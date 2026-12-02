# Architecture

## 1. 目标与约束

Skill Bank 是版本化知识/工具分发仓库，不是 Agent Harness、GPU 调度器或资产平台。首期围绕 BSD 的五项能力构建，之后按相同契约扩展到检测组。Codex 负责识别 Skill、与用户交互、调用 CLI；Python Package 负责稳定、可测试的确定性逻辑；已有调度平台、服务器、ComfyUI 是外部系统。

## 2. 候选架构

### A. 纯 Markdown Skills

优点：启动成本低、易试错、Codex 可直接消费。缺点：参数靠手工编辑脚本，输出/状态难标准化，逻辑复制漂移，回归困难。适合知识说明，不足以作为工具层。

### B. Skill + 独立 Python Package/CLI（推荐）

Skill 负责路由和流程；共享 Python package 负责文件扫描、视频/标注转换、schema 校验、配置处理、run record、ComfyUI/API client 及可替换平台 adapter。优点：复用、测试、版本锁定和 Windows/Linux 一致性较好，不绑定 Codex 内部实现。缺点：需维护安装/升级兼容性，跨机路径仍需配置。

### C. 常驻 Agent 服务/微服务

可集中认证、执行和观测，但引入部署、网络、安全、可用性、服务治理和运维负担；当前无需求证明。Phase 0 不选；仅在现有调度/API 确实要求服务代理时再评估。

### D. 所有代码/依赖装入单体容器

环境复现性强，但 Windows 本地、SCP、服务器独立环境和 ComfyUI 接入会增加摩擦，也可能重复现有 GPU 平台。特定任务可使用现有容器，不作为默认架构。

## 3. 推荐的最小结构

```text
algorithm-skill-bank/
├── README.md  AGENTS.md  CONTRIBUTING.md  pyproject.toml
├── src/algorithm_tools/
│   ├── cli.py                 # CLI 入口
│   ├── config.py              # 配置发现/校验
│   ├── contracts/             # I/O 与 run record 契约
│   ├── runs/                  # 状态、原子写入、脱敏
│   ├── profiles/              # profile 解析
│   └── adapters/              # 按需加入 local/SCP/ComfyUI/scheduler
├── .agents/skills/<skill-name>/ # Codex project discovery; one directory per Skill
├── config/server-profiles.example.yaml
├── schemas/                   # 版本化契约
├── tests/
└── docs/
```

此为目标骨架而非要求一次性创建全部目录。只有首个能力需要时才实现模块。Skill 使用兼容 Agent Skills 的 `SKILL.md`。项目级源目录与 Codex 发现位置保持一致为 `.agents/skills/<skill-name>/`，避免复制/链接双份内容；共享安装按账户/仓库授权分发，需在目标 Codex 版本验证。

## 4. 职责与依赖方向

```text
Codex → SKILL.md → algorithm-tools CLI → domain library → adapter → 文件/外部系统
                               ↘ contracts + run record
```

- **Skills**：意图识别、采集必要信息、调用顺序、解释结果、确认门槛；不放个人路径/凭证，不复制公共实现。
- **Domain tools**：视频/标注/评测等确定性逻辑；不依赖 Codex 会话或用户账户。
- **Contracts**：跨 Skill/工具稳定的参数、状态、产物版本语义。
- **Runtime config**：Server Profile、工作流 registry、服务连接配置；秘密与共享非秘密配置分离。
- **Adapters**：封装平台差异。首期本地文件；SCP、ComfyUI、scheduler 在实际开发时加入。
- **Run record**：配置快照、工具/Skill 版本、状态事件、产物引用和错误摘要；不存凭证/大文件。
- **Tests/Evals**：工具测试逻辑正确性，离线 eval 测路由/流程遵循，两者互补。

Domain 不依赖 Codex；adapter 不决定业务参数；Skill 只调用稳定 CLI；共享契约不导入 GPU 库。

## 5. 任务记录与并发

MVP 候选为文件系统 run directory + JSON manifest/state，避免数据库。状态候选 `PENDING → RUNNING → SUCCEEDED | FAILED | CANCELED | UNKNOWN`；终态不静默改写，重试新建 run 并可记录 `retry_of`。后端 job ID 是引用，远端状态以平台查询为准。

重要限制：尚未确认共享目录文件系统的 rename/锁语义，不承诺多写者强一致性。先保证每个 run 一个 writer，采用临时文件+原子替换和唯一 ID；如无法可靠共享状态，放在发起端或由调度平台作状态真源，之后才评估 SQLite。

## 6. 依赖策略

一个小型可安装 Python distribution/CLI；Skills 不要求额外 runtime。标准库优先，视频/图像/标注依赖在真实开发阶段按需确定为 optional extras。HTTP、YAML、JSON Schema 库和包发布渠道暂不武断指定。依赖须锁定，并验证 Windows/Linux 干净安装。

## 7. 边界

不自研 Harness、GPU 调度平台、资产注册 DB、Web UI、消息系统或微服务；不复制 NVIDIA 总目录的多市场同步/签名复杂度；不把每个工具包装为 MCP；不把 GPU 实现塞进 Skill。外部系统若只支持 API/MCP，用薄 client/adapter 接入。



## Phase 2A video implementation notes

Implemented `algokit video scan|extract|dedup|preprocess`, using optional OpenCV headless runtime. Source is read-only; output must be new; directory output nested beneath scanned input is rejected. Dedup only records keep/duplicate decisions. Near-duplicate policy is intentionally unsupported pending BSD owner approval of algorithm, threshold, comparison scope and acceptable false-removal rate. Run record is a per-run JSON manifest, not a general Run Manager. Windows synthetic tests passed; Linux decode/codec behavior remains unverified.
