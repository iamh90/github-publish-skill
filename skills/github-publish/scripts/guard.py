"""Local publication checks. Never log matched content."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import zipfile

LIMIT = 8 * 1024 * 1024
DENY = re.compile(
    r"(?i)(?:\.git|\.svn|\.hg|\.env(?:\..+)?|\.npmrc|\.pypirc|\.netrc|\.ssh|\.aws|"
    r"id_(?:rsa|ed25519|dsa|ecdsa)|.*\.(?:jks|keystore|p8|p12|pfx|dpapi|key|pem|sqlite\d*|db|bak|log|kdbx)|"
    r"credentials\.json|service[-_]account.*\.json|local\.properties|key\.properties|\.publish-private.*)"
)
PRIVATE = re.compile(
    r"(?i)(?:[A-Z]:[/\\]+(?:Users|Documents and Settings)[/\\]|/(?:Users|home)/[^/\s]+/|"
    r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|(?<!\d)1[3-9]\d{9}(?!\d)|"
    r"(?:https?://|ssh://)[^/\s@]+:[^/\s@]+@)"
)
SECRET = re.compile(
    r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|"
    r"\b(?:gh[pousr]_[\w-]{20,}|github_pat_[\w-]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16}|"
    r"AIza[\w-]{35}|sk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}|xox[baprs]-[\w-]{12,})|"
    r"(?i:(?:password|api[_-]?key|access[_-]?token|client[_-]?secret|private[_-]?key)"
    r"[\"']?\s*[:=]\s*[\"'][a-z0-9./+_=-]{10,}[\"'])"
)
NEEDS_EYES = re.compile(
    r"(?i)(?:\.(?:png|webp|jpe?g|gif|svg|mp4|mov|pdf|csv|tsv|xlsx?|docx?|apk|aab|zip|tar|gz|7z|exe|dll|wasm|map)|"
    r"(?:^|/)(?:fixtures?|dumps?|exports?|backups?|screenshots?|private|data|\.github/workflows)(?:/.*)?)$"
)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def safe_rel(s):
    require(isinstance(s, str) and s and not re.search(r'[\x00-\x1f\\:*?"<>|]', s),
            '只接受正斜线分隔的相对路径，不接受通配符或设备路径')
    for part in s.split('/'):
        require(part and part not in ('.', '..') and not part.endswith(('.', ' '))
                and part.casefold() != '.git'
                and not re.fullmatch(r'(?i)(?:con|prn|aux|nul|com\d|lpt\d)(?:\..*)?', part),
                '不支持越界、空段、Git 元数据或设备文件名')
    return s


def allowed(s):
    return all(not DENY.fullmatch(p) or p in ('.env.example', '.env.sample', '.env.template')
               for p in s.split('/'))


def regular(p):
    st = p.lstat()
    require(not stat.S_ISLNK(st.st_mode) and not (getattr(st, 'st_file_attributes', 0) & 0x400),
            '发现链接或重解析点，不能跟随复制')
    require(stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode), '不支持特殊文件')
    return st


def selected(root, include=None, exclude=()):
    """Traverse only literal approved paths."""
    found = {}
    if include is None:
        include = [p.name for p in root.iterdir() if p.name != '.git']
    for rel in include:
        p = root
        for part in safe_rel(rel).split('/'):
            p = p / part
            regular(p)
        todo = [p]
        while todo:
            f = todo.pop()
            key = safe_rel(f.relative_to(root).as_posix())
            if any(key == e or key.startswith(e + '/') for e in exclude):
                continue
            st = regular(f)
            require(allowed(key), '发现禁止发布的文件或目录，请在私有清单中明确排除：' + key)
            if stat.S_ISDIR(st.st_mode):
                todo.extend(f.iterdir())
            else:
                require(st.st_nlink == 1, '不接受硬链接，请先确认来源并另存为独立文件')
                require(key.casefold() not in found, '选择项重叠或文件名大小写冲突：' + key)
                found[key.casefold()] = key
    require(found, '没有可发布文件')
    return sorted(found.values())


def look(text, label, terms, review):
    require(not SECRET.search(text), '疑似凭据，已阻止：' + label)
    if terms and any(x in text.casefold() for x in terms):
        raise ValueError('命中本地禁发内容，已阻止：' + label)
    if PRIVATE.search(text):
        review.add(label + ' · 联系方式或本机路径')


def content(data, label, terms, review):
    try:
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError:
        review.add(label + ' · 二进制或非 UTF-8 内容')
        return
    if '\0' in text:
        review.add(label + ' · 二进制内容及元数据')
        return
    look(text, label, terms, review)
    require(not text.startswith('version https://git-lfs.github.com/spec/v1'),
            '检测到 LFS 指针，请另行核对实际对象：' + label)


def verify_resources(file, names, tools):
    """Only official build tools in an explicitly supplied, trusted SDK directory."""
    require(tools and file.suffix.lower() == '.apk',
            '资源名只差大小写，需用 --android-tools 指定可信的 Android SDK Build Tools 目录')
    aapt = tools / ('aapt2.exe' if os.name == 'nt' else 'aapt2')
    signer = tools / 'lib' / 'apksigner.jar'
    java = shutil.which('java')
    require(java and Path(java).resolve().parent != Path.cwd().resolve(),
            'APK 验签需要可信的 Java')
    regular(aapt)
    regular(signer.parent)
    regular(signer)
    with tempfile.TemporaryDirectory() as tmp:
        proc = subprocess.run([java, '-jar', str(signer), 'verify', str(file)], cwd=tmp,
                              capture_output=True, timeout=120)
        require(proc.returncode == 0, 'APK 签名未通过验证')
        dump = subprocess.run([str(aapt), 'dump', 'resources', str(file)], cwd=tmp,
                              capture_output=True, timeout=120)
    require(dump.returncode == 0, '读取 APK 资源表失败')
    entries = set(re.findall(rb'(?m)^\s*\([^()\r\n]*\)\s+\(file\) (res/\S+) type=\w+\s*$', dump.stdout))
    require(all(name.encode() in entries for name in names), '大小写冲突条目未全部出现在 APK 资源表中')


def inspect_zip(file, label, terms, review, tools=None):
    review.add(label + ' · 压缩包清单、嵌套内容与签名')
    with zipfile.ZipFile(file) as z:
        infos = z.infolist()
        require(len(infos) <= 10000, '压缩包条目过多，需专项检查')
        remaining = 128 * 1024 * 1024
        seen, folded, conflicts = set(), {}, set()
        for entry in infos:
            require(entry.orig_filename == entry.filename, '压缩包条目名称被截断或转换')
            name = safe_rel(entry.filename.removesuffix('/'))
            require(name not in seen and allowed(name) and not (entry.flag_bits & 1)
                    and not stat.S_ISLNK(entry.external_attr >> 16),
                    '压缩包含重名、敏感、加密或链接条目：' + label)
            seen.add(name)
            other = folded.setdefault(name.casefold(), name)
            if other != name:
                require(file.suffix.lower() == '.apk' and not entry.is_dir() and (other + '/') not in z.NameToInfo
                        and all(re.fullmatch(r'res/[a-zA-Z0-9_-]+\.(?:9\.)?(?:png|xml|webp|jpg)', s)
                                for s in (name, other)), '压缩包条目大小写冲突：' + label)
                conflicts.update((name, other))
            look(name, label, terms, review)
            if entry.is_dir():
                continue
            if entry.file_size > min(remaining, LIMIT):
                review.add(label + ' · 有大条目未做全文扫描')
                continue
            remaining -= entry.file_size
            with z.open(entry) as f:
                data = f.read(LIMIT + 1)
            require(len(data) == entry.file_size, '压缩包条目读取不完整')
            content(data, label, terms, review)
        if conflicts:
            require({'AndroidManifest.xml', 'resources.arsc'} <= seen, '无法核实 APK 资源结构')
            verify_resources(file, conflicts, tools)
            review.add(label + ' · 已核验 APK 签名及大小写资源映射，勿按不区分大小写的路径解压')


def scan(root, files, terms, review, prefix='', *, previous=None, tools=None):
    hashes = {}
    for key in files:
        f = root / key
        label = prefix + key
        look(key, '文件名', terms, review)
        digest = hashlib.sha256()
        with f.open('rb') as stream:
            data = stream.read(LIMIT + 1)
            digest.update(data)
            if len(data) > LIMIT:
                review.add(label + ' · 大文件未做内置全文扫描')
                for block in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(block)
        hashes[key] = digest.hexdigest()
        if previous and previous.get(key) == hashes[key]:
            continue
        if NEEDS_EYES.search(key):
            review.add(label + ' · 核实用途及公开范围')
        if len(data) <= LIMIT:
            content(data, label, terms, review)
        if f.suffix.lower() in ('.zip', '.apk', '.aab', '.jar', '.docx', '.xlsx'):
            inspect_zip(f, label, terms, review, tools)
    return hashes


def scanner():
    # Optional private companion outside the shareable skill. Never trust a project-supplied executable.
    if os.name == 'nt' and os.environ.get('CODEX_HOME'):
        home = Path(os.environ['CODEX_HOME']).resolve()
        if Path(__file__).resolve().is_relative_to(home / 'skills' / 'github-publish'):
            path = home.parent / 'tools' / 'github-publish' / 'gitleaks.exe'
            if path.is_file():
                regular(path)
                with path.open('rb') as f:
                    digest = hashlib.sha256()
                    for chunk in iter(lambda: f.read(1024 * 1024), b''):
                        digest.update(chunk)
                require(digest.hexdigest() == '17157e2ee8b76fc8b1d8bee607a250e34b8a8023c8bc81822d4b5ee4d78fcb7c',
                        '配套 Gitleaks 与核实版本不符，请核对来源后更新')
                return str(path)
    return shutil.which('gitleaks')


def leaks(root, required, revisions=None):
    exe = scanner()
    if exe:
        resolved = Path(exe).resolve()
        require(resolved.parent != Path.cwd().resolve() and not resolved.is_relative_to(root),
                '不能从当前工作目录或待审核内容加载扫描器')
    if not exe:
        require(not required, '需要 Gitleaks，当前不可用')
        return 'unavailable'
    with tempfile.TemporaryDirectory() as tmp:
        conf = Path(tmp, 'scan.toml')
        conf.write_text('[extend]\nuseDefault = true\n', encoding='utf-8')
        ignore = Path(tmp, 'empty.ignore')
        ignore.touch()
        mode = ['git', '--log-opts=--no-ext-diff --no-textconv --no-renames ' + revisions] if revisions else ['dir']
        cmd = [exe, *mode, '--config', str(conf), '--gitleaks-ignore-path', str(ignore),
               '--ignore-gitleaks-allow', '--redact=100', '--no-banner', '--exit-code', '9', str(root)]
        res = subprocess.run(cmd, cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             timeout=240, env={**{k: v for k, v in os.environ.items()
                                                   if not k.startswith(('GITLEAKS_', 'GIT_'))},
                                               'GIT_NO_REPLACE_OBJECTS': '1', 'GIT_NO_LAZY_FETCH': '1',
                                               'GIT_TERMINAL_PROMPT': '0'})
    require(res.returncode != 9, 'Gitleaks 报告疑似凭据，已阻止。请在本机用脱敏模式定位。')
    require(res.returncode == 0, 'Gitleaks 未正常完成，请核对版本或配置')
    return 'completed'
