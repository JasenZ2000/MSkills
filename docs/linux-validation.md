# Linux Integration Validation — Phase 2B

## 基准与环境

- Git 基准：`v0.1.0-alpha.1`，commit `301d314a2a14cac1db4fcc6d28a829a162ea6ebc`，是混合 Phase 1A/1B/2A 状态的真实根提交。
- Linux source archive：SHA-256 `40bbb3146c923a3cb24dec83b13dbbfafcb06b7d6c9cccce35ec8aa9cd74210f`，传输前后匹配。快照不含 references、客户数据、凭证和 Windows venv。
- Ubuntu 20.04.5 LTS，Linux 5.15，x86_64，72 logical CPUs，Intel Xeon Gold 6354。专用测试目录权限 `0700`，当时可用磁盘约 927 GB。
- 系统 Python 3.8.10；测试 Runtime Python 3.9.18（服务器既有 Python，不改 Conda）。媒体 Runtime：`algorithm-tools==0.1.0`、OpenCV 4.14.0、NumPy 2.0.2；`pytest==8.4.2`。ffmpeg/ffprobe 4.2.7；支持 libx264、MJPEG。
- 默认 Node 10.19.0 无法解析 Codex 0.161.0（RC 1）；使用已有 Node 24.21.0 时 `codex --version`、`codex exec --help` RC 0。

不在仓库记录服务器用户名、主机名/别名、私有绝对路径或凭证。脱敏日志、合成 fixture 和结果保留在服务器专用测试区；日志路径 `<isolated test directory>/logs/`。

## 验收矩阵

| 验收项 | 状态 | 实测结果 |
|---|---|---|
| SSH/Linux 调查、隔离目录权限 | PASS | 只操作专用隔离测试目录；未访问对象存储 API、生产数据或其他服务器。 |
| 锁定版本快照 | PASS | Commit 与 archive SHA-256 已记录且一致。 |
| package / core CLI | PASS | Python 3.9.18 隔离 venv 中安装 `algorithm-tools==0.1.0`；`algokit --help`、`version --json`、`doctor --json`、`video --help` RC 0；`pip check` RC 0。checkout cwd 的 doctor 显示 `algbank-doctor` 在 project scope；outputs cwd 则为 `found_on_disk=false`。 |
| `install_runtime.py --video` | PASS（重试） | 首次命令 120 秒限时 RC 124；之后用全新 venv 重跑，RC 0、16 秒，安装器完整安装项目和 OpenCV extra。未覆盖首个 venv。 |
| Runtime 手工补装视频依赖（媒体矩阵环境） | PASS | 工具矩阵另一个独立 venv 安装 OpenCV wheel 62 MB + NumPy，RC 0，123 秒；`cv2` import、`pip check` 均 RC 0。 |
| pytest（无 OpenCV 首轮） | PARTIAL | 8 passed、1 skipped；视频测试模块因 `cv2` 未安装而跳过。 |
| pytest（OpenCV 安装后） | PASS | 手工补装的矩阵 venv：17 passed；`install_runtime.py` 新建 venv 安装 pytest test-only extra 后亦 17 passed；均 RC 0、无 skip。 |
| Skill 静态验证 / compileall | PASS | 2 Skills + 模板通过项目静态 validator；`compileall` RC 0。 |
| `uv lock --check`（Linux） | BLOCKED | Linux 无 `uv`。Windows 使用 uv 0.11.3 执行 `uv lock --check --offline` RC 0。 |
| Linux 合成视频 Tool Matrix | PASS | AVI/MJPEG、MP4/H.264、scan、time/frame、file/pixel dedup、preprocess+dedup、损坏/缺失/非法/冲突/路径特殊字符、输入 hash 与 manifest 对账均实测。媒体矩阵 JSONL 共 57 行（56 条执行/断言事件 + summary），summary PASS、断言失败 0。 |
| Linux Codex model smoke | PASS | 既有交互式配置下，`codex exec --skip-git-repo-check --json --sandbox workspace-write` 返回预期，9 行事件含 `turn.completed`。未登录、未改配置；`login status` RC 1 不作 Provider 不可用判断。 |
| Linux Codex Skill Eval | PARTIAL | scan、time、frame、抽帧+pixel dedup 共 4 个真实案例通过；错误和负向案例未测。真实事件留在服务器隔离测试区。 |
| Linux negative Agent Eval | NOT TESTED | 最后一次批量负例调用 RC 1，events JSONL 0 字节、无可验证 Codex turn/工具事件，stderr 未显示认证错误。所有案例均保持 NOT TESTED；未重试认证。 |
| Unicode 修复快照全量 pytest | PASS | Commit `72bf0be552b755b48bda496c53abc9b966b567d3`，Linux Python 隔离环境全量 24 passed（2.25 秒），包括 Unicode/special-path 视频写入及安装器测试。测试通过将 snapshot `src` 加入 `PYTHONPATH`，避免误导入已安装旧包。 |
| Linux 用户级 installer/manifest/launcher | PASS | `72bf0be` 隔离 HOME 安装两个 Skills；manifest 断言通过；launcher shebang 为 LF、可执行；未激活 venv、未设置 `ALGBANK_CLI`，直接执行 `~/.local/bin/algbank version --json` 返回 tool 0.1.0 / contract 1。 |
| Linux Codex 用户级 Skill discovery | NOT TESTED | 最新隔离 HOME doctor 命令在产生事件前 RC 127；最近负例 batch RC 1 且无事件。之前 doctor/invalid-path 调用因 algokit/launcher 定位失败，不算 Skill/业务 Eval 通过。 |
| VFR / 原始 H.264 / 生产数据 / 共享安装 | NOT TESTED | 本轮未执行。 |

安装器重试成功耗时 16 秒；日志、版本、CLI JSON 和完整 pytest 结果在 `test-results/phase2b-linux/runtime-installer*.log`。媒体矩阵 JSONL、Codex 授权状态日志也保留在该目录及服务器原始日志目录。媒体 fixture 和输出不删除，供维护者复核。首次媒体脚本错误假定 scan JSON 有 `status` 字段而中止；按真实 schema 修正测试脚本后重新运行，最终 56 events 全部断言通过。该次脚本错误不算产品缺陷或通过证据。

## Linux 视频矩阵细节

Python 3.9.18 / OpenCV 4.14.0 / NumPy 2.0.2 下，ffmpeg 分别生成 10 帧、5 fps、2 秒的 AVI/MJPEG 和 MP4/H.264；`scan` 识别两个视频。两格式各执行 time 和 frame interval 抽帧，每次 5 帧、0 error，4 份 manifest 与 JPEG 逐项一致。

File dedup 测试 4 张图，3 kept / 1 duplicate；pixel dedup 4 张图，2 kept / 2 duplicates（含不同图像编码但解码像素相同）；preprocess+pixel dedup 抽取 5 帧，输出与 dedup manifests 均可对账。损坏 AVI 返回 RC 1、结构化 failed 和 manifest（预期输入失败）；缺失路径 RC 2；`interval=0` RC 2 且未创建输出；已存在输出目录 RC 2，sentinel 未变。输入/输出路径含中文、空格、`&`、方括号的 scan/extract 通过。7 个输入文件执行前后 SHA-256 全一致。

## Linux Codex 发现及 Phase 1C 建议

在 snapshot checkout cwd，doctor 的只读扫描显示 `algbank-doctor` 位于 project scope；切换至测试 outputs cwd 后，doctor 显示 `found_on_disk=false`。这是两个工作目录下的磁盘可见性结果，不是 Agent 激活证据。真实 Codex 运行未取得 transcript。Skill 应使用独立于 Runtime 的发现/安装机制；Runtime 则由明确的绝对路径或本次 shell PATH 定位。

OpenAI Codex 技能文档描述仓库 `.agents/skills`、用户 `$HOME/.agents/skills`、管理员 `/etc/codex/skills`；仓库技能依工作目录向上扫描，支持符号链接。参见 [Build Skills](https://developers.openai.com/codex/skills)。Phase 1C 应在一次性 HOME 与目标 CLI 版本中实际分别验证项目/用户/管理员 scope 的 Skill 加载和工具调用；管理员位置须单独授权。不要把仓库 checkout 放入用户目录后误判跨项目可见，也不要修改维护者现有用户配置。只读共享 Runtime、每用户输出、版本固定、更新/回滚、跨账户权限还未证明。

建议 Runtime 的 CLI 定位采用 `ALGBANK_CLI` 绝对路径或单次命令环境 PATH 前置某个不可变版本 Runtime；不改全局 PATH。只读共享 Runtime 可作为候选部署，不应标记可用，除非通过两个账户的权限、执行、日志隔离、回滚演练。

## 后续项

1. 安装器现已在全新隔离 venv 端到端 PASS（缓存命中，16 秒）；网络首次下载慢于 120 秒的限制应作为环境注意事项记录。
2. 模型 smoke 与四个正向 Skill Eval 已通过；错误及负向 Agent Eval 尚待完成。不得依据 `login status` 推断 Provider 不可用。
3. Windows Unicode 输出修复已实现；Windows 与 Linux 修复快照全量 pytest 均 24 passed，Linux 命令使用 commit `72bf0be` 并将 snapshot source 加入 `PYTHONPATH`，见 `video-compatibility.md`。
