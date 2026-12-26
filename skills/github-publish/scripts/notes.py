"""Extract a single existing level-2 Markdown entry into a private release draft."""
import argparse
from pathlib import Path
import re
import sys

from guard import look, regular, require
from publish import private_file


def section(md, tag):
    # Match version boundaries, not version substrings, links or examples inside fences.
    key = re.escape(tag)
    if re.match(r'^v?\d+\.', tag):
        key = 'v?' + re.escape(tag.removeprefix('v'))
    if tag.casefold() == 'unreleased':
        key = r'(?:Unreleased|未发布)'
    version = re.compile(r'(?<![\w.+/-])' + key + r'(?![\w.+/-])', flags=re.ASCII)
    matches, current = [], None
    fence = ''
    for line in md.splitlines():
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})', line)
        if not fence and not marker and re.match(r'^ {0,3}#{1,2}\s', line):
            current = None
            if re.match(r'^ {0,3}##\s', line) and version.search(line.split('](',1)[0]):
                current = []
                matches.append(current)
            continue
        if current is not None:
            current.append(line)
        if marker:
            if not fence:
                fence = marker.group(1)
            elif line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = ''
    require(not fence and len(matches) == 1 and any(s.strip() for s in matches[0]),
            '未找到唯一非空版本段或代码围栏未闭合，请按原项目格式人工核对')
    return '\n'.join(matches[0]).strip() + '\n'


def main():
    parser = argparse.ArgumentParser(description='从常见 Markdown 更新日志抽取现有条目，不改版本或原文')
    parser.add_argument('--log', type=Path, required=True)
    parser.add_argument('--tag', required=True)
    parser.add_argument('--out', type=Path, required=True)
    a = parser.parse_args()
    try:
        require(a.tag.strip() and regular(a.log).st_size < 8 * 1024 * 1024, '请核对版本号或日志大小')
        draft = section(a.log.read_text(encoding='utf-8-sig'), a.tag)
        review = set()
        look(draft, '发行说明', [], review)
        private_file(a.out, draft.encode())
        print('本地草稿已生成，须对照实际变化复核。' + ' '.join(sorted(review)))
    except (OSError, ValueError) as exc:
        print(str(exc) if type(exc) is ValueError else type(exc).__name__, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
