# 3.5 Alpha 验证报告

## 实际执行

- `python -m pytest -q`：92/92 通过（3.4 旧版 85 项 + 7 项新增）。
- `python -m unittest discover -s tests -p 'test_*.py'`：92/92 通过。
- `python tests/network35.py`：真实 Uvicorn、两个 WebSocket、临时 SQLite，10 个检查点全部通过。真实移动输入完成家园→森林→山脉→小镇；独立旅行、个人到访记录、快速旅行；双人指定岛屿出海，登陆、限制单人传送、共同登船、第二座岛屿探索、共同返航、持久化。首次运行在连续登陆/登船请求的 .15 秒冷却中超时，测试加入 .2 秒间隔后完整通过；保留首次失败日志。
- `python tests/render35.py`：桌面 1440×900、手机 390×844 的真实 Phaser/Chromium 离屏渲染成功，8 张截图，无页面异常；验证地图打开、选择森林导航、两张新区域背景及岛屿返程提示。使用模拟状态，不是联网实战。
- Python 编译、JavaScript 语法检查、ZIP 完整性检查。

## 主要新增规则覆盖

入口位置校验及山脉解锁；自动跨入口、避免重复跳图；个人已到访陆地快速旅行、海岛禁止传送；挑战或邀请中禁止切换；入口和落点可通行、区域障碍物；指定岛屿和同航程双岛切换及防重复采集；路标重复奖励限制。

## 限制

本轮未执行 Docker 实际构建/部署（无 Docker CLI）、双浏览器真实联网端到端、手机真机、长时间性能测试或完整人工游玩。场景为程序绘制基础美术，导航为入口直线方向提示而非避障自动寻路；独立区域切换非无缝加载。未实现昼夜天气、NPC 日程或全新角色动作。

日志：`test-results/v35-unit.log`、`v35-unittest.log`、`v35-network.log`、`v35-network-first-attempt.log`、`v35-render.log`、`v35-syntax.log`。截图在 `screenshots/v35/`。
