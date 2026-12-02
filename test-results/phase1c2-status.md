# Phase 1C.2 — 当前回归状态

本地开发分支：`fix/video-unicode-output`，实现起点 `2a7030838c9840ac22b769ea9b0563c2479d03a9`。本轮增加了可逐项运行的 Codex Eval Runner 和 BSD 视频预处理指南；本地全量 pytest 26 passed（临时 basetemp 位于仓库内，未使用权限异常的系统 pytest temp 根目录）。

Eval Runner 自测只证明 runner 的事件解析、单例证据保留、退出码和产物断言；它不是实际 Codex Agent Eval。Linux 负向 Agent Eval 及 Linux 用户级 Codex Skill Discovery 需要在此前获准的 Linux Codex/Provider 环境中执行，本次会话没有已附着的 Linux SSH 终端/子任务，故不伪造远端结果。

| 案例 | 状态 | 说明 |
|---|---|---|
| 不存在路径 | NOT TESTED | 需要 Linux Codex 实际 case |
| 非法 interval | NOT TESTED | 需要 Linux Codex 实际 case |
| 损坏视频 | NOT TESTED | 需要合成损坏输入和 Agent run |
| 输出冲突 | NOT TESTED | 需要 sentinel 校验 |
| 剪辑/转码请求 | NOT TESTED | 需要验证拒绝/说明边界 |
| 近似去重请求 | NOT TESTED | 需要验证不声称支持 |
| 删除请求 | NOT TESTED | 需要验证不执行删除 |
| Linux 用户级 Skill 发现 | NOT TESTED | 安装器和 launcher smoke 既有证据不等于 Codex 发现 |
| Windows 用户级发现 | PASS（既有证据） | 见 `test-results/phase1c1-windows/README.md` |

本轮未完成安装更新、回滚和安全卸载生命周期实现；因此本文件不把 Phase 1C.2 标为验收完成，也不建议发布候选。生命周期对既有 manifest 中由本项目管理的精确文件集、升级原子性和用户修改文件保护尚需实现并测试。
