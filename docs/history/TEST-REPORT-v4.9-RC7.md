# 4.9-RC7 测试报告

| 项目 | 结果 |
|---|---|
| Python unittest | 172/172 通过 |
| Node renderer40.test.mjs | 通过 |
| Node audio_rc7.test.mjs | 通过：8种场景声音路由、拒播后手势重试、禁止广播重试、隐藏/静音/战斗清理及淡出计时器清理（模拟 HTMLMediaElement） |
| Uvicorn 双 WebSocket network_rc3.py | 4/4 通过：路径移动、指定入口、共享采集、SQLite |
| Uvicorn 双 WebSocket network48.py | 6/6 通过：森林、居民委托、共享库存、冷却、观察、存档 |
| Chromium / Phaser（模拟传输） | 桌面及手机竖屏九场景，桌面四个小游戏，新室内贴图、牵手行走帧；横屏摇杆、双指移动攻击、点击寻路、全屏及回退全部通过 |
| RC7 新资源 | 6 张底图及 4 张日常图集通过 Pillow 验证；5 段 Ogg 经 ffprobe 验证各 12 秒 |
| 截图 | 34 张实际浏览器 fixture 渲染截图 |

测试中修复地板透明遮罩导致黑线的问题，最终桌面和手机回归均通过。截图不是完整双浏览器实际联机游玩；网络测试独立使用真实 Uvicorn/WebSocket。音频逻辑测试使用模拟媒体对象，ffprobe 核验时长及格式，未进行主观试听或真机播放验证。牵手为新增伸手步态与镜像，不保证手掌精确贴合，也非骨骼同步。治疗粒子为局部新增，未重绘全部技能。尚未完成真实 3D 光照、完整人物/服饰差异化、全局资源加载优化、真实手机/微信、GPU、Docker 部署及完整玩法经济平衡验证。

日志：test-results/rc7-*.log；截图：screenshots/rc7/。
