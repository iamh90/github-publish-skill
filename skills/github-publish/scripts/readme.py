"""Offline README regression checks. Never render, fetch, or execute project content."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import PurePosixPath
import posixpath
import re
from urllib.parse import unquote

from guard import regular, require

# Bound work on untrusted documents. Unsupported syntax stays in the review queue.
MAX_PAGE = 512 * 1024
README = re.compile(r'(?i)readme(?:[._-][a-z]{2,3}(?:[-_][a-z0-9]{2,8})*)?\.(?:md|markdown)')
SIGNALS = {
    '结果': r'预期(?:输出|结果|效果)|成功(?:标志|标准|条件)|(?:如何|怎样)?核对(?:这次)?运行|'
            r'运行结果|如何(?:判断|验证)(?:运行|操作)?成功|(?:应当|应该)看到|校验值.{0,28}(?:相同|一致)|expected (?:output|result|outcome|response)|'
            r'verify (?:your|the|this) (?:run|installation|result)|you should see|success criteria|'
            r'checksums?.{0,20}(?:should|must) match|실행 결과|예상 (?:출력|결과)|성공 여부|성공 기준|체크섬.{0,20}일치',
    '必要步骤': r'必要步骤|必做步骤|必需步骤|安装步骤|安装方法|快速开始|'
              r'\b(?:required steps?|installation steps?|how to install|quick ?start)\b|필수 단계|설치 방법|빠른 시작',
    '前提': r'必要条件|前置条件|运行要求|环境要求|必须先|\b(?:prerequisites?|system requirements?|must first)\b|'
            r'필수 조건|사전 준비|시스템 요구',
    '风险': r'不可撤[销回]|无法恢复|(?:会|将|可能)(?:永久)?(?:覆盖|清空|删除)(?!按钮)|警告[：:]|'
            r'\b(?:warning:|cannot be undone|irreversible|(?:will|may) (?:overwrite|erase|delete))|'
            r'경고[:：]|복구할 수 없|덮어씁|삭제됩니다',
}
PATTERNS = {name: re.compile(pattern, re.I) for name, pattern in SIGNALS.items()}
FENCE = re.compile(r'^ {0,3}(?:> ?)*(`{3,}|~{3,})(.*)$')
LINK = re.compile(r'(!?)\[[^\]\n]{0,512}\]\(\s*<?([^\s)>]{1,2048})>?(?:\s+["\'][^)\n]*["\'])?\s*\)')


def is_readme(key):
    return bool(README.fullmatch(PurePosixPath(key).name))


def signals(text):
    return {label for label, pattern in PATTERNS.items() if pattern.search(text)}


def markdown(text):
    """Mask literal examples while keeping source line numbers and code block presence."""
    fence = ''
    for line in text.splitlines():
        match = FENCE.match(line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ''
            yield ''
        elif match:
            fence = match[1]
            yield ' [code] '
        elif line.startswith(('    ', '\t')):
            yield ' [code] '
        else:
            yield re.sub(r'(?<!`)(`{1,12})(?!`)(.+?)\1(?!`)', ' [code] ', line).replace(r'\<', '&lt;')


class Reader(HTMLParser):
    """Summaries of closed sections remain visible. Their bodies do not."""
    def __init__(self):
        super().__init__()
        self.visible = []
        self.sections = []
        self.stack = []
        self.links = []
        self.uncertain = False
        self.literal = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('code', 'pre'):
            if not self.literal:
                self.handle_data(' [code] ')
            self.literal += 1
            return
        if self.literal:
            return
        if tag == 'details':
            if len(self.stack) >= 64:
                raise ValueError('nested markup')
            item = {'line': self.getpos()[0], 'title': [], 'body': [], 'summary': False,
                    'open': 'open' in attrs}
            self.stack.append(item)
            if not item['open']:
                self.sections.append(item)
        elif tag == 'summary' and self.stack:
            self.stack[-1]['summary'] = True
        elif tag in ('a', 'img'):
            self.links.append((tag == 'img', attrs.get('src' if tag == 'img' else 'href'), self.getpos()[0]))
        elif tag in ('br', 'p', 'li'):
            self.handle_data('\n')

    def handle_endtag(self, tag):
        if tag in ('code', 'pre'):
            self.literal = max(0, self.literal - 1)
        elif not self.literal and tag in ('details', 'summary'):
            if not self.stack:
                self.uncertain = True
            elif tag == 'details':
                self.stack.pop()
            else:
                self.stack[-1]['summary'] = False

    def handle_data(self, data):
        if self.literal:
            return
        line = self.getpos()[0]
        last = 0
        for m in LINK.finditer(data):
            line += data.count('\n', last, m.start())
            self.links.append((bool(m[1]), m[2], line))
            last = m.start()
        if self.stack and self.stack[-1]['summary']:
            self.stack[-1]['title'].append(data)
        for item in reversed(self.stack):
            if not item['open'] and not item['summary']:
                item['body'].append(data)
                return
        self.visible.append(data)


def parse(data):
    if len(data) > MAX_PAGE or b'\0' in data:
        return None
    try:
        text = data.decode('utf-8-sig')
        if any(len(line) > 8192 for line in text.splitlines()):
            return None
        page = Reader()
        page.feed('\n'.join(markdown(text)))
        page.close()
        return page
    except (ValueError, AssertionError):
        return None


def check_links(key, links, files, committed, review):
    for image, url, line in links:
        if not url or url.startswith(('#', '/', '?')) or re.match(r'^[a-z][\w+.-]*:', url, re.I):
            continue
        path = unquote(re.split('[?#]', url, 1)[0])
        if not image and not is_readme(path):
            continue
        target = posixpath.normpath(posixpath.join(posixpath.dirname(key), path))
        if target in files:
            continue
        msg = key + ' 第 ' + str(line) + ' 行 · ' + ('图片' if image else '说明文件') + '引用未在候选文件中找到'
        # A preview may contain only the files selected for inspection.
        if committed and not target.startswith('../') and not re.search(r'[{}$\\(]', path):
            raise ValueError(msg)
        review.add(msg)


def check_page(key, page, review):
    """Give the agent locations and topics, never grade meaning by keyword."""
    visible = ''.join(page.visible)
    if not visible.strip() and not page.links and not page.sections and not page.literal:
        raise ValueError(key + ' · 没有可读的说明内容')
    if page.uncertain or page.stack or page.literal:
        review.add('标记不完整，核对实际显示')
    if page.sections:
        lines = sorted({s['line'] for s in page.sections})
        where = '、'.join(map(str, lines[:8])) + (' 等' if len(lines) > 8 else '')
        topics = signals('\n'.join(''.join(s['title'] + s['body']) for s in page.sections))
        clue = '（可能涉及' + '、'.join(sorted(topics)) + '）' if topics else ''
        review.add('第 ' + where + ' 行有折叠内容' + clue + '，核对正文能否独立使用')
    if not re.search(r'\w', LINK.sub('', visible).replace('[code]', '')):
        review.add('核实不加载图片和代码时能否理解项目用途')
    return signals(visible)


def baseline_signals(data):
    old = parse(data)
    return signals(''.join(old.visible)) if old is not None else None


def check_readmes(tree, hashes, previous, committed, review, *, reuse_review=False):
    """Check files and links even when a recorded review still applies."""
    results = {}
    groups = {}
    notes = {}
    for key in sorted(hashes):
        if not is_readme(key):
            continue
        file = tree / key
        page = None
        if regular(file).st_size <= MAX_PAGE:
            data = file.read_bytes()
            require(sha256(data).hexdigest() == hashes[key], '检查时说明文件已变化')
            page = parse(data)
        if page is None:
            review.add(key + ' · 超出说明解析范围，需核对实际页面')
            results[key] = None
            continue
        notes[key] = set()
        results[key] = sorted(check_page(key, page, notes[key]))
        check_links(key, page.links, hashes, committed, review)
        if not reuse_review:
            groups.setdefault(posixpath.dirname(key), []).append(key)

    for peers in groups.values():
        shared = {item for key in peers for item in results[key]}
        for key in peers:
            hints = notes[key]
            locale = re.match(r'(?i)readme[._-]([a-z]{2,3})[._-]', posixpath.basename(key))
            if locale and locale[1].lower() not in {'zh', 'en', 'ko'}:
                hints.add('此语言需按原意核对步骤、结果与风险')
            if key in previous and previous[key] is None:
                hints.add('旧版说明无法比较，请复核变更')
            # One review per page, including both baseline and sibling differences.
            sources = []
            topics = set()
            for source, seen in [('旧版', previous.get(key)), ('译文', shared)]:
                difference = (seen or set()).difference(results[key])
                if difference:
                    sources.append(source)
                    topics.update(difference)
            if topics:
                hints.add('对照' + '、'.join(sources) + '核对' + '、'.join(sorted(topics)) + '的实际含义')
            if hints:
                review.add(key + ' · ' + '。'.join(sorted(hints)))
    for key in sorted(previous.keys() - hashes.keys()):
        review.add(key + ' · 原说明已移除，请核对语言入口和替代内容')
    return results
