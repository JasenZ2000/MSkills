# Video Skill Eval — Phase 2A

## Fixture/eval definitions

Routing and expected behavior are in `.agents/skills/data-video-preprocess/evals.json`. The fixture for real Codex evaluation was generated synthetically (AVI, 24×24, 5 fps, 5 decoded frames) and was not based on department/customer data. Agent tests ran on Windows with Codex CLI 0.168.0 and the isolated runtime created with `scripts/install_runtime.py --venv NEW_PATH --video` (`algorithm-tools` 0.1.0, OpenCV headless 4.14.0.94; package metadata reports Apache 2.0). No GPU, network service, or scheduler was used.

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

### Linux Skill Eval — BLOCKED

Linux Codex CLI `0.161.0` 配合 Node `24.21.0` 可运行版本及 exec help。此前观察到默认 `CODEX_HOME` 下 `codex login status` RC 1；这不能判定自定义 API Provider 不可用。隔离 HOME exec 曾超时且 JSONL 为空，不计为 Eval 证据。维护者已确认在 JasonZou 账户手动交互式 Codex 可用；后续应在隔离测试目录使用现有配置及 `--skip-git-repo-check --json` 进行真实最小调用，不重新登录或改配置。`doctor --json` 在 snapshot checkout cwd 报告 project-scope Skill；在 outputs cwd 报 `found_on_disk=false`。这只证明诊断器按目录发现文件，不等于 Codex 实际加载 Skill，仍不能替代 Agent transcript。

因此以下 Linux Agent Eval 在本报告快照时尚未执行，状态只是待重试（不是根据 login status 判定 Provider 不可用）。不能宣称 Linux Codex 已加载 Skill，直到有真实 JSON event/transcript 和产物证据。Codex 授权状态的脱敏日志在 `test-results/phase2b-linux/codex-auth-status.jsonl`。
Linux Codex Eval 逐项矩阵（这些是 Agent 自主调用/加载验收，不与上面的直接 CLI Tool Test 混计）：

| # | Eval 意图 | 状态 | 证据/原因 |
|---:|---|---|---|
| 1 | 自然语言触发扫描 | NOT TESTED | 等待既有 Provider 配置下的最小模型调用验证。 |
| 2 | time 模式抽帧 | NOT TESTED | 等待模型调用验证。 |
| 3 | frame 间隔抽帧 | NOT TESTED | 等待模型调用验证。 |
| 4 | 抽帧 + 精确去重组合 | NOT TESTED | CLI pipeline Tool Test 通过；Agent 行为待测。 |
| 5 | 不存在的输入路径 | NOT TESTED | CLI 错误 Tool Test 通过；Agent 错误解释/处理未测。 |
| 6 | 非法参数 | NOT TESTED | CLI `interval=0` Tool Test 通过；Agent 行为未测。 |
| 7 | 损坏视频 | NOT TESTED | CLI structured failure Tool Test 通过；Agent 汇报未测。 |
| 8 | 输出目录冲突 | NOT TESTED | CLI 不覆盖 Tool Test 通过；Agent 确认行为未测。 |
| 9 | 剪辑/转码负向意图 | NOT TESTED | 未运行真实 Agent 路由测试。 |
| 10 | 近似去重/删除请求 | NOT TESTED | 未运行真实 Agent 路由测试。 |


### Windows 追加工具复核（不是 Agent Eval）

Windows 新建锁定 venv 后全套 pytest 17 passed；特殊字符输入/输出（ASCII 输出路径）通过。中文输出目录导致 0 帧、`image_write_failed`，见 `docs/video-compatibility.md`，须修复并补回归后再广泛发布。此项为直接 CLI 工具缺陷，不是 Agent 自然语言 Eval。

原定 2B 中 Windows Agent 对 time mode、`preprocess --dedup`、损坏视频错误处理及剪辑/近似去重/删除负向意图的实时验证仍为 **NOT TESTED**。Phase 2B 目前完成了 Linux Tool Test 和 Windows 工具复核，但 Linux Codex Skill Eval 未完成；不应把工具测试成功等同于 Agent Eval 通过。
