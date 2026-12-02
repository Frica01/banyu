# 伴屿 4.0 Alpha · 新生世界（渲染技术预览）

基于 3.9 的增量开发。此版建立双渲染器基础设施，并提供实验性的 Three.js 海岸家园源代码，**尚未完成或验证实际 Three.js 画面**。没有改变 Python 业务代码、服务端协议、SQLite 结构、游戏数值或五分钟昼夜周期。

## 立即使用（原部署流程）

```bash
python deploy.py
```

保持 Compose 项目 `banyu`、容器 `banyu-game`、镜像 `banyu:latest`、数据卷 `banyu-data`、端口 `8000`。升级前备份数据卷，不删除旧数据。默认 Phaser.AUTO，浏览器允许 WebGL 时尝试 Phaser WebGL（非 Three.js WebGL2），否则 Canvas。旧环境可以选择兼容模式。

## 启用 Three.js 家园实验模式

本交付环境无法访问 npm 仓库，未能将 Three.js 依赖文件打入 ZIP；Chromium 也无法创建 WebGL/WebGL2 上下文。请在具备网络的本地工程目录执行以下命令（需要 Node.js/npm）：

```bash
npm install --ignore-scripts --no-audit --no-fund
npm run vendor:three
python deploy.py
```

固定依赖 `three@0.180.0`。安装脚本将 `three.module.js`、`three.core.js` 及 MIT LICENSE 复制至 `static/vendor/three/`。浏览器运行时只从当前游戏服务器读取资源，不需要访问第三方 CDN。Dockerfile 现有 `COPY static static` 将其打入镜像。普通兼容模式不依赖 npm。如果安装失败，仍可按原流程部署。

游戏内：打开「手册 → 画质设置」，选择「实验 · Three.js 家园」，选择「均衡」或「精致」，点击应用。在支持 WebGL2 的浏览器进入海岸家园、无战斗/邀请/同行/休息状态时尝试启用。开启实验模式后，非家园地图、战斗、社交互动等自动使用 Phaser；回到符合条件的家园重新尝试。设置中显示实际使用的渲染器及错误状态。选择 Canvas/自动模式作为不同基础渲染器需要确认刷新并重新入房；不允许在远征、同行、出海中刷新切换。

## 实现内容

- `static/renderer40.js`：渲染模式选择、持久化、场景选择、加载失败与上下文丢失回退。实验模式显示时暂停 Phaser 循环，隐藏 Phaser canvas，回退时恢复。均衡/精致以约 30/60 FPS 为设计上限，不是实测帧率。
- `static/three-home40.js`：Three.js 正交镜头、以原有 x/y 映射到 x/z 的三维场景、立体建筑/屋顶/岛岸/树木、程序草地与道路纹理、海面 Shader、动态环境光和阴影、窗户发光、薄雾、原有角色贴图和脚底锚点、导航入口及路线、农田/宠物/家具等家园状态同步。这里的代码尚未实际执行成功；美术和模型采用程序生成，人物仍为 billboard 精灵，不是骨骼模型。雨幕、完整社交动作、完整遮挡美术、其它地图均未迁移。地形不改变服务端碰撞，实际视觉与可行走区域须在真机核对。
- `static/engine.js`：兼容渲染器支持 Phaser.AUTO，家园水池增加轻微动态水纹（Canvas/WebGL 共用）。其余地图和业务规则保持原状。
- `static/index.html`/`diorama.js`/`diorama.css`：新增画质弹窗、缓存版本 40.0，弹窗内屏蔽移动；邀请可正常打断画质弹窗。

## 本地验收（Three.js 必做）

1. 安装并 vendor Three.js 依赖，浏览器检查 `canvas.getContext('webgl2')` 可用；控制台无模块、Shader 或资源加载错误。
2. 同一房间两位玩家分别选择 Three.js 与 Phaser；检查站立/移动/换装/农田/家具/桥/宠物/导航坐标一致。
3. 在 5 分钟周期观察清晨、日间、黄昏、夜间，检查材质、阴影、水面及路标清晰度。
4. 进入小屋、森林、海滨小镇、战斗，确认恢复原渲染；回家确认重新启用实验渲染器，避免双 canvas 同时可见。
5. 真实 PC/Android/iOS 微信浏览器记录帧率、输入延迟、发热、显存及资源释放；暂不默认启用 Three.js，直到验证通过。

## 测试

```bash
python -m pytest -q
node tests/renderer40.test.mjs
python tests/network38.py
python tests/render40.py
```

`render40.py` 使用本地资源内嵌的模拟状态，不是实际浏览器 WebSocket E2E。截图位于 `screenshots/v40/`，**全是实际 Phaser Canvas 回退画面，非 Three.js 画面**。详细限制见 TEST-REPORT.md。
