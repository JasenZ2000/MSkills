# Algorithm Skill Bank — Runtime Configuration

## Per-user Server Profile

Server Profile 是每个账户/环境独立维护的非秘密运行配置，不是资产注册表。允许用户直接给输入路径；目录 profile 仅提供已确认的默认值。仓库提供 `config/algorithm-bank.example.json`，不含真实 host、account、路径、endpoint 或 credential。

配置采用 JSON schema version 1，标准库即可解析：

```json
{
  "schema_version": 1,
  "profile": {
    "name": "replace-with-approved-profile-name",
    "data_roots": [],
    "model_roots": [],
    "output_root": null
  }
}
```

空 roots 合法；代表未登记默认路径，不表示服务或目录存在。实际服务器字段在对应 adapter 开发前定义。Secret 不进入此文件；只存未来 API adapter 必需的环境变量名称。

## Config discovery

- CLI `--config <file>` 优先。
- `ALGBANK_CONFIG` 环境变量其次。
- 再退到 OS per-user 默认配置位置（Windows `%APPDATA%\AlgorithmSkillBank\config.json`；Linux `$XDG_CONFIG_HOME/algbank/config.json`，否则 `~/.config/algbank/config.json`）。
- 工具只读取，不自动创建/修改配置。`doctor` 对缺失文件报告 `needs_configuration`；`config validate` 返回可识别的非零错误。

CLI 参数覆盖 profile 默认值。输出中可报告 profile 名与取值来源，不打印 secret 或完整环境变量。用户显式 `--input`/`--output` 始终优先，profile 不可静默改写路径。路径按执行主机解析，Windows 路径不自动映射为 Linux 路径。

## Install separation

Skill 以版本化文件形式由当前仓库 checkout 提供，项目级 Codex discovery 使用 `.agents/skills/<skill-name>/SKILL.md`。Python runtime 单独安装到用户指定的新 venv（`scripts/install_runtime.py --venv <new-path> [--video]`），不进入 Conda/全局 site-packages。仅需要视频功能时使用 `--video`，OpenCV 仍保持为可选依赖。CLI 由用户当前 shell 的 `PATH` 或 `ALGBANK_CLI` 暴露；项目阶段不修改全局 PATH。共享账户使用各自 profile 和权限，不共享 secret。

## Later adapters — unresolved

SCP/SSH alias 与密钥/host-key 规则、服务器路径、共享目录、调度 API/schema/auth/幂等语义、ComfyUI endpoint/API version/auth/timeout 均需管理员/服务所有者确认。本文不预设实际值或连通性。



## 用户级 Skill 分发（Phase 1C.1 验证中）

开发源仍唯一为仓库 `.agents/skills/`。`scripts/install_skills.py --home <isolated-or-user-home> --cli-path <absolute-algokit>` 默认安装 doctor 和视频两个 Skills；指定 `--include-setup` 时同时安装可选的 Setup Skill 到 `<home>/.agents/skills/`，并在 `<home>/.config/algbank/installation-manifest.json` 记录 Skill/tool 版本、contract 和受管理文件。发现任一同名目录或已有 manifest 即拒绝覆盖。CLI 路径可登记到 manifest，调用方可通过 `ALGBANK_CLI` 显式选择该 Runtime；不要求激活其 venv。

Linux 用户级安装器同时提供 `~/.local/bin/algbank` 稳定 Launcher：默认从 manifest 解析 Runtime 绝对路径，`ALGBANK_CLI` 有优先覆盖权。Windows Agent 验证通过 `ALGBANK_CLI` 绝对路径调用；Linux launcher 在隔离 HOME 直接执行 version JSON 已实测通过；Linux Codex 用户级 discovery 仍待补。卸载/更新操作目前不自动化。任何清理器必须只处理 manifest 中登记的文件，拒绝符号链接逃逸，并保留未知文件/目录；不得对真实用户 HOME 做未授权安装。


## Per-user Runtime record and Setup

`algbank-setup` is a standard-library bootstrap and does not depend on `algokit`. It checks, in order, the per-user Runtime record, the optional user-level Skill installation manifest, explicit `ALGBANK_CLI`, PATH, and conventional per-user venv locations. It does not scan arbitrary drives. A candidate is reusable only after version JSON, Tool Contract V1, `doctor --json`, required command help, and required optional dependency imports pass. `doctor.status=needs_configuration` alone does not disqualify a local Runtime.

The Runtime locator is stored atomically at `%LOCALAPPDATA%\AlgorithmSkillBank\runtime.json` on Windows and `$XDG_CONFIG_HOME/algbank/runtime.json` (default `~/.config/algbank/runtime.json`) on Linux. New venvs are placed under `%LOCALAPPDATA%\AlgorithmSkillBank\runtimes` or `$XDG_DATA_HOME/algbank/runtimes` (default `~/.local/share/algbank/runtimes`). The record contains local CLI/Python paths, tool and contract versions, verified capabilities, source checkout and verification time; it contains no credentials or dataset content. Setup writes the record only after successful post-install verification, or after explicitly registering a verified reusable Runtime.

Setup defaults to read-only planning. Any apply call must echo the exact reviewed action and target. Existing compatible environments are reused; incompatible environments are never upgraded or overwritten. Missing optional capabilities result in a separate venv. Runtime updates, removal, rollback and formal release pinning remain separate lifecycle work and are not implemented here.
