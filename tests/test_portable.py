#!/usr/bin/env python3
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/'skills/stella-doodle-transform'
sys.path.insert(0,str(SKILL/'scripts'))
from PIL import Image,ImageChops,ImageDraw
from render import Scene
from runtime import diagnose,resolve_ffmpeg
from prepare_scene import prepare

class PortableTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.scene=Scene(SKILL/'assets/breakfast/scene.json')
 def test_accepted_frames_unchanged(self):
  data=json.loads((ROOT/'tests/accepted-frames.json').read_text(encoding='utf-8'))
  for time,want in data['breakfast'].items():
   with self.subTest(time=time):self.assertEqual(hashlib.sha256(self.scene.frame(float(time)).tobytes()).hexdigest(),want)
 def test_new_photo_regression_if_supplied(self):
  case=os.environ.get('DOODLE_APPLE_SCENE')
  if not case:self.skipTest('Independent photo fixture not supplied')
  data=json.loads((ROOT/'tests/accepted-frames.json').read_text(encoding='utf-8'))
  scene=Scene(case)
  for time,want in data['apple'].items():self.assertEqual(hashlib.sha256(scene.frame(float(time)).tobytes()).hexdigest(),want)
 def test_strokes_stable_and_material_after_lines(self):
  obj=self.scene.objects[1]
  previous=Image.new('L',self.scene.size)
  for f in [.05,.2,.4,.6,.8,1]:
   layer=self.scene.drawing(obj,obj['durations']['draw']*f)
   alpha=layer.getchannel('A')
   self.assertFalse(ImageChops.subtract(previous,alpha).getbbox())
   previous=alpha
  self.assertEqual(self.scene.frame(2).tobytes(),self.scene.frame(2).tobytes())
  start=obj['accents'][0]['start']
  def white(t):return sum(1 for r,g,b,a in self.scene.drawing(obj,t).getdata()if min(r,g,b)>190 and a>25)
  self.assertEqual(white(start-.01),0)
  self.assertGreater(white(obj['durations']['draw']),white(start+.2))
 def test_instant_reveal(self):
  import math
  for obj in self.scene.objects:
   boundary=obj['start']+obj['durations']['draw']+obj['durations']['hold']
   frame=math.ceil(boundary*self.scene.fps-1e-9)/self.scene.fps
   self.assertEqual(self.scene.frame(frame).tobytes(),self.scene.frame(obj['end']-1e-6).tobytes())
 def test_same_time_does_not_depend_on_fps(self):
  with tempfile.TemporaryDirectory(prefix='fps ')as folder:
   spec=json.loads((SKILL/'assets/breakfast/scene.json').read_text(encoding='utf-8'));base=SKILL/'assets/breakfast'
   spec['fps']=60;spec['base']=str(base/spec['base'])
   for obj in spec['objects']:
    for key in ('photo','mask','ink'):
     if key in obj:obj[key]=str(base/obj[key])
    for a in obj.get('accents',[]):a['image']=str(base/a['image'])
   p=Path(folder)/'scene.json';p.write_text(json.dumps(spec),encoding='utf-8');scene=Scene(p)
   for time in [1.1,3.7,6.4,6.7,7.3,11.5,14.3]:self.assertEqual(self.scene.frame(time).tobytes(),scene.frame(time).tobytes())
 def test_ffmpeg_has_no_private_app_dependency(self):
  self.assertNotIn('/Applications/',(SKILL/'scripts/runtime.py').read_text())
  with patch.dict(os.environ,{'FFMPEG_BINARY':''}),patch('runtime.shutil.which',return_value=None):
   binary=resolve_ffmpeg();self.assertIn('imageio_ffmpeg',binary)
  report=diagnose();self.assertTrue(report['ok'],report)
 def test_explicit_invalid_binary_does_not_silently_fallback(self):
  with self.assertRaises(RuntimeError):resolve_ffmpeg('/not-an-executable/ffmpeg')
 def test_explicit_binary_path_with_spaces(self):
  with tempfile.TemporaryDirectory(prefix='binary path ')as folder:
   p=Path(folder)/'ffmpeg test';p.write_text('placeholder');p.chmod(0o755)
   self.assertEqual(resolve_ffmpeg(str(p)),str(p.resolve()))
 def fixture(self,folder):
  folder=Path(folder);size=(128,128)
  original=Image.new('RGB',size,'#eee8e0');ImageDraw.Draw(original).rectangle((35,35,75,80),fill='#bb4433')
  original.save(folder/'照片.png');Image.new('RGB',size,'#eee8e0').save(folder/'empty.png')
  spec={'original':'照片.png','background':'empty.png','intro':.1,'outro':.2,'objects':[{'name':'测试物件','region':{'polygon':[[30,30],[80,30],[80,85],[30,85]],'padding':2,'feather':1},'draw':.35,'hold':.1,'settle':.1,'strokes':[{'points':[[35,35],[75,35],[75,80]],'width':4,'color':'#bb4433'}]}]}
  p=folder/'计划.json';p.write_text(json.dumps(spec,ensure_ascii=False),encoding='utf-8');return p,spec
 def test_prepare_unicode_paths_original_endpoint_and_empty_background(self):
  with tempfile.TemporaryDirectory(prefix='photo project ')as folder:
   p,spec=self.fixture(folder);result=prepare(p,Path(folder)/'场景')
   scene=Scene(result['scene']);original=Image.open(Path(folder)/'照片.png').convert('RGB')
   self.assertFalse(ImageChops.difference(scene.frame(scene.duration),original).getbbox())
   self.assertEqual(scene.base.getpixel((50,50)),(238,232,224))
   self.assertEqual(scene.base.getpixel((5,5)),original.getpixel((5,5)))
   with self.assertRaises(ValueError):prepare(p,Path(folder)/'场景')
 def test_prepare_rejects_overlap_and_wrong_aspect(self):
  with tempfile.TemporaryDirectory()as folder:
   p,spec=self.fixture(folder);spec['objects'].append(spec['objects'][0]);p.write_text(json.dumps(spec))
   with self.assertRaisesRegex(ValueError,'overlap'):prepare(p,Path(folder)/'scene')
   spec['objects'].pop();Image.new('RGB',(120,80)).save(Path(folder)/'empty.png');p.write_text(json.dumps(spec))
   with self.assertRaisesRegex(ValueError,'match original size'):prepare(p,Path(folder)/'scene',True)
 def test_portable_cli_real_encode_from_other_directory(self):
  with tempfile.TemporaryDirectory(prefix='encode test ')as folder:
   p,_=self.fixture(folder);result=prepare(p,Path(folder)/'scene');out=Path(folder)/'成片.mp4'
   run=subprocess.run([sys.executable,str(SKILL/'scripts/doodle.py'),'render',result['scene'],'--output',str(out)],cwd=folder,capture_output=True,text=True,encoding='utf-8',timeout=60)
   self.assertEqual(run.returncode,0,run.stderr);self.assertTrue(out.is_file())
   report=json.loads(out.with_suffix('.render.json').read_text(encoding='utf-8'));self.assertEqual(report['codec'],'libx264')
   decode=subprocess.run([resolve_ffmpeg(),'-v','error','-i',str(out),'-f','null','-'],capture_output=True)
   self.assertEqual(decode.returncode,0)
 def test_still_cannot_overwrite_input(self):
  with tempfile.TemporaryDirectory()as folder:
   p,_=self.fixture(folder);result=prepare(p,Path(folder)/'scene');src=Path(folder)/'scene/original.png';before=src.read_bytes()
   run=subprocess.run([sys.executable,str(SKILL/'scripts/doodle.py'),'render',result['scene'],'--still',str(src)],capture_output=True)
   self.assertNotEqual(run.returncode,0);self.assertEqual(before,src.read_bytes())
 def test_release_structures_metadata_and_relative_links(self):
  import re,yaml
  subprocess.run([sys.executable,str(ROOT/'scripts/build_release.py')],check=True,capture_output=True)
  names=['sketch-to-life-codex-v1.0.1.zip','sketch-to-life-source-v1.0.1.zip']
  for name in names:
   with zipfile.ZipFile(ROOT/'artifacts'/name)as z:
    entries=z.namelist();self.assertIsNone(z.testzip())
    prefix='stella-doodle-transform/'if '-codex-' in name else 'sketch-to-life/skills/stella-doodle-transform/'
    body=z.read(prefix+'SKILL.md').decode('utf-8');front=yaml.safe_load(body.split('---',2)[1]);self.assertEqual(front['name'],'stella-doodle-transform')
    self.assertEqual(z.read(prefix+'LICENSE'),(ROOT/'LICENSE').read_bytes())
    for entry in entries:
     self.assertFalse(entry.startswith('/'));self.assertNotIn('..',Path(entry).parts)
     if entry.endswith(('.py','.md','.yaml','.json')):
      text=z.read(entry).decode('utf-8');self.assertIsNone(re.search('/'+'Users'+r'/[^/]+/',text))
  for md in SKILL.rglob('*.md'):
   for ref in re.findall(r'\[[^\]]*\]\(([^)]+)\)',md.read_text(encoding='utf-8')):
    if not ref.startswith(('https:','http:','#')):self.assertTrue((md.parent/ref.split('#')[0]).exists(),f'{md}: {ref}')

if __name__=='__main__':unittest.main(verbosity=2)
