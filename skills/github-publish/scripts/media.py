"""Local video and preview output. Only decoded pixels and explicit captions reach the encoder."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from guard import regular, require

SIZE = (1280, 720)
FPS = 10
COMPANION = {
    'ffmpeg.exe': 'ed8f66cb877087a96f5bbb40a2944f0e764f2ad8870d5cb647360d912e62bc07',
    'ffprobe.exe': 'df0199f606faa88e9ad192732a7c3987acfb647663534c297772e17730611a08',
}


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def binaries(explicit):
    win = os.name == 'nt'
    suffix = '.exe' if win else ''
    home = Path(os.environ['CODEX_HOME']).resolve() if os.environ.get('CODEX_HOME') else None
    trusted = (home and win and Path(__file__).resolve().is_relative_to(home / 'skills' / 'github-publish'))
    base = home.parent / 'tools' / 'github-publish' / 'ffmpeg-9.1-essentials_build' / 'bin' if trusted else None
    if explicit:
        exe = Path(explicit)
        require(exe.is_absolute(), '请提供已核对的 FFmpeg 绝对路径')
    elif base and base.exists():
        exe = base / 'ffmpeg.exe'
    else:
        found = shutil.which('ffmpeg')
        require(found and Path(found).is_absolute(), '请提供可信 FFmpeg 和同目录的 FFprobe')
        exe = Path(found)
    probe = exe.with_name('ffprobe' + suffix)
    for tool in (exe, probe):
        require(tool.is_file() and tool.resolve().parent != Path.cwd().resolve(), '需要工作目录外可信的 FFmpeg 和 FFprobe')
        if base and tool.parent == base:
            regular(tool)
            require(tool.resolve() == tool and digest(tool) == COMPANION[tool.name], '配套视频工具已变化，先复核来源')
    return str(exe.resolve()), str(probe.resolve())


def command(exe, *args):
    return [exe, '-nostdin', '-hide_banner', '-loglevel', 'error', '-xerror', *map(str, args)]


@contextmanager
def pipe(args, **kwargs):
    with subprocess.Popen(args, stderr=subprocess.DEVNULL, **kwargs) as proc:
        try:
            yield proc
            if proc.stdin:
                proc.stdin.close()
            require(proc.wait(timeout=60) == 0, '视频编解码失败，请核对文件与编码器支持')
        finally:
            if proc.poll() is None:
                proc.kill()


def source_args(src):
    # No playlists, redirects, protocol URLs or audio. Use strict demuxers.
    fmt = {'.mp4': 'mov', '.webm': 'matroska'}[src.suffix.lower()]
    return ['-protocol_whitelist', 'file', '-f', fmt, '-i', str(src)]


def probe_streams(probe, path, count=False):
    args = [probe, '-v', 'error', '-show_streams', '-show_format', '-of', 'json']
    if count:
        args.append('-count_frames')
    data = subprocess.run(args + source_args(path), capture_output=True, timeout=90, check=True)
    return json.loads(data.stdout)


def clip_frames(tools, src, start, count):
    from PIL import Image
    stream = next((s for s in probe_streams(tools[1], src)['streams'] if s['codec_type'] == 'video'), None)
    require(stream and 0 < stream['width'] * stream['height'] <= 4096 * 2304,
            '视频没有画面或分辨率过大')
    args = command(tools[0], '-ss', start, '-threads', 2, *source_args(src), '-an', '-sn', '-dn',
                   '-vf', f'fps={FPS},scale=1280:720:force_original_aspect_ratio=decrease,'
                   'pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x10283c,setsar=1',
                   '-frames:v', count, '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1')
    size = SIZE[0] * SIZE[1] * 3
    with pipe(args, stdout=subprocess.PIPE) as proc:
        for _ in range(count):
            raw = proc.stdout.read(size)
            require(len(raw) == size, '原片不足剪辑时长，请缩短片段或提前起点')
            yield Image.frombytes('RGB', SIZE, raw)


def inspect_video(tools, path, frames=None):
    info = probe_streams(tools[1], path, count=True)
    require(len(info['streams']) == 1, '成片只允许一条无声视频流')
    s = info['streams'][0]
    require(s.get('codec_name') == 'h264' and s.get('pix_fmt') == 'yuv420p'
            and (s['width'], s['height']) == SIZE and s['avg_frame_rate'] == f'{FPS}/1', '成片编码或分辨率不符')
    actual = int(s['nb_read_frames'])
    require(0 < actual <= 60 * FPS and (frames is None or frames == actual), '解码帧数与分镜不符')
    for item in [s, info['format']]:
        require(set(item.get('tags', {})) <= {'major_brand', 'minor_version', 'compatible_brands',
                'encoder', 'language', 'handler_name', 'vendor_id'}, '成片中发现额外元数据')
    subprocess.run(command(tools[0], *source_args(path), '-f', 'null', '-'),
                   capture_output=True, check=True, timeout=90)
    return {'codec': 'h264', 'audio': False, 'frames': actual, 'seconds': actual / FPS}


def captions(steps):
    def time(n):
        return f'00:{n//(60*FPS):02}:{n//FPS%60:02},{(n%FPS)*1000//FPS:03}'
    pos = 0
    for i, step in enumerate(steps, 1):
        end = pos + step['frames']
        yield f"{i}\n{time(pos)} --> {time(end)}\n{step['caption']}\n\n"
        pos = end


def encode(tools, out, steps, generate, *, bundle=True):
    from PIL import Image
    total = sum(step['frames'] for step in steps)
    mp4 = out / 'demo.mp4'
    args = command(tools[0], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1280x720',
                   '-framerate', FPS, '-i', 'pipe:0', '-an', '-sn', '-dn', '-map_metadata', -1,
                   '-c:v', 'libx264', '-threads', 2, '-preset', 'veryfast', '-crf', '19',
                   '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-n', mp4)
    brief = []
    written = 0
    with pipe(args, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL) as proc:
        for i, step in enumerate(steps):
            # Pick up to four frames per step for a short, memory-bounded README preview.
            take = {max(0, int(step['frames'] * t) - 1) for t in (.25, .5, .75, 1)}
            for j, frame in enumerate(generate(i, step)):
                if bundle and i == 0 and j == step['frames'] - 1:
                    frame.save(out / 'cover.png')
                if bundle and j in take:
                    brief.append(frame.resize((800, 450), Image.Resampling.LANCZOS))
                proc.stdin.write(frame.tobytes())
                written += 1
    require(written == total, '实际帧数不符')
    result = inspect_video(tools, mp4, total)
    if not bundle:
        return result
    brief[0].save(out / 'demo.webp', format='WEBP', save_all=True, append_images=brief[1:],
                  loop=0, duration=min(500, 9000 // len(brief)), quality=84, method=3)
    (out / 'demo.srt').write_text(''.join(captions(steps)), encoding='utf-8')
    return result


def verify(tools, out, steps=None, checked=None, *, bundle=True):
    from PIL import Image
    files = [out / 'demo.mp4']
    if bundle:
        files.extend([out / 'demo.webp', out / 'demo.srt', out / 'cover.png'])
    for path in files:
        require(regular(path).st_nlink == 1 and path.is_file(), '请检查输出文件')
    if steps is None:
        manifest = json.loads((out / 'review.json').read_text(encoding='utf-8'))
        require(manifest['sha256'] == {p.name: digest(p) for p in files}, '素材已变化，请重新生成并复核')
        checked = inspect_video(tools, files[0], manifest['frames'])
    if not bundle:
        return dict(checked, result='local-review-required', format='mp4', sha256={'demo.mp4': digest(files[0])})
    with Image.open(files[1]) as anim:
        require(anim.format == 'WEBP' and anim.n_frames >= 2 and anim.size == (800, 450), '动图无有效变化')
        for n in range(anim.n_frames):
            anim.seek(n)
            anim.load()
    with Image.open(files[3]) as cover:
        require(cover.size == SIZE and cover.format == 'PNG', '封面规格不正确')
        cover.verify()
    return dict(checked, result='local-review-required', sha256={p.name: digest(p) for p in files})
