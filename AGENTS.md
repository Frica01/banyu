# 伴屿 · Agent 接手入口
仓库 Frica01/banyu。先读实际安装最新 Game Dev Studio、[CONTEXT.md](CONTEXT.md)、[项目 Skill](.agents/skills/game-development-workflow/SKILL.md)，再查真实 ref/HEAD/tree、PR/CI/累计 diff、源码和用户授权。缺失/冲突/过期则展开原历史，旧候选沿用原入口，不改待验 HEAD。

- 保留 Phaser、手机横屏全屏（画面铺满、控件避让）、单/双人协议、旧存档/房间/令牌/衣装兼容、服务器权威、私有数据隔离、共享锁/修订及幂等奖励；温馨低压力养成，无强制签到/抽卡/衰减/限时/强制战斗。原创或授权美术。
- [实际 CI 矩阵](docs/CI-REVOLUTION-III.md)、policy.json、plan.cjs、smart.sh 决定门禁：纯 Markdown 无累计待验只 FAST；独立专项按真实覆盖，混合取并集，核心/原生/依赖/未知/CI 迁移 FULL。累计失败/取消不可注销，同完整树及全部所需成功作业才复用，非正式发布凭证；缓存不替代测试。低风险已授权先可执行检查/diff 后交付，滚动开发不等待例行 CI，高风险与依赖合并门禁不绕过。
- 冻结、独立候选、禁止操作优先。禁止强推、不自动部署、不升级版本、不重打/签名 APK，除非明确另行授权。正式生产固定干净 SHA 独立 FULL + release-gate.cjs、真机、备份/回滚及用户批准；APK 遵循实际签名工作流、原包名/证书、递增 versionCode、完整性与三件套。当前 main 固定 https://www.frica01.cn/banyu/、生产禁明文、保留 TLS 验证；debug 独立 HTTP 不变。旧服务/存档已由用户删除，不做迁移。测试独立数据库/卷，不 down -v、不泄漏秘密。
- 实质变化同步 DEVELOPMENT.md 与同分支 CONTEXT；测试报告、README、CHANGELOG 按职责更新。报告实际成果、CI 选择、证据、失败/未测、冻结。纯复查不造提交，未知自身 SHA 待回读。已授权且唯一可定位的下一阶段给具体计划、轻量预演（适用时）及短一键继续；指定验收/发布保留精确限制。冻结无授权不造按钮。

历史：[DEVELOPMENT.md](DEVELOPMENT.md)、[TEST-REPORT.md](TEST-REPORT.md)、[迁移索引](docs/history/CONTEXT-MIGRATION-2026-12-04.md)、[原 AGENTS 全文](docs/history/AGENTS-before-context-2026-12-04.md)。原 3.0 上游 c1452c689ed5b1998688aa87f44c6f63a16e0c47 及项目 references/UPSTREAM-3.0.md 保留；旧“当前”/“最高优先级”不自动复活。

- CI IV 已合并 main：自动 SMART 不启动 FULL，只验证精确独立 FULL 证据并在缺失时失败；新增 android-config host 诊断，原高风险/正式/首次迁移 FULL 不降级。47315577798 FAST/android-config 实际成功，FULL 收据阻塞，尚未正式放行；禁止擅自远端 CI。

- APK PIPELINE 独立候选：正式工作流 auto 版本从已验证归档三件套递增，可手工指定更大值；复用精确独立 FULL gate，不主动运行；当前 v3 不变。未合并、未打包/签名/部署。

- 本次 V4 单次发布例外见 DEVELOPMENT 最新章节，仅固定候选/三项真实成功/auto V4；原全站门禁和通用 V4.7 未改。
