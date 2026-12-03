#!/usr/bin/env python3
"""Observable cleanup regressions; DOODLE_SCRIPTS can target the old installed code."""
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(os.environ.get('DOODLE_SCRIPTS', ROOT/'skills/stella-doodle-transform/scripts'))
sys.path.insert(0, str(SCRIPTS))
from prepare_scene import prepare
from render import Scene


class CleanupTests(unittest.TestCase):
    def fixture(self, folder):
        size = (128, 96)
        empty = Image.new('RGB', size, '#eee8e0')
        original = empty.copy()
        draw = ImageDraw.Draw(original)
        draw.rectangle((38, 33, 88, 59), fill='#998877')  # cast shadow
        draw.rectangle((20, 20, 44, 45), fill='#bb4433')
        original.save(folder/'original.png')
        empty.save(folder/'empty.png')
        plan = dict(original='original.png', background='empty.png', objects=[dict(
            name='red object', draw=.4, hold=.1, settle=.1,
            region=dict(polygon=[[20,20],[44,20],[44,45],[20,45]], padding=0, feather=2),
            cleanup_region=dict(polygon=[[16,16],[94,16],[94,65],[16,65]], padding=0, feather=3),
            strokes=[dict(points=[[20,20],[44,20],[44,45]], width=3, color='#bb4433')])])
        path = folder/'plan.json'
        path.write_text(json.dumps(plan))
        return path, plan, original, empty

    def test_clear_shadow_and_keep_opaque_core_and_exact_endpoint(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            path, plan, original, empty = self.fixture(folder)
            scene = Scene(prepare(path, folder/'scene')['scene'])
            self.assertEqual(scene.frame(0).getpixel((75,50)), empty.getpixel((75,50)), 'Cast shadow leaked into opening')
            self.assertEqual(scene.frame(0).getpixel((20,20)), empty.getpixel((20,20)), 'Core feather retained object colour')
            self.assertEqual(scene.frame(0).getpixel((2,2)), original.getpixel((2,2)), 'Unaffected background changed')
            self.assertEqual(scene.frame(scene.duration).tobytes(), original.tobytes())

    def test_shared_cleanup_never_reveals_future_body(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            path, plan, original, empty = self.fixture(folder)
            ImageDraw.Draw(original).rectangle((70,20,92,42), fill='#3366aa')
            original.save(folder/'original.png')
            plan['objects'].append(dict(name='blue object', draw=.4, hold=.1, settle=.1,
                region=dict(polygon=[[70,20],[92,20],[92,42],[70,42]],padding=0,feather=2),
                cleanup_region=dict(polygon=[[54,16],[99,16],[99,65],[54,65]],padding=0,feather=3),
                strokes=[dict(points=[[70,20],[92,20],[92,42]],width=3,color='#3366aa')]))
            # First cleanup also extends across the future body's location.
            path.write_text(json.dumps(plan))
            scene = Scene(prepare(path, folder/'scene')['scene'])
            first = scene.objects[0]
            boundary = first['start']+first['durations']['draw']+first['durations']['hold']
            before, after = scene.frame((math.ceil(boundary*30-1e-9)-1)/30), scene.frame(math.ceil(boundary*30-1e-9)/30)
            self.assertEqual(before.getpixel((30,30)), empty.getpixel((30,30)))
            self.assertEqual(after.getpixel((30,30)), original.getpixel((30,30)))
            self.assertEqual(after.getpixel((80,30)), empty.getpixel((80,30)), 'Future body appeared with first object')
            self.assertEqual(after.getpixel((75,50)), empty.getpixel((75,50)), 'Shared shadow restored too early')
            self.assertEqual(scene.frame(scene.duration).tobytes(), original.tobytes())

    def test_cleanup_must_contain_body(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            path, plan, _, _ = self.fixture(folder)
            plan['objects'][0]['cleanup_region']['polygon'] = [[24,24],[40,24],[40,40],[24,40]]
            path.write_text(json.dumps(plan))
            with self.assertRaisesRegex(ValueError, 'fully contain'):
                prepare(path, folder/'scene')

    def test_outward_feather_has_no_half_opacity_step_at_core_edge(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            path, _, _, _ = self.fixture(folder)
            scene_path = Path(prepare(path, folder/'scene')['scene'])
            alpha = Image.open(scene_path.parent/'cleanup-alpha.png')
            self.assertEqual(alpha.getpixel((94,40)),255)
            self.assertGreaterEqual(alpha.getpixel((95,40)),245, 'Feather jumps from opaque core to half opacity')
            self.assertLess(alpha.getpixel((104,40)),245)

    def test_check_detects_contaminated_opening(self):
        if not (SCRIPTS/'check_scene.py').read_text().find('check_preparation') >= 0:
            self.skipTest('Old version has no preparation provenance check')
        from check_scene import check
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            path, _, _, _ = self.fixture(folder)
            output = prepare(path, folder/'scene')
            report = check(output['scene'], folder/'original.png')
            self.assertTrue(report['preparation']['objectBodiesProtected'])
            base = Image.open(folder/'scene/base.png').convert('RGB')
            base.putpixel((75,50), (99,88,77))
            base.save(folder/'scene/base.png')
            with self.assertRaisesRegex(AssertionError, 'cleanup composite'):
                check(output['scene'], folder/'original.png')


if __name__ == '__main__':
    unittest.main(verbosity=2)
