# 伴屿 v2.6 Alpha · 战斗与羁绊

基于用户上传的 2.5 工程增量开发。保留 Phaser 及本地资产、FastAPI / WebSocket / SQLite、经典家园玩法、固定 Docker 名称。原版说明见 README-v2.5.md。

## 升级

在解压目录执行 `python deploy.py`。脚本沿用上一版：识别旧容器和数据卷、构建镜像、停止并备份旧存档、删除旧容器、启动新版。Compose 项目 `banyu`，容器 `banyu-game`，镜像 `banyu:latest`，卷 `banyu-data`，端口 8000，数据库 `/data/world.db`。不要执行 `docker compose down -v`。实际 Docker 环境未验证，请先备份存档。

## 本版玩法

- 牵手、拥抱、同行、远征及结束远征统一邀请协议；15 秒邀请、60 秒准备、双方确认后 3 秒倒计时，拒绝/取消/超时。远征选择职业不限房间编号。退出进行中的远征需伙伴确认。
- 剑卫、游侠、元素师、灵愈师，各有普攻、三个技能、终极技能和闪避。灵愈师回血、持续治疗、护盾、减伤、攻击及移速增益，终极技能可复活附近倒地伙伴。效果范围320世界单位；护盾与增益有服务器端有效期。
- 远程投射物在服务端逐步推进，线段与目标碰撞检测，首次命中或超出范围消失；不再于攻击发起时直接扣血。支持自动索敌、目标锁定和独立攻击方向。怪物术士也有真实远程弹道，普通近战怪有攻击预警。
- 断线后战斗暂停30秒，玩家重新连接可保留进度及剩余时间，超时按失败处理。战斗状态为进程内临时状态，服务重启不会恢复进行中的副本；永久奖励与家园存档仍使用 SQLite。

## 操作

桌面：WASD/方向键移动，长按 J 自动普攻，鼠标左键瞄准并连续攻击，Tab 依次锁定/取消目标，K/E/Q 技能1/2/3，R 终极，空格闪避。家园 E 交互，Q 确认徒步路标。

手机：左摇杆移动，右摇杆控制射击方向并持续攻击，点选敌人锁定，技能及闪避按钮独立。真机多点触控手感仍待验证。

## 测试

`pip install -r requirements-dev.txt`

- `python -m unittest discover -s tests -p 'test_*.py' -v`
- `python tests/network26.py`（启动临时 Uvicorn 端口8766，真实两个 WebSocket）
- `CHROMIUM_PATH=/usr/bin/chromium python tests/render26.py`（离屏，模拟状态）
- `python -m playwright install chromium` 后 `python tests/browser26.py`（真实双浏览器；使用独立临时库和端口8765；当前环境访问被阻止，未通过）。Windows PowerShell 可设置 `$env:CHROMIUM_PATH='实际浏览器路径'`，不设置则使用 Playwright 自带浏览器（browser26.py）。

测试原始输出见 test-results/，截图见 screenshots/v26/。

## 限制

尚未实现完整八方向角色动画、独立四职业模型、独立攻击动作资源、完整障碍物寻路与投射物墙体碰撞、客户端预测回滚、多阶段 Boss 或多塔种。游侠仍使用原角色外观，部分技能为基础范围或弹道实现；净化仅预留简单慢速状态移除，并未建立完整玩家负面状态体系。当前固定数值尚待真实双人平衡测试。画面沿用2.5资产，重点改动交互和战斗HUD，不是完整美术重制。Docker、真机、双浏览器端到端及帧率仍待验证。
