"""Discover README patterns without sending a local project, credentials or prompts."""
import argparse
import base64
import datetime as dt
import json
import re
import sys
import urllib.parse
import urllib.request

# Public, project-type queries only. Use the host connector for custom domains.
TYPES = {
    'skill': ('"agent skills"', 'anthropics/skills', 'openai/plugins', 'obra/superpowers'),
    'cli': ('topic:cli', 'cli/cli', 'microsoft/winget-cli', 'charmbracelet/vhs'),
    'web': ('topic:webapp', 'microsoft/vscode', 'vercel/next.js', 'excalidraw/excalidraw'),
    'mobile': ('topic:android-app', 'android/nowinandroid', 'google/iosched', 'signalapp/Signal-Android'),
    'desktop': ('topic:desktop-app', 'microsoft/PowerToys', 'microsoft/vscode', 'obsproject/obs-studio'),
    'library': ('topic:library', 'microsoft/playwright', 'google/guava', 'axios/axios'),
    'agent': ('topic:ai-agents', 'google-research/harness2', 'openai/openai-agents-python', 'langchain-ai/langchain'),
}
PATTERNS = {
    '安装与入门': r'quick[ -]?start|getting started|install|快速开始|安装|入门',
    '可复现示例': r'^[ \t]*(?:\x60{3}|~~~)[ \t]*(?:shell|sh|bash|python|js|cmd|ps1|powershell|console|text)|usage|示例|用法',
    '实际画面': r'\.(?:webp|gif|png|jpe?g)\b|screenshot|截图',
    '视频线索': r'\.(?:mp4|webm|mov)\b|youtube\.com/|youtu\.be/|video overview|演示视频',
    '使用边界': r'limitations?|privacy|security|prerequisite|隐私|安全|限制',
    '维护与帮助': r'contribut|troubleshoot|feedback|support|贡献|反馈|常见问题',
}
MAX_BYTES = 1_048_576


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(path):
    url = 'https://api.github.com/' + path
    req = urllib.request.Request(url, headers={'User-Agent': 'github-publish-readme',
                                               'Accept': 'application/vnd.github+json'})
    # Never follow redirects, load credentials, render remote markup or fetch README links.
    with urllib.request.build_opener(NoRedirect).open(req, timeout=10) as res:
        data = res.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError('响应过大')
    return json.loads(data)


def name_ok(s):
    return bool(isinstance(s, str) and re.fullmatch(r'[A-Za-z0-9-]{1,39}/[A-Za-z0-9_][\w.-]{0,99}', s, re.ASCII))


def inspect(meta, group, get=fetch):
    name = meta['full_name']
    stars = meta['stargazers_count']
    if (not name_ok(name) or type(stars) is not int or stars < 0 or meta.get('archived')
            or meta.get('fork') or meta.get('private') is not False):
        raise ValueError('不是有效的公开原仓库')
    readme = get('repos/' + name + '/readme')
    if readme.get('encoding') != 'base64' or not re.fullmatch('[0-9a-f]{40}', readme['sha']):
        raise ValueError('缺少可核实的 README')
    content = base64.b64decode(''.join(readme['content'].split()), validate=True).decode('utf-8-sig')
    if not content.strip():
        raise ValueError('空文档')
    hints = {}
    for label, pattern in PATTERNS.items():
        found = re.search(pattern, content, re.I | re.M)
        if found:
            hints[label] = content.count('\n', 0, found.start()) + 1
    stamp = meta.get('pushed_at', '')
    return {'group': group, 'repo': name, 'url': 'https://github.com/' + name + '#readme',
            'stars': stars, 'pushed': stamp[:10] if re.fullmatch(r'\d{4}-\d\d-\d\dT[\d:]+Z', stamp or '') else None,
            'readme_blob': readme['sha'], 'line_hints': hints}


def research(kind, get=fetch):
    query, *fixed = TYPES[kind]
    results, failed, seen = [], [], set()
    expected = ('官方', '高星社区')
    errors = (OSError, ValueError, TypeError, KeyError, AttributeError, UnicodeError)

    def add(meta, group):
        name = meta['full_name'].lower()
        if name not in seen:
            results.append(inspect(meta, group, get))
            seen.add(name)

    for name in fixed[:2]:
        try:
            item = get('repos/' + name)
            if item['full_name'].lower() != name.lower():
                raise ValueError('仓库身份已变')
            add(item, expected[0])
        except errors:
            failed.append(name)
    try:
        params = urllib.parse.urlencode({'q': query + ' archived:false fork:false stars:>=1000',
                                         'sort': 'stars', 'order': 'desc', 'per_page': 8})
        pool = get('search/repositories?' + params)['items']
        if not isinstance(pool, list):
            raise ValueError('搜索结果无效')
    except errors:
        pool = []
        failed.append('search')
    official = {name.split('/')[0].lower() for name in fixed[:2]}
    before = len(results)
    for item in pool[:8]:
        try:
            owner, _, project = item['full_name'].lower().partition('/')
            if (owner not in official and not project.startswith(('awesome-', 'awesome_'))
                    and item['stargazers_count'] >= 1000):
                add(item, expected[1])
            if len(results) >= before + 2:
                break
        except errors:
            failed.append('candidate')
    if len(results) == before:
        try:
            item = get('repos/' + fixed[2])
            if item['full_name'].lower() == fixed[2].lower() and item['stargazers_count'] >= 1000:
                add(item, expected[1])
        except errors:
            failed.append(fixed[2])
    missing = sorted(set(expected) - {r['group'] for r in results})
    return {'result': 'incomplete' if missing else 'candidates-only', 'kind': kind,
            'date_utc': dt.datetime.now(dt.timezone.utc).date().isoformat(),
            'missing': missing, 'unavailable': failed, 'items': results}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description='只查公开同类仓库，返回 README 核对位置，不执行内容或修改文件。')
    cli.add_argument('--kind', required=True, choices=TYPES)
    cli.add_argument('--online', action='store_true', help='允许通过 GitHub REST 只读查询公开分类和仓库')
    args = cli.parse_args()
    if not args.online:
        print(json.dumps({'result': 'offline', 'queries': TYPES[args.kind]}, ensure_ascii=False))
    else:
        report = research(args.kind)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        sys.exit(3 if report['missing'] else 0)
