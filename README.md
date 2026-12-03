# Sketch to Life｜涂鸦变变变

简体中文 | [English](README.en.md)

**上传一张照片，让物件被一笔笔画出来，再一下变成实物。**

给日常照片加一点小魔法：早餐、咖啡、杯子、摆件和喜欢的小物，都可以成为创作灵感。适合用作 Vlog 片头、好物展示与日常记录，无需绘画基础。

由裙裙 Stella 制作的 Codex Skill。默认使用加粗、有颗粒和轻微歪斜的蜡笔笔触，补上照片里本来就有的材质细节，最后让实物瞬间出现。固定镜头，保留照片画幅，不添加手、画笔或文字。

[新手按步骤使用](docs/新手教程.md) · [下载 Codex 安装包](https://github.com/sellafeng123/sketch-to-life/releases/latest) · [使用授权](LICENSE)

## 效果展示

预览会在本页自动循环，直接看完整个“逐笔画出 → 实物瞬现”的过程。

### 苹果早餐

![苹果早餐：逐笔画出蜡笔涂鸦，再瞬间变成实物](examples/apple-doodle.gif)

[下载完整 MP4](https://github.com/sellafeng123/sketch-to-life/raw/refs/heads/main/examples/apple-doodle.mp4)

### 面包早餐

![面包早餐：粗颗粒蜡笔、撒糖霜细节与逐个实物瞬现](examples/breakfast-doodle.gif)

[下载完整 MP4](https://github.com/sellafeng123/sketch-to-life/raw/refs/heads/main/examples/breakfast-doodle.mp4)

<details>
<summary>查看「空背景 → 涂鸦 → 实物」三阶段对照图</summary>

![逐笔涂鸦与实物瞬现效果对照](examples/preview.jpg)

</details>

两组案例使用同一套已确认的默认笔触与瞬现规则；面包早餐也是安装包自带的环境检查示例。GIF 为方便观看而压缩的无声预览，原画质请下载 MP4。

## 新手从这里开始

你需要已登录的 Codex，以及能看图、编辑图片、读写工作区和运行本地代码的会话。Skill 不附带模型、账号或生成额度；具体用量按你使用的服务计算。

**第一步：安装。** 在 Codex 中复制发送：

```text
请使用 skill-installer，从 https://github.com/sellafeng123/sketch-to-life
的 skills/sketch-to-life 目录安装“涂鸦变变变”。
安装后确认技能名称和实际路径；如果已有同名版本，先说明情况，不要直接覆盖。
```

**第二步：检查。** 安装完成后，下一轮消息复制发送：

```text
请检查 $sketch-to-life 是否可用，并按照它的 Codex 说明检查环境。
检查当前会话是否具备看图、图片编辑、工作区读写和 Python 本地执行能力。
运行 doctor，再把包内早餐示例渲染成 MP4，保存到当前工作区。
缺少 Python 依赖时优先使用当前工作区的虚拟环境，按客户端权限规则处理。
这一步只验证随包示例，不重新生成图片。请展示实际生成的 MP4。
```

**第三步：上传照片并制作。** 将自己的照片添加到对话，再发送：

```text
用 $sketch-to-life 把这张照片做成“涂鸦变变变”视频，沿用默认效果：
加粗、有蜡笔颗粒、略微歪斜的线条，一笔笔真实画出来；
补上符合照片的材质小细节；画完稍停，实物下一帧完整出现，不要渐显。
保持原图画幅和固定镜头，不加手、画笔或文字。
请输出 MP4 到当前工作区，检查背景衔接和瞬现效果，并保留可修改的场景素材。
```

不会安装、找不到 Skill 或没有生成视频？查看[完整新手教程与常见问题](docs/新手教程.md)。

## 这个版本的范围

当前正式分享 **Codex 版 1.0.2**。Stella 已验收两张照片的效果；代码提供随包示例及回归检查。macOS 已有本地验证，Windows 尚未实机验证。不同照片仍需要逐张检查背景、轮廓、材质和遮挡。

WorkBuddy、豆包版本尚未达到相同视觉标准，不作为本次正式支持的平台；也未上传即梦 Skill 市场。包内保留的其他宿主技术参考和历史验证记录不代表兼容承诺。

动画由随包 Python 脚本渲染；理解照片、补背景和规划笔画由 Codex 及它实际可用的工具完成。仅运行脚本不能自动完成任意新照片的素材准备。缺少图像编辑能力时，需切换到具备能力的会话，或提供已准备好的干净底图。

## 你可以怎样使用

| 行为 | 是否允许 |
| --- | --- |
| 免费下载、学习、使用 Skill | 可以 |
| Fork、修改，保留署名与许可证后免费分享 | 可以 |
| 用自己的照片生成视频，并将视频用于商业用途 | 可以 |
| 售卖 Skill、付费打包、放进付费课程或会员资源中提供 | 不可以 |
| 用该 Skill 或修改版提供收费生成服务、收费代做视频、付费网站或 API | 不可以 |

**Skill 的限制不自动附加到你生成的视频上。** 商用视频的图片、音乐、肖像等素材仍需由使用者取得必要权利。仓库示例及参考素材不属于“你自己生成的视频”。完整条款以 [LICENSE](LICENSE) 为准。本项目采用自定义授权，不是 MIT 等允许商业分发的开源许可证。

## 关于作者

<img src="examples/stella-avatar.png" alt="裙裙 Stella 头像" width="160">

**裙裙 Stella**

👩‍💻 0代码研究AI玩法中 | Learn in public  
🎀 Share | AI·MKT·效率 | 更多探索中...  
🐱 有1只咪

- [小红书](https://xhslink.cn/o/1LnfcX7MKlw)
- [抖音](https://v.douyin.com/a2O7_QLF5Hw/)
- 公众号：**裙裙Stella**
- [GitHub](https://github.com/sellafeng123)

## 给想修改源码的人

技能入口在 [skills/sketch-to-life/SKILL.md](skills/sketch-to-life/SKILL.md)。技能文件夹、安装目录和技能标识均为 `sketch-to-life`，在对话中使用 `$sketch-to-life` 调用。

在独立虚拟环境安装 `requirements-dev.txt`，运行 `python -m unittest discover -s tests -p 'test_*.py' -v`。运行 `python scripts/build_release.py` 可在 `artifacts/` 重建 Codex 安装包与源码包，不会上传。更多说明见[维护与验证](docs/维护与验证.md)。
