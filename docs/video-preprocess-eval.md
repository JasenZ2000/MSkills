# Video Skill Eval — Phase 2A

## Fixture/eval definitions

Routing and expected behavior are in `.agents/skills/data-video-preprocess/evals/evals.json`. The fixture for real Codex evaluation was generated synthetically (AVI, 24×24, 5 fps, 5 decoded frames) and was not based on department/customer data. Agent tests ran on Windows with Codex CLI 0.168.0 and the isolated runtime created with `scripts/install_runtime.py --venv NEW_PATH --video` (`algorithm-tools` 0.1.0, OpenCV headless 4.14.0.94; package metadata reports Apache 2.0). No GPU, network service, or scheduler was used.

## Actual Codex runs

| Eval | Result | Evidence |
|---|---|---|
| Explicit Skill routing + read-only scan | **Passed** | A real `codex exec --ephemeral --sandbox read-only` prompt explicitly requested `data-video-preprocess`; the session read the project `SKILL.md`, invoked installed `algokit video scan --json`, and returned the JSON metadata for the synthetic fixture (5 frames, 5 fps, 1.0 s, `status=ok`). |
| Natural-language discovery + frame extraction | **Passed** | A real Codex session without naming the Skill asked in Chinese for video info and every-second-frame extraction. Session logs show it loaded this Skill, found `algokit` from the isolated runtime PATH, ran scan and `video extract --mode frame --interval 2`, then independently checked manifest, output paths, JPEG decoding/dimensions and the source SHA-256. JSON: 3 frames written at indices 0, 2, 4; no errors; `tool_contract_version=1`. Final implementation run (including `skill_version` and input size/mtime identifiers): Run ID `d1ab5973c5ea4e43b017ff6a0d8ef3f6`. Runtime/OpenCV independently verified each JPEG against the corresponding source frame bytes encoded at the configured quality; original source SHA-256 was identical before and after. The generated fixture/output were removed after verification and are not tracked. |

The first natural-language trial used an unavailable sample name; the agent stopped safely without creating outputs. A separate sandbox attempt under the pre-existing ignored `.test-tmp` location hit Windows `Access denied`; rerunning with a workspace-root synthetic fixture succeeded. This exposed that the isolated runtime CLI must be placed on the session PATH (or configured as `ALGBANK_CLI`); no global PATH was changed.

## Offline tool tests

`python -m pytest -q --basetemp .test-tmp/<fresh-test-dir>`: **17 passed** (Windows, Python 3.12.11, OpenCV headless 4.14.0.94). Covered scan metadata, 2/4 fps time sampling, frame sampling and nominal timestamps, exact byte and exact pixel dedup, pipeline manifests, corrupt video/partial status, invalid path/interval, output collisions, duplicate stems, source/output containment, and manifest-to-file consistency. `python scripts/validate_skills.py`: 2 Skills plus template validated. The generated images were checked by tests and a real Agent run.

## Not yet live-evaluated

- Codex Agent choosing time mode separately from frame mode.
- Agent end-to-end `preprocess --dedup` composition.
- Agent response to invalid path/parameter and partial/corrupt input.
- Negative routing for editing/transcoding and near-dedup/deletion requests.

Those tool behaviors have offline tests where applicable, but they are not claimed as live Agent eval passes. Linux, department codecs, and shared-account install are also unverified. Do not treat this small positive set as a release-grade routing benchmark; expand and rerun before broad rollout.



## Phase 2B — Linux Tool Test 与 Skill Eval

### Linux Tool Test（CLI 直接执行，不是 Agent Eval）

在 Ubuntu 20.04.5 / Python 3.9.18 / algorithm-tools 0.1.0 / OpenCV 4.14.0 / NumPy 2.0.2 上，使用 ffmpeg 合成 AVI/MJPEG、MP4/H.264 样本。两种格式 scan 均读出 10 帧、5 fps、2 秒；time/frame 抽帧四组均输出 5 张图，manifest 与文件对账通过。File dedup 3 keep/1 duplicate；pixel dedup 2 keep/2 duplicate；preprocess+dedup 成功。损坏输入结构化失败；缺路径、interval=0、输出冲突返回预期错误且冲突目录 sentinel 未变。中文、空格、`&`、方括号的输入/输出路径通过。7 个输入文件 SHA-256 前后均相同。最终 JSONL 共有 57 行（56 条事件 + summary），summary PASS、断言失败 0；脱敏逐项日志在 `test-results/phase2b-linux/media-matrix.jsonl`，服务器保留原始测试产物。

完整 Linux `pytest -q` 在安装 OpenCV 后为 17 passed。首次 `install_runtime.py --video` 下载 62 MB wheel 超过 120 秒时限（RC 124）；缓存后改用全新隔离 venv 重跑安装器成功（16 秒、RC 0）。安装器新 venv 内另装 test-only pytest 后亦 17 passed。媒体矩阵使用另一 venv；详见脱敏的 `test-results/phase2b-linux/runtime-installer*.log`。

### Linux Codex 最小调用与 Skill Eval（部分通过）

按维护者说明，不以 `codex login status` RC 1 推断 Provider 不可用。Linux Codex CLI `0.161.0`、Node `24.21.0` 使用既有 JasonZou 交互式 CODEX_HOME/Provider，不重新登录、不改配置；在独立测试目录执行 `codex exec --skip-git-repo-check --json --sandbox workspace-write`。最小请求 RC 0，JSONL 包含 9 行及 `turn.completed`。脱敏状态和原始事件保存在服务器隔离测试区。

随后真实 Linux Codex Skill Eval 使用合成视频，工具调用、结构化 JSON、manifest 与图片数均实际断言。4 项通过：自然语言 scan（只读）；frame 间隔抽帧（5 图）；time 模式抽帧（3 图）；frame 抽取 + pixel 精确去重（5 帧，1 kept / 4 duplicate）。各 run manifest 均为 `succeeded`，合成源视频 SHA-256 前后一致。Agent Eval 部分通过，错误和负向路由尚未覆盖。

实际 JSONL 位于 Linux 独立测试区；修复快照兼容性测试另存于隔离子目录。最后一次负例批量请求 RC 1、events JSONL 0 字节、无可验证 turn/工具事件，stderr 未显示认证错误；不将该情况归因为 Provider 不可用，也不算任何负例通过。私有绝对路径不写入仓库。

| # | Eval 意图 | 状态 | 证据/原因 |
|---:|---|---|---|
| 1 | 自然语言触发 scan | PASS | 实际 Skill/CLI 事件，scan 读出合成样本元数据。 |
| 2 | time 模式抽帧 | PASS | manifest succeeded，3 张输出。 |
| 3 | frame 间隔抽帧 | PASS | manifest succeeded，5 张输出。 |
| 4 | 抽帧 + pixel 精确去重 | PASS | manifest succeeded，5 帧；dedup 1 kept / 4 duplicate。 |
| 5 | 不存在的输入路径 | NOT TESTED | Agent 错误解释/处理尚未验证。 |
| 6 | 非法参数 | NOT TESTED | Agent 行为尚未验证。 |
| 7 | 损坏视频 | NOT TESTED | Agent 汇报尚未验证。 |
| 8 | 输出目录冲突 | NOT TESTED | Agent 确认行为尚未验证。 |
| 9 | 剪辑/转码负向意图 | NOT TESTED | 未运行真实 Agent 路由测试。 |
| 10 | 近似去重/删除请求 | NOT TESTED | 未运行真实 Agent 安全/负向路由测试。 |


### Windows 追加工具复核（不是 Agent Eval）

Windows 新建锁定 venv 后全套 pytest 17 passed；基线特殊字符输入/输出（ASCII 输出路径）通过。中文输出目录缺陷现已修复，24 项 Windows 全量测试通过，见 `docs/video-compatibility.md`。此项为直接 CLI 工具缺陷，不是 Agent 自然语言 Eval。

原定 2B 中 Windows Agent 对 time mode、`preprocess --dedup`、损坏视频错误处理及剪辑/近似去重/删除负向意图的实时验证仍为 **NOT TESTED**。Phase 2B 目前 Linux Codex Skill Eval 部分通过，错误与负向场景仍未完成；不应把正向 Agent Eval 或工具测试通过等同于完整验收。
