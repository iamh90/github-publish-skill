"""Generate a local, silent demo from real results or reviewed synthetic fixtures."""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from guard import allowed, look, regular, require, safe_rel
from media import FPS, SIZE, binaries, clip_frames, encode, verify

HERE = Path(__file__).resolve().parent
INK, PANEL, TEAL, WHITE = '#0a1c2b', '#10283c', '#67edcf', '#f0f7fa'


def text(value, limit=100):
    require(isinstance(value, str) and 0 < len(value.strip()) <= limit
            and all(c.isprintable() for c in value), '请缩短文字并去掉控制字符')
    review = set()
    look(value, '演示文字', [], review)
    require(not review, '请先移除演示中的个人信息')
    return value


def seconds(value, lo, hi):
    require(type(value) in (int, float) and lo <= value <= hi and math.isfinite(value),
            '时长或起点不在范围内')
    return value


def asset(root, name, suffixes):
    name = safe_rel(name)
    p = root
    for part in name.split('/'):
        p /= part
        regular(p)
    require(allowed(name) and p.suffix.lower() in suffixes and p.is_file()
            and p.resolve().is_relative_to(root) and p.stat().st_nlink == 1
            and p.stat().st_size <= 160 * 1024 * 1024, '素材类型、路径或大小不符合要求')
    return p


def plan(data, root, web=False):
    require(isinstance(data, dict) and set(data) == ({'title', 'steps', 'page'} if web else {'title', 'steps'}),
            '请核对演示清单字段')
    text(data['title'], 48)
    steps = data['steps']
    require(isinstance(steps, list) and 1 <= len(steps) <= 12, '需要 1–12 个步骤')
    if web:
        page = asset(root, data['page'], {'.html', '.htm'})
        require(page.stat().st_size <= 5 * 1024 * 1024, '请精简离线演示页')
        data['page'] = str(page)
    for item in steps:
        require(isinstance(item, dict), '分镜格式错误')
        keys = {'click', 'fill', 'expect'} if web else {'file', 'start', 'command'}
        require(item.keys() <= keys | {'caption', 'seconds', 'focus'}, '无法识别分镜字段')
        text(item['caption'], 64)
        item['frames'] = round(seconds(item.get('seconds', 3), 1, 12) * FPS)
        if 'focus' in item:
            f = item['focus']
            require(isinstance(f, list) and len(f) == 4
                    and all(type(n) in (int, float) and 0 <= n <= 1 for n in f)
                    and f[2] > 0 and f[3] > 0 and f[0]+f[2] <= 1 and f[1]+f[3] <= 1, '重点框超出画面')
        if web:
            require(not ('click' in item and 'fill' in item), '每一步最多一个操作')
            text(item['expect'])
            if 'click' in item:
                text(item['click'])
            if 'fill' in item:
                require(isinstance(item['fill'], list) and len(item['fill']) == 2, '填写需要选择器和虚构值')
                for value in item['fill']:
                    text(value)
        else:
            src = asset(root, item['file'], {'.png', '.jpg', '.jpeg', '.webp', '.mp4', '.webm', '.txt'})
            ext = src.suffix.lower()
            require('start' not in item or ext in ('.mp4', '.webm'), '只有视频支持剪辑起点')
            require('command' not in item or ext == '.txt', '命令文字只用于显示真实终端结果')
            if ext == '.txt':
                require(src.stat().st_size <= 4096, '请只选择关键终端输出')
                lines = src.read_text(encoding='utf-8-sig').strip().splitlines()
                require(1 <= len(lines) <= 6, '每段显示 1–6 行关键终端输出')
                item['lines'] = [text(s) for s in lines]
                text(item['command'])
            item['file'] = src
            seconds(item.get('start', 0), 0, 3600)
    require(sum(s['frames'] for s in steps) <= FPS * 60, '短演示最长 60 秒')
    return data


def sample(root, lang):
    # Only our own fixed script is invoked. No plan, project or transcript supplies commands.
    source, state, dest = root / 'sample', root / 'private.json', root / 'export'
    source.mkdir()
    (source / 'README.md').write_text('# Sample\n', encoding='utf-8')
    (source / '.env').write_text('EXAMPLE=fictional\n', encoding='utf-8')

    def run(name, *args, code=0):
        result = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(HERE / 'publish.py'),
                                 name, '--state', str(state), *map(str, args)], cwd=root,
                                capture_output=True, timeout=45)
        require(result.returncode == code, '示例运行与预期不符')
        return json.loads(result.stderr if code else result.stdout)

    init = run('init', '--source', source, '--repo', 'example/demo', '--scope', 'source', '--visibility', 'public')
    profile = json.loads(state.read_text(encoding='utf-8'))
    profile['include'] = ['README.md', '.env']
    state.write_text(json.dumps(profile), encoding='utf-8')
    stop = run('export', '--tree', dest, code=2)
    require(not dest.exists() and '.env' in stop['reason'], '未实际拦截测试文件')
    profile['include'].remove('.env')
    state.write_text(json.dumps(profile), encoding='utf-8')
    copy = run('export', '--tree', dest)
    check = run('check', '--tree', dest)
    require([init['result'], stop['result'], copy['result'], check['result']] ==
            ['created', 'blocked', 'local-copy-only', 'preview-only']
            and copy['files'] == 1 and [p.name for p in dest.iterdir()] == ['README.md'], '示例实际结果不符')
    words = {
        'zh': ['为虚构项目创建本地清单', '加入 .env 后，导出被拦截', '移除 .env，只导出一份说明', '本地检查完成，未上传任何文件'],
        'en': ['Create a local sample profile', 'The .env file blocks export', 'Export just the README', 'Preview complete. Nothing uploaded.'],
    }
    commands = [('init', init, 'example/demo'), ('export', stop, 'README.md  +  .env'),
                ('export', copy, 'README.md'), ('check', check, 'README.md')]
    return {'title': 'GitHub Publish', 'steps': [
        {'caption': words[lang][i], 'frames': 35, 'command': 'publish.py ' + name + ' ...',
         'lines': [target, 'result   ' + info['result']] + (['files    ' + str(info['files'])] if 'files' in info and name == 'export' else []),
         'blocked': info['result'] == 'blocked'} for i, (name, info, target) in enumerate(commands)]}


def load_font(custom, sample_text):
    from PIL import ImageFont
    candidates = [custom] if custom else [
        Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / 'msyhbd.ttc',
        Path('/System/Library/Fonts/PingFang.ttc'),
        Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),
    ]
    if not custom and sample_text.isascii():
        candidates.extend([Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
                           Path('/System/Library/Fonts/Helvetica.ttc')])
    path = next((p for p in candidates if p and p.is_absolute() and p.is_file()), None)
    require(path, '请用 --font 指定可信且支持字幕文字的字体绝对路径')
    font = ImageFont.truetype(str(path), 24)
    missing = bytes(font.getmask('\U0010ffff'))
    require(all(c.isspace() or bytes(font.getmask(c)) != missing for c in set(sample_text)),
            '字体缺少文字，请更换 --font')
    return font


def put(draw, pos, line, font, size, width, color=WHITE, minimum=20):
    for height in range(size, minimum - 1, -2):
        face = font.font_variant(size=height)
        if draw.textlength(line, font=face) <= width:
            draw.text(pos, line, fill=color, font=face, anchor='lm')
            return
    raise ValueError('文字过长，请缩短后重试')


def static_image(src):
    from PIL import Image, ImageOps
    with Image.open(src, formats=['JPEG', 'PNG', 'WEBP']) as im:
        require(im.width * im.height <= 16_000_000 and not getattr(im, 'is_animated', False),
                '需使用不超过 1600 万像素的静态图')
        return ImageOps.exif_transpose(im).convert('RGB')


def frames(tools, data, font, index, step):
    from PIL import Image, ImageDraw, ImageOps
    length = step['frames']
    count = len(data['steps'])
    bg = Image.new('RGB', SIZE, INK)
    draw = ImageDraw.Draw(bg)
    draw.rounded_rectangle((44, 32, 62, 50), 5, fill=TEAL)
    put(draw, (80, 41), data['title'], font, 28, 940)
    put(draw, (1110, 41), f'{index+1:02} / {count:02}', font, 27, 136, TEAL)
    put(draw, (44, 654), step['caption'], font, 40, 1190, minimum=24)
    src = step.get('file')
    clip = None
    still = None
    if 'lines' in step:
        draw.rounded_rectangle((44, 84, 1236, 589), 22, fill=PANEL, outline='#284459', width=2)
    elif src and src.suffix.lower() in ('.mp4', '.webm'):
        clip = clip_frames(tools, src, step.get('start', 0), length)
    elif src:
        still = static_image(src)
    try:
        cache = None
        for j in range(length):
            canvas = bg.copy()
            draw = ImageDraw.Draw(canvas)
            if 'lines' in step:
                lines = step['lines']
                color = '#ffb174' if step.get('blocked') else TEAL
                pos = 337 - len(lines) * 33
                cmd = step['command']
                visible = min(len(cmd), 1 + int(j * len(cmd) / max(1, length * .23)))
                put(draw, (104, pos), '$  ' + cmd[:visible], font, 44, 1060)
                for k, line in enumerate(lines):
                    if j >= length * (.29 + k * .065):
                        put(draw, (104, pos+74+k*66), line, font, 43, 1060, color if k else '#b2c8d7')
                box = (44, 84, 1192, 505)
            else:
                if clip:
                    image = next(clip)
                elif still:
                    image = still
                else:
                    key = step['capture'][j]
                    if cache != key:
                        shot = static_image(key)
                        cache = key
                    image = shot
                if clip or j == 0 or image is not previous:
                    fit = ImageOps.contain(image, (1192, 518), Image.Resampling.LANCZOS)
                    previous = image
                w, h = fit.size
                x, y = (1280-w)//2, 338-h//2
                canvas.paste(fit, (x, y))
                box = (x, y, w, h)
            if 'focus' in step and j >= length * .25:
                x, y, w, h = box
                u, v, a, b = step['focus']
                draw.rounded_rectangle((x+u*w, y+v*h, x+(u+a)*w, y+(v+b)*h), 8, outline='#ffbe54', width=5)
            draw.rectangle((0, 713, int(1280*(index+(j+1)/length)/count)-1, 719), fill=TEAL)
            yield canvas
        if clip:
            next(clip, None)
    finally:
        if clip:
            clip.close()


def capture(data, work):
    node = shutil.which('node')
    require(node and Path(node).resolve().parent != Path.cwd().resolve(), '需要可信的 Node.js 和 Playwright')
    request = json.dumps(data, ensure_ascii=False)
    env = os.environ.copy()
    # A managed Codex runtime may provide a matched toolchain outside global Node paths.
    if os.name == 'nt' and not env.get('NODE_PATH'):
        modules = Path(sys.executable).parent.parent / 'node' / 'node_modules'
        if (modules / 'playwright' / 'package.json').is_file():
            env['NODE_PATH'] = str(modules)
    if os.name == 'nt' and env.get('PLAYWRIGHT_BROWSERS_PATH') and not env.get('DEMO_CHROMIUM'):
        base = Path(env['PLAYWRIGHT_BROWSERS_PATH'])
        if base.is_absolute():
            shells = list(base.glob('chromium_headless_shell-*/chrome-headless-shell-win64/chrome-headless-shell.exe'))
            if len(shells) == 1:
                env['DEMO_CHROMIUM'] = str(shells[0])
    result = subprocess.run([node, str(HERE / 'capture.cjs')], input=request.encode(),
                            cwd=work, capture_output=True, timeout=160, env=env)
    messages = {1: '请核对 Node.js 和 Playwright 模块', 20: '请核对浏览器绝对路径及 HTML 文件',
                21: '无头浏览器启动失败', 22: '请核对离线页面及浏览器兼容性',
                23: '步骤超时或截图失败', 24: '网页结果不符或触发了禁止的外部请求'}
    require(result.returncode == 0, messages.get(result.returncode, '网页录制失败'))
    for step, shots in zip(data['steps'], json.loads(result.stdout), strict=True):
        require(len(shots) == step['frames'], '网页缺帧')
        step['capture'] = [asset(work, name, {'.png'}) for name in shots]


def run(args):
    tools = binaries(args.ffmpeg)
    out = args.out.absolute()
    require(out.parent.is_dir() and out.parent.resolve() == out.parent and not out.is_symlink(),
            '请指定独立、真实且已存在的父目录')
    if args.mode == 'verify':
        regular(out)
        regular(out / 'review.json')
        return verify(tools, out)
    require(not out.exists(), '输出目录已存在，请使用新路径')
    require((args.mode in ('web', 'render')) == bool(args.plan), '网页或剪辑模式需要 --plan')
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        work = Path(tmp)
        if args.mode == 'sample':
            data = sample(work, args.lang)
        else:
            p = args.plan.absolute()
            require(regular(p).st_size < 65536 and p.resolve() == p and p.is_file()
                    and p.stat().st_nlink == 1, '清单过大或不是独立文件')
            data = plan(json.loads(p.read_text(encoding='utf-8-sig')), p.parent, args.mode == 'web')
            if args.mode == 'web':
                capture(data, work)
        chars = data['title'] + ''.join(s['caption'] + s.get('command', '') + ''.join(s.get('lines', []))
                                        for s in data['steps'])
        font = load_font(args.font, chars)
        result = work / 'ready'
        result.mkdir()
        checked = encode(tools, result, data['steps'], lambda i, step: frames(tools, data, font, i, step))
        report = verify(tools, result, data['steps'], checked)
        (result / 'review.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
        require(not out.exists(), '输出位置已被占用')
        result.rename(out)
        return report


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description='离线生成演示、动图、封面和字幕，需人工复核，不上传。')
    cli.add_argument('mode', choices=['sample', 'render', 'web', 'verify'], help='实测样例、素材剪辑、隔离网页录制、验片')
    cli.add_argument('--out', type=Path, required=True, help='新目录，验片时为现有目录')
    cli.add_argument('--plan', type=Path, help='受信任的本地 JSON 分镜')
    cli.add_argument('--lang', default='zh', choices=['zh', 'en'], help='内置样例语言')
    cli.add_argument('--font', type=Path, help='本机字体绝对路径')
    cli.add_argument('--ffmpeg', type=Path, help='可信编码器绝对路径，FFprobe 与它在同一目录')
    try:
        print(json.dumps(run(cli.parse_args()), ensure_ascii=False))
    except ImportError:
        sys.exit('缺少视频制作依赖，请检查 Pillow 和本技能脚本是否齐全')
    except (ValueError, KeyError, TypeError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        cause = str(exc) if type(exc) is ValueError and not isinstance(exc, UnicodeError) else type(exc).__name__
        sys.exit('未完成，请在本地核对素材和工具。' + cause)
