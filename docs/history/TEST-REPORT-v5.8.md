# 伴屿 5.8 Alpha · 测试报告

## 实施范围
基于5.7增量实现永久共享收藏目录、固定探索点、居民故事、两组情侣造型和家具配色、宠物领巾/玩具、收藏柜/纪念墙、旧存档证据导入及伙伴回顾。保留SQLite表、Phaser、旧房间及部署方式。

## 本轮实际验证
| 检查 | 结果 |
| --- | --- |
| `python -m unittest discover -s tests -p 'test_*.py'` | 245/245，含原237项与新增8项 |
| `python tests/network58.py` | 5个真实Uvicorn+双WebSocket检查点通过：共享解锁、独立换装、距离与去重、共享装饰与修订拒绝、重启持久化 |
| `python tests/render58.py` | 桌面1440×900、模拟横屏844×390通过；实际Chromium/Phaser Canvas，显式状态及WS传输fixture；收藏UI、造型、家具、宠物、陈列、探索点与操作协议，无JS错误 |
| `node --check static/diorama.js`、`node --check static/engine.js` | 通过 |
| `node tests/renderer40.test.mjs` | 通过 |

新增单元测试覆盖50条目录、永久收录与旧证据、距离与居民故事、关联解锁、无额外资源、陈列权限/重复/修订、纪念卡副本、宠物饰品和家具风格。日志位于 `test-results/v58-*.log`。旧版本测试报告保留于 `docs/history/`。

## 局限
当前环境的Chromium直接本地HTTP访问被管理员策略拒绝（`ERR_BLOCKED_BY_ADMINISTRATOR`），因此浏览器走离线资源渲染与显式fixture；真实网络由独立脚本验证，并非真实浏览器端到端联机。未实际执行Windows Docker构建、手机/微信/Safari真机测试、长期多人联机及经济/留存验收。新增素材基于现有原画调色与程序小图，不是全新发型、骨骼动画或完整宠物衣橱。陈列固定三格、一张插画纪念卡，不是真实照片。继续作为Alpha发布。
