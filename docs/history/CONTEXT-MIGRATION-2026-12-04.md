# MEMORY REVOLUTION · 迁移索引与验收
固定原 main `85ac72af087ad25f17e912b249e17a6c96dff16a` / tree 498ec9cbc8eab0d117302b9a9dde68a34604dbe0。表中 SHA 是 Git blob；长度为 JS UTF-16 code units（非 token），行含末尾空行。原 AGENTS 用原 blob 归档，DEVELOPMENT 与 Skill 仅追加；其他原文件不改。旧历史标题不是实时状态或授权。

| 原路径（固定 commit） | blob SHA | 字符 | 行 |
|---|---|---:|---:|
| [AGENTS.md](https://github.com/Frica01/banyu/blob/85ac72af087ad25f17e912b249e17a6c96dff16a/AGENTS.md) | 4e04d5e58afc648166c8577f1a5355ad776df9f5 | 2677 | 31 |
| [DEVELOPMENT.md](https://github.com/Frica01/banyu/blob/85ac72af087ad25f17e912b249e17a6c96dff16a/DEVELOPMENT.md) | c4642c4468f196e6b5ba3c555d319cc6df627c3a | 91856 | 1060 |
| [.agents/skills/game-development-workflow/SKILL.md](https://github.com/Frica01/banyu/blob/85ac72af087ad25f17e912b249e17a6c96dff16a/.agents/skills/game-development-workflow/SKILL.md) | d71b6ca0d996e7bef23ff888cca37f93be63e181 | 7302 | 105 |
| [TEST-REPORT.md](https://github.com/Frica01/banyu/blob/85ac72af087ad25f17e912b249e17a6c96dff16a/TEST-REPORT.md) | 7813ae8aa764927fc3bf38d595617af7086935ea | 20330 | 252 |
| [CHANGELOG.md](https://github.com/Frica01/banyu/blob/85ac72af087ad25f17e912b249e17a6c96dff16a/CHANGELOG.md) | 3bfe6889f683b0580c0a7d124dc5638e589fdb32 | 9755 | 280 |
| [docs/PRODUCT-DIRECTION.md](https://github.com/Frica01/banyu/blob/85ac72af087ad25f17e912b249e17a6c96dff16a/docs/PRODUCT-DIRECTION.md) | 71384bc8a4b50b428de4d4624b4feec594db156c | 2150 | 36 |
| [REBIRTH-PLAN.md](https://github.com/Frica01/banyu/blob/85ac72af087ad25f17e912b249e17a6c96dff16a/REBIRTH-PLAN.md) | a2531d37524cbb5d14e9419733b3b0341bce1316 | 1788 | 38 |
| [README.md](https://github.com/Frica01/banyu/blob/85ac72af087ad25f17e912b249e17a6c96dff16a/README.md) | cdc5ec4af2f0db503ca89b349d113565b8df984c | 22000 | 277 |
| [docs/CI-REVOLUTION-III.md](https://github.com/Frica01/banyu/blob/85ac72af087ad25f17e912b249e17a6c96dff16a/docs/CI-REVOLUTION-III.md) | aab0e7e470db9b8cff5275df1c116e38d3adf325 | 2501 | 27 |
| [docs/DEPLOYMENT.md](https://github.com/Frica01/banyu/blob/85ac72af087ad25f17e912b249e17a6c96dff16a/docs/DEPLOYMENT.md) | 2d54aacb2c91375e1e5560c025a219a735e4d452 | 6218 | 110 |
| [android/README.md](https://github.com/Frica01/banyu/blob/85ac72af087ad25f17e912b249e17a6c96dff16a/android/README.md) | 3a4d7047fabb4dabfe3349fdc565aba1d8c03c05 | 2421 | 27 |

## 保真映射
- 原 AGENTS CI I/II/III、接力及移动规则 → 新 AGENTS、CONTEXT §2/3/5/6；[逐字原档](AGENTS-before-context-2026-12-04.md) 同 blob，含独有固定上游、阶段报告、缓存/累计门禁与历史冲突。
- DEVELOPMENT 产品/养成/单双人/权威协议/稳定ID/权限/存档 → CONTEXT §1/2 HIST-01；Beta/RELEASE、R07–R15、手机/REBIRTH/EXPEDITION/IMMERSIVE、玩家反馈/真实设备限制 → §3/4/7 HIST-02–04；原 DEVELOPMENT、TEST-REPORT、REBIRTH-PLAN 完整保留。
- APK 下载/签名/HTTP、部署/回滚与私有数据限制 → AGENTS、CONTEXT §1/2/5 RISK-01/02/04，原 android/README、docs/DEPLOYMENT、工作流；最新 #42、真实证据及冻结 → §5/6 HIST-06。
- PR #40 [候选开发史](https://github.com/Frica01/banyu/blob/975d092308413f0b1e0555371ef800d3dd3582d2/DEVELOPMENT.md)、[Relay 设计](https://github.com/Frica01/banyu/blob/975d092308413f0b1e0555371ef800d3dd3582d2/docs/RELEASE-RELAY-I.md)、候选 TEST-REPORT/AGENTS/Skill：原 HEAD 不改，47255085791 failure。
- PR #41 [候选开发史](https://github.com/Frica01/banyu/blob/79477e052a7e5204a31491c04df1cf7d3b6b3062/DEVELOPMENT.md)、[候选矩阵](https://github.com/Frica01/banyu/blob/79477e052a7e5204a31491c04df1cf7d3b6b3062/docs/CI-REVOLUTION-III.md)、候选 TEST-REPORT/AGENTS/Skill：原 HEAD 不改，47258433191 failure/cancelled。两候选仍暂停，风险独立，非 main 已合并成果。

## 字符与读取成本
原核心 AGENTS+项目 Skill+DEVELOPMENT = 101835；新 AGENTS+项目 Skill+CONTEXT = 17869，减少 82.5%。AGENTS 2677→1241；CONTEXT 新 8963；Skill 7302→7665。不含按需历史、通用插件、源码/实时查询；不等于 token 或耗时实测。保留历史导致仓库文档总量增加；不能承诺摘要无损。

## 接力校验（结构化检查，非独立 Agent 实际运行）
- 正常：新 Agent 由入口恢复产品、版本、当前冻结、真实 main/候选/CI 与风险，按 HIST/固定 commit 展开。
- 缺 CONTEXT/不可读历史：旧入口/扩大读取；错 repo/ref、旧 SHA、并发冲突：核实实时 Git，未解决则停止受影响动作。文档不是授权。
- frozen/无授权：只读或明确限定文档迁移，不开发、不签名、不部署、无主动下一步。两候选保持原 HEAD，失败/取消未清除。
- 累计代码/失败/未知/发布按原 CI 和独立 FULL 等适用门禁；同树复用不等于独立生产凭证。实体机/公网仍未测。原文前缀/同 blob、路径、精确编号与关键限制检查；未执行新运行时测试或独立 Agent 会话。迁移 commit 与 CI 待回读；历史产物可过期。
