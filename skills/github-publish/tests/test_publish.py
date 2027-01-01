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

    def test_reader_natural_phrasing_does_not_block(self):
        path = self.tree / 'README.md'
        for text, title, body in [
            ('运行后显示“已保存”。', '完整日志', '预期输出：已保存。'),
            ('When it finishes, the page shows “Saved”.', 'Full logs', 'Expected output: Saved'),
            ('저장하면 완료 문구가 표시됩니다.', '로그', '예상 출력: 완료'),
            ('已提醒读者先备份。', '故障排查', '警告：这会覆盖本地数据。'),
        ]:
            with self.subTest(text=text):
                path.write_text(text + '\n<details><summary>' + title + '</summary>' +
                                body + '</details>', encoding='utf8')
                report = self.check()
                self.assertEqual(report['result'], 'preview-only')
                self.assertEqual(sum('折叠' in note for note in report['review']), 1)
                self.assertNotIn(body, str(report['review']))

    def test_reader_combines_hints_without_grading_the_text(self):
        page = self.tree / 'README.md'
        page.write_text('Expected output: Saved')
        (self.tree / 'README.en.md').write_text('Expected output: Saved')
        base = self.commit()
        page.write_text('保存完成时屏幕显示“已保存”。\n<details><summary>日志</summary>预期输出：已保存。</details>\n'
                        '<details><summary>排错</summary>出错时请重试。</details>', encoding='utf8')
        self.commit()
        report = self.check('--base', base, rc=3)
        notes = [s for s in report['review'] if s.startswith('README.md ')]
        self.assertEqual(len(notes), 1)
        for clue in ('折叠', '旧版', '译文', '结果', '2', '3'):
            self.assertIn(clue, notes[0])
        self.assertNotIn('已保存', str(notes))
        self.assertEqual(self.check('--base', base, '--reviewed', report['fingerprint'])['result'], 'matched')

    def test_reader_only_reuses_confirmed_unchanged_evidence(self):
        page = self.tree / 'README.md'
        page.write_text('Ready.\n<details><summary>Details</summary>More info</details>')
        first = self.commit()
        report = self.check('--base', 'new', rc=3)
        self.assertIn('折叠', ' '.join(report['review']))
        self.call('record', '--tree', self.tree, '--base', 'new', '--reviewed', report['fingerprint'],
                  '--observed-repo', REPO, '--observed-visibility', 'public', '--observed', first)
        cached = self.check('--base', first, rc=3)
        self.assertTrue(cached['readme_review_reused'])
        self.assertNotIn('折叠', ' '.join(cached['review']))
        self.assertEqual(cached['readmes'], report['readmes'])
        for opts in [('--full',), ('--tag', 'v1.0.0')]:
            self.assertIn('折叠', ' '.join(self.check('--base', first, *opts, rc=3)['review']))
        self.config(languages=['fr'])
        self.assertIn('折叠', ' '.join(self.check('--base', first, rc=3)['review']))
        page.write_text('Different.\n<details><summary>Details</summary>More info</details>')
        self.commit()
        self.assertIn('折叠', ' '.join(self.check('--base', first, rc=3)['review']))

    def test_reader_routes_hidden_essentials_for_review(self):
        path = self.tree / 'README.md'
        for label, content in [
            ('如何核对这次运行', '对照两次校验值，两者应当相同。'),
            ('How to verify your run', 'The checksums should match.'),
            ('실행 결과 확인하기', '두 값이 일치해야 합니다.'),
            ('More', 'Warning: this will overwrite your backup.'),
            ('注意事项', '必要步骤：先安装运行环境。'),
            ('More', 'Expected output: done'),
            ('상세 정보', '필수 조건: Python 3'),
        ]:
            with self.subTest(label=label):
                path.write_text('# Demo\n~~~sh\nrun\n~~~\n<DETAILS\n class="a"><summary>'
                                + label + '</summary>\n' + content + '\n</details>', encoding='utf8')
                notes = ' '.join(self.check()['review'])
                self.assertIn('README.md', notes)
                self.assertIn('折叠', notes)
                self.assertNotIn(content, notes)

    def test_reader_preserves_legitimate_alternatives(self):
        path = self.tree / 'README.md'
        for body in [
            '运行后会看到绿色对勾。',
            '<details open><summary>Expected output</summary>Done</details>',
            '<details><summary>Expected output: Done</summary>Diagnostic log</details>',
            'Expected output: Done\n<details><summary>Full log</summary>\n'
            '~~~text\nExpected output: Done\n~~~\n</details>',
            'Expected output: Done\n<details><summary>Expected output</summary>Done</details>',
            '`<details><summary>Warning</summary>item</details>`',
            '<!-- <details><summary>Warning</summary>item</details> -->',
            '```html\n<details><summary>Warning</summary>item</details>\n```',
            '    <details><summary>Warning</summary>item</details>',
            '~~~sh\ncat README.md\n~~~\n<details><summary>完整排错日志</summary>'
            '\n~~~text\nWarning: sample only\n~~~\n</details>',
        ]:
            with self.subTest(body=body):
                path.write_text('# Demo\n' + body, encoding='utf8')
                self.assertIn('README.md', self.check()['readmes'])
        path.write_text('<details><summary>More</summary>Unclear</details>')
        self.assertIn('折叠', ' '.join(self.check()['review']))

    def test_reader_rechecks_record_and_translations(self):
        page = self.tree / 'README.ko.md'
        page.write_text('실행 결과 확인하기\n두 값이 일치해야 합니다.', encoding='utf8')
        base = self.commit()
        token = self.check('--base', 'new', rc=3)['fingerprint']
        page.write_text('<details open><summary>Info</summary><details>'
                        '<summary>실행 결과 확인하기</summary>두 값을 비교하세요.</details></details>', encoding='utf8')
        head = self.commit()
        for flags in [[], ['--full']]:
            notes = self.check('--base', base, *flags, rc=3)['review']
            self.assertTrue(any('README.ko.md' in n and '折叠' in n for n in notes))
        self.assertIn('重新检查', self.check('--base', base, '--reviewed', token, rc=2)['reason'])
        report = self.call('record', '--tree', self.tree, '--base', base, '--reviewed', token,
                           '--observed-repo', REPO, '--observed-visibility', 'public', '--observed', head, rc=2)
        self.assertIn('重新检查', report['reason'])
        self.assertIsNone(self.config()['last'])

    def test_reader_local_links_and_missing_content(self):
        path = self.tree / 'README.md'
        path.write_text('<!-- Placeholder -->')
        self.assertIn('README.md', self.check(rc=2)['reason'])
        path.write_text('[English](./README.en.md#demo)\n![Example](docs/shot.png)')
        self.assertIn('引用', ' '.join(self.check()['review']))
        self.commit()
        self.assertIn('引用', self.check('--base', 'new', rc=2)['reason'])
        (self.tree / 'README.en.md').write_text('## Hello\n[Back](README.md)')
        (self.tree / 'docs').mkdir()
        (self.tree / 'docs/shot.png').write_bytes(b'\0image')
        path.write_text('<a href="README.en.md">English</a>\n![A](docs/shot.png)'
                        '\n[external](https://example.org/README.fr.md)\n`[text](README.es.md)`')
        head = self.commit()
        self.check('--base', head, rc=3)
        (self.tree / 'docs/shot.png').unlink()
        self.commit()
        self.assertIn('引用', self.check('--base', head, rc=2)['reason'])

    def test_reader_reviews_rewording_instead_of_pinning_copy(self):
        page = self.tree / 'README.md'
        page.write_text('# Demo\n```sh\nrun\n```\nExpected output: Done')
        base = self.commit()
        page.write_text('# Demo\n```sh\nrun\n```\nLook for a green tick.')
        self.commit()
        report = self.check('--base', base, rc=3)
        self.assertTrue(any('README.md' in s and '结果' in s for s in report['review']))
        self.check('--base', base, '--reviewed', report['fingerprint'])
        page.write_text('# Demo\n```sh\nrun\n```')
        self.commit()
        self.assertIn('结果', ' '.join(self.check('--base', base, '--linear', rc=3)['review']))

    def test_reader_compares_steps_without_locking_layout(self):
        path = self.tree / 'README.md'
        detail = '<details><summary>Expected output</summary><pre>OK</pre></details>'
        for prefix in ['# Demo\n', 'Expected output: One\n~~~sh\nrun second\n~~~\n']:
            path.write_text(prefix + detail, encoding='utf8')
            self.assertIn('折叠', ' '.join(self.check()['review']))
        for text in [detail + '\nExpected output: OK',
                     '<details><summary>Optional troubleshooting</summary>Warning: demo log</details>',
                     '预期输出为 OK。\n<details><summary>预期输出</summary>OK</details>']:
            path.write_text(text, encoding='utf8')
            self.assertEqual(self.check()['result'], 'preview-only')

    def test_reader_compares_peers_without_imposing_language_defaults(self):
        path = self.tree / 'README.md'
        path.write_text('Expected output: Done', encoding='utf8')
        self.assertFalse(any('译文' in item for item in self.check()['review']))
        page = self.tree / 'README.ko.md'
        page.write_text('### 체험\nWelcome!', encoding='utf8')
        self.assertTrue(any('README.ko.md' in item and '译文' in item for item in self.check()['review']))
        page.write_text('실행 결과: Done', encoding='utf8')
        self.assertFalse(any('译文' in item for item in self.check()['review']))
        page.write_bytes(b'\xff\xfe')
        self.assertIn('解析范围', ' '.join(self.check()['review']))

    def test_reader_rechecks_links_with_cached_homepage(self):
        img = self.tree / 'shot.png'
        img.write_bytes(b'\0image')
        (self.tree / 'README.md').write_text('# Example\n![A](shot.png)')
        first = self.commit()
        report = self.check('--base', 'new', rc=3)
        self.call('record', '--tree', self.tree, '--base', 'new', '--reviewed', report['fingerprint'],
                  '--observed-repo', REPO, '--observed-visibility', 'public', '--observed', first)
        img.unlink()
        self.commit()
        self.assertIn('图片引用', self.check('--base', first, rc=2)['reason'])
        self.assertEqual(self.config()['last']['commit'], first)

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

    def test_multilingual_profile(self):
        default = ['en', 'zh-CN']
        self.assertEqual(self.config()['languages'], default)
        self.config(languages=[])
        self.assertEqual(self.check()['languages'], default)
        original = ['zh-CN', 'en']
        self.config(languages=original)
        self.assertEqual(self.check()['languages'], original)
        self.state = self.home / 'private.json'
        self.call('init', '--source', self.src, '--scope', 'source', '--repo', REPO,
                  '--visibility', 'private')
        self.assertEqual(self.config()['languages'], default)
        self.state = self.home / 'extra.json'
        opts = ('init', '--source', self.src, '--scope', 'source', '--repo', REPO, '--visibility', 'private')
        self.call(*opts, '--language', '../bad', rc=2)
        self.call(*opts, '--language', 'ko', '--language', 'ja', '--language', 'en', '--language', 'ko')
        self.assertEqual(self.check()['languages'], [*default, 'ko', 'ja'])
        self.config(languages=['fr'])
        self.assertEqual(self.check()['languages'], ['fr'])

    def test_reuse_bound_to_recorded_baseline(self):
        picture = self.tree / 'photo.png'
        picture.write_bytes(b'\0demo')
        first = self.commit()
        report = self.check('--base', 'new', rc=3)
        self.assertEqual(report['reused'], 0)
        self.call('record', '--tree', self.tree, '--base', 'new', '--reviewed', report['fingerprint'],
                  '--observed-repo', REPO, '--observed-visibility', 'public', '--observed', first)
        (self.tree / 'news.md').write_text('fresh')
        self.commit()
        update = self.check('--base', first, rc=3)
        self.assertEqual(update['reused'], 2)
        full = self.check('--base', first, '--full', rc=3)
        self.assertEqual(full['reused'], 0)
        self.assertTrue(any('photo.png' in msg for msg in full['review']))
        self.check('--base', first, '--reviewed', full['fingerprint'], rc=2)
        self.assertFalse(any('photo.png' in msg for msg in update['review']))
        self.assertEqual(update['delta']['added'], ['news.md'])
        terms = self.home / 'terms.txt'
        terms.write_text('示例', encoding='utf-8')
        self.check('--base', first, '--terms', terms, rc=2)
        last = self.config()['last']
        last.pop('policy')
        self.config(last=last)
        self.assertEqual(self.check('--base', first, rc=3)['reused'], 0)
        (self.tree / 'README.md').write_text(FAKE)
        self.check('--base', first, rc=2)

    def test_batch_history_and_removed_images(self):
        if self.check()['gitleaks'] != ['completed']:
            self.skipTest('requires Gitleaks for multi-commit history')
        base = self.commit()
        screenshot = self.tree / 'image.png'
        screenshot.write_bytes(b'\0demo')
        first = self.commit('Add example')
        (self.tree / 'help.md').write_text('Guide')
        second = self.commit('Document')
        screenshot.unlink()
        tip = self.commit('Remove example')
        self.check('--base', base, rc=2)
        opts = ['--base', base, '--linear']
        result = self.check(*opts, rc=3)
        self.assertEqual(result['history']['commits'], [first, second, tip])
        self.assertEqual(len(result['history']['intermediate']), 1)
        self.assertIn('image.png', ' '.join(result['review']))
        self.check(*opts, '--reviewed', result['fingerprint'])
        self.assertEqual(self.git('rev-parse', 'HEAD'), tip)
        self.assertEqual(self.git('status', '--porcelain'), '')

    def test_batch_history_secrets_and_banned_paths(self):
        base = self.commit()
        for name, value, cause in [('note.txt', FAKE, '凭据'), ('local.db', 'test', '禁发路径')]:
            path = self.tree / name
            path.write_text(value)
            self.commit('Intermediate')
            path.unlink()
            tip = self.commit('Remove')
            self.assertIn(cause, self.check('--linear', '--base', base, rc=2)['reason'])
            base = tip
        path = self.tree / 'intro.md'
        path.write_text('Public')
        self.commit(FAKE)
        path.write_text('Other')
        self.commit('Clean title')
        self.assertIn('凭据', self.check('--linear', '--base', base, rc=2)['reason'])

    def test_history_requires_scanner(self):
        base = self.commit()
        f = self.tree / 'changed.txt'
        f.write_text('token = "'+'glpat-'+'bY2FR5kg8Rt21UxqS2p4'+'"')
        self.commit()
        f.write_text('ok')
        self.commit()
        self.assertIn('Gitleaks', self.check('--linear', '--base', base, rc=2)['reason'])

    def test_history_rejects_unrelated_base_and_merge(self):
        base = self.commit()
        self.git('checkout', '-qb', 'other')
        (self.tree / 'other.txt').touch()
        branch = self.commit()
        self.git('checkout', '-q', 'main')
        (self.tree / 'main.txt').touch()
        self.commit()
        self.check('--linear', '--base', branch, rc=2)
        self.git('merge', '--no-ff', '-qm', 'Example merge', 'other')
        self.check('--linear', '--base', base, rc=2)

    def test_archive_case_conflicts_fail_closed(self):
        folder = self.home / 'assets'
        folder.mkdir()
        args = ['--assets', folder]
        for ext, prefix in [('zip', 'res/'), ('apk', 'assets/'), ('apk', 'res/')]:
            f = folder / ('app.' + ext)
            with zipfile.ZipFile(f, 'w') as z:
                z.writestr('AndroidManifest.xml', b'\0manifest')
                z.writestr('resources.arsc', b'\0resources')
                z.writestr(prefix + 'aB.png', b'\0image')
                z.writestr(prefix + 'ab.png', b'\0image')
            self.check(*args, rc=2)
            self.check(*args, '--android-tools', self.src, rc=2)
            f.unlink()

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
