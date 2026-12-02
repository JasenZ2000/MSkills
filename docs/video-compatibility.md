# Video Compatibility — Phase 2B

基准：`v0.1.0-alpha.1` / `301d314a2a14cac1db4fcc6d28a829a162ea6ebc`。仅使用 CPU 合成数据，不等于生产媒体全面认证。

## Windows 独立复核

Python 3.12.11 x86-64，OpenCV headless 4.14.0.94（`cv2.__version__=4.14.0`），NumPy 2.5.5，pytest 8.4.2。新 temp venv 执行 `uv sync --locked --extra video --extra test --no-editable`（RC 0），`python -m pytest -q --basetemp <fresh-temp>`（RC 0，17 passed，无 skip），`uv lock --check --offline` RC 0。

| 测项 | 状态 | 结果 |
|---|---|---|
| AVI/MJPEG 基础测试 | PASS | 扫描、两种采样、精确去重、manifest、损坏视频、非法参数、冲突、输入输出重叠。 |
| 中文/空格/`& []` 输入，ASCII 输出 | PASS | scan/extract RC 0；8 帧按 frame interval 2 输出 4 帧；输入 SHA-256 不变。 |
| ASCII 输入和含空格/`& []` 的 ASCII 输出路径 | PASS | extract RC 0，写出 4 帧。 |
| 中文输出目录 `输出 目录 & []` | FAIL | extract RC 1，0 帧、4 个 `image_write_failed`，失败 manifest 写出，源 hash 不变。 |

**缺陷修复：**根因是 Windows OpenCV `imwrite(path, frame)` 对 Unicode 目标路径写入失败。改为 `cv2.imencode` 编码后通过 `Path.open("xb")` 写入（Python Path 文件接口），异常仍记录为 `image_write_failed`；不改变拒绝覆盖和 manifest 协议。新增中文/特殊字符输入输出及编码失败测试。Windows 全套 pytest：24 passed（含写入失败、中文/特殊字符路径及安装器测试）；Linux 子 Agent 在 commit `72bf0be552b755b48bda496c53abc9b966b567d3` 上全量 pytest 24 passed（含 Unicode 输出回归）。Dedup 中文路径读回尚未单独覆盖。

## Linux 实测

Linux Ubuntu 20.04.5 / x86_64 / Python 3.9.18，隔离 runtime OpenCV 4.14.0 / NumPy 2.0.2。首次 `install_runtime.py --video` 被 120 秒外部时限终止（RC 124）；缓存就绪后在全新隔离 venv 重跑安装器 RC 0、16 秒。媒体矩阵使用另一隔离 venv，手动依赖补装后运行；两环境完整 pytest 均 17 passed。

| 测项 | 状态 | 结果 |
|---|---|---|
| AVI/MJPEG 与 MP4/H.264 scan | PASS | 合成样本均 10 帧、5 fps、2 秒，识别成功。 |
| time/frame 抽帧及 manifest | PASS | 两种格式各执行两种模式；4 份 manifest 每份 5 帧、0 error，产物引用逐项存在。 |
| file/pixel dedup 和组合 pipeline | PASS | File 3 keep/1 duplicate；pixel 2 keep/2 duplicate；pipeline 抽帧 5，清单一致。 |
| 损坏视频、缺路径、interval=0、输出冲突 | PASS | 损坏输入结构化 failed + manifest；缺路径、非法参数、冲突用预期非零码拒绝；冲突 sentinel 保留。 |
| 中文、空格、`&`、方括号路径 | PASS | Linux 上 scan/extract 输入输出路径均正常。 |
| 源数据只读与产物审计 | PASS | 7 个输入 SHA-256 前后相同；全部 manifest 与真实输出一致；最终 56 执行/断言 events + summary / 0 assertion failures。 |
| VFR 与原始 H.264 elementary stream | NOT TESTED | 本轮未构造或执行。 |

详细环境和 Linux 状态见 `linux-validation.md`；脱敏媒体逐项 RC、JSON 和 hash 断言保存在 `test-results/phase2b-linux/media-matrix.jsonl`，服务器隔离测试目录仍保留原始日志和产物。

## 时间戳语义

当前契约使用 `frame_index / reported_fps`，不是容器逐帧 PTS。VFR 时间准确度需与 `ffprobe` 帧时间轴对照；可解码并不等于按真实秒点抽样。本阶段未引入新后端、转码或近似去重。
