## CI REVOLUTION · 极速交付（2026-12-03，当前有效）

- FAST 检查语法/分类自测，SMART 根据 Git Diff 选择专项组；仅监听 main push 与目标 main 的 PR，同 ref 过时 SMART 自动取消。main 从最近成功 SMART 的可证明祖先累计 diff，覆盖失败/取消轮次；无可靠基线、未知路径、核心/依赖/CI 改动保守回退 FULL。纯文档且无累计待验代码只做工程自测。仅可证明同一完整树、全部原 FULL 作业通过时复用 PR 证据，不算新 SHA 正式发布凭证。
- 低风险且已授权的文档/UI/局部表现改动，先执行可执行的 FAST 基础与必要专项检查、审查 diff 后直接提交/合并 main，不等待远端 CI；下一轮只查询一次前序证据并精准修复失败。未执行不报通过，不绕过已知失败。高风险存档/经济/联机/核心/部署/CI 改动保留必要专项或 FULL 门禁，待合并 HEAD 与证据对应才合并。明确冻结、独立实验、禁止合并优先，不擅自新增阶段。禁止强推与自动部署。
- FULL 保留原全部作业/步骤/测试/产物；手动 Actions → FULL CI → Run workflow（候选分支/tag）或 v*/release-*/candidate-* 候选 tag 触发；不自动发布。正式生产固定干净 SHA，必须该 SHA 独立手动/标签 FULL 成功、原真机/授权/回滚门禁满足且用户批准。SMART 或旧 SHA 不代替发布凭证。
- 生产前登录 gh CLI，在固定干净提交工作树运行 node .github/ci/release-gate.cjs，检查精确 SHA 和 FULL 全部作业；可在 -- 后接明确部署命令，通过才执行。原 deploy 脚本保留供本地/CI，不自动部署，生产不绕过门禁。远端不可读、失败/未完成或不干净一律阻止。保留数据卷、配置、备份及回滚。
- 本节替代历史每次完整 CI 才能合并、main 再全量、反复验收规则；不解除既有冻结、独立实验或正式发布约束。报告已执行、失败和未执行项，不为例行排队要求用户反复点击。

---
以下历史项目约束保留，冲突的通用 CI 规则以新节为准。

# 伴屿开发接力

每次游戏开发先读取 [Game Development Workflow](.agents/skills/game-development-workflow/SKILL.md)、[DEVELOPMENT.md](DEVELOPMENT.md) 和实际源码、CI；采用2026-12-03滚动开发与延迟验收规则。用户已授权的下一阶段直接开发，不等待上一轮CI。仅最新HEAD完整CI、约定实际截图和专项验收均通过才合并main；依赖PR依次合并，检查main CI。不自动部署、不强推、不升级版本（除非用户明确授权），保持存档与双人协议兼容。最终冻结不擅自扩展阶段。共享 Skill 3.0 固定来源 https://github.com/Frica01/road-fury-xi/blob/c1452c689ed5b1998688aa87f44c6f63a16e0c47/.agents/skills/game-development-workflow/SKILL.md（完整 SHA c1452c689ed5b1998688aa87f44c6f63a16e0c47，2026-12-04），本地完整副本见项目 Skill references。

## CI REVOLUTION II · 精准打击（2026-12-04）

- 将稳定独立功能的逻辑及专项测试从大文件抽离；以明确模块、依赖路径和实际测试覆盖分类，不凭提交标题、人工标签或未验证的行级猜测跳过核心测试。共享入口、横屏/引擎、依赖及 CI 改动仍按保守门禁，未知路径 FULL；混合改动取并集。伴屿 APK 专项仅覆盖独立下载模块与专属测试，包含真实 Docker HEAD/GET、SHA256、两手机视口、错误/重试和原生入口隐藏，不跑游戏旅程、GPU 或 Android 安装。正式签名包/原生外壳变更仍 FULL。各游戏落地模块必须独立验证。
- PR 与 main 均纳入最近成功 main SMART 可证明祖先以来的累计 diff，失败/取消不得被后续文档或新 PR 掩盖。main 仅在完整源码树相同且成功 PR 具备 FAST 和当前全部所需专项作业（或全部 FULL 作业）时复用；失败、跳过所需门禁、缺证据、不同树或 API 不可读一律按计划重跑。复用只用于开发验收，不是生产发布凭证。
- 缓存依赖下载及浏览器二进制（OS/架构/依赖键），仍安装依赖、执行检查，不缓存成功标志或产物充当新测试。首次 CI 规则/共享模块迁移需 FULL 验收；保持原所有 FULL 任务并按新增专项更新发布门禁。历史明确失败优先原样重跑，不能通过新分类注销旧失败；实际耗时以作业日志为准。


## CI REVOLUTION III · 恰到好处
- 接手先读固定通用 Skill、项目 Skill、[真实 CI 矩阵](docs/CI-REVOLUTION-III.md)。按累计 diff、真实依赖、实际入口选 FAST + 必要 SMART；核心/依赖/未知/迁移 FULL，正式独立 FULL 不变。
- 已授权阶段滚动开发，不等待日常远端 CI；下一轮复查前序证据，仅修确认失败项，高风险及依赖合并门禁不绕过；同树证据不代替正式发布。
- 每轮明确实际成果、玩家体验、实际 CI 与选择原因、已通过/未测/失败、main/版本/APK/部署/冻结。非 FINAL 且有规划下一阶段：2–4 项具体预告、体验/验收/边界，可行时轻量预演并明确结果及限制；一键继续携带证据，不提前实现。适用时 1–3 张原创动漫演示并明确非实机，纯 CI/文档可省略。冻结即收官。


## RELEASE RELAY I · 畅通无阻（2026-12-04，非生产候选）
- 本轮按实际已安装 Game Dev Studio V4.2 主 Skill、V4.1 权限预检、release-relay、release-relay-integration、请求 schema 及 ops-handoff 参考执行。项目设计、真实权限证据、测试与阻塞见 docs/RELEASE-RELAY-I.md。
- 实际 main protected=false、rulesets=[]、详细保护接口 403；未验证独立可信批准、保护账本及事件触发。仅候选实现严格请求模型、SQLite 事务幂等测试、独立 FULL 关联 guard 和真实 Python 测试入口。不开启自动 Issue 调度、不授 Actions:write、不触及签名工作流、密钥、正式 APK 或生产环境。不得声称本地 SQLite 是保护的跨 runner 持久账本。保留手动/Codex fallback、原七项 FULL、SMART 累计与原发布门禁；迁移 PR 首轮 FULL。未经真实保护及独立隔离演练不得启用接力。
- main CI 47249760001 attempt 1 Journey cancelled；其余七项成功，已成功请求原 job 144762312648 重跑，结果待验。正式 APK versionCode 1 不动。冻结玩法与版本、不自动部署；待候选验收和安全阻塞解决，不合并本候选。
