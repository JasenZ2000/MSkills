# Roadmap

阶段按风险和真实反馈推进。Phase 1A/1B/2A 已形成首个 alpha 基线。下列 Phase 2B 与 Phase 1C.1/1C.2 验收结论均为历史状态，未因 Track B 开始而变更：Linux 合成媒体 Tool Matrix、4 项 Linux 正向 Skill Eval 和用户级安装/launcher 既有结果按各文档记录；Linux 负向 Eval 与 Linux 用户级 Codex Skill discovery 仍未验证；Runtime 版本绑定和安装更新/回滚/卸载未实现。Windows Unicode 缺陷已修复；历史 24 项测试结果和 Skill Creator 新增后的 Windows 27 项测试结果分别记录，不互相替代。`codex login status` 非零不作为自定义 Provider 不可用证据。跨账户共享和正式发布尚未验证；任何阶段默认不触发 GPU 或生产 API。

## Phase 0 — 设计完成

设计文档定义独立仓库、Skill/Tool 边界、安全约束和业务能力顺序。实施审查将配置格式收敛为 JSON（标准库支持 Python 3.9+），Skill 源目录采用 Codex 项目发现路径 `.agents/skills/`，工具独立安装至显式指定的虚拟环境；与当前实现一致。

## Phase 1A — 最小工程骨架、Package、CLI、Skill 模板（已完成）

交付：独立 Git 根目录并忽略参考 checkout；`pyproject.toml`/`uv.lock`；`algorithm-tools` package、`algokit` CLI；JSON profile 校验；Skill 模板、静态校验、pytest。

验证：Python 3.12.11 Windows 独立临时 venv 安装成功；`version`/help/config validate 可运行；Skill 与模板静态检查通过；8 个测试通过。Python 3.9、Linux 尚未实测。

## Phase 1B — 安装、Skill 发现、Runtime、Doctor（本机已验证）

交付：项目 Skill `algbank-doctor`；新建 venv 安装脚本；只读 Doctor 检查版本、契约、Python、Codex CLI、项目 Skill 文件和 profile 状态。

实际验证：Codex CLI `0.168.0` 在新的 `codex exec --ephemeral --sandbox read-only` 会话中读取并激活 Skill，实际调用临时 venv 中的 `algokit doctor --json`，读取并报告 `tool_contract_version=1`、`tool_version=0.1.0`、Codex CLI `0.168.0` 和配置缺失。配置缺失是该机器实情，工具未猜路径。Doctor 命令只读。

范围限制：仅证明 Windows 本机 Codex CLI 的真实链路；未验证桌面 UI 的单独入口、Linux 服务器 Codex、共享账户或多服务器 profile。

## Phase 2A — 视频预处理业务 Skill（Windows 和 Linux Tool Test 已验证；Linux Agent Eval 另见 Phase 2B）

交付：`data-video-preprocess` Skill、可选 OpenCV Runtime、`algokit video scan|extract|dedup|preprocess`、文件式 Run Manifest 与样本记录。Windows Python 3.12 合成视频测试 17 项通过；真实 Codex CLI 0.168.0 上验证显式 Skill 扫描和自然语言路由/帧间隔抽取，实际检查 JSON、清单及图片文件。详细证据见 `docs/video-preprocess-eval.md`。Linux synthetic AVI/MJPEG、MP4/H.264 Tool Matrix 已通过；VFR、原始 H.264、部门生产媒体和共享账户未验证。Windows Codex 的时间模式、端到端去重和负例/异常路由尚未完成。
## Phase 2B — 真实 Agent 执行与复盘（工具跨平台测试完成；Skill Eval 部分完成）

Phase 1B 已验证 doctor 的 Windows Agent→CLI 链路。Phase 2B 的 Linux 工具矩阵已在固定 commit 上通过（17 pytest + 合成 AVI/MJPEG、MP4/H.264 及清单/哈希检查）；Linux Codex 最小调用通过，真实 Skill Eval 已通过 scan、time/frame 抽帧和抽帧+精确去重 4 项，错误及负向用例待补。Windows 与 Linux Unicode 修复快照全量 pytest 均 24 passed（Linux commit `72bf0be`）。详情见 `docs/linux-validation.md`、`docs/video-compatibility.md`、`docs/video-preprocess-eval.md`。Phase 2B 不视为全部验收通过；待错误/负向 Agent Eval 后再完成。
## Phase 1C.1 — 用户级分发最小验证（Windows 已验证，Linux 待补）

已实现用户级安装脚本、manifest-backed Runtime launcher 和 `ALGBANK_CLI` 覆盖；Windows 隔离 HOME 中真实 Codex CLI 从非项目目录发现并调用两个用户级 Skills，提取产物与 manifest 对账通过。Linux 隔离 HOME 安装与 launcher 版本调用通过；Linux Codex 用户级 discovery 和共享账户权限未测试。

## Phase 1C — 根据实际需求完善公共组件

在 2A/2B 证据基础上决定共享 Run Record、Profile schema、能力目录、安装更新/回滚、日志策略、跨平台传输和契约测试范围。只抽象被多个实际流程复用或有明确安全/兼容价值的部分。验收：有真实消费者、迁移说明和回归测试；未知的 Workflow Engine/Asset Registry/DB 不建设。

## Release 0.1.0 — 跨账户/服务器试用

确认共享账户权限、Linux 主运行环境、Python 版本、安装/锁版本方式、Server Profile、日志保留、SCP/SSH 和责任分工。提供不可变版本 pin、升级/回滚演练及跨账户试用记录。验收：至少两个账户/环境安装相同版本；真实路径由管理员配置；试用不覆盖源数据；失败可定位/恢复。

## 后续业务阶段

1. 数据集标准化：VOC/YOLO/COCO 转换、校验、统计、构建；先确定 canonical schema 和信息损失规则。
2. ComfyUI 素材生成：mock-first Client、workflow registry、Prompt Skill；真实服务需单独授权。
3. 模型测试：推理结果标准化、检测评测及分析；以真实输出样例确认坐标/指标口径。
4. 模型训练/调度：接已有平台 API，实现配置、提交/状态/日志/取消和产物引用；先 sandbox，不建新调度器。

## 当前范围外

不建设完整 Asset Registry、Job Manager、Workflow Engine、MCP Server、Web UI、数据库；不接生产 ComfyUI 或调度 API，不运行自动训练，不批量建占位 Skill，不开发 Agent Harness。

## 并行 Track A/B/C — Skill Engineering MVP（本轮）

- **Track A：基础工程完善（未闭合）**：Linux 负向 Agent Eval、Linux 用户级 Skill discovery、Runtime 版本绑定、安装更新/回滚/卸载仍是正式发布条件；不因 Track B 开始而改写验收结论。
- **Track B：Skill Engineering（MVP）**：新增 `algbank-skill-create`，指导从真实源码/接口证据到边界、工具模式、Skill、Tool Test、Skill Eval 和 review checklist；只使用现有项目规范与 `scripts/eval/run_case.py`，不引入通用编排框架。
- **Track C：专业能力建设**：下一项候选为 `data-standardize-dataset`，先用 Skill Creator 做设计和小范围验证；本轮不实现、不连接生产 API。

本轮 Skill Creator 的 Eval 数据集覆盖视频脚本、数据集转换、HTTP API、训练框架、协议缺失、同名冲突、未执行测试诚实标记，以及“不应触发作者 Skill”的负例。真实 Agent Eval 仍需逐 case 执行并独立检查产物；静态验证和 fixture 单测不能替代它。

## Phase 1C.2 — Eval 分项与 BSD 试用准备（进行中）

新增 `scripts/eval/run_case.py`，单 case 留存 Codex JSONL、stderr、退出码、Agent turn/tool event 断言及独立磁盘产物检查；新增 `docs/eval-runner.md`。Runner 自身单测不作为 Agent Eval 证据。Linux 负例及用户级真实 Skill discovery 仍待使用已配置 Linux Codex 环境执行。安装更新/回滚/卸载尚未自动化，不能宣称分发生命周期闭合。BSD 预处理指南见 `docs/guides/bsd-video-preprocess.md`。详见 `test-results/phase1c2-status.md`。

### Skill Creator real Eval evidence

The design-only `dataset-design` case was run once with real Codex and independently inspected; seven other cases remain `NOT TESTED`. Evidence and scope are documented in `docs/skill-create-eval.md`. This is not a release or Track A closure claim.
