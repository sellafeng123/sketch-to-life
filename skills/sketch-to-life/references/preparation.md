# 从照片准备场景

Agent 在看图并准备好空背景之后，写 plan.json。所有路径相对该计划文件；坐标按方向规范化后的原图像素计算。宽高需是偶数。背景必须与原图对齐；同画幅但尺寸不同的背景可显式用 --resize-background 缩放，画幅不同会拒绝。

```json
{
  "original": "original.png",
  "background": "empty.png",
  "fps": 30,
  "intro": 0.5,
  "outro": 1.4,
  "objects": [{
    "name": "物件一",
    "region": {"polygon": [[100,100],[300,100],[300,350],[100,350]], "padding": 2, "feather": 0},
    "cleanup_region": {"polygon": [[90,90],[360,90],[380,390],[90,390]], "padding": 4, "feather": 12},
    "draw": 2.8,
    "hold": 0.35,
    "settle": 0.2,
    "strokes": [{"points": [[140,150],[190,130],[240,160]], "color": "#a56a42", "width": 4.8, "smooth": true}]
  }]
}
```

示例中的区域仅说明字段。实际 `region` 沿照片物件本体外轮廓规划，包含杯把、苹果梗、突出的配料等；`cleanup_region` 包含该物件的整个投影、接触阴影和可能残留的边沿，并完全包含 `region` 及其 padding。复杂轮廓可用 `mask`（与原图同尺寸的灰度 PNG）代替 polygon；两个字段使用相同格式。蒙版中的非零像素视作选中范围，脚本自行处理外侧过渡。

`padding` 先向外扩张，`feather` 仅在核心范围外过渡：核心全部替换为空背景，避免对着物体边沿做高斯模糊而混回原物体。过渡宽度随照片分辨率与色差调整，756px 宽的本次修复案例使用 16px；不是所有图片的固定参数。干净背景本身若仍有残影、构图错位或大范围色差，应先修图，扩大羽化不能代替合格素材。

多个 `cleanup_region` 可以因共享投影而重叠。组装时先合并清除透明度、只补一次背景，再按物件分配实物恢复范围：物件本体随自己出现，共享背景/阴影区域随涉及的最后一个物件恢复。最终恢复蒙版包含所有被修改过的像素，保证片尾逐像素恢复原图。默认拒绝本体相互重叠；遮挡复杂时优先成组，确有合理覆盖顺序并已检查后可给后面的对象设置 `allow_overlap: true`。仍需检查相邻物件出现后的投影是否合理。

旧计划只填 `region` 时仍可运行，返回 `legacyRegions` 提醒；无法据此证明已覆盖全部阴影。新照片应填写两个范围。旧场景可直接渲染，渲染器与已确认笔触不变。

prepare 额外输出 `cleanup-core.png`、`cleanup-alpha.png`、`body-N.png` 和 `clean-background.png`，场景含 preparation 校验信息。先看 `base.png` 全图，再放大检查杯沿/杯把/果梗/食物周边和原投影位置。对照原图与空背景确认物件和阴影都被清掉，同时稳定环境衔接自然。check 会检查核心没有混回原图、清除和恢复范围一致、其他物件不会恢复某个物件的独有本体；它不识别图像里的残影，也不能判断生成背景是否正确。

`ink` 和 `accents` 与渲染格式一致；相对图片路径会复制为场景内的稳定文件名。accent 的 start/duration 为当前对象内的秒数。首次材质出现前，结构线应已画完。

```bash
python scripts/doodle.py prepare /path/plan.json --output-dir /path/scene-v1
python scripts/doodle.py render /path/scene-v1/scene.json --output /path/result.mp4
python scripts/doodle.py check /path/scene-v1/scene.json --expected-photo /path/scene-v1/original.png
```

输出目录必须为空，修改时使用新版本目录。prepare 只负责蒙版合成、资源复制、格式校验及片尾检查，不包含对象识别、图像生成或自动描线模型。
