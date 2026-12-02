# 伴屿 Together Isle 4.9 Stable · 发布验收版

基于 v4.9-RC9 的兼容发布版本。主游戏仍使用 Phaser Canvas/兼容渲染，保留五分钟昼夜、双人联机、六套日常造型、四职业、家园、探索、海岛、小游戏、远征及纪念册。手机横屏优先，摇杆与点击寻路共存，竖屏可玩。未引入新的玩法、Three.js 或运行依赖；原存档字段与碰撞几何不变。Stable 指本轮代码合并与回归通过，正式真机验收仍待完成。

## Windows 一键部署

1. 解压到本地目录，启动 Docker Desktop，确认 Docker Compose v2、Python 3（推荐 3.12）可用。
2. 双击 `deploy.bat`，或在命令提示符执行 `deploy.bat --no-pause`。
3. 健康检查成功后打开 http://localhost:8000 。同一局域网的手机可使用电脑局域网 IP 加 `:8000`，需允许防火墙访问。公网部署应另行配置 HTTPS/WSS 和访问控制，不直接暴露未经保护的测试服务。

Linux/macOS 可执行 `python3 deploy.py`。容器 `banyu-game`，镜像 `banyu:latest`，数据卷 `banyu-data`，端口 8000 不变。已有容器升级前自动备份 `/data` 到工程目录 `backups/<时间戳>/`；拒绝旧容器与指定旧卷不一致、多源冲突或覆盖既有目标卷。复制后检查 SQLite integrity_check、worlds 表和 JSON 对象，失败时中止并尝试启动此前停止的旧容器。新容器健康失败仍需人工排查，并不会自动回滚旧镜像。不要执行 `docker compose down -v`。

## 发布检查与诊断

`GET /healthz` 返回 `{"status":"ok"}` 表示存档表可读且模拟循环任务仍在运行，否则返回 503；不等于所有功能或写入权限均通过验证。首次启动准备 SQLite schema。新版入口使用 `49.stable` 缓存版本。可用 `docker compose ps`、`docker compose logs --tail 100 game` 检查。

在线备份示例（需为新文件名）：

```sh
docker exec banyu-game python backup.py /data/world.db /data/backups/manual-001.db
docker cp banyu-game:/data/backups/manual-001.db ./manual-001.db
```

## 游玩方式

两位玩家使用同一 6–12 位字母数字房间码，分别在自己的设备加入。房间持有者身份由浏览器存储的令牌识别；不要清除站点数据或把同一浏览器配置复制给另一位玩家。手机横屏优先，左手摇杆、右手点击目标，点击地面可自动寻路；竖屏隐藏摇杆。全屏/方向锁定由浏览器支持情况决定，微信/iOS 不保证。电脑 WASD、鼠标、键盘技能。手册 → 旅程指南查看现有玩法；环境音默认关闭，可以自行开启。

## 测试与源码

- `python -m unittest discover -s tests -p 'test_*.py'`：本次 185 项通过。
- `python tests/network_release49.py [RC9源码目录]`：实际旧版本写入、升级、重启检查；不提供旧目录时使用本版执行重启检查。
- `python tests/render_rc9.py`：桌面与触屏 Chromium + 实际 Phaser，使用模拟消息和测试状态。需要 Playwright 和 Chromium，可通过 `CHROMIUM_PATH` 指定可执行文件。
- `node tests/renderer40.test.mjs`、`node tests/audio_rc7.test.mjs`、`node tests/preload_rc9.test.mjs`。
- `requirements-dev.txt` 为测试依赖；资源生成脚本位于 `tools/`，另需 Pillow/NumPy/FFmpeg（仅生成资源时）。旧页面与 Three.js 实验代码保留，不作为正式主渲染器。
- 详细历史说明在 `docs/history/`。本版测试日志在 `test-results/stable-*.log`；历次渲染截图不打入部署包，避免重复体积。最新截图另行提供；测试脚本可重新生成。

## 真机验收（尚未执行）

首次部署、RC9 旧卷升级与备份恢复；两台独立设备同房间；微信/Safari/Android 全屏与横屏，摇杆及两指攻击，切后台再进入；完整四室远征与首领通关、长期经济/奖励平衡；手机 FPS/内存/发热、持续联机及网络断开；真实 Docker 健康失败恢复。测试通过前不将本版描述为全面生产验收完成。
