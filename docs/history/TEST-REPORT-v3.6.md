# 伴屿 3.6 Alpha · 实际测试报告

基于 `/mnt/data/banyu-v3.5-alpha.zip` 实际解包并修改。旧版基线 92 项通过；新版本新增 7 项。

| 检查 | 实际结果 |
|---|---|
| pytest -q | 99/99 passed |
| Uvicorn 双 WebSocket | 6 个实际检查点通过：相同快照、共同休息/手账、个人起身、独立旅行/NPC、宠物换场景、持久化 |
| Chromium 离屏渲染 | 桌面 1440×900、手机 390×844；各五场景，无未捕获页面错误；使用明确模拟状态而非真实浏览器联机 |
| OGG 格式 | ffprobe 检查三个 12 秒 Vorbis 音频 |
| Python / JavaScript | 编译及模块语法检查 |
| 浏览器 HTTP | 本地地址访问 net::ERR_BLOCKED_BY_ADMINISTRATOR，未完成真实浏览器端到端联机 |
| Docker、真机、性能、听感 | 未验证（环境无 Docker CLI；未实际手机操作或听取环境音） |

日志 `test-results/v36-unit.log`, `v36-network.log`, `v36-render.log`, `v36-browser.log`, `v36-syntax.log`。

范围限制：环境为程序绘制色调、粒子、简化灯光和摇摆，不是实时物理光照；NPC 为预设路线和简短对话，无复杂日程/委托；宠物使用受限移动及碰撞，无完整寻路；观景为双人位置及简化姿态，尚非真实坐卧动画；无新音乐。新增天气不会改变原数值。固定 Docker 配置和 SQLite 表结构不变。新增服务端环境广播只在有在线玩家且最近没有正常广播时补发，未进行负载/带宽实测。旧存档迁移依赖现有 JSON 默认字段，未在用户真实存档上部署。
