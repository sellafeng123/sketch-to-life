# Sketch to Life｜涂鸦变变变

[简体中文](README.md) | English

![Sketch to Life: crayon strokes, material details, instant reveals](examples/brand-header.png)

**Upload an everyday photo. Watch its objects being drawn, stroke by stroke, then pop into real life.**

I turned this process into a Codex Skill to share with you. It keeps the thick, grainy crayon strokes, slightly uneven hand-drawn feel, and little surprise of an instant reveal. You don't need to cut out objects or trace them yourself.

> **Currently available for Codex only.** Your session needs image understanding, image editing, and local code execution. The Skill does not include an account, model service, or generation credits.

[Get started](#three-steps-to-get-started) · [Installation video (Chinese)](https://xhslink.cn/o/1yNN1LXeOlZ) · [Full guide](docs/Beginner-Guide.en.md) · [Latest download](https://github.com/sellafeng123/sketch-to-life/releases/latest) · [Prompt examples](examples/prompts.en.md)

## See it in action

The previews loop on this page. Stella has approved both examples, which use the same default strokes and instant-reveal rules.

### Apple breakfast: draw the objects back into the photo

![Apple breakfast: progressive crayon drawing and instant reveals](examples/apple-doodle.gif)

**Watch for:** the layers of apple slices, slightly uneven grainy lines, and complete objects appearing instantly in their original positions.

[Download the full MP4](https://github.com/sellafeng123/sketch-to-life/raw/refs/heads/main/examples/apple-doodle.mp4)

### Bread breakfast: outlines, then a sprinkle of sugar

![Bread breakfast: grainy crayon, powdered sugar details, and instant reveals](examples/breakfast-doodle.gif)

**Watch for:** outlines and structure first, then small material gestures such as powdered sugar. More detail means more than adding lines. This scene is also bundled for checking your environment.

[Download the full MP4](https://github.com/sellafeng123/sketch-to-life/raw/refs/heads/main/examples/breakfast-doodle.mp4)

<details>
<summary>View the empty background → drawing → photo comparison</summary>

![Empty background, crayon drawing, and the real object](examples/preview.jpg)

</details>

GIFs are compressed, silent previews. Download the MP4 for the original video quality.

## What could you make?

| Your idea | Something to try |
| --- | --- |
| A short vlog intro | Draw objects into the photo one by one, then enter the real scene |
| Breakfast, coffee, or everyday favorites | Emphasize shapes with crayon strokes and set a rhythm with instant reveals |
| A favorite ornament | Start with one clearly outlined object against a simple background |

The two food photos above are the approved cases so far. Other subjects are suggestions to explore and need checking individually. For a first attempt, choose a still life with a simple background, clear subjects, and limited overlap.

## Three steps to get started

Need help installing? Start with my [installation video (Chinese)](https://xhslink.cn/o/1yNN1LXeOlZ).

**1. Install the Skill.** Open Codex, select a working folder for your videos, and send:

```text
Please use skill-installer to install the Skill from
https://github.com/sellafeng123/sketch-to-life, directory skills/sketch-to-life.
Confirm the installed skill name and actual location.
If a version is already installed, explain the situation before replacing anything.
```

**2. Upload a photo and make the video.** After installation, attach a photo in your next message and send:

```text
Use $sketch-to-life to turn this photo into a video.
Check the environment first, then use the default thick, grainy crayon strokes,
progressive drawing, and instant real-object reveals. Do not use a fade.
Keep the original aspect ratio and a fixed camera. Add no hands, pens, or text.
Save an MP4 in this workspace and keep the editable scene and supporting assets.
```

**3. Preview, adjust, and save.** Play the video and save the MP4 when you're happy. To revise it, stay in the same conversation and ask for thicker strokes or small material details that match the photo.

For ZIP installation, a first sample render, and troubleshooting, see the [full beginner guide](docs/Beginner-Guide.en.md).

## Workflow

**Upload photo → Analyze scene → Prepare assets → Draw stroke by stroke → Reveal real objects → Check and export**

1. **Read the photo and check the environment:** confirm orientation, aspect ratio, and available tools.
2. **Analyze the scene and plan the order:** identify objects, background, and overlaps; decide on grouping and sequence.
3. **Prepare assets:** create a clean background and plan strokes and material details that fit the objects.
4. **Animate the drawing:** draw outlines and necessary structure progressively, then add material gestures from the photo.
5. **Reveal instantly:** hold briefly after drawing, then show the complete object in the next frame.
6. **Check and deliver:** inspect seams, strokes, occlusion, and reveals; export an MP4 and editable scene assets.

You upload the photo and request revisions. Codex prepares the assets and runs the bundled renderer. Grouping, sequence, and timing adapt to each photo; every scene does not need the same object breakdown.

## Common revision prompts

| What to change | What to say |
| --- | --- |
| Thicker lines | Make the strokes thicker. Keep crayon grain and slight irregularity; avoid smooth solid lines. |
| Richer details | Add small material gestures from the photo, rather than extra outlines. |
| Reveal timing | Show the entire real object in the next frame, with no opacity fade. |
| Opening remnants or seams | Check the clean background, cleanup regions, and mask transitions; repair them before exporting again. |

See [copyable prompt examples](examples/prompts.en.md) for complete prompts with context.

## How to judge the result

- The opening has no remaining object edges or contact shadows, and the background blends naturally.
- Lines grow along their paths. Existing marks stay stable, with grain and gaps still visible in thick strokes.
- Small material details come from the photo. A scene without powdered sugar should not gain it.
- After a brief hold, complete real objects appear instantly, and the ending restores the original photo content.

Codex also uses a fuller [quality checklist (Chinese)](skills/sketch-to-life/references/qa-checklist.md) before delivery.

## Frequently asked questions

**Can't find `$sketch-to-life`?** Make sure the complete skill folder is installed, rather than only downloading a ZIP or copying `SKILL.md`. Try in your next message; if it is still unavailable, open a new conversation. See the [installation guide](docs/Beginner-Guide.en.md).

**No image-editing tool?** Use a Codex session with that capability, or supply a prepared clean background. Local scripts alone cannot understand and prepare an arbitrary new photo.

**Does it work on other platforms?** Only the Codex version is officially available. WorkBuddy and Doubao experiments did not reach the same visual standard. This is not a Jimeng marketplace package.

**Has Windows been tested?** Not on an actual Windows machine. Local verification has been performed on macOS. Let Codex check your environment and render the bundled sample before starting.

**Does downloading the Skill include free generation?** No model service or credits are bundled. Available tools and usage costs depend on your account and the services you use.

See the [beginner guide](docs/Beginner-Guide.en.md) for more installation, dependency, and revision help.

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

## Usage and licensing

| Use | Allowed? |
| --- | --- |
| Download, study, and use the Skill for free | Yes |
| Fork, modify, and redistribute for free, retaining attribution, the repository link, the license, and modification notes | Yes |
| Use videos generated from your own properly licensed materials commercially | Yes |
| Sell the Skill or include it in paid courses, memberships, software, or resource bundles | No |
| Use the Skill or a modified version for paid generation, client video commissions, paid websites, or APIs | No |

Permission to use generated videos commercially does not grant rights to third-party photos, music, or likenesses. Bundled examples and reference assets are not your generated output. This project uses a custom license. The full Chinese [LICENSE](LICENSE) governs; this English section is a summary.

## For contributors

The current version is **1.0.3**. The entry point is [skills/sketch-to-life/SKILL.md](skills/sketch-to-life/SKILL.md), invoked as `$sketch-to-life`. The package includes the current visual standard, asset format, quality checks, and a sample scene.

Install `requirements-dev.txt` in a virtual environment, then run `python -m unittest discover -s tests -p 'test_*.py' -v`. Run `python scripts/build_release.py` to rebuild installation and source archives in `artifacts/`; this does not upload anything. See [maintenance and verification notes (Chinese)](docs/维护与验证.md) for scope, packaging, and historical records.
