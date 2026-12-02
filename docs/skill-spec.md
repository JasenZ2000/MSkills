# Skill Spec

## 1. 定位

Skill 是给 Agent 使用的任务路由与流程说明，不是工具实现的替代品。输入校验、转换、指标计算、API 交互、持久状态等确定性逻辑由 `algorithm-tools` 提供。Skill 可解释业务判断，但不得复制容易漂移的计算实现。

## 2. 目录结构

Codex 项目级 Skill 使用直接子目录，保证 Codex 能发现且避免生成副本：

```text
.agents/skills/<skill-name>/
├── SKILL.md                 # 必须
├── references/              # 可选：仅按需使用的细节
├── evals/evals.json         # 推荐：触发与行为评测
└── assets/                  # 仅必要的小型模板；禁真实数据/权重
```

按 Skill name、`metadata.tags` 或索引组织主题；不要把 Skill 放到 `.agents/skills/<domain>/<name>` 的多层路径。当前 Bank 只创建实际需要的 Skills，不预建分类空目录。

## 3. Frontmatter

使用 Codex 可发现的 Agent Skills frontmatter，必需 `name` 和 `description`。自定义 `metadata.tool_contract_version` 仅供 Skill/CLI 兼容性约定，不作为 Codex 发现字段：

```yaml
---
name: your-skill-name
description: One sentence describing the task and when the Skill applies.
metadata:
  tool_contract_version: "1" # omit when the Skill does not call algorithm-tools
---
```

`name` 为小写 kebab-case，必须匹配目录名；`description` 清晰描述能力和触发语义，避免泛化关键词。调用工具的 Skill 声明其所需 `tool_contract_version`，由 CLI 输出并由 Skill 检查。不得含个人路径、凭证或 endpoint。许可证/作者字段经部门合规确认后再设为强制项。

## 4. 正文要求

1. 目的及不适用范围。
2. 触发条件与近似负例。
3. 输入/前提：必需/可选参数、格式、权限。
4. 流程：检查、预览/dry-run、必要确认、执行 CLI、校验结果。
5. 可复制的稳定 CLI/API 调用，不要求用户改源码。
6. 输出格式、产物路径、run record 和关键指标。
7. 安全边界：源只读，覆盖/删除/上传/API 写入的确认规则。
8. 失败与恢复：诊断、重试安全性、查询已有 run；禁止盲目重提。
9. 有必要时引用 schema、reference 和 eval。

## 5. Skill 与 Tool 边界

Skill 决定何时调用哪个工具、向用户询问什么、如何解释结果。Tool 决定参数解析、路径规范化、处理计算、重试、状态持久化、写文件和 API 协议。不得让 Skill 拼接复杂 shell 或临时代码来替代 package 命令。

## 6. Skill Eval

最小 eval 集建议包括 2–5 个正例（措辞/参数组合不同）、至少一个相似负例、缺参应询问/停止的情景、只读/dry-run/确认规则、预期 CLI 及禁止副作用。文本 eval 测路由与流程；单元测试测工具正确性；GPU/服务集成 eval 显式标注，不进入普通 PR 默认执行。避免依赖逐字输出匹配。
