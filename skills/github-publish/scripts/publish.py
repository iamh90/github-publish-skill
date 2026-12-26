"""Offline GitHub publication workbench. No network writes or automatic push."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

from guard import leaks, look, regular, require, safe_rel, scan, selected


def sha(b):
    return hashlib.sha256(b).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode()


def private_file(path, data, old=None):
    """Create exclusively or update only if the previous profile is unchanged."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if old is None:
        with path.open('xb') as f:
            os.chmod(path, 0o600)
            f.write(data)
    else:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            f.write(data)
        try:
            require(path.read_bytes() == old, '配置已被改动，请重读')
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def validate(profile, state):
    require(profile['format'] == 1 and profile['visibility'] in ('private', 'public')
            and profile['scope'] in ('source', 'product'), '配置版本或范围无效')
    require(re.fullmatch(r'[A-Za-z0-9][\w-]*/[A-Za-z0-9_.-]+', profile['repo'], re.ASCII)
            and profile['repo'].split('/')[1] not in ('.', '..'), '仓库必须是 owner/repo')
    src = Path(profile['source'])
    require(src.is_absolute() and src.is_dir() and src.resolve() == src and src.parent != src,
            '请核对项目实体目录，不能选整个磁盘')
    require(not state.is_relative_to(src), '本地配置必须在原项目和发布目录之外')
    for key in ['include', 'exclude']:
        require(isinstance(profile[key], list), '文件清单应为数组')
        for s in profile[key]:
            safe_rel(s)
    last = profile.get('last')
    if last:
        require(last['repo'] == profile['repo'] and last['visibility'] == profile['visibility']
                and last['scope'] == profile['scope'], '仓库或公开范围变化，请先单独核实')
    return src


def separate(root, src, state):
    require(root.parent != root and not root.is_relative_to(src) and not src.is_relative_to(root)
            and not state.is_relative_to(root), '候选目录必须与源项目、私有配置隔离')


def git(root, *args):
    env = {k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_NO_REPLACE_OBJECTS='1', GIT_TERMINAL_PROMPT='0', GIT_NO_LAZY_FETCH='1',
               GIT_OPTIONAL_LOCKS='0')
    proc = subprocess.run(['git', '-C', str(root), '-c', 'core.fsmonitor=false', *args],
                          env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=120)
    require(proc.returncode == 0, '读取独立 Git 目录失败，请核对仓库及对象完整性')
    return proc.stdout


def committed(tree, hashes, base, terms, review):
    meta = tree / '.git'
    require(meta.is_dir(), '请在独立的发布仓库根目录核对')
    regular(meta)
    require(Path(git(tree, 'rev-parse', '--show-toplevel').decode().strip()).resolve() == tree,
            'Git 工作树与候选目录不一致')
    head = git(tree, 'rev-parse', '--verify', 'HEAD').decode().strip()
    raw = git(tree, 'cat-file', 'commit', head).decode()
    header = raw.split('\n\n', 1)[0]
    parents = re.findall(r'^parent ([a-f0-9]+)$', header, re.M)
    if head != base:
        require(parents == ([] if base == 'new' else [base]),
                '提交含额外历史或基线已变化，请从目标分支的新基线重新整理')
    look(raw, '提交身份、签名或提交说明', terms, review)
    refs = git(tree, 'ls-tree', '-rz', '--full-tree', head).split(b'\0')
    tracked = {}
    for line in filter(None, refs):
        spec, path = line.split(b'\t', 1)
        mode, kind, oid = spec.split()
        require(kind == b'blob' and mode in (b'100644', b'100755'), '不自动发布子模块或链接')
        tracked[safe_rel(path.decode())] = oid.decode()
    require(set(tracked) == set(hashes), '磁盘与提交的文件清单不同，含遗漏或额外文件')
    for key, oid in tracked.items():
        path = tree / key
        h = hashlib.new('sha1' if len(oid) == 40 else 'sha256', usedforsecurity=False)
        h.update(f'blob {path.stat().st_size}\0'.encode())
        current = hashlib.sha256()
        with path.open('rb') as f:
            for block in iter(lambda: f.read(1024 * 1024), b''):
                h.update(block)
                current.update(block)
        require(h.hexdigest() == oid and current.hexdigest() == hashes[key],
                '内容与提交不同，检查未提交修改、过滤器或换行转换：' + key)
    return head


def run(a):
    state = a.state.expanduser().absolute()
    require(not state.is_symlink() and state.name.endswith('.json'), '需指定独立的本地 JSON 文件')
    state = state.resolve()
    if a.command == 'init':
        p = dict(format=1, repo=a.repo, visibility=a.visibility, scope=a.scope,
                 source=str(a.source.resolve()), include=[], exclude=[], languages=[],
                 license=None, presentation={}, release={}, last=None)
        validate(p, state)
        private_file(state, encode(p))
        return {'result': 'created', 'repo': p['repo'], 'next': '填写 include，初始为空，不自动选择文件'}
    require(regular(state).st_nlink == 1, '本地配置不能使用硬链接')
    original = state.read_bytes()
    p = json.loads(original.decode('utf-8-sig'))
    src = validate(p, state)
    dst = a.tree.absolute()
    require(not dst.is_symlink(), '不支持发布目录链接')
    dst = dst.resolve()
    separate(dst, src, state)
    if a.command == 'export':
        require(not dst.exists(), '目标已存在，不能覆盖。请另选空白路径。')
        if p['scope'] == 'product':
            require(all((src / s).is_file() for s in p['include']), '仅发布产品时只选单个展示文件')
        files = selected(src, p['include'], p['exclude'])
        dst.mkdir(mode=0o700, parents=True)
        for key in files:
            old, new = src / key, dst / key
            regular(old)
            require(old.resolve() == old, '源文件路径发生变化')
            new.parent.mkdir(parents=True, exist_ok=True)
            with old.open('rb') as origin, new.open('xb') as target:
                shutil.copyfileobj(origin, target)
            if os.name != 'nt' and old.stat().st_mode & 0o111:
                new.chmod(0o755)
        return {'result': 'local-copy-only', 'files': len(files), 'repo': p['repo']}

    require(dst.is_dir(), '候选目录不存在')
    roots = [dst]
    if a.assets:
        regular(a.assets)
        assets = a.assets.resolve()
        separate(assets, src, state)
        require(assets.is_dir() and not assets.is_relative_to(dst) and not dst.is_relative_to(assets)
                and not (assets / '.git').exists(), '发行附件必须存放在独立目录')
        roots.append(assets)
    terms = []
    if a.terms:
        regular(a.terms)
        require(all(not a.terms.resolve().is_relative_to(r) for r in roots + [src]),
                '敏感词清单不能在发布或项目目录内')
        terms = [line.strip().casefold() for line in a.terms.read_text(encoding='utf-8-sig').splitlines()
                 if line.strip()]
        require(terms, '指定的敏感词列表为空')
    review = set()
    text_sha = None
    if a.text:
        require(regular(a.text).st_size <= 1024 * 1024 and a.text.is_file(),
                '外发文案须为独立的小型 UTF-8 文本')
        require(not any(a.text.resolve().is_relative_to(r) for r in roots + [src])
                and a.text.resolve() != state, '文案草稿必须保存在独立位置')
        raw = a.text.read_bytes()
        require(raw.strip() and b'\0' not in raw, '外发文案为空或格式不受支持')
        look(raw.decode('utf-8-sig'), '外发文案', terms, review)
        text_sha = sha(raw)
    files = selected(dst)
    if p['scope'] == 'product':
        require(all(re.fullmatch(r'(?i)(?:.+\.(?:md|rst|jpg|jpeg|webp|png|gif|mp4|svg|txt)|LICENSE|NOTICE)', k)
                    for k in files), '仅发布产品时，公开树只允许展示文档、图片和视频')
        review.add('确认展示素材和每个安装包都不含未授权源码')
    hashes = scan(dst, files, terms, review)
    attachments = scan(assets, selected(assets), terms, review, '附件/') if a.assets else {}
    if attachments:
        require(all('/' not in name for name in attachments), '附件应放在同一层目录')
        review.add('核对所有下载文件、签名与内容')
    head = None
    if a.base:
        require(a.base == 'new' or re.fullmatch('[0-9a-f]{40}(?:[0-9a-f]{24})?', a.base),
                '基线应为完整提交号或 new')
        require(not (a.base == 'new' and p.get('last')), '已有发布记录，禁止重建根提交')
        head = committed(dst, hashes, a.base, terms, review)
    scanners = [leaks(root, a.require_scanner) for root in roots]
    if 'unavailable' in scanners:
        review.add('未执行 Gitleaks，请检查风险并使用适用的补充扫描')
    last = p.get('last') or {}
    if a.base and last and last['commit'] != a.base:
        review.add('远端基线与上次记录不一致，须核对他人的修改和冲突')
    previous = last.get('files', {})
    diff = {'added': [k for k in files if k not in previous],
            'modified': [k for k in files if k in previous and hashes[k] != previous[k]],
            'removed': sorted(previous.keys() - hashes.keys())}
    if diff['removed']:
        review.add('核实移除项，防止遗漏远端独有文件')
    if a.tag:
        require(head and re.fullmatch(r'[A-Za-z0-9][\w./+-]*', a.tag)
                and '..' not in a.tag and '//' not in a.tag and not a.tag.endswith(('/', '.')),
                '标签需指向已核对的提交，格式无效')
        old = p.get('last_release')
        if old and old['tag'] == a.tag:
            require(old['commit'] == head and old['assets'] == attachments,
                    '同名发行版已有不同内容，不得改写已发布版本')
    manifest = dict(repo=p['repo'], visibility=p['visibility'], scope=p['scope'],
                    commit=head, files=hashes)
    fingerprint = sha(encode([manifest, a.base, a.tag, attachments, text_sha, scanners, sorted(review),
                              sha(encode(terms)), sha(original)]))
    report = dict(repo=p['repo'], visibility=p['visibility'], scope=p['scope'], commit=head,
                  delta=diff, assets=attachments, review=sorted(review), gitleaks=scanners,
                  fingerprint=fingerprint, tag=a.tag, text_sha256=text_sha)
    if a.reviewed:
        require(head and a.reviewed == fingerprint, '内容、提交、配置或检查结果已改变，重新检查')
        report['result'] = 'matched'
    else:
        report['result'] = 'review-needed' if head else 'preview-only'
    if a.command == 'record':
        require(a.reviewed and head and a.observed == head and a.observed_repo == p['repo'],
                '远端读回的仓库或提交与审核对象不符')
        require(a.observed_visibility == p['visibility'], '可见性不符')
        if a.tag:
            require(a.observed_tag == a.tag and a.observed_target == head, '发行标签或目标不一致')
            p['last_release'] = dict(tag=a.tag, commit=head, assets=attachments)
        else:
            require(not attachments and not a.observed_tag and not a.observed_target, '源码同步不记录发行附件')
        p['last'] = manifest
        private_file(state, encode(p), original)
        report['result'] = 'recorded-from-supplied-evidence'
    return report


def main():
    cli = argparse.ArgumentParser(description='本地发布副本和提交核验。所有命令均不推送。')
    cmds = cli.add_subparsers(dest='command', required=True)
    for name in ('init', 'export', 'check', 'record'):
        sub = cmds.add_parser(name)
        sub.add_argument('--state', type=Path, required=True)
        if name == 'init':
            sub.add_argument('--source', type=Path, required=True)
            sub.add_argument('--repo', required=True)
            sub.add_argument('--visibility', choices=['public', 'private'], required=True)
            sub.add_argument('--scope', choices=['source', 'product'], required=True)
            continue
        sub.add_argument('--tree', type=Path, required=True)
        if name == 'export':
            continue
        sub.add_argument('--base', required=name == 'record')
        sub.add_argument('--assets', type=Path)
        sub.add_argument('--text', type=Path, help='外发文案的独立 UTF-8 草稿')
        sub.add_argument('--terms', type=Path)
        sub.add_argument('--tag')
        sub.add_argument('--require-scanner', action='store_true')
        sub.add_argument('--reviewed', required=name == 'record')
        if name == 'record':
            sub.add_argument('--observed', required=True)
            sub.add_argument('--observed-repo', required=True)
            sub.add_argument('--observed-visibility', required=True)
            sub.add_argument('--observed-tag')
            sub.add_argument('--observed-target')
    try:
        report = run(cli.parse_args())
        print(encode(report).decode(), end='')
        return 0 if report['result'] != 'review-needed' else 3
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError,
            zipfile.BadZipFile, RuntimeError, EOFError) as exc:
        reason = str(exc) if type(exc) is ValueError else type(exc).__name__
        print(json.dumps({'result':'blocked', 'reason':reason}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
