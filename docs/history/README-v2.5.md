# 伴屿 Together Isle · 2.5 Alpha「潮汐之间」

两位旅人共享一座海岛。播种、收获和探索积累金币及材料，可以升级家园与装备，然后一起进入地下遗迹或守卫水晶。

首次登岛时会显示移动、播种和邀请伙伴的引导。跟着第二步的金色地图标记找到花圃。收起后可在顶部点「玩法」查阅操作，行动结果也会在画面上方显示。

## 2.5 的玩法和架构

- `/` 使用本地 Phaser 3.90.0 Canvas 场景渲染海岸家园、地下遗迹和海岸防线。固定斜俯视、按落脚点排序、人物和敌人位置插值。角色使用本地精灵，行走、法术、普攻和闪避使用精灵位移、倾斜及特效表现。
- 桌面用 WASD 或方向键移动，E 交互，Q 确认徒步路标，J 普攻，K 技能，空格闪避。手机用左侧模拟摇杆移动，右侧交互和技能按钮操作。手机手册可收起。双人进入同一房间需要不同浏览器配置文件或不同设备。
- 走近花圃播种或收获。每株成熟需要 18 秒，每朵收获 5 金币。走近已解锁区域可探索。手册提供拥抱、牵手和结束同行，双方靠近后依次确认同一互动。相册、室内布置、小游戏等入口保留在经典玩法。
- 两位旅人在线时可远征。首位登岛者担任剑卫，普攻「斩击」打击近处单个敌人，技能「旋刃」攻击周围敌人并击退普通怪物。第二位担任术师，普攻「灵矢」远程打击单个敌人，技能「回春」治疗自己与附近队友，也能救起倒地队友。换装独立于远征职责。装备每级增加 3 点普攻，以及 3 点旋刃伤害或回春治疗。
- 在塔防中，靠近已有塔可升级。首领攻击带有预警圈，闪避窗口由服务端计算。通关奖励为 35 金币和 5 材料，只结算一次。胜利或失败都会在结算后 6 秒同步回家，也可点「立即回家」。回家后可以再次开始远征。
- `main.py` 继续托管 FastAPI、房间 WebSocket 和 SQLite。`activities.py` 管理活动、探索及互动，`combat.py` 判定战斗和奖励。`static/diorama.js` 管理输入与 HUD，`static/engine.js` 负责 Phaser 场景。沿用既有存档格式、角色令牌和经典玩法路由。
- 美术、引擎与战斗音效随镜像本地分发。具体资产来源、授权和生成记录见 [SOURCES.md](static/art/v25/SOURCES.md)。

## 本地开发与验证

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m playwright install chromium firefox
New-Item -ItemType Directory -Force .local | Out-Null
$env:GAME_DB = "$PWD\.local\dev-world.db"
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8765
```

开发服务是 `http://127.0.0.1:8765`。下列脚本各自使用临时存档。测试覆盖范围和实测记录见 [TEST-REPORT.md](TEST-REPORT.md)。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe tests/browser_e2e.py
.\.venv\Scripts\python.exe tests/play_dungeon.py
.\.venv\Scripts\python.exe tests/smoke.py
.\.venv\Scripts\python.exe tests/render_fixture.py
```

## Docker 升级

固定 Compose 项目 `banyu`、容器 `banyu-game`、镜像 `banyu:latest`、数据卷 `banyu-data`、端口 `8000`，数据库位于 `/data/world.db`。`python deploy.py` 先构建镜像，再停止已识别的旧容器、备份卷至 `backups/`、删除旧容器并启动新容器。避免执行 `docker compose down -v`。已有存档时，应以 `deploy.py` 升级并保留备份目录。

本机已有 `banyu-data` 和其他历史卷，重跑升级时应明确指定固定卷。如果 Docker Desktop 自定义构建器卡在拉取 BuildKit，可以使用已运行的内置构建器。部署后通过 `docker compose ps` 检查状态，游戏地址是 `http://localhost:8000`。

```powershell
$env:COMPOSE_BAKE = 'false'
$env:BUILDX_BUILDER = 'default'
$env:BANYU_OLD_VOLUME = 'banyu-data'
python deploy.py
docker compose ps
```

真实浏览器回归也可指向隔离实例。应为隔离容器配置临时 `/data`，避免测试房间写入固定存档卷。

## 历史版本

以下是 2.1–2.4 的发布记录和当时的验证范围。

### 伴屿 2.1 · 微缩世界 Alpha

#### 当时的部署流程
解压到独立目录，运行 `python deploy.py`（Windows），或 `bash deploy.sh`（Linux）。脚本先检查 8000 端口的 Compose 服务身份，构建镜像，停止识别出的旧容器，备份旧卷到 backups/，首次迁移到固定卷 banyu-data，然后删除旧容器、启动新容器。不要执行 down -v。Docker 容器 banyu-game，镜像 banyu:latest，Compose 项目 banyu，存档 /data/world.db。若多个候选卷，设置环境变量 BANYU_OLD_VOLUME 指定来源；若目标卷已存在且与旧卷不同，脚本拒绝覆盖。旧卷不会删除。Docker 实机未验证；建议先手工备份已有卷。若启动失败，可修复后重新执行 compose up -d，备份及旧卷仍保留。

首次全新部署可直接 `docker compose up -d --build`；之后同名容器也可由 Compose 重建。访问 http://localhost:8000。公网需自行配置 HTTPS/WSS、防火墙及访问控制；房间码不是强身份认证，避免开放给不可信用户。仅支持单进程服务端。

#### 当时的操作说明
创建房间后邀请伙伴，两个不同浏览器配置文件或设备使用同一房间码（同一浏览器配置文件共享角色令牌）。WASD 移动，E 交互，J 普攻，K 技能，空格闪避。手机使用方向键和技能按钮。地下遗迹与守卫水晶需要两位在线；前者三波怪物含首领，后者可消耗两点物资建塔（最多三座），水晶归零失败。玩家 A 近战，玩家 B 远程范围判定及治疗；技能自动选取范围目标，非手动瞄准；闪避位移与短暂无敌。胜利奖励 35 金币、5 材料，服务端仅结算一次。任一玩家掉线结束当前战斗；长期存档保留。退出副本返回家园。旧家园装饰、宠物、相册等功能通过经典玩法入口；原 3D 模式在 /reborn.html。

#### 当时的架构与范围
FastAPI、SQLite、WebSocket 延用旧版。combat.py 服务端固定间隔更新；static/engine.js 为独立自编 Canvas 精灵渲染模块，深度排序、固定斜视投影、移动插值。static/art 是原创本地 SVG 精灵，四套衣装、四方向、四步态帧；非精细预渲染 3D 美术，也非 Phaser。前端使用 DOM HUD，无额外网络资源。地图碰撞沿用旧版规则，装饰与树木并非全部碰撞体，背包仅展示共享资源收藏，未有装备装备栏。塔防与地下城为首个原型，不含复杂关卡和物理投射物。战斗中断不保留进度。

#### 当时的测试报告
`python -m unittest discover -s tests -v`。浏览器离屏测试需要安装 playwright 和 Chromium，运行 `python tests/render_fixture.py .`。此脚本使用内联实际页面代码与本地素材、注入模拟状态，不代表实际 HTTP/WebSocket 浏览器端到端通过。详见 TEST-REPORT.md。

### 2.2 遗迹与守望（Alpha）

在2.1上增量开发。固定容器 banyu-game、镜像 banyu:latest、数据卷 banyu-data，数据库 /data/world.db。升级前备份，运行 `python deploy.py`；已迁移固定数据卷后也可 `docker compose up -d --build --force-recreate`。不要删除数据卷。

- 地下城首领有1.1秒范围攻击预警，半血后扩大攻击范围；红圈内受到24伤害，可走位或利用闪避无敌避开。
- 三种普通怪物移动速度有区别；范围技能击退非首领怪物，新增伤害数字。
- 塔防每进入后两波补充2物资，靠近防御塔可消耗2物资升级，最高三级。
- 家园背包装备强化最高5级，每级增加3点攻击和技能伤害；第n级消耗15n金币及2n材料，按玩家槽位保存。旧存档默认0级。战斗中不能强化。
- 首次点击页面后允许 Web Audio 合成音效，可关闭。海岸线略作修饰，怪物色彩区分。没有新的精细角色资产或完整装备掉落系统。
- 20项单元/集成测试与4种离屏渲染夹具通过；见 TEST-REPORT.md。Docker、真机、实际音频及浏览器联机端到端未验证。

### 2.3 光影之境（Alpha）
- 重绘两种屋顶、带阴影和瓦片的木屋、两种植被、柱子、火盆、三类家具。家具正确呈现，不再用岩石或树木替代。
- 地面增加细节，地下遗迹与塔防有独立色调、石砖边缘与火光；攻击增加粒子反馈；技能冷却显示数字；大距离位置变更不再缓慢插值。
- 保留 2.2 战斗规则、数据结构和固定 Docker 配置。运行 `python deploy.py` 备份并删除重建旧容器，或固定名称迁移完成后 `docker compose up -d --build --force-recreate`。
- 仍为自制 SVG + Canvas 2.5D，未引入高质量外部资源、真实弹道、独立角色攻击动画或背景音乐。美术为增量改善，不是商业级重制。

### 2.4 Alpha — 世界重塑（增量版）
- 本地 PNG 草地、海面、石材纹理，独立 WorldArt 模块，北部丘陵视觉层次。
- 主世界显示下一处徒步路标、距离、完成次数；两人到达后按 Q 或点击确认。沿用原服务端 trail_check，首次奖励 20 金币。
- 主世界恢复换装按钮。原有战斗、存档和 Docker 固定名称保持不变。
- 纹理生成脚本 static/art/terrain.py 仅开发时依赖 Pillow 和 NumPy，部署无需安装。
- 部署仍用 python deploy.py；已迁移固定数据卷时可 docker compose up -d --build --force-recreate。
- 本版非商业级美术重制，详细限制及实测见 TEST-REPORT.md。
