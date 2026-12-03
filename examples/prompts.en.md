# Sketch to Life prompt examples

[简体中文](prompts.md) | English

After installing, attach your photo in Codex and copy a prompt below. Currently available for Codex only, invoked as `$sketch-to-life`.

## Check the environment first

```text
Use $sketch-to-life and follow its Codex setup instructions to check image understanding,
image editing, workspace file access, and Python execution in this session.
Run doctor, then render the bundled breakfast scene to an MP4 in this workspace.
Use the existing sample assets without generating new images.
Show the actual file and tell me where it is saved.
```

## Make a video from a new photo

```text
Use $sketch-to-life to turn this photo into a video with the approved default effect.
Check the environment first. Plan object groups, drawing order, and reveals for this photo.
Use thick, grainy, slightly uneven crayon strokes. Draw outlines and necessary structure
stroke by stroke, then add small material details that match the photo.
Hold briefly after drawing, then show the complete real object in the next frame. No fade.
Keep the original aspect ratio and a fixed camera. Add no hands, pens, text, or decorations.
Check background and shadow remnants, stable strokes, and instant reveals.
Save an MP4 in this workspace and keep the editable assets.
```

## Make the strokes thicker

Send in the same conversation as the existing video:

```text
Continue with $sketch-to-life and make the strokes thicker. Keep the crayon grain,
broken coverage, and slight irregularity. Do not turn the lines into smooth solid strokes.
Reuse the current scene and other approved choices. Export and show the revised MP4.
```

## Add small material details

```text
Continue with $sketch-to-life and add small material gestures that match the original photo,
rather than extra outlines. For example, if powdered sugar is actually present,
add a detail like sprinkling it. Do not invent materials that are absent.
Keep the composition, strokes, and instant reveals. Export a revised MP4.
```

## Make the objects appear instantly

```text
Use $sketch-to-life to fix the current video. Hold briefly after drawing,
then show the entire real object in the next frame, without an opacity fade.
Inspect adjacent frames around the transition to confirm there are no translucent
intermediate states, then export the MP4.
```

## Fix background seams or remnants

```text
Continue with $sketch-to-life and check the opening for object edges, shadow remnants,
or background seams. Inspect the clean background, object body regions,
shadow cleanup regions, and mask transitions. Repair the background before rendering again.
Keep the approved stroke thickness, grain, and instant reveals. Export a revised MP4.
```

## Change the reveal order

```text
Continue with $sketch-to-life and let the object I name be drawn and revealed first.
Check occlusion and group objects that cannot be separated cleanly when necessary.
Keep later objects and shadows hidden until their turn.
Preserve the other approved choices and export a revised MP4.
```

Name the specific object when sending this prompt. For complex photos, grouping may look more natural than separating every object.

## Find the final files

```text
Tell me the actual save location of the final MP4 and provide a clickable local file link.
Also tell me where the scene file and supporting assets are saved for future revisions.
```

For missing tools or installation problems, see the [beginner guide](../docs/Beginner-Guide.en.md). A sample video, prompt, or storyboard does not count as a completed video from your new photo.
