# 伴屿 v4.9-RC9 测试报告

| 项目 | 实际结果 |
|---|---|
| Python unittest | 178/178 通过（172 旧测试，5 个部署健康状态测试，1 个衣柜集成测试） |
| Uvicorn 双 WebSocket | 15/15 检查点通过：network_rc3 4、network48 6、network_rc9 5 |
| Chromium / Phaser 桌面 | 九场景、四种小游戏、方向动作、遮挡、昼夜、共舞姿态、衣柜、24技能图标与冷却、弹道、受击通过 |
| Chromium 手机 | 九场景、点击移动与避障、重新寻路、全屏及回退、横竖屏切换、摇杆、真实双触点移动与攻击、衣柜六项可视范围通过 |
| Node 检查 | renderer40、audio_rc7、preload_rc9 通过；JavaScript 语法检查通过 |
| 资源 | 28个新增 WebP 经 Pillow 完整性检查；42张实际浏览器截图 |
| 兼容 | main.py 仅调整造型选择/恢复；deploy.py 改善健康确认；其他顶层 Python、world25.js、compose.yaml 与 RC8 一致 |
| Windows 部署 | deploy.bat ASCII/CRLF，健康状态测试模拟 Docker inspect；未在 Windows/Docker 实际部署 |

实际 Phaser 预加载：105项、4,103,928字节；RC8 为103项、3,903,112字节。增加两个日常动作图集（200,816字节）。仅文件统计，不等于带宽/显存/FPS。24个技能图标及衣柜预览是 HTML 图片，不计入 Phaser 预加载。

浏览器使用真实 Phaser/客户端代码及测试状态、模拟消息传输。Uvicorn 网络检查另行真实执行。测试脚本早期因森林内手册隐藏、数字选择器未加引号、模拟传输未持续更新心跳导致断言失败；最终修正测试环境并通过完整回归。战斗截图时间基准亦改为真实时间，避免模拟时钟造成不合理倒计时。衣柜横屏缩小卡片后复测六项完整显示。触屏双指并行使用真实 Chromium 触摸输入，摇杆独立取消使用合成事件。

尚未实际验证 Windows/Docker、手机真机、微信全屏、完整双浏览器端到端联机、真实 GPU、长期经济/战斗平衡与性能。方向性投影为2D效果，共舞仍为逐帧姿势和轻摆，不是三维地形或骨骼动画。原四套造型及 profiles 存档字段保留，新索引4–5在旧页面/实验 Three.js 中降级为旧造型；部署健康失败不自动回滚旧镜像。

日志：test-results/rc9-*.log；截图：screenshots/rc9/。
