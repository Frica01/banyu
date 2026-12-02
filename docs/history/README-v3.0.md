# 伴屿 v3.0 Alpha · 品质重构（第一轮）

基于 v2.9 实际源码增量开发，继续使用 Phaser 3.90、FastAPI、WebSocket、SQLite。保留四室远征、经典三波、塔防、个人装备、职业流派与家园存档。此版本为品质改进候选原型，非正式成品。

## 部署
升级前备份。解压至项目目录，执行 `python deploy.py`。固定 Compose `banyu`、容器 `banyu-game`、镜像 `banyu:latest`、数据卷 `banyu-data`、端口 `8000`。已完成存档迁移且已备份的用户也可执行：

```sh
docker compose build
docker rm -f banyu-game
docker compose up -d
```

访问 http://localhost:8000，不要删除数据卷。未修改 SQLite 表结构。Docker 实际执行尚未验证。

## 新版内容
- 游侠使用独立持弓站姿与派生四帧姿态图集；原其他职业继续使用旧有不同配色的剑士/术师。远程投射物按职业配色，箭矢有独立几何描绘，技能释放朝向与瞄准方向同步。
- 四室远征各有独立本地 WebP 地面纹样和配色（同源遗迹背景二次制作，而非全新墙体/地图几何）。原经典地图不变。
- 24 个职业技能图标、4 个角色头像、3 种装备图标；HUD 展示房间进度、队友血量/护盾/Buff、首领血条和实时战场雷达。雷达黄色自身、青色伙伴、红色敌人、灰色障碍物，绿色出口、金色防御塔。
- 已装备武器、防具、饰品的独立栏位与品质边框；掉落卡片进入动画，只展示已由服务端结算的物品。保留旧装备操作和奖励规则。
- 队伍 HUD 节点复用，避免每次服务器广播重建头像及血条 DOM；未做性能基准，不能保证实际帧率变化。
- 手机适配技能图标和塔防工具栏高度，离屏验证瞄准摇杆无遮挡。实际触控尚未验证。

## 资源与测试
`tools/art30.py` 可重新生成派生素材（Pillow、CairoSVG 仅为离线开发依赖，运行时不需要）。原美术与音频来源见 `static/art/v25/SOURCES.md`。新增图标、纹样、弓形素材由本地脚本生成，未引入外部资源。完整角色动作仍未重制。

测试：`python -m unittest discover -s tests -q`；`python tests/network29.py`；`python tests/render30.py`（Playwright 和 Chromium）。真实双浏览器测试 `CHROMIUM_PATH=/usr/bin/chromium python tests/browser26.py` 在当前环境被管理员策略阻断。详见 TEST-REPORT.md 与 test-results/v30-*.log。历史玩法详见 README-v2.9.md。
