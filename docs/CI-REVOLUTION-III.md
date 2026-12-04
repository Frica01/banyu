# 伴屿 · CI REVOLUTION III 项目执行矩阵

规范源：[Game Development Workflow 3.0](https://github.com/Frica01/road-fury-xi/blob/c1452c689ed5b1998688aa87f44c6f63a16e0c47/.agents/skills/game-development-workflow/SKILL.md)，固定 SHA `c1452c689ed5b1998688aa87f44c6f63a16e0c47`，同步日期 2026-12-04；本地完整原文 `.agents/skills/game-development-workflow/references/UPSTREAM-3.0.md`。以本项目真实 Phaser、FastAPI、WebSocket、Docker 架构为准。

| 可证明的变更范围 | 当前 SMART 路由与实际入口 | 边界 |
| --- | --- | --- |
| Markdown/Skill/AGENTS/开发文档 | FAST：plan.cjs、release-gate.cjs 自测与累计 diff | 未验代码取并集 |
| static/apk-download.js、专属 APK 测试 | apk：test_android_download.py、apk_download_live.py，Docker HEAD/GET/hash/cmp、两手机视口、异常/重试、微信/native UA | 不登录、不启动游戏 GPU/模拟器；非公网真机 |
| tests/audio_rc7.test.mjs 独立修改 | audio：Node VM 实际音频函数、模拟媒体对象、PCM 与接缝 | 无 GPU；不是实体播放；生产音频仍在 diorama.js，改核心 FULL |
| 已接入 Node 客户端测试 | client：smart.sh 明列套件、核心 JS 语法 | 未接入历史脚本不冒充已执行；未知路径 FULL 并明确补实际专项 |
| 首页与共享 CSS | apk + immersive + mobile + visual | 共享横屏、触控与 Phaser；游戏文案未独立，不按 Markdown 处理 |
| renderer40.js / three-home40.js / activities.js / details.js | client + visual + mobile + immersive | 默认 Phaser，Three.js 实验保留既有约束 |
| tests/player_live_r15.py | visual + journey | journey 直接 import observe/wait/ready |
| tests/render64rebirth.py | visual：真实 Phaser 离线 fixture 与双客户端浏览器 | fixture 非线上联机，加载真实 APK 模块 |
| tests/mobile_live_r08.py | mobile：真实浏览器触控/滚轮长流程 | APK 短登录不替代完整操作 |
| tests/immersive_live.py | immersive + apk | APK 复用 context/snap；UA 非真机 |
| tests/journey_final.py | journey：真实鲜鱼、两卷剧情及养殖成长 | 不跳过真实入账 |
| 已列业务后端（life.py、combat.py、coastfarm.py、backup.py 等） | backend + journey：Python unittest、实际 HTTP/WS、持久化及主线 | 经济/联机/存档高风险保留原门禁 |
| Dockerfile、.dockerignore、compose*.yaml | docker + apk | 镜像可能影响网页安装包，验证容器隔离及实际下载 |
| deploy 脚本、.env.example、test_deploy_rc9.py | docker：主/预览隔离、数据卷、健康、部署单测 | 不部署生产 |
| main.py、diorama.js、engine.js、核心 world、依赖、CI、android、正式 downloads、未知路径 | FULL | 不凭行级猜测缩小影响 |
| 正式发布 | 固定干净 SHA 独立 FULL：test/visual/mobile/journey/immersive/android/apk + 原真机/手动批准/回滚 | SMART/同树复用不是发布凭证 |

执行入口：.github/ci/policy.json（精确路径、示例、入口清单），plan.cjs（累计 diff、FAST、自测、实际 checkout tree 收据），smart.sh（真实命令），.github/workflows/ci.yml（完整 FULL），release-gate.cjs（生产）。audio 是既有 FULL test 的音频逻辑断言独立 SMART 调用入口，原 FULL test 仍执行同一套断言；没有独立生产音频模块、实际浏览器播放、独立 Effects/Balance/Locale 专项，不宣称这些能力已完成。现有客户端及后端耦合需要保守 FULL/原门禁；只有另行授权才拆分。

每轮实际成果 → 适用动漫概念演示（1–3 张，标明非实机；纯 CI/文档可省略）→ 实际验收与选择原因 → GitHub/版本/APK/部署/遗留 → 已规划下一阶段 2–4 项具体内容、轻量可行性预演及一键继续。无授权下一阶段或冻结则收官，不为排队反复点击，不把示意当证据；保留单/双人协议、旧存档、手机横屏、正式 APK 签名与版本。


## CI REVOLUTION IV · 智能验收（独立候选，尚未启用）
- 自动 SMART 仍以可信 main 成功祖先累计 diff、未知/核心/依赖/原生信任边界保守 FULL、真实同树证据复用为基础。区别：FULL-required 不再自动调用 ci.yml，而是运行短时 FULL evidence required (manual) 作业，检查当前精确干净 SHA 的独立 FULL 及全七项；无有效证据则失败，不冒充绿色，不自动启动 GPU/旅程/模拟器。经授权手动 FULL 成功后可原样复查门禁；普通独立 SMART 专项不受影响。
- 新增 android-config：JDK17 host 编译实际 GameEntry.java、执行原 instrumentation URL 正负向断言及实际 updater base 方法，检查生产/调试网络 XML。只跑 Python+Java，不构建 APK、不启动浏览器/模拟器/GPU；生产域/白名单、更新器等变更属于安全边界，仍 FULL-required，只追加诊断；不把 host 诊断视为原生/公网/正式发布通过。新增专项在原 FULL android 作业内先运行，原全部作业、设备断言、签名与 release-gate 均保留。
- 单独修改 android/tests/check_entry.py 路由 android-config；android/README.md 为纯文档。混合/未知/CI 迁移仍保守，缺基线不猜。自动门禁不会注销 47296526912 a2 failure、47296374477 cancelled；原 FULL 独立手动/tag 入口与签名 gate 不变。
- 首次 CI 迁移仍须原独立 FULL 实际成功后才能宣布启用，当前不合并、不触发远端、不自动部署；用户另行授权。PR 合成 checkout SHA 若需 FULL 且无精确证据会明确阻塞，不伪造证据。旧 #40/#41 继续暂停。
