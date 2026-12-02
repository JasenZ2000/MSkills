# Algorithm Skill Bank

面向图像算法研发的独立 Codex Skill Bank。Phase 1A/1B 交付最小可执行链路：Codex 发现项目 Skill，Skill 调用隔离安装的 `algorithm-tools` CLI，Python runtime 输出 JSON 结构化诊断。

## Phase 1A/1B quick start

1. 在本仓库根目录打开 Codex。项目 Skill 位于 `.agents/skills/algbank-doctor/SKILL.md`。
2. 安装工具到一个**新建且独立**的虚拟环境（不修改 Conda 或全局 Python）：

   PowerShell：
   ```powershell
   $venv = Join-Path $env:TEMP ("algbank-" + [guid]::NewGuid().ToString("N"))
   python scripts/install_runtime.py --venv $venv
   & "$venv\Scripts\algokit.exe" version --json
   & "$venv\Scripts\algokit.exe" doctor --json
   ```

   Linux：
   ```bash
   venv="${TMPDIR:-/tmp}/algbank-$(date +%s)-$$"
   python3 scripts/install_runtime.py --venv "$venv"
   "$venv/bin/algokit" version --json
   "$venv/bin/algokit" doctor --json
   ```

   安装脚本要求目标路径不存在，并拒绝将环境建在本仓库或当前 Python/Conda 环境内。实际共享安装位置由管理员决定。
3. 要让 Skill 直接调用该环境，在**当前 shell 会话**临时把 venv 的 `Scripts`（Windows）或 `bin`（Linux）加入 PATH，或将 CLI 放入受控账户 PATH。测试不修改系统/用户全局 PATH。命令不可用时，Skill 应报告并停止，不自行安装。
4. `doctor` 默认只读。未配置 Profile 时报告 `needs_configuration`，不猜路径；显式输入路径的本地工作可独立进行。

## Skill 与工具安装分离

- **Skill**：`.agents/skills/` 下版本化文件，由 Codex 项目级发现。共享/其他项目通过版本化 checkout 或经批准的 Skill 分发流程提供。
- **Python runtime**：由 `scripts/install_runtime.py` 安装到调用者指定的新 venv；更新 Skill 文件不会自动改 Python 环境，更新工具也不会改 Skill 文件。
- **兼容性**：Skill 要求 `tool_contract_version=1`；工具当前 semver 为 `0.1.0`。Doctor 输出两者并检查本地 Skill 文件位置。目录存在不等于 Codex 已加载，真实调用另行验收。

## Configuration

配置为 JSON，可用 `ALGBANK_CONFIG` 或 `--config` 指定，也有 OS per-user 默认位置。仓库只提供 `config/algorithm-bank.example.json`，不含真实地址、账户或路径。校验：

```bash
algokit config validate --config /path/to/private-config.json --json
```

## Development checks

```bash
python scripts/validate_skills.py
python -m pytest --basetemp .test-tmp
```

Runtime 无第三方依赖；`pytest` 只用于开发测试。详见 `docs/roadmap.md`、`docs/runtime-config.md` 和 `docs/security.md`。
## Verification status

On the current Windows development host, the package installed into a new temporary virtual environment using Python 3.12.11. A real ephemeral Codex CLI session (`0.168.0`, read-only sandbox) discovered/loaded `algbank-doctor`, called `algokit doctor --json`, and used the structured result. No server profile was present, which was correctly reported as `needs_configuration`. Linux/server and the desktop UI's separate entry point have not yet been tested.


## Video preprocessing Skill

The project Skill is `.agents/skills/data-video-preprocess/SKILL.md`. It routes local video inventory and frame sampling to the optional `algokit video` commands. Install video support into an isolated runtime with `python -m pip install '.[video]'` from a checkout (or install the extra in a separately approved venv). See `docs/tool-spec.md`, the Skill's `evals.json`, and `docs/reference-analysis.md` for exact semantics and current limitations.
