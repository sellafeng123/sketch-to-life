# WorkBuddy 桌面版适配

目标是能执行本地文件任务的 WorkBuddy 桌面版，Windows/macOS 分别验证；不能据此宣称手机、云端或所有模型均兼容。

1. 以客户端提供的技能导入流程加载专用 ZIP，并在已安装技能中确认已启用。官方市场包还需要展示名称、双语描述、作者与版本等字段，构建脚本会为 WorkBuddy 包补充这些元数据。ZIP 可解析不代表实际任务已通过。
2. 使用能理解图片的模型和可读写的本轮工作空间；实际检查当前任务能否编辑已有图片。客户端具备图生图功能不意味着每个账号、模型或任务都能自动调用。优先使用当前可用的图片编辑工具，不强行调用某个猜测的 API 名称。
3. 背景编辑与代码渲染是两个步骤。图片编辑按 WorkBuddy 自己的工具约定执行；去掉原物件并重建背景后，将输出保存到工作区，并打开检查尺寸、构图和位置。
4. 用实际 Python 解释器运行 `scripts/doodle.py doctor`，按 runtime.md 准备 Pillow/FFmpeg。调用共用 `prepare`、`render`、`check`，不让视频模型重新生成整段动画。
5. 用 WorkBuddy 支持的产物文件展示方式交付真实 MP4。本包不调用内部接口，不读取应用凭证，也不要求安装 ChatCut、Screen Studio 或 Codex。

最小测试指令：

> 读取这个技能文件夹的 SKILL.md。先只运行环境检查和 assets/breakfast/scene.json 的本地渲染，不调用图像/视频生成、不安装额外软件。把实际输出 MP4 与检查结果给我。成功后再用一张新照片，验证看图、补背景、笔画规划、渲染和交付全链路。

本地回归与客户端完整任务的验证范围必须分别报告。官方依据：
- https://open.workbuddy.cn/docs/skill
- https://www.codebuddy.cn/docs/workbuddy/Results
