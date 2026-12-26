"""Offline behavioural tests. Only temporary directories and local Git remotes."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'publish.py'
REPO = 'example-org/sample'
FAKE = 'gh' + 'p_' + 'x' * 36


class Publish(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.src = self.home / '源 项目'
        self.src.mkdir()
        (self.src / 'README.md').write_text('# 示例\n', encoding='utf-8')
        (self.src / 'local.db').write_text('example')
        self.tree = self.home / '候选'
        self.state = self.home / 'private' / 'profile.json'
        self.env = {k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
        self.env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='file',
                        GIT_AUTHOR_NAME='Example', GIT_COMMITTER_NAME='Example',
                        GIT_AUTHOR_EMAIL='test@example.org', GIT_COMMITTER_EMAIL='test@example.org',
                        PYTHONUTF8='1')
        self.call('init', '--source', self.src, '--scope', 'source', '--repo', REPO,
                  '--visibility', 'public')
        self.config(include=['README.md'])
        self.call('export', '--tree', self.tree)

    def config(self, **updates):
        obj = json.loads(self.state.read_text(encoding='utf-8'))
        if updates:
            obj.update(updates)
            self.state.write_text(json.dumps(obj), encoding='utf-8')
        return obj

    def call(self, *args, rc=0):
        proc = subprocess.run([sys.executable, '-B', str(SCRIPT), *map(str,args), '--state', str(self.state)],
                              capture_output=True, cwd=self.home, env=self.env, timeout=45)
        output = (proc.stdout + proc.stderr).decode()
        self.assertNotIn(FAKE, output)
        self.assertEqual(proc.returncode, rc, output)
        return json.loads(output)

    def git(self, *args, root=None):
        cmd = ['git', '-c', 'core.autocrlf=false', '-c', 'commit.gpgsign=false', *map(str,args)]
        proc = subprocess.run(cmd, cwd=root or self.tree, capture_output=True, env=self.env, timeout=15)
        self.assertEqual(proc.returncode, 0, proc.stderr.decode(errors='replace'))
        return proc.stdout.decode().strip()

    def commit(self, message='Example'):
        if not (self.tree / '.git').exists():
            self.git('init','-q','-b','main')
        self.git('add', '--all')
        self.git('commit','-qm', message)
        return self.git('rev-parse','HEAD')

    def check(self, *args, rc=0):
        return self.call('check', '--tree', self.tree, *args, rc=rc)

    def test_export_is_opt_in(self):
        self.assertEqual([p.name for p in self.tree.iterdir()], ['README.md'])
        self.assertEqual(self.check()['result'], 'preview-only')
        self.call('export','--tree',self.tree,rc=2)
        self.call('export','--tree',self.src/'out',rc=2)
        other = self.home/'other'
        for include in ([], ['local.db'], ['../outside'], ['.git/config'], ['README.md','README.md']):
            self.config(include=include)
            self.call('export','--tree',other,rc=2)
            self.assertFalse(other.exists())
        self.assertEqual((self.src/'local.db').read_text(), 'example')

    def test_no_hard_links(self):
        os.link(self.src / 'README.md',self.tree / 'link.txt')
        self.check(rc=2)

    def test_secrets_and_review(self):
        note = self.tree/'note.txt'
        note.write_text(FAKE)
        self.check(rc=2)
        note.write_text('fictitious customer')
        terms = self.home/'terms'
        terms.write_text('FICTITIOUS')
        out = self.check('--terms',terms,rc=2)
        self.assertNotIn('fictitious', str(out).lower())
        (self.tree/'sample.png').write_bytes(b'png\0image')
        self.assertTrue(any('sample.png' in s for s in self.check()['review']))
        (self.tree/'bundle.jar').write_bytes(b'bad')
        self.check(rc=2)

    def test_assets(self):
        directory = self.home/'artifacts'
        directory.mkdir()
        z = directory/'app.apk'
        for path, value in [('local.db','example'),('test.txt',FAKE),('../escape','example')]:
            with zipfile.ZipFile(z,'w') as f:
                f.writestr(path,value)
            self.check('--assets',directory,rc=2)
        with zipfile.ZipFile(z,'w') as f:
            f.writestr('about.txt','example')
        h = self.check('--assets',directory)['assets']['app.apk']
        self.assertEqual(h,hashlib.sha256(z.read_bytes()).hexdigest())

    def test_product_mode(self):
        self.config(scope='product')
        (self.tree/'backend.py').touch()
        self.check(rc=2)

    def test_release_binding(self):
        c = self.commit()
        folder = self.home/'assets'
        folder.mkdir()
        asset = folder/'build.dat'
        notes = self.home/'draft.md'
        notes.write_text('Release')
        asset.write_bytes(b'first')
        opts = ['--base','new','--tag','v1.0.0','--text',notes,'--assets',folder]
        token = self.check(*opts,rc=3)['fingerprint']
        notes.write_text('Release changed')
        self.check(*opts,'--reviewed',token,rc=2)
        notes.write_text('Release')
        asset.write_bytes(b'second')
        self.check(*opts,'--reviewed',token,rc=2)
        self.config(last_release={'tag':'v1.0.0','commit':c,'assets':{}})
        self.check(*opts,rc=2)

    def test_changed_base_and_omissions(self):
        base = self.commit()
        self.config(last={'repo':REPO,'visibility':'public','scope':'source',
                          'commit':'1'*40,'files':{'extra.md':'a'}})
        result = self.check('--base',base,rc=3)
        self.assertIn('extra.md',result['delta']['removed'])
        self.assertIn('远端基线',' '.join(result['review']))
        self.check('--base','new',rc=2)

    def test_public_changelog(self):
        log = self.src/'CHANGELOG.md'
        data = ('# Changes\n## [Unreleased]\n### Added\n- Preview\n'
                '## [1.2.0] - 2025-04-01\n### Security\n- Update\n'
                '## [1.2.0-rc.1]\n### Changed\n- Test\n## 1.1.0\n- Before\n')
        log.write_bytes(data.encode())
        def notes(tag, rc):
            out = self.home/(tag+'.md')
            result = subprocess.run([sys.executable,'-B',str(SCRIPT.with_name('notes.py')),
                                     '--log',log,'--tag',tag,'--out',out],
                                    env=self.env,cwd=self.home,capture_output=True,timeout=10)
            self.assertEqual(result.returncode, rc, result.stderr)
            if not rc:
                return out.read_text(encoding='utf-8')
        self.assertEqual(notes('v1.2.0',0),'### Security\n- Update\n')
        self.assertEqual(notes('Unreleased',0),'### Added\n- Preview\n')
        notes('v1.2.0',2)
        notes('1.2',2)
        self.assertEqual(log.read_bytes(),data.encode())
        log.write_bytes((data+'## v1.2.0\n- Duplicate\n').encode())
        notes('1.2.0',2)

    def test_content_and_history(self):
        self.commit()
        opts = ['--base','new']
        token = self.check(*opts,rc=3)['fingerprint']
        self.check(*opts,'--reviewed',token)
        f = self.tree/'README.md'
        old = f.read_bytes()
        f.write_bytes(b'changed')
        self.check(*opts,'--reviewed',token,rc=2)
        f.write_bytes(old)
        self.git('commit','--amend','-qm','new message')
        self.check(*opts,'--reviewed',token,rc=2)
        (self.tree/'extra').touch()
        self.check(*opts,rc=2)
        self.commit()
        self.check(*opts,rc=2)

    def test_private_commit_text(self):
        self.commit(FAKE)
        self.check('--base','new',rc=2)

    def test_local_roundtrip(self):
        remote = self.home/'remote.git'
        self.git('init','--bare','-q','-b','main',remote)
        first = self.commit()
        opts = ['--tree',self.tree,'--base','new']
        report = self.call('check',*opts,rc=3)
        opts += ['--reviewed',report['fingerprint']]
        self.call('check',*opts)
        self.git('push',remote,first+':refs/heads/main')
        readback = self.git('rev-parse','refs/heads/main',root=remote)
        evidence = ['--observed-repo',REPO,'--observed-visibility','public']
        self.call('record',*opts,*evidence,'--observed','0'*40,rc=2)
        self.assertIsNone(self.config()['last'])
        self.call('record',*opts,*evidence,'--observed',readback)
        self.assertEqual(self.config()['last']['commit'],first)
        (self.tree/'README.md').write_bytes(b'new')
        second = self.commit()
        self.check('--base','0'*40,rc=2)
        tag = 'v1.0.0'
        opts = ['--tree',self.tree,'--base',first,'--tag',tag]
        report = self.call('check',*opts,rc=3)
        self.assertEqual(report['delta']['modified'],['README.md'])
        opts += ['--reviewed',report['fingerprint']]
        self.call('check',*opts)
        self.git('tag',tag,second)
        self.git('push',remote,second+':refs/heads/main','refs/tags/'+tag)
        readback = self.git('rev-parse','refs/heads/main',root=remote)
        target = self.git('rev-parse',tag+'^{commit}',root=remote)
        evidence += ['--observed', readback, '--observed-tag',tag]
        self.call('record',*opts,*evidence,'--observed-target',first,rc=2)
        self.call('record',*opts,*evidence,'--observed-target',target)
        self.assertEqual(self.config()['last_release']['commit'],second)
        self.assertEqual(self.check('--base',second,rc=3)['delta'],
                         dict(added=[],removed=[],modified=[]))
        self.assertFalse((self.src/'.git').exists())

    def test_scanner(self):
        if self.check()['gitleaks'] == ['completed']:
            self.assertEqual(self.check('--require-scanner')['gitleaks'],['completed'])
            (self.tree/'example.txt').write_text('token = "'+'glpat-'+'bY2FR5kg8Rt21UxqS2p4'+'"')
            self.assertIn('Gitleaks',self.check('--require-scanner',rc=2)['reason'])
        self.env['PATH']=''
        self.env.pop('CODEX_HOME', None)
        self.check('--require-scanner',rc=2)
        self.assertEqual(self.check()['gitleaks'],['unavailable'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
