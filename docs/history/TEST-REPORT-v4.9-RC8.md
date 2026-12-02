# 4.9-RC8 测试报告

| 项目 | 结果 |
|---|---|
| Python unittest | 172/172 通过 |
| Node renderer40.test.mjs | 通过 |
| Node audio_rc7.test.mjs | 通过（模拟媒体对象） |
| Node preload_rc8.test.mjs | 103 项资源键唯一、文件存在，9 套新版动作图集加载，指定旧资源不预加载 |
| Uvicorn 双 WebSocket network_rc3.py | 4/4 通过 |
| Uvicorn 双 WebSocket network48.py | 6/6 通过 |
| Chromium / Phaser | 桌面与手机竖屏九场景，四个小游戏，角色方向及牵手帧，遮挡、昼夜、受击反馈、全屏回退、横屏摇杆、双指移动/攻击均通过；桌面四职业施法和三种弹道专项通过 |
| 新资源 | 17 个 WebP 经 Pillow 完整性检查 |
| 兼容 | 顶层 Python 文件、world25.js 与 RC7 逐字节一致 |
| deploy.bat | ASCII/CRLF、脚本引用、失败返回码和无暂停开关静态检查通过；未执行 Windows 或 Docker |

实际 Phaser preload 调用：RC7 154 项，9,728,426 字节；RC8 103 项，3,903,112 字节。仅统计文件体积，非实际带宽、显存或帧率测试。旧素材保留以供旧版页面。浏览器运行使用本地游戏代码及模拟状态；双 WebSocket 独立使用真实 Uvicorn。技能专项首次断言使用了错误的测试弹道 ID，修正后完整桌面测试通过。未完成真实手机、微信全屏、完整双浏览器端到端、GPU、Docker 部署及长期数值平衡验证。未重绘全部技能图标、完整地形空间层次和双人骨骼动作。新增造型沿用既有换装选项，不增加服饰背包系统。

日志：test-results/rc8-*.log；截图：screenshots/rc8/（其中 character-preview.png 为素材拼图，其他 35 张为实际浏览器测试状态截图）。
