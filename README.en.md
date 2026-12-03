# Sketch to Life｜涂鸦变变变

[简体中文](README.md) | English

**Upload a photo. Watch its objects being drawn, stroke by stroke, then pop into real life.**

Add a little magic to everyday photos. Breakfast, coffee, mugs, ornaments, and favorite little objects can all become creative starting points for vlog intros, product showcases, and everyday storytelling. No drawing experience needed.

A Codex Skill by **裙裙 Stella**, featuring thick, grainy crayon strokes with a slightly uneven hand-drawn feel. Small material details come from the photo itself, and each finished drawing cuts instantly to the real object. The camera stays fixed, the original aspect ratio is preserved, and no hands, pens, or text are added.

[Beginner guide](docs/Beginner-Guide.en.md) · [Download the Codex package](https://github.com/sellafeng123/sketch-to-life/releases/latest) · [License](LICENSE)

## See it in action

The previews loop directly on this page: drawing, material details, then an instant reveal.

### Apple breakfast

![Apple breakfast: hand-drawn crayon strokes followed by an instant photo reveal](examples/apple-doodle.gif)

[Download the full MP4](https://github.com/sellafeng123/sketch-to-life/raw/refs/heads/main/examples/apple-doodle.mp4)

### Bread breakfast

![Bread breakfast: grainy crayon strokes, powdered sugar details, and instant object reveals](examples/breakfast-doodle.gif)

[Download the full MP4](https://github.com/sellafeng123/sketch-to-life/raw/refs/heads/main/examples/breakfast-doodle.mp4)

<details>
<summary>View the empty background → drawing → photo comparison</summary>

![Three stages of the drawing-to-photo effect](examples/preview.jpg)

</details>

Both examples use the same approved crayon style and instant-reveal rules. The bread scene is also included in the installation package for checking your environment. GIFs are compressed, silent previews; download the MP4 for the original video quality.

## Quick start

You need a signed-in Codex session with image understanding, image editing, workspace file access, and local code execution. This Skill does not include an account, model service, or generation credits. Usage is billed according to the services you use.

**1. Install.** Copy this into Codex:

```text
Please use skill-installer to install the sketch-to-life skill from
https://github.com/sellafeng123/sketch-to-life, directory skills/sketch-to-life.
Confirm the installed skill name and its actual location.
If a version is already installed, explain the situation before replacing anything.
```

**2. Check your environment.** After installation, send this in your next message:

```text
Check whether $sketch-to-life is available and follow its Codex setup instructions.
Verify image understanding, image editing, workspace access, and local Python execution.
Run doctor, then render the bundled breakfast scene to an MP4 in this workspace.
If Python dependencies are missing, prefer a workspace virtual environment
and follow the client's permission rules.
Use the bundled sample without generating new images. Show the actual MP4.
```

**3. Upload your photo and create a video.** Attach a photo, then send:

```text
Use $sketch-to-life to turn this photo into a video with the default effect:
thick, grainy, slightly uneven crayon lines drawn stroke by stroke;
small material details that match the photo; a brief hold after drawing;
then the complete real object appears in the very next frame, without a fade.
Keep the original aspect ratio and a fixed camera. Add no hands, pens, or text.
Save an actual MP4 in this workspace, check background seams and instant reveals,
and keep the editable scene and supporting assets.
```

For ZIP installation, troubleshooting, and revision prompts, see the [full beginner guide](docs/Beginner-Guide.en.md).

## Supported scope

The current release is **Codex v1.0.2**. Stella has approved results for two photos. The repository includes a sample scene and regression checks. Local verification has been performed on macOS; Windows has not been tested on an actual Windows machine. Backgrounds, outlines, material details, and occlusion still need checking for each new photo.

WorkBuddy and Doubao have not reached the same visual standard and are not officially supported by this release. This package has not been published to the Jimeng Skill marketplace. Other host references and historical verification records in the package are not compatibility guarantees.

Bundled Python scripts render the animation. Codex and its available tools handle photo understanding, background editing, and stroke planning. Running the scripts alone cannot prepare an arbitrary new photo. If image editing is unavailable, use a session with that capability or supply a suitable clean background.

## Usage and licensing

| Use | Allowed? |
| --- | --- |
| Download, study, and use the Skill for free | Yes |
| Fork, modify, and redistribute for free, retaining attribution, the repository link, and the license, and identifying modifications | Yes |
| Use videos generated from your own properly licensed materials commercially | Yes |
| Sell the Skill or include it in paid courses, memberships, software, or resource bundles | No |
| Use the Skill or a modified version to provide paid generation services, client video commissions, websites, or APIs | No |

**Restrictions on distributing the Skill do not automatically apply to the videos you generate.** You remain responsible for rights to photos, music, likenesses, and other materials. Bundled examples and reference assets are not your generated output. This is a source-available project under a custom license, not MIT or another license permitting commercial redistribution. The full Chinese [LICENSE](LICENSE) governs; this English section is a summary.

## About the author

<img src="examples/stella-avatar.png" alt="Stella's pixel-crayon avatar" width="160">

**裙裙 Stella**

👩‍💻 Exploring no-code AI | Learn in public<br>
🎀 Sharing | AI · Marketing · Productivity | Still exploring...<br>
🐱 One cat at home

- [Xiaohongshu](https://xhslink.cn/o/1LnfcX7MKlw)
- [Douyin](https://v.douyin.com/a2O7_QLF5Hw/)
- WeChat public account: **裙裙Stella**
- [GitHub](https://github.com/sellafeng123)

## For contributors

The skill entry point is [skills/sketch-to-life/SKILL.md](skills/sketch-to-life/SKILL.md). The repository name, skill directory, and skill identifier are all `sketch-to-life`; invoke it as `$sketch-to-life`.

Install `requirements-dev.txt` in a virtual environment, then run `python -m unittest discover -s tests -p 'test_*.py' -v`. Run `python scripts/build_release.py` to build the Codex and source archives in `artifacts/`; this script does not upload anything. Further [maintenance notes](docs/维护与验证.md) and technical skill references are currently in Chinese.
