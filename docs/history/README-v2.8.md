# 伴屿 2.8 Alpha · 战斗进化
基于 v2.7 Alpha 增量修改，沿用 Phaser、FastAPI、WebSocket、SQLite、本地资源和全部原有玩法。

## 部署
备份旧存档，解压到项目目录，运行 `python deploy.py`。固定 Compose 项目 `banyu`，容器 `banyu-game`，镜像 `banyu:latest`，卷 `banyu-data`，端口 8000。脚本先构建，再停止旧容器、备份数据、删除旧容器并启动。首次迁移如存在多个旧卷须人工确认。不要使用 `docker compose down -v`。
手动升级（仅在已完成固定卷迁移且已备份时）：
```sh
docker compose build
docker rm -f banyu-game
docker compose up -d
```
访问 http://localhost:8000 。

## 更新
- 地下城两个可碰撞石柱：角色、怪物和闪避不能穿过，支持滑动。玩家与敌人的投射物根据首次碰撞顺序被石柱阻挡；普通近战也检查遮挡。范围技能仍采用原有半径规则，可跨遮挡。
- 怪物使用小型可见性图绕柱追击；远程怪物检查直线射界。并非通用复杂地图寻路或完整物理引擎。
- 本人移动的视觉插值加快；战斗客户端根据输入与快照时间最多预测0.10秒，遇障碍停止、收到权威坐标后逐帧校正。没有输入序号重放或完整回滚，未测真实网络延迟。
- 攻击、施法、闪避及受击状态由服务端时间戳驱动，原有角色资源按职业区分配色与外观，并在受击时变色。仍使用旧素材，不是完整独立职业武器和八方向动画。
- 战报记录实际扣除的怪物生命值、有效治疗、实际承伤、护盾吸收（归入承伤者）及击败数；防御塔伤害与治疗归建造者。正常结束战斗后将最近一场战报保存在世界 JSON 内，背包可回顾。主动退出与断线超时暂不写入该战报。原奖励规则不变。旧存档无需迁移表结构。

## 操作
WASD/左摇杆移动，J 自动普攻或鼠标左键/右摇杆手动瞄准，K/E/Q/R 技能，空格闪避，Tab 锁定。副本邀请、四职业和塔防操作沿用 2.7。

## 测试
`python -m unittest discover -s tests -p 'test_*.py'`
`python tests/network28.py`
`python tests/render28.py`（安装 Playwright 和 Chromium，可设置 CHROMIUM_PATH）
详见 TEST-REPORT.md、test-results/v28-*.log、screenshots/v28/。

未验证 Docker 实机部署、真实浏览器双人联机、移动真机、帧率及长期平衡。离屏截图来自实际代码与模拟状态。多房间地图、装备掉落、独立武器与八方向动作暂未开发。
