# 6.0 Alpha 8 · 测试报告

实际执行于当前开发环境：

| 项目 | 结果 |
|---|---|
| Python `unittest discover` | 316/316 通过（旧312、新4） |
| Node 当前版本测试 | 3/3 通过：音频、渲染选择、预加载360个资源条目 |
| `network60a8.py` | 真实双客户端回忆导出、私信隔离、节流及连接继续通过 |
| `network60a7.py` | 真实双客户端历史回归、封存与重启开启通过 |
| `render60a8.py` | 实际 Chromium / Phaser，桌面1440×900、手机模拟844×390；导出下载内容检查、时间轴、写作、纪念册、时光信、回顾和纪念日通过 |
| JS 语法 | `diorama.js`、`engine.js` 检查 |

历史 `preload_rc8.test.mjs` 与 `preload_rc9.test.mjs` 首次运行因写死9/11个旧服饰数量失败；保留历史脚本，现版 CI 使用 `preload60a8.test.mjs` 验证实际15个方向图集和对应行走图集、资源存在性、重复键与过时资源排除。

日志见 `test-results/v60a8-*.log`。渲染脚本使用明确构造的状态和本地资源，与真实网络测试分开。当前环境无 Docker CLI；CI、Docker、Windows、本地真实设备、完整浏览器端到端联机、大规模并发、长期经济和全量美术尚未验收。可选 Origin 规则由单元测试验证；公网鉴权、WSS及反代需在目标服务器验证。回忆导出不含时光信，非完整备份，无导入功能。仍为 Alpha 发布准备，不宣称 Beta 或正式生产验收。


## Beta 3 动作预览测试（Alpha 8 基线）

- Python unittest：316/316 通过。
- Node：8/8 通过（原有 3 个测试入口 + 新增 5 项动作测试）。
- 真实双 WebSocket `network60a8.py`：通过共享回忆导出、私信隔离、节流与连接回归；未新测睡眠协议（本轮不改后端）。
- Chromium/Phaser：桌面 1440×900、手机模拟横屏 844×390（减少动态效果），双人床正/侧向、混合休息、结束动作恢复原人物均通过。使用构造状态，不代表真机或完整端到端验收。
- GitHub 分支为 beta3-animation，尚未合并 main；远端 Beta 1/2 尚未同步。闭眼/完整躺卧美术、全量动作重制仍待完成。


### Beta 3 第三轮动作预览

- 本地 Python unittest 316/316 通过；Node 11/11 通过（3个既有入口、8项动作测试）；`node --check static/engine.js` 与 `static/diorama.js` 通过。
- `python tests/network60a8.py` 通过：双连接、回忆导出、隐私及节流回归；未修改服务端协议。
- `python tests/render60b3.py`：1440×900 桌面与844×390减少动态效果横屏通过。验证正向/侧向床铺、两种自定义造型闭眼（含蝴蝶结与眼镜）、单人退出、纹理恢复、经典正/侧面闭眼纹理、普通待机眨眼及再次睁眼、减少动态效果、牵手共享帧与翻转及结束状态。为实际 Phaser + 构造状态测试，不代表手机真机或浏览器端到端联机。素材回退规则与全部服装组合未逐项主观验收。
- GitHub 直接提交至 beta3-animation；本地与远端 engine.js、动作单元测试的 Git blob SHA 一致。远端 Actions 尚未核实结果；main、Beta 1/2 仍未同步，不标记完整 Beta 3。
