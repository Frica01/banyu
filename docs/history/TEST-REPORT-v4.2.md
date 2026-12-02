# v4.2 Alpha 测试报告（4.1 + 4.2 核心合并）

## 当前执行结果

- `python -m unittest discover -s tests`：120/120 通过（旧版111，新增探索6、信箱3）。
- `node tests/renderer40.test.mjs`：通过，模拟双渲染切换和上下文丢失回退；并非真实 WebGL2。
- `python tests/routes37.py`：1440个坐标与Python碰撞判定一致；七条绕行路径和不可达目的地检查通过。
- `python tests/network41.py`：真实Uvicorn、双WebSocket；6个检查点通过，包含线索与共享洞窟解锁、实际步行进入、单人开箱拒绝、双人奖励与去重、独立退出及快旅限制、SQLite持久化。
- `python tests/network42.py`：真实Uvicorn、先后上线的WebSocket；5个检查点通过，包含离线投递、禁止发送者代读、收件人后续登录并已读、重连、SQLite保存。
- `python tests/render42.py`：实际Phaser离屏Chromium，桌面1440×900和手机390×844尺寸通过；各5张截图，共10张。验证森林、瀑布、洞窟纹理、交互标签、洞窟世界地图、信箱未读标记与输入草稿不会因状态刷新丢失。使用测试状态，并非双浏览器实际联网或手机真机。
- Python compileall、JS语法检查通过。

原始日志位于 test-results/v42-*；截图位于 screenshots/v42/。

## 限制

本轮未实际部署Docker（当前无Docker CLI），未验证真实WebGL2/Three.js、真实手机、双浏览器在线联机、完整历史玩法端到端实战及长期负载；旧111项回归为自动化业务测试，不能等同于所有玩法人工验收。4.1真实网络测试完成于加入信箱前，合并后120项规则测试和两尺寸渲染重新运行；4.2离线信箱真实网络测试在合并后运行。未取得Codex外部代码，不含外部分支合并。
