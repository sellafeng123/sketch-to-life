#!/usr/bin/env python3
"""Check observable rendering invariants; visual review is still required."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageChops
from render import Scene

def check_preparation(scene):
 spec=scene.data.get('preparation')
 if not spec:return None
 assert spec['version']==2, 'Unsupported preparation metadata version'
 empty=scene.load(spec['background']).convert('RGB')
 core=scene.load(spec['cleanup_core']).convert('L')
 alpha=scene.load(spec['cleanup_alpha']).convert('L')
 assert not ImageChops.subtract(core,alpha).getbbox(), 'Cleanup feather reduced core opacity'
 original=scene.load(scene.data['objects'][0]['photo']).convert('RGB')
 expected=Image.composite(empty,original,alpha)
 assert not ImageChops.difference(scene.base,expected).getbbox(), 'Base does not match the reviewed cleanup composite'
 delta=ImageChops.difference(scene.base,empty)
 assert not ImageChops.multiply(delta,Image.merge('RGB',(core,core,core))).getbbox(), 'Original pixels leaked into cleanup core'
 supports=alpha.point(lambda value:255 if value else 0)
 restored=Image.new('L',scene.size)
 bodies=[scene.load(obj['body_mask']).convert('L') for obj in scene.data['objects']]
 for i,obj in enumerate(scene.objects):
  restored=ImageChops.lighter(restored,obj['mask'])
  others=Image.new('L',scene.size)
  for j,body in enumerate(bodies):
   if i!=j:others=ImageChops.lighter(others,body)
  unique_body=ImageChops.subtract(bodies[i],others)
  assert not ImageChops.subtract(unique_body,obj['mask']).getbbox(), 'Body assigned to another object'
  for j,other in enumerate(scene.objects):
   if j!=i:
    assert not ImageChops.multiply(unique_body,other['mask']).getbbox(), 'Another reveal exposes this object body'
 assert not ImageChops.difference(supports,restored).getbbox(), 'Cleanup and photo restoration footprints differ'
 return dict(coreUsesEditedBackground=True,outwardFeather=True,allCleanedPixelsRestored=True,
             objectBodiesProtected=True,legacyRegions=spec.get('legacy_regions',[]),
             semanticShadowCoverage='requires visual review')

def check(path, expected=None, output=None):
 scene=Scene(path)
 preparation=check_preparation(scene)
 assert scene.frame(0).tobytes()==scene.base.tobytes(), 'Start is not clean base'
 times=[round(i*.173,5) for i in range(int(scene.duration/.173)+1)]
 for t in times[::7]:
  assert scene.frame(t).tobytes()==scene.frame(t).tobytes(), 'Rendering is nondeterministic'
 combined=Image.new('L',scene.size)
 from PIL import ImageDraw
 for obj in scene.objects:
  combined=ImageChops.lighter(combined,obj['mask'])
  for s in obj['strokes']:
   d=ImageDraw.Draw(combined)
   d.line(s['points'],fill=255,width=int(s['width']+12),joint='curve')
 stable=combined.point(lambda n: 0 if n else 255)
 for t in times:
  changed=ImageChops.difference(scene.frame(t),scene.base)
  assert not ImageChops.multiply(changed.convert('RGB'),Image.merge('RGB',(stable,stable,stable))).getbbox(), f'Background changed at {t}'
 # A completed pigment pixel must persist through the drawing phase.
 for obj in scene.objects:
  prior=Image.new('L',scene.size)
  for fraction in [.05,.2,.4,.6,.8,1.0]:
   alpha=scene.drawing(obj,obj['durations']['draw']*fraction).getchannel('A')
   assert not ImageChops.subtract(prior,alpha).getbbox(), 'Completed ink disappeared'
   prior=alpha
  boundary=obj['start']+obj['durations']['draw']+obj['durations']['hold']
  first_frame=__import__('math').ceil(boundary*scene.fps-1e-9)/scene.fps
  assert scene.frame(first_frame).tobytes()==scene.frame(obj['end']-1e-6).tobytes(), 'Real object faded in instead of appearing complete'
 if expected:
  image=Image.open(expected).convert('RGB')
  assert image.size==scene.size
  assert not ImageChops.difference(scene.frame(scene.duration),image).getbbox(), 'Final composition differs from input photo'
 report=dict(passed=True,framesChecked=len(times),deterministic=True,backgroundStable=True,
             strokesPersist=True,instantReveal=True,endpointMatchesPhoto=True if expected else None,
             duration=scene.duration,objects=len(scene.objects),
             preparation=preparation,
             note='Visual similarity, natural pen order, clean source background and complete object/shadow coverage require human review.')
 if output: Path(output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(report,ensure_ascii=True))
 return report

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('scene');parser.add_argument('--expected-photo');parser.add_argument('--output')
 a=parser.parse_args();check(a.scene,a.expected_photo,a.output)
