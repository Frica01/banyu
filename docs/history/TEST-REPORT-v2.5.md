# 伴屿 2.5 Alpha 实测报告

## 远征职责与结算调整

- 本地 23 项 Python 测试通过，覆盖剑卫单体斩击、范围旋刃、术师远程灵矢、回春治疗、倒地救起及装备影响。胜利和失败均有自动回家回归。
- 真实 Chromium / Firefox 完成三波，验证只发放一次 35 金币和 5 材料。结算界面显示倒计时，两端自动回家，而且能立即开启下一局。
- Playwright 检查两个角色各自的招式名称、四种能力的跨端同步、场景切换时清除旧提示及 Pixel 7 触屏。复跑新手引导、经典玩法、首领预警和 SQLite 重启恢复。
- 最终 Docker 镜像在隔离存档上通过双浏览器联机回归。固定容器已重建；8000 端口和容器内服务端文件与工作区一致。[本次备份](backups/20261201-134344/world.db) 与在线存档均通过 SQLite 完整性检查，各保留 2 个房间。

[剑卫旋刃](screenshots/banyu-25-vanguard.png) · [术师回春](screenshots/banyu-25-support.png) · [远征结算](screenshots/banyu-25-expedition-result.png)

## 走路与登岛引导调整

`tests/play_guidance.py` 通过真实页面验证走路时会切换迈步帧、停下后回到站姿、提示背景和字号、桌面引导推进、手机摇杆与播种、收起与再次查阅。复跑了 20 项 Python 测试、Chromium / Firefox 双人联机、遗迹三波通关、经典玩法及首领预警渲染。

固定容器已重建，8000 端口的页面、脚本、样式及四套走路素材与工作区一致。本次 [升级前备份](backups/20261201-131205/world.db) 与在线存档均通过 SQLite 完整性检查，各保留 2 个房间。

[走路与花圃高亮](screenshots/banyu-walk-desktop.png) · [桌面登岛引导](screenshots/banyu-guide-desktop.png) · [移动端顶部提示](screenshots/banyu-notice-mobile.png)

## 2.5 Alpha 基线

验证日期为 2026-12-01。环境为 Windows、Python 3.12、Docker Desktop Linux 容器和 Playwright 1.50.0。桌面联机使用两个独立浏览器进程，移动场景使用 Chromium 的 Pixel 7 触屏配置。

| 验证 | 实测结果 |
| --- | --- |
| Python 回归 | `python -m unittest discover -s tests -v` 20/20 通过。覆盖旧存档迁移、碰撞、活动、协作奖励、塔防、首领预警与伤害、胜利一次性结算、装备与徒步持久化。Windows 基线用例原先未显式关闭夹具 SQLite 连接，已修复。当前 Starlette 仍提示旧版 TestClient 的 `httpx` 适配弃用。 |
| JavaScript | 逐一通过 `node --input-type=module --check` 检查 `static` 的顶层 JS 模块。 |
| 本地双浏览器 | `tests/browser_e2e.py` 通过。Chromium 和 Firefox 使用真实 HTTP 与 WebSocket，覆盖单人远征受限、徒步、拥抱、花圃播种及成熟收获、塔防建塔升级、遗迹技能和闪避、换设备后恢复身份及存档。临时服务重启后恢复房间资源和徒步进度。 |
| 遗迹三波实战 | `tests/play_dungeon.py` 通过。Chromium 和 Firefox 通过真实键盘操作完成三波，确认双方共享 35 金币、5 材料及一次胜场结算。 |
| 移动端 | Pixel 7 模拟中通过双轴摇杆、松手停止、探索材料跨端同步、触屏进遗迹、闪避及回家。验证页面宽度、检查 Phaser 和美术响应、检查本地技能 OGG 请求及浏览器解码。 |
| 经典玩法 | `tests/smoke.py` 通过，两个独立上下文用真实 WebSocket 移动、修桥并同步奖励。 |
| 首领渲染夹具 | `tests/render_fixture.py` 通过。实际 HTTP 加载新版项目及素材，向两个视口注入确定性首领预警状态，断言存在红色预警像素。 |
| Docker 隔离回归 | 从 `banyu:latest` 启动临时 QA 容器，使用内存存档和随机本机端口。真实执行 `tests/browser_e2e.py --url …` 且通过。测试容器已停止并自动清理。 |
| 固定 Docker 部署 | 已构建并启动 Compose 项目 `banyu` 的 `banyu-game`，镜像为 `banyu:latest`，挂载 `banyu-data:/data`。8000 端口返回新版页面、渲染脚本和本地资源，抽查内容与工作区一致。启动前没有旧游戏容器。原 8000 占用进程退出后，继续启动先前已创建的容器。 |
| 既有 SQLite | 部署前备份至 [world.db](backups/20261201-124910/world.db)。备份和在线数据库均通过 `PRAGMA quick_check`，各含 1 个房间。对比确认公开世界状态和已保存角色数一致。在线文件在有实际 WebSocket 连接后字节校验和与备份不同。 |

实看了桌面家园、移动家园、建塔、遗迹及首领预警画面。首轮截图显示地图边缘突兀、地标材质割裂、塔等级与角色名挤在一起。修复后重新执行渲染及联机验证。

- [登岛页](screenshots/banyu-25-lobby.png) · [桌面家园](screenshots/banyu-25-desktop.png) · [移动家园](screenshots/banyu-25-mobile.png)
- [塔防真实联机](screenshots/banyu-25-defense.png) · [移动模拟真实联机](screenshots/banyu-25-mobile-dungeon.png)
- [首领预警桌面夹具](screenshots/banyu-25-boss.png) · [首领预警移动夹具](screenshots/banyu-25-boss-mobile.png)

手机验证使用浏览器仿真。尚未测量真机性能、外网延迟或扬声器播放体验。双浏览器通关由自动化脚本操作。

## 历史记录 · 2.4 世界重塑
- Python unittest discover: 20/20 通过，见 test-output.txt。旧 SQLite ResourceWarning 仍存在。
- Node ES module syntax check: diorama.js, world24.js 通过。
- Chromium 离屏夹具：1440×900、390×844、塔防、首领四种场景均无 pageerror；桌面及移动夹具验证徒步按钮在两人到达时可用、下一路标未到达时禁用，并验证进度文字。见 render-output.txt 和 screenshots/。
- 图像通过内联本地 SVG/PNG 与模拟游戏状态渲染，非真实 HTTP/WebSocket 端到端。
- 未验证 Docker 实机、手机真机、音频、帧率、公网延迟。服务器、存档结构、固定容器配置未改。
- 地表纹理为本地程序生成 PNG，地形高差仅为视觉装饰，未引入成熟商业资产或物理高度。人物及建筑仍沿用 2.3 SVG。
