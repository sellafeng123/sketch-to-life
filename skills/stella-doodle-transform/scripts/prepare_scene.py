#!/usr/bin/env python3
"""Turn a host-authored photo plan and clean plate into a portable scene.

The host provides image understanding, clean background and semantic stroke paths.
This helper does not pretend to identify objects or inpaint images.
"""
import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


def load(path):
    with Image.open(path) as im:
        return ImageOps.exif_transpose(im).copy()


def binary(mask):
    return mask.point(lambda value: 255 if value else 0)


def region_masks(spec, root, size):
    """Return a fully opaque core and a feather that extends only OUTSIDE it."""
    width, height = size
    if 'mask' in spec:
        raw = load(root/spec['mask']).convert('L')
        if raw.size != size:
            raise ValueError('Region mask size mismatch')
        raw = binary(raw)
    else:
        points = spec.get('polygon', [])
        if len(points) < 3 or any(len(p) != 2 or not 0 <= p[0] <= width or not 0 <= p[1] <= height for p in points):
            raise ValueError('Each region needs an in-canvas polygon or a full-canvas mask')
        raw = Image.new('L', size)
        ImageDraw.Draw(raw).polygon([tuple(p) for p in points], fill=255)
    padding, feather = spec.get('padding', 3), spec.get('feather', 2)
    if not isinstance(padding, int) or not 0 <= padding <= 100 or not isinstance(feather, (int, float)) or not 0 <= feather <= 100:
        raise ValueError('Invalid padding or feather')
    core = raw.filter(ImageFilter.MaxFilter(padding*2+1)) if padding else raw
    if not core.getbbox():
        raise ValueError('Empty region')
    # Blurring alone reduces opacity inside the silhouette and leaks the source
    # object's colour back into the supposedly empty opening frame.
    if feather:
        # Blur an OUTER expansion, not the core itself: max(core, blur(core))
        # creates an abrupt 255→~127 step immediately outside the boundary.
        margin = math.ceil(feather*3)
        outer = core.filter(ImageFilter.MaxFilter(margin*2+1))
        alpha = ImageChops.lighter(core, outer.filter(ImageFilter.GaussianBlur(feather)))
    else:
        alpha = core.copy()
    return core, alpha


def restoration_masks(bodies, supports):
    """Give each object its body; shared background/shadow pixels restore last.

    Cleanup regions may overlap without revealing a later object's body early.
    The renderer still receives ordinary binary masks and remains unchanged.
    """
    assigned = Image.new('L', bodies[0].size)
    masks = [None]*len(bodies)
    for i in reversed(range(len(bodies))):
        protected = Image.new('L', assigned.size)
        for j, body in enumerate(bodies):
            if j != i:
                protected = ImageChops.lighter(protected, body)
        candidate = ImageChops.lighter(ImageChops.subtract(supports[i], protected), bodies[i])
        masks[i] = ImageChops.subtract(candidate, assigned)
        assigned = ImageChops.lighter(assigned, masks[i])
    return masks


def prepare(plan_path, output_dir, resize_background=False):
    plan_path, out = Path(plan_path).resolve(), Path(output_dir).resolve()
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    if out.exists() and any(out.iterdir()):
        raise ValueError('Output directory must be empty; choose a new version directory.')
    original = load(plan_path.parent/plan['original']).convert('RGB')
    empty = load(plan_path.parent/plan['background']).convert('RGB')
    width, height = original.size
    if width % 2 or height % 2:
        raise ValueError('Normalize the photo to even dimensions first, then author matching paths and masks.')
    if empty.size != original.size:
        ratio_delta = abs((empty.width/empty.height)/(width/height)-1)
        if not resize_background or ratio_delta > .005:
            raise ValueError('Background must match original size. For same-aspect backgrounds, explicitly use --resize-background.')
        empty = empty.resize(original.size, Image.Resampling.LANCZOS)
    objects = plan.get('objects', [])
    if not objects:
        raise ValueError('objects must not be empty')
    bodies, cores, alphas, supports = [], [], [], []
    legacy = []
    for i, obj in enumerate(objects):
        body, legacy_alpha = region_masks(obj.get('region', {}), plan_path.parent, original.size)
        if 'cleanup_region' in obj:
            core, alpha = region_masks(obj['cleanup_region'], plan_path.parent, original.size)
            if ImageChops.subtract(body, core).getbbox():
                raise ValueError('cleanup_region must fully contain region, including its padding')
        else:
            core, alpha = body.copy(), legacy_alpha
            legacy.append(i+1)
        support = binary(alpha)
        for j, previous in enumerate(bodies):
            # Legacy plans retain the old conservative overlap guard. Explicit
            # cleanup regions may share shadows, but bodies must be reviewed.
            legacy_pair = i+1 in legacy and j+1 in legacy
            overlap = ImageChops.multiply(support, supports[j]) if legacy_pair else ImageChops.multiply(body, previous)
            if overlap.getbbox() and not obj.get('allow_overlap', False):
                raise ValueError('Object regions overlap. Merge occluding objects into one group, '
                                 'refine body masks, or explicitly allow reviewed overlap. '
                                 'Separate cleanup_region fields can overlap for shared shadows.')
        bodies.append(body)
        cores.append(core)
        alphas.append(alpha)
        supports.append(support)
    cleanup_core, cleanup_alpha = Image.new('L', original.size), Image.new('L', original.size)
    for core, alpha in zip(cores, alphas):
        cleanup_core = ImageChops.lighter(cleanup_core, core)
        cleanup_alpha = ImageChops.lighter(cleanup_alpha, alpha)
    # Composite the union once; repeatedly pasting soft overlapping regions
    # otherwise changes the background according to object ordering.
    base = Image.composite(empty, original, cleanup_alpha)
    masks = restoration_masks(bodies, supports)
    generated, files = [], {'original.png': original, 'clean-background.png': empty,
                            'cleanup-core.png': cleanup_core, 'cleanup-alpha.png': cleanup_alpha}
    for i, obj in enumerate(objects, 1):
        mask_name, body_name = f'mask-{i}.png', f'body-{i}.png'
        files[mask_name], files[body_name] = masks[i-1], bodies[i-1]
        scene_obj = {key: obj[key] for key in ['name', 'draw', 'hold', 'settle', 'strokes'] if key in obj}
        if not scene_obj.get('strokes'):
            raise ValueError('Semantic stroke paths must be supplied by the host')
        scene_obj.update(photo='original.png', mask=mask_name, body_mask=body_name, reveal='cut', transform=0)
        if 'ink' in obj:
            name = f'ink-{i}.png'
            files[name] = load(plan_path.parent/obj['ink'])
            scene_obj['ink'] = name
        accents = []
        for j, accent in enumerate(obj.get('accents', []), 1):
            name = f'accent-{i}-{j}.png'
            files[name] = load(plan_path.parent/accent['image'])
            accents.append(dict(accent, image=name))
        if accents:
            scene_obj['accents'] = accents
        generated.append(scene_obj)
    for name, im in files.items():
        if im.size != original.size:
            raise ValueError(f'{name}: all assets must use the same canvas size')
    scene = dict(version=1, width=width, height=height, fps=plan.get('fps', 30),
                 base='base.png', intro=plan.get('intro', .5), outro=plan.get('outro', 1.4), objects=generated)
    scene['preparation'] = dict(version=2, background='clean-background.png',
                                cleanup_core='cleanup-core.png', cleanup_alpha='cleanup-alpha.png',
                                legacy_regions=legacy)
    # Validate all inputs using the same renderer before reporting success.
    out.mkdir(parents=True, exist_ok=True)
    try:
        for name, im in files.items():
            im.save(out/name)
        base.save(out/'base.png')
        (out/'scene.json').write_text(json.dumps(scene, ensure_ascii=False, indent=2), encoding='utf-8')
        from render import Scene
        checked = Scene(out/'scene.json')
        if ImageChops.difference(checked.frame(checked.duration), original).getbbox():
            raise ValueError('Final frame does not restore the original photo')
    except Exception:
        # Only remove this helper's newly written files, never a prior project.
        for name in list(files)+['base.png', 'scene.json']:
            (out/name).unlink(missing_ok=True)
        raise
    return {'ok': True, 'scene': str(out/'scene.json'), 'size': [width, height],
            'objects': len(generated), 'finalFrameMatchesOriginal': True,
            'legacyRegions': legacy, 'visualReviewRequired': True,
            'note': 'Inspect opening frame and full shadow coverage. Legacy region alone cannot establish cleanup extent.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--resize-background', action='store_true')
    args = parser.parse_args()
    print(json.dumps(prepare(args.plan, args.output_dir, args.resize_background), ensure_ascii=False))
