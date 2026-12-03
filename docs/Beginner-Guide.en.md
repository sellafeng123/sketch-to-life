# Sketch to Life: from a photo to a video

[简体中文](新手教程.md) | English

This guide covers **Sketch to Life（涂鸦变变变）, the Codex Skill by 裙裙 Stella**. You choose a photo and review the result; Codex prepares the scene and renders the video. You do not need to write code, cut out every object, or draw the outlines yourself.

[Quick start and workflow](../README.en.md#workflow) · [Prompt examples](../examples/prompts.en.md) · [Installation video (Chinese)](https://xhslink.cn/o/1yNN1LXeOlZ)

## 1. Prepare Codex and a workspace

Start with the [official Codex site](https://developers.openai.com/codex/), install a suitable client, and sign in. This guide assumes a desktop session with local code execution; interface labels may vary by version.

Create a folder such as `Sketch Videos` and select it as your Codex workspace. Your photo, scene assets, and exported videos can then stay together.

Your session needs to be able to:

- Understand your uploaded photo.
- Edit the photo to remove objects and reconstruct a clean background.
- Read and write workspace files and execute Python locally.

Local rendering requires Python 3.9+, Pillow, and FFmpeg. The `imageio-ffmpeg` package can supply FFmpeg. The environment-check prompt below asks Codex to inspect these requirements, so you do not have to start by typing terminal commands.

The Skill does not include an account, API key, subscription, model access, or generation credits. Tool availability and charges depend on your account and the services used.

## 2. Install the Skill

Copy this into Codex:

```text
Use skill-installer to install the sketch-to-life skill from
https://github.com/sellafeng123/sketch-to-life, directory skills/sketch-to-life.
Confirm that the installed skill name is sketch-to-life and tell me its actual location.
If a version already exists, explain what is installed before deleting or replacing anything.
```

After installation, send the environment-check prompt in your next message. If the client still cannot find the Skill, try a new chat.

A successful installation should include an actual local path containing `SKILL.md`, `scripts`, `references`, and `assets`. A summary of the repository webpage alone is not an installation.

### Alternative: install from a ZIP

1. Open the [latest release](https://github.com/sellafeng123/sketch-to-life/releases/latest).
2. Download `sketch-to-life-codex-v1.0.3.zip`. GitHub's automatic `Source code (zip)` contains the entire repository; choose the Codex package for the simplest first installation.
3. Extract it to obtain the `sketch-to-life` folder.
4. Give Codex the actual path to that extracted folder and send:

```text
Install Sketch to Life from the local sketch-to-life folder whose path I provided.
Confirm that it contains SKILL.md, scripts, references, and assets, then follow
the current client's skill installation mechanism.
Keep the complete folder and its LICENSE; do not copy only SKILL.md.
If the destination already contains this Skill, explain before replacing anything.
Tell me the installed location and confirm the skill name I can use next.
```

Use your own extracted folder path. If Codex cannot access it, move it into the current workspace and provide the new path. A ZIP filename is not the path to an extracted skill directory.

## 3. Check the environment and render the sample

Copy this into Codex:

```text
Use $sketch-to-life. Read its Codex instructions and check this environment:
1. Verify image understanding, image editing, workspace access, and local Python execution.
2. Run doctor with an available interpreter. If dependencies are missing, prefer
   a workspace virtual environment and follow the client's permission rules.
   Avoid changing the global Python environment.
3. Render assets/breakfast/scene.json from the installed Skill to an MP4 in this workspace.
4. Check and show the actual video and its saved location.
Use the existing sample assets without generating new images.
If a capability is missing, identify the specific missing capability.
```

A successfully rendered sample verifies local rendering. **It does not verify background editing for a new photo.** Codex must check that image editing is available separately.

If Python itself is missing, address the specific requirement Codex reports. If only Python packages are missing, let Codex install them in the workspace environment. If image editing is unavailable, use a session with that capability or supply a suitable clean background. Repeating “continue” does not add a missing tool.

## 4. Upload a photo and create your video

Attach your photo using the client's attachment control and confirm it appears in the conversation. For a first attempt, choose a clear still life or food photo with a simple background and limited overlap between objects. JPEG and PNG are both suitable; use the original photo where possible.

Then send:

```text
Use $sketch-to-life to make a Sketch to Life video from this photo with the default look.

Draw thick, grainy, slightly uneven crayon lines stroke by stroke.
Add small material details that actually match the photo, rather than simply more lines.
After drawing, hold briefly, then show the complete real object in the very next frame.
Do not fade it in. Preserve the original aspect ratio and a fixed camera.
Add no hands, pens, text, or extra decorations.

Choose object groups and drawing order to suit this photo. Prepare the background,
strokes, and scene, then actually render an MP4.
Check the opening for object edges or shadows left behind, background seams,
stable strokes, and instant reveals. Keep editable scene assets.
Save the final MP4 in this workspace, show the video, and provide its actual file path.
```

Codex analyzes the photo, prepares the background, plans the strokes, and runs the renderer. Time depends on the photo and tool response; there is no guaranteed completion time. Image editing may use an online service, while animation rendering processes local files.

If the client requests file or tool access, check that the request concerns this workspace and its materials before deciding whether to allow it.

## 5. Review and revise

You should receive a playable **`.mp4` file** and editable scene materials. A prompt, storyboard, or sample link alone is not the finished video for your photo.

Look for four things:

1. A clean opening background, without objects or their contact shadows appearing early.
2. Strokes that grow along their paths while completed marks stay stable; thick lines should retain crayon grain.
3. Material details based on the photo, such as powdered sugar, fruit skin, or cinnamon specks.
4. A brief pause after drawing, followed by the whole real object appearing at once, with the photo restored by the end.

Continue in the same chat to reuse the prepared assets. Useful revision prompts include:

```text
Make the strokes a little thicker, keeping the grainy gaps and slight hand-drawn irregularity.
Reuse this scene, render a revised MP4, and show it.
```

```text
Add material details that belong in the photo, rather than more outline strokes.
Only add a powdered-sugar effect if the photo actually contains powdered sugar.
```

```text
The complete real object must appear in the next frame, without a fade.
Check the adjacent frames and export a revised MP4.
```

```text
The opening still contains object edges or shadows. Check the clean background,
cleanup regions, and mask seams. Repair them and render again, preserving the approved strokes.
```

To find the export, ask Codex for the final MP4's actual saved location and a clickable local file link. Keep the scene folder and supporting assets for future revisions.

## Common questions

**Codex cannot find `$sketch-to-life`.**

Confirm that the extracted Skill was installed in the directory the current client actually reads. Ask Codex to check `SKILL.md`, then try your next message or a new chat. The skill identifier and directory name are both `sketch-to-life`; invoke it with `$sketch-to-life`.

**An earlier version is already installed.**

Ask Codex to identify it and back it up to a separate workspace folder before updating. Install the latest package, confirm the new skill name, and use `$sketch-to-life` afterward. Keep your existing scene assets.

**Can I use this in WorkBuddy, Doubao, Jimeng, or a regular mobile chat?**

This release officially covers Codex. Other clients have not reached the same visual standard, and this package is not a Jimeng marketplace submission.

**Does it work on Windows?**

Portable runtime instructions exist, but no actual Windows-machine verification has been completed. Run the environment check and sample first; macOS test results do not establish Windows support.

**Will every photo look exactly like the examples?**

The stroke style and instant-reveal rules are fixed, but background reconstruction, stroke planning, and occlusion affect the result. Complex photos may need revisions.

**Do I need an API key, and is generation free?**

The Skill does not supply or require one particular API provider. Configuration depends on the tools your session uses. Downloading it does not include credits; account, image-editing, and other tool charges follow the actual services used.

**Can I use the videos commercially or share the Skill?**

Videos made from your own properly licensed materials may be used commercially. Free forks, modifications, and redistribution are allowed with attribution, the repository link, the license, and notices of modifications. Selling or bundling the Skill for payment, or using it to provide paid generation services, is prohibited. The full Chinese [LICENSE](../LICENSE) governs.

## Author and references

**裙裙 Stella** · [Xiaohongshu](https://xhslink.cn/o/1LnfcX7MKlw) · [Douyin](https://v.douyin.com/a2O7_QLF5Hw/) · WeChat public account: **裙裙Stella**.

For client setup and the skill mechanism, see the [official Codex documentation](https://developers.openai.com/codex/) and [Skills documentation](https://developers.openai.com/codex/skills/). Follow your current client's actual capabilities if its interface differs from this guide.
