# 通用运行环境

运行代码需要 Python 3.9+、Pillow 和 FFmpeg。FFmpeg 查找顺序是显式 `--ffmpeg`、环境变量 `FFMPEG_BINARY`、系统 PATH、`imageio-ffmpeg` Python 包自带的对应系统可执行文件。无需安装某个剪辑软件；不使用作者电脑路径。

`python scripts/doodle.py doctor` 是只读检查。若失败，使用当前工作区自己的虚拟环境，按宿主权限规则安装，避免修改全局 Python、shell 配置或别的项目：

macOS / Linux：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r /path/to/skill/requirements.txt
.venv/bin/python /path/to/skill/scripts/doodle.py doctor
```

Windows PowerShell：

```powershell
py -3 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r C:\path\to\skill\requirements.txt
& .\.venv\Scripts\python.exe C:\path\to\skill\scripts\doodle.py doctor
```

上述是两种环境的命令示例，不要把占位路径原样执行；优先使用宿主已经准备好的合适解释器。有可用 FFmpeg 时不必安装 imageio-ffmpeg，运行时用 `--ffmpeg` 指向可执行文件，不能传带参数的 shell 命令。安装依赖需网络，渲染脚本本身只处理本地文件。

推荐 H.264；脚本会实际测试编码器是否可用。缺少 H.264 时可能退回 MPEG-4，必须读取输出报告，兼容性敏感的分享场景应准备可用 H.264 编码器后重导。颜色、笔画和时间均不依赖操作系统路径。

背景编辑由宿主提供。无需额外 API key 只是可用宿主工具下的情况，不代表生成免费或无限额。缺图像编辑工具时保留“待补背景”状态；可使用用户已提供或之前任务生成的合格底图，不能声称只运行脚本就完成任意照片的自动识别和去物件。
