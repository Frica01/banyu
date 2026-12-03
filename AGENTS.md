## CI REVOLUTION · 极速交付（2026-12-03，当前有效）

- FAST 检查语法/分类自测，SMART 根据 Git Diff 选择专项组；仅监听 main push 与目标 main 的 PR，同 ref 过时 SMART 自动取消。main 从最近成功 SMART 的可证明祖先累计 diff，覆盖失败/取消轮次；无可靠基线、未知路径、核心/依赖/CI 改动保守回退 FULL。纯文档且无累计待验代码只做工程自测。仅可证明同一完整树、全部原 FULL 作业通过时复用 PR 证据，不算新 SHA 正式发布凭证。
- 低风险且已授权的文档/UI/局部表现改动，先执行可执行的 FAST 基础与必要专项检查、审查 diff 后直接提交/合并 main，不等待远端 CI；下一轮只查询一次前序证据并精准修复失败。未执行不报通过，不绕过已知失败。高风险存档/经济/联机/核心/部署/CI 改动保留必要专项或 FULL 门禁，待合并 HEAD 与证据对应才合并。明确冻结、独立实验、禁止合并优先，不擅自新增阶段。禁止强推与自动部署。
- FULL 保留原全部作业/步骤/测试/产物；手动 Actions → FULL CI → Run workflow（候选分支/tag）或 v*/release-*/candidate-* 候选 tag 触发；不自动发布。正式生产固定干净 SHA，必须该 SHA 独立手动/标签 FULL 成功、原真机/授权/回滚门禁满足且用户批准。SMART 或旧 SHA 不代替发布凭证。
- 生产前登录 gh CLI，在固定干净提交工作树运行 node .github/ci/release-gate.cjs，检查精确 SHA 和 FULL 全部作业；可在 -- 后接明确部署命令，通过才执行。原 deploy 脚本保留供本地/CI，不自动部署，生产不绕过门禁。远端不可读、失败/未完成或不干净一律阻止。保留数据卷、配置、备份及回滚。
- 本节替代历史每次完整 CI 才能合并、main 再全量、反复验收规则；不解除既有冻结、独立实验或正式发布约束。报告已执行、失败和未执行项，不为例行排队要求用户反复点击。

---
以下历史项目约束保留，冲突的通用 CI 规则以新节为准。

# 伴屿开发接力

每次游戏开发先读取 [Game Development Workflow](.agents/skills/game-development-workflow/SKILL.md)、[DEVELOPMENT.md](DEVELOPMENT.md) 和实际源码、CI；采用2026-12-03滚动开发与延迟验收规则。用户已授权的下一阶段直接开发，不等待上一轮CI。仅最新HEAD完整CI、约定实际截图和专项验收均通过才合并main；依赖PR依次合并，检查main CI。不自动部署、不强推、不升级版本（除非用户明确授权），保持存档与双人协议兼容。最终冻结不擅自扩展阶段。共享Skill来自 Frica01/road-fury-xi main 3ef9c25 的已确认规则，本仓库留存可审计副本。
