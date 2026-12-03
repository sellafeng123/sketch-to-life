#!/usr/bin/env python3
"""Deterministic, stroke-by-stroke photo animation. Python 3 + Pillow."""
import argparse
import bisect
import hashlib
import json
import math
import os
from pathlib import Path
import random
import shutil
import subprocess

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter


def positive(value, label, zero=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or (value < 0 if zero else value <= 0):
        raise ValueError(f'{label} must be finite and {"nonnegative" if zero else "positive"}')
    return float(value)


def curve(points, smooth):
    if not smooth or len(points) < 3:
        return [tuple(p) for p in points]
    src = [points[0]] + points + [points[-1]]
    out = []
    for i in range(1, len(src)-2):
        a, b, c, d = src[i-1:i+3]
        n = max(3, int(math.dist(b, c) / 1.5))
        for j in range(n):
            t = j/n
            out.append(tuple(0.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t) for k in (0, 1)))
    return out + [tuple(points[-1])]


def resample(points, step=0.8):
    lengths = [0.0]
    for a, b in zip(points, points[1:]):
        lengths.append(lengths[-1]+math.dist(a, b))
    if lengths[-1] < 0.01:
        raise ValueError('A stroke must have nonzero length')
    count = max(2, math.ceil(lengths[-1]/step))
    out = []
    for i in range(count+1):
        distance = lengths[-1]*i/count
        j = min(len(points)-2, max(0, bisect.bisect_right(lengths, distance)-1))
        ratio = (distance-lengths[j]) / max(1e-9, lengths[j+1]-lengths[j])
        out.append(tuple(points[j][k]+(points[j+1][k]-points[j][k])*ratio for k in (0, 1)))
    return out, lengths[-1]


def handmade(points, width, rnd):
    """Freeze small hand-pressure and direction errors in the physical stroke."""
    spacing = 18
    controls = [(rnd.uniform(-1.1, 1.1), rnd.uniform(.65, 1.18))
                for _ in range(len(points)//spacing+3)]
    out, pigment = [], []
    for i, p in enumerate(points):
        a, b = controls[i//spacing:i//spacing+2]
        u = (1-math.cos(math.pi*(i % spacing)/spacing))*.5
        wobble = a[0]*(1-u)+b[0]*u
        taper = min(1, i/7, (len(points)-1-i)/7)
        before, after = points[max(0, i-2)], points[min(len(points)-1, i+2)]
        dx, dy = after[0]-before[0], after[1]-before[1]
        norm = max(.001, math.hypot(dx, dy))
        out.append((p[0]-dy/norm*wobble*taper, p[1]+dx/norm*wobble*taper))
        pigment.append((max(.5, (a[1]*(1-u)+b[1]*u)*rnd.uniform(.88, 1.1)), 1))
    return out, pigment


def accent_patches(image, seed):
    """Keep the supplied pigment shapes; reveal disconnected flecks as clusters."""
    bounds = image.getbbox()
    if bounds is None:
        raise ValueError('Empty accent image')
    crop = image.crop(bounds)
    width, height = crop.size
    alpha = crop.getchannel('A').tobytes()
    seen = bytearray(width*height)
    patches = []
    for index, value in enumerate(alpha):
        if not value or seen[index]:
            continue
        seen[index] = 1
        queue, component = [index], []
        while queue:
            n = queue.pop()
            component.append(n)
            x, y = n % width, n // width
            for yy in range(max(0, y-1), min(height, y+2)):
                for xx in range(max(0, x-1), min(width, x+2)):
                    other = yy*width+xx
                    if not seen[other] and alpha[other]:
                        seen[other] = 1
                        queue.append(other)
        xs, ys = [n % width for n in component], [n // width for n in component]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs)+1, max(ys)+1
        patch = crop.crop((x0, y0, x1, y1))
        mask = Image.new('L', patch.size)
        values = mask.load()
        for n in component:
            values[n % width-x0, n // width-y0] = alpha[n]
        patch.putalpha(mask)
        patches.append((patch, (bounds[0]+x0, bounds[1]+y0)))
    random.Random(seed).shuffle(patches)
    return patches


class Scene:
    def __init__(self, path):
        self.path = Path(path).resolve()
        self.data = json.loads(self.path.read_text(encoding='utf-8'))
        if self.data.get('version') != 1:
            raise ValueError('Expected scene version 1')
        self.size = tuple(self.data[k] for k in ('width', 'height'))
        if any(isinstance(x, bool) or not isinstance(x, int) or x < 2 or x % 2 for x in self.size):
            raise ValueError('width and height must be positive even integers')
        self.fps = positive(self.data.get('fps', 30), 'fps')
        if self.fps > 120:
            raise ValueError('fps must be <=120')
        self.base = self.load(self.data['base']).convert('RGB')
        grain_random = random.Random(731)
        self.grain = Image.frombytes('L', self.size, bytes(grain_random.choices(
            (0, 80, 160, 225, 255), weights=(.10, .10, .20, .25, .35), k=self.size[0]*self.size[1])))
        coarse_size = (max(1, self.size[0]//3), max(1, self.size[1]//3))
        coarse = Image.frombytes('L', coarse_size, bytes(grain_random.choices(
            (130, 200, 245, 255), weights=(.10, .25, .35, .30), k=coarse_size[0]*coarse_size[1])))
        self.grain = ImageChops.multiply(self.grain, coarse.resize(self.size, Image.Resampling.BILINEAR))
        self.intro = positive(self.data.get('intro', .3), 'intro', True)
        self.outro = positive(self.data.get('outro', 1), 'outro')
        self.objects = []
        self.check_times = [0.0]
        cursor = self.intro
        if not self.data.get('objects'):
            raise ValueError('objects must not be empty')
        for oi, spec in enumerate(self.data['objects']):
            durations = {k: positive(spec.get(k, v), k, k != 'draw') for k, v in [('draw', 2.5), ('hold', .35), ('transform', 0), ('settle', .15)]}
            if spec.get('reveal', 'cut') != 'cut' or durations['transform'] != 0:
                raise ValueError('The approved look uses instant reveal: reveal="cut", transform=0')
            photo = self.load(spec['photo']).convert('RGBA')
            if 'mask' in spec:
                mask = self.load(spec['mask']).convert('L')
            else:
                polygon = spec.get('polygon', [])
                self.points_valid(polygon, 3)
                mask = Image.new('L', self.size)
                ImageDraw.Draw(mask).polygon([tuple(p) for p in polygon], fill=255)
                feather = positive(spec.get('feather', 1.0), 'feather', True)
                if feather:
                    mask = mask.filter(ImageFilter.GaussianBlur(feather))
            mask = ImageChops.multiply(mask, photo.getchannel('A'))
            if not mask.getbbox():
                raise ValueError('Empty photo mask')
            ink = None
            if 'ink' in spec:
                raw = self.load(spec['ink'])
                if 'A' not in raw.getbands():
                    raise ValueError('ink must have transparency')
                ink = raw.convert('RGBA')
            accents = []
            for ai, accent in enumerate(spec.get('accents', [])):
                start = positive(accent['start'], 'accent start', True)
                duration = positive(accent['duration'], 'accent duration')
                if start+duration > durations['draw']+1e-6:
                    raise ValueError('Accents must finish within draw time')
                accent_image = self.load(accent['image'])
                if 'A' not in accent_image.getbands():
                    raise ValueError('Accents need a transparent image')
                accents.append(dict(start=start, duration=duration, patches=accent_patches(
                    accent_image.convert('RGBA'), accent.get('seed', oi*101+ai))))
            strokes = []
            for si, stroke in enumerate(spec.get('strokes', [])):
                self.points_valid(stroke.get('points', []), 2)
                points, length = resample(curve(stroke['points'], stroke.get('smooth', True)))
                width = positive(stroke.get('width', 4.8), 'stroke width')
                pause = positive(stroke.get('pause_after', .07), 'pause_after', True)
                color = ImageColor.getrgb(stroke.get('color', '#8c6039'))
                seed = int.from_bytes(hashlib.sha256(f'{oi}:{si}'.encode()).digest()[:8], 'big')
                rnd = random.Random(seed)
                if ink:
                    pigment = [(1, 1) for _ in points]
                else:
                    points, pigment = handmade(points, width, rnd)
                strokes.append(dict(points=points, width=width, pause=pause, length=length,
                                    weight=positive(stroke.get('weight', length), 'stroke weight'), color=color, pigment=pigment))
            if not strokes:
                raise ValueError('Each object needs strokes')
            line_duration = min(a['start'] for a in accents) if accents else durations['draw']
            active = line_duration-sum(s['pause'] for s in strokes[:-1])
            if active <= 0:
                raise ValueError('draw must exceed pen-lift pauses')
            weight = sum(s['weight'] for s in strokes)
            at = 0.0
            for s in strokes:
                s['start'] = at
                s['duration'] = active*s['weight']/weight
                at += s['duration']+s['pause']
            obj = dict(name=spec.get('name', str(oi+1)), start=cursor, durations=durations,
                       photo=photo.convert('RGB'), mask=mask, ink=ink, strokes=strokes, accents=accents)
            obj['end'] = cursor+sum(durations.values())
            self.objects.append(obj)
            self.check_times.extend(cursor+durations['draw']*f for f in (.12, .5, .98))
            self.check_times.extend([cursor+durations['draw']+durations['hold']/2,
                                     cursor+durations['draw']+durations['hold']+durations['transform']/2,
                                     obj['end']])
            cursor = obj['end']
        self.duration = cursor+self.outro
        self.frame_count = math.ceil(self.duration*self.fps)
        self.check_times.append((self.frame_count-1)/self.fps)

    def load(self, value):
        p = (self.path.parent / value).resolve()
        with Image.open(p) as im:
            if im.size != self.size:
                raise ValueError(f'{p.name}: size {im.size} != canvas {self.size}')
            return im.copy()

    def points_valid(self, points, minimum):
        if not isinstance(points, list) or len(points) < minimum:
            raise ValueError(f'Expected at least {minimum} points')
        for p in points:
            if not isinstance(p, (list, tuple)) or len(p) != 2:
                raise ValueError('Points must be [x,y]')
            for k, n in enumerate(p):
                positive(n, 'coordinate', True)
                if n > self.size[k]:
                    raise ValueError(f'Point outside canvas: {p}')

    def drawing(self, obj, elapsed):
        scale = 2
        layer = Image.new('RGBA', (self.size[0]*scale, self.size[1]*scale))
        paint = ImageDraw.Draw(layer)
        for s in obj['strokes']:
            progress = min(1.0, max(0.0, (elapsed-s['start'])/s['duration']))
            if progress <= 0:
                continue
            count = min(len(s['points']), max(2, 1+int(progress*(len(s['points'])-1))))
            points = s['points'][:count]
            if obj['ink']:
                paint.line([(x*scale, y*scale) for x, y in points], fill=(255, 255, 255, 255), width=max(1, round(s['width']*scale)), joint='curve')
            else:
                for i, (x, y) in enumerate(points):
                    thickness, opacity = s['pigment'][i]
                    r = s['width']*scale*.5*thickness
                    x, y = x*scale, y*scale
                    paint.ellipse((x-r, y-r, x+r, y+r), fill=(*s['color'][:3], 235))
        # Positive filter weights keep already-drawn pigment stable as ink grows.
        layer = layer.resize(self.size, Image.Resampling.BOX)
        if obj['ink']:
            mask = ImageChops.multiply(layer.getchannel('A'), obj['ink'].getchannel('A'))
            layer = obj['ink'].copy()
            layer.putalpha(mask)
        else:
            layer.putalpha(ImageChops.multiply(layer.getchannel('A'), self.grain))
        for accent in obj['accents']:
            progress = min(1, max(0, (elapsed-accent['start'])/accent['duration']))
            count = int(progress*len(accent['patches'])+1e-7)
            for patch, position in accent['patches'][:count]:
                layer.alpha_composite(patch, position)
        return layer

    def frame(self, time):
        if not math.isfinite(time) or time < 0:
            raise ValueError('time must be finite and nonnegative')
        frame = self.base.copy()
        for obj in self.objects:
            elapsed = time-obj['start']
            if elapsed < 0:
                break
            d = obj['durations']
            transition_start = d['draw']+d['hold']
            if elapsed+1e-9 >= transition_start:
                frame.paste(obj['photo'], (0, 0), obj['mask'])
                continue
            drawing = self.drawing(obj, min(elapsed, d['draw']))
            frame = Image.alpha_composite(frame.convert('RGBA'), drawing).convert('RGB')
        return frame


from runtime import resolve_ffmpeg


def encoder_path(explicit):
    return resolve_ffmpeg(explicit)


def select_codec(ffmpeg):
    options = [('libx264', ['-crf', '18', '-preset', 'fast']),
               ('h264_videotoolbox', ['-allow_sw', '1', '-b:v', '8M']),
               ('mpeg4', ['-q:v', '2'])]
    for codec, flags in options:
        result = subprocess.run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-f', 'lavfi',
                                 '-i', 'color=black:s=64x64:r=30', '-frames:v', '1',
                                 '-c:v', codec, *flags, '-f', 'null', '-'], capture_output=True)
        if result.returncode == 0:
            return codec, flags
    raise RuntimeError('No usable libx264, VideoToolbox or MPEG-4 encoder')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--frames-dir', type=Path)
    parser.add_argument('--ffmpeg')
    parser.add_argument('--at', type=float, default=0)
    parser.add_argument('--still', type=Path)
    args = parser.parse_args()
    scene = Scene(args.scene)
    if args.still:
        target = args.still.resolve()
        sources = {(scene.path.parent / s).resolve() for s in [scene.data['base']]+[o[k] for o in scene.data['objects'] for k in ('photo', 'mask', 'ink') if k in o]+[a['image'] for o in scene.data['objects'] for a in o.get('accents', [])]}
        if target in sources or target == scene.path:
            raise ValueError('Refusing to overwrite source')
        target.parent.mkdir(parents=True, exist_ok=True)
        scene.frame(args.at).save(target)
    if not args.output:
        if not args.still:
            parser.error('--output or --still required')
        return
    output = args.output.resolve()
    sources = {(scene.path.parent / s).resolve() for s in [scene.data['base']]+[o[k] for o in scene.data['objects'] for k in ('photo', 'mask', 'ink') if k in o]+[a['image'] for o in scene.data['objects'] for a in o.get('accents', [])]}
    if output in sources or output == scene.path:
        raise ValueError('Refusing to overwrite source')
    output.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = encoder_path(args.ffmpeg)
    codec, flags = select_codec(ffmpeg)
    cmd = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{scene.size[0]}x{scene.size[1]}', '-r', str(scene.fps), '-i', '-', '-an', '-c:v', codec, *flags, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(output)]
    process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for f in range(scene.frame_count):
            process.stdin.write(scene.frame(f/scene.fps).tobytes())
        process.stdin.close()
        error = process.stderr.read().decode(errors='replace')
        process.wait()
        if process.returncode:
            raise RuntimeError(error)
    except BrokenPipeError as exc:
        error = process.stderr.read().decode(errors='replace')
        process.wait()
        raise RuntimeError(f'FFmpeg stopped: {error}') from exc
    except BaseException:
        process.kill()
        process.wait()
        raise
    times = sorted(set(round(t, 4) for t in scene.check_times if t < scene.duration))
    if args.frames_dir:
        args.frames_dir.mkdir(parents=True, exist_ok=True)
        for t in times:
            scene.frame(t).save(args.frames_dir/f't{t:08.4f}.png')
    report = dict(scene=str(scene.path), output=str(output), size=scene.size, fps=scene.fps,
                  duration=scene.frame_count/scene.fps, frames=scene.frame_count, ffmpeg=ffmpeg, codec=codec,
                  sampleTimes=times, objects=[dict(name=o['name'], start=o['start'], end=o['end'], strokes=len(o['strokes'])) for o in scene.objects], audio=False)
    output.with_suffix('.render.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=True))


if __name__ == '__main__':
    main()
