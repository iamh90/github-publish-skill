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

from readme import MAX_PAGE, baseline_signals, check_readmes, is_readme
from guard import allowed, leaks, look, regular, require, safe_rel, scan, selected


DEFAULT_LANGUAGES = ['en', 'zh-CN']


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
    langs = profile.get('languages', [])
    require(isinstance(langs, list) and all(isinstance(s, str) and s.strip() for s in langs),
            'languages 应为语言列表')
    last = profile.get('last')
    if last:
        require(last['repo'] == profile['repo'] and last['visibility'] == profile['visibility']
                and last['scope'] == profile['scope'], '仓库或公开范围变化，请先单独核实')
    return src


def separate(root, src, state):
    require(root.parent != root and not root.is_relative_to(src) and not src.is_relative_to(root)
            and not state.is_relative_to(root), '候选目录必须与源项目、私有配置隔离')


def git(root, *args, output=subprocess.PIPE):
    env = {k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_NO_REPLACE_OBJECTS='1', GIT_TERMINAL_PROMPT='0', GIT_NO_LAZY_FETCH='1',
               GIT_OPTIONAL_LOCKS='0')
    proc = subprocess.run(['git', '-C', str(root), '-c', 'core.fsmonitor=false', *args],
                          env=env, stdout=output, stderr=subprocess.DEVNULL, timeout=120)
    require(proc.returncode == 0, '读取独立 Git 目录失败，请核对仓库及对象完整性')
    return proc.stdout


def tree_index(tree, commit, product, terms, review):
    tracked, seen = {}, set()
    refs = git(tree, 'ls-tree', '-rz', '--full-tree', commit).split(b'\0')
    for line in filter(None, refs):
        spec, path = line.split(b'\t', 1)
        mode, kind, oid = spec.split()
        require(kind == b'blob' and mode in (b'100644', b'100755'), '不自动发布子模块或链接')
        key = safe_rel(path.decode())
        look(key, '提交文件名', terms, review)
        require(allowed(key) and key.casefold() not in seen, '提交包含禁发路径或大小写冲突')
        seen.add(key.casefold())
        tracked[key] = oid.decode()
    if product:
        product_files(tracked, review)
    return tracked


def product_files(files, review):
    require(all(re.fullmatch(r'(?i)(?:.+\.(?:md|rst|jpg|jpeg|webp|png|gif|mp4|svg|txt)|LICENSE|NOTICE)', k)
                for k in files), '仅发布产品时，公开树只允许展示文档、图片和视频')
    review.add('确认展示素材和每个安装包都不含未授权源码')


def check_history(tree, head, base, linear, tracked, product, terms, review, tools):
    """Check the raw parent chain. A clean tip cannot hide deleted files or earlier messages."""
    revisions = head if base == 'new' else base + '..' + head
    commits = [head]
    if linear and base != head:
        commits = git(tree, 'rev-list', '--first-parent', '--reverse', revisions).decode().splitlines()
        require(commits and commits[-1] == head, '目标基线与当前提交不在同一条历史中')
    parent = base
    checked = set(tracked.items())
    intermediate = []
    with tempfile.TemporaryDirectory() as scratch:
        for commit in commits:
            raw = git(tree, 'cat-file', 'commit', commit).decode()
            parents = re.findall(r'^parent ([a-f0-9]+)$', raw.split('\n\n', 1)[0], re.M)
            if head != base:
                require(parents == ([] if parent == 'new' else [parent]),
                        '不是直接后继提交。连续提交可用 --linear，合并或基线变化需单独核实')
            parent = commit
            look(raw, '提交身份、签名或提交说明', terms, review)
            if commit == head:
                continue
            index = tree_index(tree, commit, product, terms, review)
            for key, oid in index.items():
                if (key, oid) in checked:
                    continue
                checked.add((key, oid))
                directory = Path(scratch) / commit
                target = directory / key
                target.parent.mkdir(exist_ok=True, parents=True)
                with target.open('xb') as stream:
                    git(tree, 'cat-file', 'blob', oid, output=stream)
                scan(directory, [key], terms, review, '中间提交/' + commit[:12] + '/', tools=tools)
                intermediate.append([commit, key, oid])
        if intermediate:
            leaks(Path(scratch), True)
    if len(commits) > 1:
        leaks(tree, True, revisions)
    return {'commits': commits, 'intermediate': intermediate}


def committed(tree, hashes, base, terms, review, linear, product, tools):
    meta = tree / '.git'
    require(meta.is_dir(), '请在独立的发布仓库根目录核对')
    regular(meta)
    require(Path(git(tree, 'rev-parse', '--show-toplevel').decode().strip()).resolve() == tree,
            'Git 工作树与候选目录不一致')
    head = git(tree, 'rev-parse', '--verify', 'HEAD').decode().strip()
    tracked = tree_index(tree, head, product, terms, review)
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
    history = check_history(tree, head, base, linear, tracked, product, terms, review, tools)
    return head, history, tracked


def prior_readmes(tree, base, tracked):
    """Use the verified parent tree, not a mutable working directory or an old profile."""
    if not base or base == 'new':
        return {}
    prior = {}
    for row in git(tree, 'ls-tree', '-rz', '--full-tree', base).split(b'\0'):
        if not row:
            continue
        spec, path = row.split(b'\t', 1)
        key = path.decode()
        if not is_readme(key):
            continue
        mode, kind, oid = spec.split()
        if tracked.get(key) == oid.decode():
            continue
        prior[key] = None
        if key not in tracked or kind != b'blob' or mode not in (b'100644', b'100755'):
            continue
        if int(git(tree, 'cat-file', '-s', oid.decode())) <= MAX_PAGE:
            prior[key] = baseline_signals(git(tree, 'cat-file', 'blob', oid.decode()))
    return prior


def run(a):
    state = a.state.expanduser().absolute()
    require(not state.is_symlink() and state.name.endswith('.json'), '需指定独立的本地 JSON 文件')
    state = state.resolve()
    if a.command == 'init':
        p = dict(format=1, repo=a.repo, visibility=a.visibility, scope=a.scope,
                 source=str(a.source.resolve()), include=[], exclude=[],
                 languages=list(dict.fromkeys([*DEFAULT_LANGUAGES, *a.language])),
                 license=None, presentation={}, release={}, last=None)
        require(all(re.fullmatch(r'[A-Za-z]{2,3}(?:-[a-zA-Z0-9]{2,8})*', lang) for lang in a.language),
                '请使用语言代码，如 ko 或 ja')
        validate(p, state)
        private_file(state, encode(p))
        return {'result': 'created', 'repo': p['repo'], 'languages': p['languages'], 'next': '填写 include，初始为空，不自动选择文件'}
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
    product = p['scope'] == 'product'
    if product:
        product_files(files, review)
    tools = None
    if a.android_tools:
        tools = a.android_tools.resolve(strict=True)
        regular(tools)
        require(tools.is_dir() and all(not tools.is_relative_to(root) for root in roots + [src]),
                '只允许使用待审核目录以外的可信 Android SDK')
    require(not a.linear or a.base, '批量核验需要明确的提交基线')
    last = p.get('last') or {}
    previous = last.get('files', {})
    # Only trust an already recorded baseline in the private profile. Rehash every file.
    policy = sha(encode([sha(Path(__file__).read_bytes()),
                         sha(Path(__file__).with_name('guard.py').read_bytes()),
                         sha(Path(__file__).with_name('readme.py').read_bytes()), str(src),
                         {k: v for k, v in p.items() if k not in ('last', 'last_release')}]))
    reuse = previous if (not a.full and a.base and a.base == last.get('commit') and not terms
                         and last.get('policy') == policy) else {}
    hashes = scan(dst, files, terms, review, previous=reuse, tools=tools)
    reused = sum(reuse.get(path) == digest for path, digest in hashes.items())
    attachments = scan(assets, selected(assets), terms, review, '附件/', tools=tools) if a.assets else {}
    if attachments:
        require(all('/' not in name for name in attachments), '附件应放在同一层目录')
        review.add('核对所有下载文件、签名与内容')
    head, history, tracked = None, None, {}
    if a.base:
        require(a.base == 'new' or re.fullmatch('[0-9a-f]{40}(?:[0-9a-f]{24})?', a.base),
                '基线应为完整提交号或 new')
        require(not (a.base == 'new' and p.get('last')), '已有发布记录，禁止重建根提交')
        head, history, tracked = committed(dst, hashes, a.base, terms, review, a.linear, product, tools)
    unchanged = bool(head and head == a.base)
    prior = {} if unchanged else prior_readmes(dst, a.base, tracked)
    reuse_review = unchanged and reuse == hashes and not (a.assets or a.tag or a.text or a.full)
    readmes = check_readmes(dst, hashes, prior, bool(head), review, reuse_review=reuse_review)
    scanners = [leaks(root, a.require_scanner) for root in roots]
    if 'unavailable' in scanners:
        review.add('未执行 Gitleaks，请检查风险并使用适用的补充扫描')
    if a.base and last and last['commit'] != a.base:
        review.add('远端基线与上次记录不一致，须核对他人的修改和冲突')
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
                    commit=head, files=hashes, policy=policy if not terms else None)
    fingerprint = sha(encode([manifest, history, a.linear, a.full, a.base, a.tag, attachments, text_sha, scanners, sorted(review),
                              sha(encode(terms)), sha(original), policy, readmes]))
    report = dict(repo=p['repo'], visibility=p['visibility'], scope=p['scope'], commit=head,
                  languages=p.get('languages') or DEFAULT_LANGUAGES, delta=diff, history=history,
                  readmes=readmes, readme_review_reused=reuse_review, reused=reused,
                  assets=attachments, review=sorted(review), gitleaks=scanners,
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
            sub.add_argument('--language', action='append', default=[], help='在英文、简体中文外增加语言，可重复使用')
            sub.add_argument('--repo', required=True)
            sub.add_argument('--visibility', choices=['public', 'private'], required=True)
            sub.add_argument('--scope', choices=['source', 'product'], required=True)
            continue
        sub.add_argument('--tree', type=Path, required=True)
        if name == 'export':
            continue
        sub.add_argument('--base', required=name == 'record')
        sub.add_argument('--full', action='store_true', help='不复用上次已核验文件的内容检查')
        sub.add_argument('--linear', action='store_true', help='逐笔核验同一基线上的连续提交，拒绝合并历史')
        sub.add_argument('--android-tools', type=Path, help='可信 Android SDK Build Tools 目录，仅用于 APK 资源大小写冲突')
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
