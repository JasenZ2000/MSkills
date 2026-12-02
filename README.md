# MS-Agent-System / Algorithm Skill Bank

面向图像算法研发部门的独立 Codex Skill Bank。它提供可发现的 Skills 和稳定、可测试的 `algorithm-tools` / `algokit` 工具，不替代 Agent Harness、GPU 调度平台或资产管理服务。

## 当前状态（2026-12-02）

- 已有 3 个项目级 Skills：`algbank-doctor`、`data-video-preprocess`、`algbank-skill-create`。
- `algorithm-tools` Python Package、统一 `algokit` CLI 与 Tool Contract V1 已建立；视频依赖为可选 Runtime 依赖。
- 当前提交线包含 Phase 2B / Phase 1C.2 部分工程变更与 Skill Engineering MVP；**不是正式部门发布版本**。
- Windows 本机当前测试：27 pytest passed；静态 Skill 验证通过。Skill Creator 仅有 1/8 个真实 Agent Eval case 通过；其他 case 仍是 NOT TESTED。
- Linux 负向 Agent Eval、Linux 用户级 Codex Skill discovery、Runtime 版本绑定、安装更新/回滚/卸载仍未闭合，是正式发布的前置事项。历史状态和证据见 [Roadmap](docs/roadmap.md) 与 [Phase 1C.2 状态](test-results/phase1c2-status.md)。

## 项目目录

```text
.agents/skills/   项目级 Codex Skills（唯一版本化源）
config/           无凭证的配置示例
src/algorithm_tools/  Python Package 与 CLI 实现
scripts/          Runtime 安装、Skill 验证和逐项 Eval Runner
templates/        Skill 模板
tests/             pytest 与合成 Skill Creator fixtures
docs/              架构、契约、安全、路线图、测试和使用指南
test-results/      已脱敏的阶段证据
references/        本机只读研究 checkout；被 Git 忽略，不随本仓库分发
```

## Skills

- [algbank-doctor](.agents/skills/algbank-doctor/SKILL.md)：只读诊断 Bank CLI、契约、Codex 和本机配置状态。
- [data-video-preprocess](.agents/skills/data-video-preprocess/SKILL.md)：扫描视频、按时间/帧间隔抽帧、文件/像素级精确去重。BSD 试用说明见 [视频预处理指南](docs/guides/bsd-video-preprocess.md)，行为 Eval 定义位于 `.agents/skills/data-video-preprocess/evals/evals.json`。
- [algbank-skill-create](.agents/skills/algbank-skill-create/SKILL.md)：指导将已有研发工程转化为符合本仓库规范的独立能力；Eval 定义和当前证据见 [Skill Creator Eval](docs/skill-create-eval.md)。

## Quick start: isolated Runtime

不修改 Conda、全局 Python 或现有开发环境。先创建一个全新 venv：

PowerShell：

```powershell
$venv = Join-Path $env:TEMP ("algbank-" + [guid]::NewGuid().ToString("N"))
python scripts/install_runtime.py --venv $venv --video
& "$venv\Scripts\algokit.exe" version --json
& "$venv\Scripts\algokit.exe" doctor --json
```

Linux：

```bash
venv="${TMPDIR:-/tmp}/algbank-$(date +%s)-$$"
python3 scripts/install_runtime.py --venv "$venv" --video
"$venv/bin/algokit" version --json
"$venv/bin/algokit" doctor --json
```

只有要处理视频时才使用 `--video`。安装脚本要求目标 venv 不存在。Doctor 是只读诊断；未配置 Profile 时如实报告配置状态，不猜路径。

## Development checks

```bash
python scripts/validate_skills.py
python -m pytest -q --basetemp .test-tmp
python -m compileall -q src scripts tests
```

逐项进行真实 Codex Eval 时，使用 `scripts/eval/run_case.py`，为每项建立独立的可写测试工作区，并把 `--evidence` 指向工作区**之外**的新目录。参考 [Eval Runner 说明](docs/eval-runner.md)。模拟 runner 单测不等于真实 Agent Eval。

## 文档入口

- [Contributing](CONTRIBUTING.md) / [AGENTS.md](AGENTS.md)：开发、安全及协作约定。
- [Architecture](docs/architecture.md)、[Skill Spec](docs/skill-spec.md)、[Tool Spec](docs/tool-spec.md)。
- [Runtime Config](docs/runtime-config.md)、[Security](docs/security.md)。
- [Roadmap](docs/roadmap.md)、[本地参考工程分析](docs/reference-analysis.md)。
- [Linux Validation](docs/linux-validation.md)、[Video Compatibility](docs/video-compatibility.md)、[Video Skill Eval](docs/video-preprocess-eval.md)。

`references/` 中的 NVIDIA 和 BSD 研究 checkout 为本机只读材料：不要修改或提交。此仓库当前没有自动发布、共享账户安装或正式部门 Release 流程。
