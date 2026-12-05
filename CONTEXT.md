# 《伴屿》· 当前开发上下文
> 2026-12-05，HEART REVOLUTION IV · 岁岁相伴，独立累计候选；main 5b8e738 不变。

## 0. 快照
- repo Frica01/banyu；本阶段实际 main 2e138d23c40d9d1689002351c704db416f307f60 / tree c6561dc56f1e4fe5bda50696448854b0332ffe86；APK V4 专项 47319366253 三项 success，正式签名 47330051255 success，归档 main 2e138d23c40d9d1689002351c704db416f307f60。旧整游戏 SMART 47319366322 failure（独立 FULL 收据缺失），本次单次 V4 例外已结束，不用于新玩法/整游戏发布。公网/实体机未独立验收。
- [DEVELOPMENT.md](DEVELOPMENT.md) 完整开发史，[TEST-REPORT.md](TEST-REPORT.md) 实测史，[CHANGELOG.md](CHANGELOG.md) 版本史，[项目 Skill](.agents/skills/game-development-workflow/SKILL.md) 实际合同。[原文件清单/迁移映射](docs/history/CONTEXT-MIGRATION-2026-12-04.md)、[原 AGENTS 全文](docs/history/AGENTS-before-context-2026-12-04.md)。原固定 commit 85ac72af087ad25f17e912b249e17a6c96dff16a。历史“当前”“候选”“最高优先级”按当时语境，不覆盖实时事实。

## 1. 产品、授权、版本
- 温馨、养成、碎片化、同步/异步共同生活，单人或双人都有可玩路径；主线提供方向而非强制。不引入强制签到、连续登录、宠物死亡、衰减、付费抽卡、限时绝版、强制战斗；收藏不额外发经济奖励。Phaser 主线，Three.js 实验非维护目标，原创/授权素材。
- limited_unfreeze：LIVING WORLD I/II/III/IV 候选；IV 自然线索及重复观察，无新奖励/存档字段；保留双人和原发布门禁。停止新功能，FINAL 仅验收/确认失败修复。不合并、不部署，#40/#41 暂停。
- 网页 R15 / bugfix15，Beta 4.7.6 美术系列继承 6.0 Alpha 8 等底层功能，非降级；五分钟游戏昼夜与现实成长分开。资源查询 ui=mobilepolish2，不是版本升级。正式 APK 与网页版本独立。
- 正式 APK applicationId com.frica.banyu.android、versionCode 4、1680143 bytes、SHA256 178c3747b5b2a7a028ea52949559ed34b2626ef027b026f846cdff91f8febdc8、证书 83621d808df986c94d846dd80dc14ffd47d8defdfd04bccf30e54b72cfeaba23，三件套 downloads/；签名 47330051255 success，源 2990b4a965a7fd81f1033787e3bfd9de4f436d32，归档 2e138d23c40d9d1689002351c704db416f307f60。
- 正式 V4 使用新 HTTPS 域名与同源更新器。普通网页美术/玩法不需要重打 APK；未独立验证公网/实体机。

## 2. 实现导航与不变量
- main.py FastAPI/Uvicorn、SQLite world JSON、WebSocket 房间锁、身份槽位、模拟/状态与持久化；/、/healthz、/ws/{code}。6–12位字母数字房间码，两槽共享世界，各自浏览器令牌、造型、私有回顾/心意；solo 等价路线。服务端权威校验位置、距离、解锁、金额、revision、重复奖励与重启恢复。保留旧 schema/衣装稳定 ID/房间/令牌/数据卷/协议；不重置存档、不伪造历史归属、不公开私人正文、不复制或清除身份。
- life.py、house60.py、decor60.py、yard60.py、appearance60.py、pets60.py、hearth60.py、memories60.py：住宅/卧室/厨房/庭院、穿搭、宠物、花卉、料理、时间轴/纪念册/时光信；homecoming.py、dates57.py、together59.py、collections58.py：错峰回顾、心意、约会卡、共享留言、小约定、永久图鉴。回忆 JSON 导出不是完整备份/导入，不含时光信/令牌；时光信服务端权限隔离非端到端加密，容量/隐私/持久化合同详见原 A7/A8。
- REBIRTH：story_rebirth.py、coastfarm.py、region_journey.py、wildjourney.py、prosperity.py、navigation.py。首/第二卷主线、居民委托、探索清单、鸡鸭鱼自然成长/繁殖/品种/扩容、产物经济、竹林/遗迹/隐秘海湾、事件/宝匣/秘密图鉴、家园荣誉/熟练度/共同成就；单人等价、一次性权威奖励、不强迫刷材料。规划与已完成区分见 REBIRTH-PLAN 和 DEVELOPMENT。
- combat.py/adventure.py/party.py：四室、塔防、无尽守护（12分钟上限、分档奖励）、首领试炼（5室）、秘境寻宝（4室、宝匣最终入账）；双人邀请/确认、全员集合过门、共同宝匣、断线重连/暂停、奖励幂等/重启存档；单/双人难度记录分开。技能语义/冷却/数值不因设备改变。
- static/index.html、diorama.js/css、engine.js、renderer40.js、world25.js：Phaser 2.5D/2D、手机进入横屏（不可锁定时虚拟横屏）、全屏、统一游戏内横屏选择。生活点击移动/交互、单指拖镜头、双指/滚轮 75–300%；自动导航复用权威碰撞和过门，到 NPC/船边手动确认；阻塞弹窗暂停后恢复，明确停止/手动/断线/后台安全中断；战斗无持续自动托管，清场出口自动寻路仍需全员集合。回家≠退出登录，原生返回逐层。系统 IME/浏览器界面不保证可控。
- Android MainActivity.java、GameEntry.java、network_security_config.xml、ApkUpdater.java、android/tests/emulator.sh、AndroidShellTest.java。Java WebView Android 8+、JDK17/AGP8.9.2/Gradle8.11.1；本独立候选固定 HTTPS https://www.frica01.cn/banyu/ 自动启动、无服务器配置框；只允许该精确域/入口与标准 HTTPS 端口、生产禁止明文、SSL 错误取消，无 JS 权限桥/文件访问/通配明文；debug 10.0.2.2:8771/banyu/、.test 独立包。UA 非认证，正式 v3 固定 GitHub HTTPS 更新源；main 源码已改为固定游戏服务器 downloads，禁止重定向，原证书、包名、递增 versionCode、32MiB/SHA、用户确认安装。浏览器/微信/APK 与不同 origin 的 localStorage 隔离；用户确认旧服务/存档已删除，明确不迁移历史身份。新版壳只 IME 暂时缩减画面，安全区数字传控件。
- Dockerfile/compose.yaml、deploy.bat/deploy.py/backup.py；生产 banyu-game/banyu-data/8000，预览 compose.preview.yaml 独立 isle-preview-game/isle-preview-data、127.0.0.1:18000。测试独立 GAME_DB/卷，不 down -v、不覆盖真实 .env、不挂生产库；先备份/验证恢复、固定 SHA、健康检查/回滚。用户本轮明确生产 HTTPS 替代历史 HTTP 决策；debug HTTP 保留。反代仍须原根资源/WS 和 /banyu/downloads/ 路由；下载子路径适配不是任意子路径部署支持。

## 3. 有效与废弃决策
- DEC-01 active：Phaser、温馨养成/单双人，参考 PRODUCT-DIRECTION 与 REBIRTH；早期 Three.js 实验、低龄空旷/仅闲逛不是当前维护目标。
- DEC-02 active：普通远征四键、塔防六键共用固定中心，普攻最大、独立浮动摇杆/双指；设施两行四格、状态/雷达/提示避让、塔防镜头保证水晶净空。旧弧形/塔防 flex wrap、整 WebView padding 已被 #42 替代，旧正式包仍有留边；不改战斗坐标。
- DEC-03 superseded in candidate：#39 历史固定 HTTP；本候选由用户明确授权替换为新 HTTPS 域，旧域/明文拒绝，原签名/包名与同源下载模块不变。main 尚未改变。
- DEC-04 active：实际 CI III 滚动/精准分类与同树复用，历史每轮等 FULL/main 再全量 superseded；高风险、独立生产发布门禁仍有效。#40 Relay、#41 独立 Android 门禁 paused，未进入 main，禁止借迁移恢复。
- DEC-05 active：固定同源更新（参照摩托实际 main 310667944dcbb9960c284cc9a08a71530cbe4988），替代 GitHub Raw；严格校验与安装确认不变。正式 v3 仍旧更新器；#43 源码已验收合并。

## 4. 真实反馈
| ID | 来源、现象 | 状态 |
|---|---|---|
| FB-01 | REBIRTH-PLAN 新手缺方向、入口深、初始图小、导航逐段；此前交流亦提及低龄/过家家 | reported→已做主线、牧场、探索成长、导航、美术纠偏；人类新手长期评价/留存未复验 |
| FB-02 | DEVELOPMENT 手机选项/结算遮挡、摇杆、出口寻路、暂停导航、地图拖缩、回家与退出混淆 | 历史自动化验收，真实设备限制保留，见 R07–R15/MOBILE/FINAL PATCH/MOBILE UX |
| FB-03 | 用户旧 v2 APK 登录/观景/普通远征/塔防四图：左下留边、技能及提示/HP遮挡 | reproduced：root padding/旧塔防布局；#42 源码 verified（浏览器/模拟器），旧包未换，真机 pending |
| FB-04 | #42 首轮实图：设施第三行裁切、水晶被技能遮挡 | verified：最终两行四格、实际 sprite+ring 投影净空，横屏/旋转竖屏/模拟 inset 通过 |

## 5. CI、证据、累计风险
现行 .github/ci/policy.json、plan.cjs、smart.sh，SMART main push/PR 按最近可信成功 main 祖先累计 diff，覆盖失败/取消；Markdown（根/docs/.agents）无累计代码仅 FAST，未知、共享核心、原生、依赖、CI、正式 downloads FULL；混合取并集。组 backend/client/visual/mobile/journey/immersive/docker/apk/audio。APK 仅独立下载模块与测试；audio 仅独立测试文件，生产音频耦合 diorama.js。共享 index/css=apk+immersive+mobile+visual，diorama/engine FULL，不虚构 Android 独立组或 Effects/Balance/Locale。FULL 七作业 test/visual/mobile/journey/immersive/android/apk；入口 tests/mobile_live_r08.py、render64rebirth.py、player_live_r15.py、journey_final.py、immersive_live.py、apk_download_live.py、network_expedition_variants.py、audio_rc7.test.mjs、android/tests/emulator.sh，详见 docs/CI-REVOLUTION-III.md。Python unittest/Node/真实 HTTP/WS/Docker。正式生产固定干净 SHA 独立 FULL + release-gate.cjs + 真机/备份/回滚/批准；现有 android-stable.yml 实际接受精确 main FULL 或完整 SMART fallback，非同树复用/纯文档 FAST；不得将 APK 签名凭证等同独立生产 FULL。

| 阶段 | 精确 HEAD / tree | PR、run/attempt、状态 |
|---|---|---|
| HTTP 壳 | 17c3be1597cde5af1644bc4d3fa3cfe865d45a32 | #39 merged，SMART 47249760001 a1 Journey cancelled、a2 全8项 success；签名 47259533916 a1 success |
| Relay | 975d092308413f0b1e0555371ef800d3dd3582d2 / dd17ad849b1260fdf01631f163d9bdafac820881 | #40 draft open，release-relay-i-preview；47255085791 a1 failure，Mobile failure，其余有效组成功；非生产模型，无真实调度/保护账本，未合并 |
| Android 精准 | 79477e052a7e5204a31491c04df1cf7d3b6b3062 / e50b1370104f05bb4a9109825d6287c2fe0317c4 | #41 open，android-precise-ci；47258433191 a1 failure，Android ANR、Mobile cancelled；独立专项未实测，未合并 |
| Mobile 首候选 | 7b2af8b309914b84f11b88f89e398a7cdc9926b8 | #42 47263740251 a1 8项 success，人工 FB-04 未通过，后续替代 |
| Mobile 最终 | 88cc37138cf69a4d3417434849451382b075afd4 / 62ae628270872967708ddf63c45b7590e98d628d | #42 merged，47270421308 a1 8项 success；Mobile job 144831474603/Android 144831474522；artifacts 15811629389/15810468480 已下载目视；568×300、320×568、1280×720，Android 2400×1080；三原生测试、同证书覆盖安装数据保留、双指 WS、90s soak、各远征入口/返回通过 |
| main 合并 | 88d4dcfeda27aa66740eb85e020d7ca234b36237 / 62ae628270872967708ddf63c45b7590e98d628d | 47273882738 a1 success，FAST+同树复用，不是独立 FULL |
| 文档基线 | 85ac72af087ad25f17e912b249e17a6c96dff16a / 498ec9cbc8eab0d117302b9a9dde68a34604dbe0 | 47273980143 a1 success，FAST，groups=[]；迁移父提交 |

| APK HOTFIX 最终 | b7cf7b91d6233fba9e79b6faad0b8fa0adf4c8af / 8c59a723c2dd1966a9132a3b7b7a2ea73d5e7d97 | #43 merged，47284816430 a3 8项 success；Android 15821959436 四图目视、3 tests、HTTP 更新及覆盖安装通过；Mobile 15820942535、Immersive 15820361973 已核验 |
| APK HOTFIX main | 53285d077066f03099d04c2ea7268fb0944dc5f9 / 8c59a723c2dd1966a9132a3b7b7a2ea73d5e7d97 | 47296374477 首次回查仍在运行，未宣称通过，同树，不是独立 FULL |

CI https://github.com/Frica01/banyu/actions/runs/ + ID；PR https://github.com/Frica01/banyu/pull/ + 编号。实际证据详 DEVELOPMENT「MOBILE POLISH FINAL · 正式冻结」及「APK HOTFIX FINAL · 畅通无阻」。产物 ID 可过期；本轮重新查状态/收据，不重复下载未受影响的已验实图。
- RISK-01 open：实体 iOS/微信/Android、两实体机、厂商输入法/挖孔/手势、长时间发热/内存/真实 GPU、公网网络、真实旧库副本升级/恢复与回滚、长期经济/留存仍未由模拟器证明。
- RISK-02 open：正式 v3 仍旧入口及 GitHub Raw 更新器，独立候选新域未发布；旧服务及存档用户已删除，无兼容迁移。需未来获授权正式签名、网页覆盖安装、公网 TLS/WSS/三件套及真机验收。
- RISK-03 paused：#40/#41 都基于旧 17c3be1597cde5af1644bc4d3fa3cfe865d45a32，候选失败/取消未关闭，且 main 已独立演进；不改其 HEAD，不自动合并或算作 main 已进入累计代码。恢复须新授权、真实累计 diff/冲突、原 FULL。
- RISK-04 blocked：连接器可读写代码/Workflow、PR、查询/重跑，无新 workflow_dispatch 接口；main protected=false、rulesets=[]，历史详细保护 403。Relay 未启用、无保护跨 runner 账本/独立授权；不能同身份 Issue 冒充批准。不得扩大权限、泄露密钥；现有手动工作流或获授权 gh/Codex。
- RISK-05 closed：文档迁移 main 8a357469c6035905568cdc3803aabc3a01d02665 / SMART 47275505470 success，后续独立 FULL 47276403048 a2 success。新候选原生改动 SMART FULL fallback a3 success；签名归档不当作新 SHA 的 FULL。

## 6. 下一步/接力
原 FULL 47364438536 a2 5/7；独立诊断 47369250625 已确认气泡候选不足，原 Android Launcher ANR 与首次 WebView 超时不能混为一谈，按钮未复现。只修气泡 HUD 边缘 fallback，真实样本回放通过。复查实际精准回归、原 44px 与气泡断言，保留新精确 SHA 原独立 FULL 门禁；不得复用旧 SHA 收据或盲目重跑，不合并、不升级、不签名、不部署。

## 7. 历史索引
原 DEVELOPMENT.md 固定 commit 85ac72af087ad25f17e912b249e17a6c96dff16a 全文保留：
- HIST-01 §1–8、§10–Alpha8：产品/工程/数据流、收藏/陪伴、住宅/庭院/外观/宠物/料理/岁月。
- HIST-02 Beta3–4.7.6、RELEASE02–06、R07–R15、STABLE01：动作、美术、性能、实测及旧失败。
- HIST-03 MOBILE II–FINAL、玩家实机反馈、FINAL PATCH、全量横屏选项：手机/双指/导航/结算。
- HIST-04 REBIRTH I–FINAL、MOBILE UX、EXPEDITION I–FINAL、PLAYER FEEDBACK/IMMERSIVE：真实反馈、任务/养殖/探索/成长、联机全屏；REBIRTH-PLAN.md。
- HIST-05 CI REVOLUTION I–III、ANDROID FINAL、APK DELIVERY PATCH、APK HOTFIX/DOWNLOAD II/路径适配、一键登岛：发布、签名、下载、HTTP/分类。
- HIST-06 MOBILE POLISH/FINAL/正式冻结：最终精确图/证据；HIST-07 暂停候选独有历史保存在各 HEAD 的原开发文档及专项 docs，见迁移索引。
- HIST-08 本次 MEMORY REVOLUTION：DEVELOPMENT 末尾与 [迁移索引](docs/history/CONTEXT-MIGRATION-2026-12-04.md)；原 AGENTS 同 blob 归档。未测项不因摘要删除。

- HIST-09 APK V3 / APK HOTFIX · 一键更新：DEVELOPMENT 最新章节；FB-05 实机报告已阻止更新 timeout，网页成功，源码已定位两条源不同，手机网络细节未确认，候选修复已验收合并，公网/实体机待正式 v4。

- HIST-10：用户更正 .cn 替代 .com；见 DEVELOPMENT「DOMAIN MIGRATION · 域名更正」。独立候选 26 项 Java 地址断言通过，公网/完整 Android 未验，不执行远端 CI。

- HIST-11：CI IV 自动调度/手动 FULL 门禁候选；见 DEVELOPMENT 最新章节、docs/CI-REVOLUTION-III.md 附录。未完成迁移验收，不视为 main 已启用。

- HIST-12：APK PIPELINE 独立候选，详 DEVELOPMENT 最新章节；历史 CI IV 已于 b0ca881 合并，实际 FAST/Android Config 成功，FULL 证据阻塞。

- HIST-13：APK V4 最小化 CI，单次项目例外；详 DEVELOPMENT 最新章节。

- HIST-14：APK V4 正式签名归档已完成，见 DEVELOPMENT 最新章节；LIVING WORLD 计划及 I 实际变更见 [docs/LIVING-WORLD.md](docs/LIVING-WORLD.md)。

- HIST-15：LIVING WORLD II，详 DEVELOPMENT 最新章节及 docs/LIVING-WORLD.md。

- HIST-16：LIVING WORLD III，详 DEVELOPMENT 最新章节及 docs/LIVING-WORLD.md。

- HIST-17：LIVING WORLD IV，详 DEVELOPMENT 最新章节及 docs/LIVING-WORLD.md。


## HEART REVOLUTION · 当前候选

## HEART REVOLUTION IV · 岁岁相伴（2026-12-05）
- 独立累计候选 heart-revolution/04-years，父 PR51 341cbe24ed22e1da3a9c0bb18b9a09243b1a3e36；III 47503058833 三作业成功，15 Python+7 Node、8 项真实约会 WS PASS，artifact15925008139 七张图与JSON已下载目视（双人阅读实际、九卡、锁定、错峰回顾，隔离家具/坐标夹具，软件WebGL），II 旧离线加载失败已由实际 HTTP 替代补验；未确认新产品失败，不改前序候选。SOUL 精确FULL47499827566 七项成功历史证据保留，不作为新SHA收据。main 5b8e738abf2dba3475ef85a018343d556024b6b9 不动。
- IV 仅客户端：年度回顾改生活书页，可点击实际有记录的春夏秋冬及未知季节，沿原服务器 timeline/year/season 分页筛选，亦可翻阅全年；空白年份不催促/补写；首末收录按服务器既有顺序展示，单条只展示一次，分类计数默认折叠仅供查阅，年度页码修正为1/1。原时间轴/珍藏/纪念卡/封存信/导出与权限、服务器、存档、协议、奖励均不变；明确来信到期可随时打开、无过期。新增 Node 回归，实际浏览器与原信件 WS 回归待验；共享客户端累计 FULL 保留。
- FINAL 心之归处：仅累计验收 I–IV，复查新专项/实际截图、旧证据闭包和精确候选原 FULL 七项；仅修确认失败项；原门禁满足后冻结，不新增功能、不合并main、不升级、不重打正式APK、不部署。缺新独立 FULL 时经现有手动入口接力，不重复盲跑。

III 详情见固定父提交 341cbe24ed22e1da3a9c0bb18b9a09243b1a3e36 的 CONTEXT.md 及 PR51 账本；SOUL 历史见固定 3fd69bf4418f52d4de91fc83aee57b9db0f2c260 CONTEXT.md、docs/SOUL-REVOLUTION.md、PR48 验收账本。原开放风险与发布门禁保留。

## HEART FINAL · 门禁时序修复（2026-12-05）
- 新独立候选 heart-revolution/05-gate-timing，父 PR52 精确 edc550ce331fa75191490cc7bd97630615c1c0e5/tree f8c4211e119e39e13f89af12263e7d5e9de9957a；原FULL47504305017 attempt2 5/7失败保留。专项47509752007真实固定原产品源码，两作业成功；Android artifact15928626404 原3仪器/4截图、10次健康采样、0 ANR、同证书数据保留通过；Mobile artifact15928012488 3真实568×300会话9/9原断言、36/36命中，3生命周期、12图已目视。见PR52账本7436616409，不替代新SHA FULL。
- 仅测试基础设施：原FULL android 入口执行 emulator-health.sh，有界150s等待真实HOME解析、5次正常焦点与真实HOME输入后5次再验；保留原emulator.sh/Java全部安装、覆盖、3仪器及4图，正式门禁对任何启动ANR或健康失败直接失败，不采用未实际执行过的Launcher恢复分支；保存前后窗口/ANR/屏幕，原API35及30分钟不改。Mobile原完整三视口旅程、原44px/位置/命中布尔及原塔防断言不改；直接接入已验只读生命周期观察与有界12s/连续600ms同场景稳定呈现，在同一JS任务执行原命中断言一次，保存每次结果/失败截图/每视口生命周期。不隐藏遮罩、不修改产品、原22分钟不改。
- 保留原FULL七作业、policy/release-gate精确SHA与触发合同，其他五作业不动；CI基础设施变更需新候选完整独立FULL，旧绿组只作历史证据，不拼接收据。先FAST/实际新FULL，七项全部成功及补验产物检查才正式冻结；用户手动接力若缺dispatch，不自动发布。原PR52和main不改，不升级、不合并、不重打正式APK、不部署。
