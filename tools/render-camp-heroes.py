#!/usr/bin/env python3
"""Rebuild the three camp hero loops from the original, private ZIP archives.

Usage: python3 tools/render-camp-heroes.py --ffmpeg /path/to/ffmpeg
Requires FFmpeg with zscale, tonemap, libvpx-vp9, libx264 and libwebp.
Only final web assets go in dist; intermediates stay in --work-dir.
"""
import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--ffmpeg', default='ffmpeg')
parser.add_argument('--work-dir', type=pathlib.Path)
parser.add_argument('--location', choices=['lazy', 'jastarnia', 'dabki'])
args = parser.parse_args()
work = args.work_dir or pathlib.Path(tempfile.mkdtemp(prefix='longwave-heroes-'))
work.mkdir(parents=True, exist_ok=True)
output = ROOT / 'dist/assets/camp-heroes'
output.mkdir(parents=True, exist_ok=True)
edit = json.loads((ROOT / 'sources/camp-hero-edits.json').read_text())
DURATION, FPS, TRANSITION = edit['duration'], edit['fps'], edit['transition']
fingerprint = hashlib.sha256(json.dumps(edit, sort_keys=True).encode()).hexdigest()
stamp = work / 'edit.sha256'
if stamp.exists() and stamp.read_text() != fingerprint:
    raise SystemExit('The edit changed. Use a new --work-dir to avoid stale intermediates.')
stamp.write_text(fingerprint)
COLORS = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv']


def run(options, label):
    print(label, flush=True)
    # A stopped encoder must never leave a partial file that resume treats as done.
    target = pathlib.Path(options[-1])
    temporary = target.with_name(target.stem + '.partial' + target.suffix) if target.suffix in ('.mkv', '.mp4', '.webm', '.webp') else None
    if temporary:
        options = [*options[:-1], temporary]
    with (work / 'render.log').open('a') as log:
        result = subprocess.run([args.ffmpeg, '-hide_banner', '-nostdin', '-y', '-filter_complex_threads', '2', *map(str, options)], stdout=log, stderr=log)
    if result.returncode:
        raise RuntimeError(f'{label} failed; see {work / "render.log"}')
    if temporary:
        temporary.replace(target)


def lossless(path):
    return ['-an', '-map_metadata', '-1', '-c:v', 'ffv1', '-level', '3', '-threads', '2', *COLORS, path]


def loop(inputs, path, step):
    # 6.4s scenes (desktop) or 3.4s shots (mobile), overlapping by .4s.
    # Closing dissolve returns to the first .4s. Trim that opening overlap
    # so the last and first displayed frames are consecutive source frames.
    filters = []
    for i in range(len(inputs)):
        filters.append(f'[{i}:v]trim=duration={step+TRANSITION},setpts=PTS-STARTPTS,settb=AVTB,format=yuv420p[v{i}]')
    filters.append('[v0]split=2[first][closing]')
    prev = 'first'
    for i in range(1, len(inputs)):
        filters.append(f'[{prev}][v{i}]xfade=transition=fade:duration={TRANSITION}:offset={i*step}[x{i}]')
        prev = f'x{i}'
    assert abs(len(inputs)*step-DURATION) < .001
    filters.append(f'[{prev}][closing]xfade=transition=fade:duration={TRANSITION}:offset={DURATION},trim=start={TRANSITION}:end={DURATION+TRANSITION},setpts=PTS-STARTPTS,format=yuv420p[out]')
    opts = [item for p in inputs for item in ['-i', p]]
    run([*opts, '-filter_complex', ';'.join(filters), '-map', '[out]', *lossless(path)], f'Loop {path.name}')


for loc, config in edit['locations'].items():
    if args.location and loc != args.location:
        continue
    assert len(config['shots']) == 9, f'{loc}: desktop requires 3 scenes of 3 shots'
    assert len(config['mobile_shots']) == 6 and all(0 <= i < 9 for i in config['mobile_shots'])
    assert all(s['duration'] >= DURATION/3+TRANSITION for s in config['shots'])
    normalized = []
    for i, shot in enumerate(config['shots']):
        source = work / f'{loc}-{i}-source.mov'
        if not source.exists():
            with zipfile.ZipFile(ROOT / 'sources' / shot['archive']) as archive:
                with archive.open(shot['member']) as src, source.open('wb') as dest:
                    shutil.copyfileobj(src, dest)
        target = work / f'{loc}-{i}-normalized.mkv'
        normalized.append(target)
        if target.exists():
            continue
        # Source metadata was inspected: SDR P3 clips carry smpte432 primaries;
        # zscale reads those input tags and converts their gamut to Rec.709.
        color = 'zscale=primaries=bt709:transfer=bt709:matrix=bt709:range=limited'
        if shot['color'] == 'hlg':
            color = 'zscale=transfer=linear:npl=100,format=gbrpf32le,tonemap=mobius:param=0.3:desat=1,zscale=primaries=bt709:transfer=bt709:matrix=bt709:range=limited'
        vf = f'fps={FPS},{color},scale=720:1280:flags=lanczos,setsar=1,format=yuv420p'
        run(['-ss', shot['start'], '-i', source, '-t', shot['duration'], '-vf', vf, *lossless(target)], f'Normalize {loc} {i}: {shot["subject"]}')
    scenes = []
    for i in range(3):
        path = work / f'{loc}-scene-{i}.mkv'
        scenes.append(path)
        if path.exists():
            continue
        filters = [f'[{n}:v]scale=640:-2:flags=lanczos,crop=640:1080,setsar=1[v{n}]' for n in range(3)]
        filters.append('[v0][v1][v2]hstack=inputs=3[out]')
        inputs = [v for p in normalized[i*3:i*3+3] for v in ['-i', p]]
        run([*inputs, '-filter_complex', ';'.join(filters), '-map', '[out]', *lossless(path)], f'Triptych {loc} {i}')
    for variant, inputs, step, bitrate, crf in [
        ('desktop', scenes, DURATION/3, '2800k', '22'),
        ('mobile', [normalized[i] for i in config['mobile_shots']], DURATION/6, '1200k', '22'),
    ]:
        master = work / f'{loc}-{variant}-master.mkv'
        if not master.exists():
            loop(inputs, master, step)
        base = output / f'{loc}-{variant}'
        asset_stamp = work / f'{loc}-{variant}.encoded'
        encoded = asset_stamp.exists() and asset_stamp.read_text() == fingerprint
        vp9 = ['-i', master, '-an', '-map_metadata', '-1', '-c:v', 'libvpx-vp9', '-b:v', bitrate, '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-tile-columns', '2', '-threads', '4', '-g', '60', '-pix_fmt', 'yuv420p', *COLORS]
        if not encoded or not base.with_suffix('.webm').exists():
            run([*vp9, '-pass', '1', '-passlogfile', work / f'{loc}-{variant}', '-f', 'webm', '/dev/null'], f'VP9 pass 1 {loc} {variant}')
            run([*vp9, '-pass', '2', '-passlogfile', work / f'{loc}-{variant}', base.with_suffix('.webm')], f'VP9 pass 2 {loc} {variant}')
        if not encoded or not base.with_suffix('.mp4').exists():
            run(['-i', master, '-an', '-map_metadata', '-1', '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-maxrate', bitrate, '-bufsize', '5600k' if variant=='desktop' else '2400k', '-g', '60', '-threads', '4', '-pix_fmt', 'yuv420p', *COLORS, '-movflags', '+faststart', base.with_suffix('.mp4')], f'H264 {loc} {variant}')
        run(['-i', master, '-frames:v', '1', '-c:v', 'libwebp', '-quality', '84', output / f'{loc}-{variant}-poster.webp'], f'Poster {loc} {variant}')
        asset_stamp.write_text(fingerprint)
print(f'Finished. Web assets: {output}; intermediates: {work}', flush=True)
