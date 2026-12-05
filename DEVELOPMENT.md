# 伴屿 · 开发与维护文档

> 当前维护阶段：ANDROID FINAL · 随身伴屿（正式 APK 已交付，功能冻结，维护模式；生产发布仍遵循独立门禁）；运行时 R15 / bugfix15，Beta 4.7.6 美术系列及 6.0 Alpha 8 底层功能保留。本文随源码更新，是后续开发的技术入口；产品原则见 `docs/PRODUCT-DIRECTION.md`，游玩与部署见 `README.md`，实测范围见 `TEST-REPORT.md`。

## 每轮交付报告（强制，2026-12-03）

每一次开发、修复、复查、验收和冻结结束时，必须在对用户的最终回复中主动说明 **本轮实际完成了什么**，不得只报告 CI 状态、提交号或下一步按钮。先说成果和玩家能感受到的变化，再列技术与验收证据；篇幅与改动规模匹配，小修简述、大版本分模块说明。

- **本轮已完成**：列出实际完成的功能、修复、优化或文档变更，指出原问题、处理方式、具体结果及玩家体验（如仅测试或文档变更，明确没有产品体验变化）。不把计划、未执行操作或上轮成果冒充本轮完成。
- **实际验收**：区分已实现、已测试通过、已合并、已交付、已部署；注明测试范围、真实日志/截图/产物、CI ID 与对应 HEAD。运行中、失败、未测及真机限制如实列明。
- **交付与接力**：提供真实提交/PR/产物链接、main 状态、剩余阻塞、下一步和必要的一键继续入口；保持已有冻结/不部署/版本约束。已收官则明确结束，不擅自扩展阶段。
- **开发文档留痕**：每轮实际开发或修复同步 DEVELOPMENT.md（项目开发文档）的本轮成果、原因、范围、验证证据与未完成事项；纯 CI 复查不为写日志反复提交、重触发验收，在最终回复记录并于下一次必要文档更新合并归档。规则不得成为绕开验收或额外重复 CI 的理由。

固定报告顺序：**完成了什么 → 验收结果 → 交付状态及剩余事项**。即使本轮没有代码改动，也须明确完成的检查及未改动的范围。

本次规则更新仅修改本开发文档和仓库 Game Development Workflow Skill，不涉及游戏代码、数值、版本、存档、联机、Android 外壳或部署；正在运行的 ANDROID FINAL 验收保留原 HEAD，不为纯文档规则重启其 CI。

## 1. 产品与实现约束

- 温馨、养成、碎片化、异步共建优先；不加入付费抽卡、强制连续登录、收藏衰减、限时绝版或强制战斗。收藏不是经济奖励。
- 主线仍为 Phaser 2D、五分钟世界昼夜、手机登录前强制横屏。Three.js 和旧版入口保留但不作为维护主线。
- 两个槽位共享世界存档；各自独立控制、穿戴与接收私有回顾。涉及共同世界的更新由服务器决定，不信任客户端传来的位置、解锁、金额、旧修订号。
- 版本升级默认保持已有房间、玩家令牌、服装编号、SQLite 表和 Docker 数据卷兼容。不得以重置存档代替迁移。

## 2. 工程导航

| 路径 | 职责 |
| --- | --- |
| `memories60.py` | A7时间轴归档、纪念册、封存信、分页及按身份读取 |
| `hearth60.py` | A6共享料理、餐桌双份、生活姿势、距离与修订校验 |
| `tools/art60a6.py` | 原创程序绘制8张料理WebP和5个合成生活OGG |
| `appearance60.py` | 个人穿搭配置、白名单、修订号、旧造型与持久化 |
| `tools/art60a4.py` | 57帧组合底图、透明配饰、4帧高清预览生成 |
| `yard60.py` | 独立小院、共享格位、四季景观、花坛与双座位、权限/碰撞/修订号 |
| `tools/art60a3.py` | CairoSVG/Pillow 生成原创四季背景及14个庭院图像资源 |
| `decor60.py` | 房间独立外观、0/90朝向、共享实体储物箱、双修订号写入校验 |
| `tools/art60a2.py` | Pillow/NumPy 生成独立外观层和方向家具图 |
| `house60.py` | 独立住宅扩建、房间数据、布局/通道校验、主题、家具交互 |
| `tools/art60.py` | 新厨房工作台透明 WebP 素材生成 |
| `main.py` | FastAPI、WebSocket 房间、身份槽位、模拟循环、锁、状态广播、SQLite 加载/保存/健康检查 |
| `life.py` | 生活资源、家园家具、共同花园、花束及生活交互 |
| `exploration.py` | 航海、钓鱼、海岛、宠物及寻宝、旅行手账 |
| `navigation.py` | 场景连接、解锁与地图导航 |
| `atmosphere.py` | 昼夜/天气、居民位置、自然观察、环境状态 |
| `companionship.py` | 双人生活交互、姿势及家具座位 |
| `homecoming.py` | 5.6 独立回顾与私人心意 |
| `dates57.py` | 5.7 约会地点、双方确认、临时状态与纪念卡 |
| `together59.py` | 5.9 共享留言、小约定、完成历史及伙伴回顾 |
| `tools/art59.py` | 5.9 八帧步态图集生成 |
| `collections58.py` | 5.8 收藏目录、收录条件、初始化、权限校验、装饰和陈列 |
| `town.py`, `activities.py`, `adventure.py`, `combat.py`, `party.py` | 小镇、活动、冒险、战斗及组队 |
| `static/index.html` | 正式入口、面板与缓存版本 |
| `static/diorama.js`, `static/diorama.css` | 输入、WS协议、状态、菜单、收藏/衣橱UI、横屏门禁与样式 |
| `static/engine.js`, `static/renderer40.js`, `static/world25.js` | Phaser渲染、贴图/姿势、地图与辅助逻辑 |
| `static/art/v25/`, `static/vendor/` | 本地美术资源与浏览器依赖 |
| `tools/art58.py` | 5.8 可复现的素材生成（不在运行时执行） |
| `tests/`, `test-results/` | 单元、真实网络、浏览器 fixture 测试及日志 |
| `Dockerfile`, `compose.yaml`, `deploy.py`, `deploy.bat`, `backup.py` | 构建、部署、备份、健康检查 |
| `docs/history/` | 历史版本 README/测试报告 |

## 3. 运行与数据流

```text
浏览器输入 / 点击 / 摇杆
    -> diorama.js 发送 WebSocket JSON
    -> main.py 房间锁内验证与业务分发
    -> life / exploration / dates57 / collections58 等规则
    -> world JSON 持久化 SQLite（变更才保存）
    -> state 广播（各槽位分别过滤私人字段）
    -> diorama.js 更新面板，engine.js 更新 Phaser 场景
```

主页面 `/`，健康接口 `/healthz`，联机 `/ws/{code}`。同一个6–12位字母数字房间码，两位玩家用各自浏览器令牌进入；不要复制浏览器身份或清空站点数据。状态消息 `type: state` 包含 `world`、`players`、`collections58.catalog` 等；私人回顾、心意由服务端按查看者过滤。服务端是最终事实来源。真实时间成长与五分钟游戏日是不同时间轴。不要在客户端生成永久收录或自行扣减资源。

## 4. 5.8 收藏系统

目录是 `collections58.CATALOG`，唯一稳定字符串 ID，不要在升级中复用或更改已发布 ID。各条目包含 `id/category/name/source/art`；固定探索点附 `scene/point`，居民附 `npc/scene/story`（未收录不下发正文）；造型附 `look`，家具配色附 `style`，宠物附 `accessory` 或 `toy`。

| 分类 | 数量 | 来源 |
| --- | ---: | --- |
| nature | 20 | 8花、4寻宝、4既有自然观察、3探索点、1鱼拓 |
| travel | 13 | 3海岛、5约会地点、5居民故事 |
| furniture | 10 | 8既有家具、2配色套装 |
| wardrobe | 4 | 两组短发/长发情侣造型 |
| pet | 3 | 两款领巾、星星玩具 |

### 4.1 持久化结构

`world.collection58`：

```json
{
  "owned": {"flower_rose": {"at": null, "by": null}},
  "display": ["flower_rose", null, null],
  "style": "classic",
  "pet": "classic",
  "toy": false,
  "photo": null,
  "revision": 1
}
```

`owned` 记录第一次获得（Unix秒整数、玩家槽位）；旧证据导入时间和获得者均为 null。`display` 三格，每项只能是已收录的自然或旅行 ID 或 null，不重复。`style/pet` 使用 `classic/rose/ocean`，需已解锁才可选新样式。`photo` 为已存在约会卡的独立副本或 null，原相册达到60张滚动上限也不会抹掉已经陈列的卡。`toy` 布尔值。`revision` 随新增收录和共享编辑递增。衣橱仍使用 `world.profiles` 存各槽位的造型整数，0–5为旧款，6–9为新款；不把两人绑定为相同造型。

`data(w)` 补缺省字段；`sync(w,t,p)` 从真实花园图鉴、宠物寻宝、自然观察、海岛访问、纪念卡、室内家具、现有鲜鱼及累计陪伴数推导收录。`grant` 去重且不发经济收益；首次导入不制造历史事件。旧家具若已收起、鱼已消耗、纪念卡已滚出相册且无证据，不会凭空补入；之后正常游玩仍可取得。新版本一旦收录，消耗或收起不撤销。新解锁使用伙伴回顾提醒；固定点和居民故事还写旅行手账。

### 4.2 WebSocket 契约

所有收藏操作发送 `type: "collection58"`，结果为当前玩家的 `type: "collection58_result"`、`ok`、`message`；成功后的世界变化在正常 `state` 广播中体现。换装走原 `look` 消息与服务端新增 `look_allowed` 验证。

| action | 额外字段 | 规则 |
| --- | --- | --- |
| `discover` | `item` | 固定点、对应场景、已解锁、85单位内 |
| `story` | `item` | 动态居民位置、对应场景、已解锁、85单位内 |
| `display` | `item` (ID/null), `slot` (0–2), `revision` | 室内、已收录、分类与重复检查 |
| `style` | `item`, `revision` | 室内、配色已解锁 |
| `pet` | `item`, `revision` | 室内、领巾已解锁 |
| `toy` | `visible` (bool), `revision` | 室内、玩具已解锁 |
| `photo` | `item` (卡片ID/null), `revision` | 室内、已存在约会卡 |

例如 `{"type":"collection58","action":"display","item":"shell","slot":0,"revision":12}`。客户端不得自增修订号后强行重试；收到旧版本拒绝时以服务器最新状态重新选择。同行、挑战、约会等冲突状态下禁用收藏操作；每人短时间节流。已收录故事可以重读，重复请求不增加收藏或资源。

## 5. 扩展开发方法

1. 新收藏：在 `collections58.py` 增加稳定 ID、获取说明、贴图；在实际玩法成功或 `sync` 的可验证证据链上收录，不在 UI 按钮直接解锁。固定点要验证实际地图可达性、场景、距离、旧解锁条件。新增规则要覆盖重复提交与旧存档。
2. 新造型：保留0–9旧编号，在 `OUTFITS` 声明新编号和前置，维护 `look_allowed`；同步 `diorama.js` 衣橱、`engine.js` 预加载/帧映射、静态预览、纪念卡剪影。检查普通移动、坐姿、双人交互和重启后身份独立。
3. 新家具/宠物：配色扩展不应改变原碰撞/成本；若引入新家具实体须单独更新生活、碰撞和导航。宠物清醒/睡眠都要有素材，保留所有物种、跟随和陪伴进度。
4. 新共享编辑：优先复用房间锁、修订号与伙伴回顾；验证异常类型、无权限、过期修订、重复请求、重启；私有信息不要加入公开快照。
5. 更新目录、图片预加载、所有入口缓存版本、README、本文和测试报告；Dockerfile 显式 COPY 列表要包含新模块。保持历史说明，不把规划写成已完成。

### 美术资源

5.8 使用现有短发/长发轮廓的调色图集、家具配色、宠物领巾及程序绘制收藏小图。原始素材不覆盖。运行 `python -m pip install Pillow numpy`（仅开发），然后 `python tools/art58.py` 重建新增资源。输出在 `static/art/v25/`：`v58-*`、`rc8-idle-collection*`、`rc8-daily-collection*`、`v51-pair-collection*`、`v57-look-6` 至 `9`。注意保持透明通道、帧网格和原图比例；新图集需通过实际 Phaser 渲染，不只看缩略图。当前套装是配色，不是全新逐帧原画。

## 6. 本地开发、测试及部署

Python 3.12 推荐。进入项目根目录：

```sh
python -m pip install -r requirements-dev.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

开发库默认 `data/world.db`，通过环境变量 `GAME_DB` 指定隔离测试数据库，不要使用生产存档做测试。打开 `http://localhost:8000`；两浏览器独立配置/无痕会话加入相同房间测试。

```sh
python -m unittest discover -s tests -p 'test_*.py'
python tests/network59.py
python tests/network58.py
python -m playwright install chromium
python tests/render59.py
node --check static/diorama.js
node --check static/engine.js
node tests/renderer40.test.mjs
```

渲染测试可指定 `CHROMIUM_PATH`；采用实际 Chromium/Phaser 与显式 fixture，验证绘制和发出的请求，不冒充真实联机；真实网络由 `network59.py` 单独验证。已有 5.7/5.6/5.2 网络脚本可按功能复测。测试临时库必须与真实存档隔离；发布前检查 `test-results/v59-*.log` 与 `TEST-REPORT.md`。

Windows：启动 Docker Desktop，双击 `deploy.bat`。Linux/macOS：`python3 deploy.py`。容器 `banyu-game`，镜像 `banyu:latest`，卷 `banyu-data`，端口8000。部署脚本负责升级前备份并检查 SQLite，勿执行 `docker compose down -v`。可使用 `docker compose ps`、`docker compose logs --tail 100 game`、`/healthz` 排查。在线备份示例见 README。对外开放前配置 HTTPS/WSS、访问控制及独立备份。健康接口成功不代表所有功能验收完成。

## 7. 发布验收与后续开发

本轮：253项单元测试、真实双WebSocket及重启、桌面/模拟手机横屏Phaser渲染、JS语法与渲染辅助测试通过。当前运行环境阻止Chromium直接访问本地HTTP，故采用离线素材/状态fixture渲染，未完成真实浏览器到后端的完整链路；未实际构建Windows Docker、未实测微信/iOS/Android真机。

当前有意限制：固定三格陈列和一张纪念卡；无独立发型组合、多件宠物衣服、独立家具新品、真实摄影。新家具套装不额外增加库存。自然点固定而非随机限时掉落；居民故事为静态文本。图鉴目录随状态下发，后续可进行静态目录缓存、差量同步及低端机性能验证；收录不做数量排行榜。

下一步建议：先验证真实两人错峰游玩与三分钟体验，再根据反馈增加小屋/庭院展示空间、独立装扮与长周期经济平衡。优先打通真实手机和持续联机测试，保持低压力，不用留存数字强迫玩家日常登录。


## 8. 5.9 陪伴与动画技术说明

### 8.1 数据与协议

`world.together59 = {cards: {"0": {note, plan, revision, name, at}, "1": {...}}, history: []}`。`note` 为不超过100字的共享留言；`plan` 为 `flower/pet/date/discover` 或 null；`revision` 为每个槽位独立的整数；`at` 为最后编辑的真实时间（Unix秒）或 null。无计时失效、无连续签到、无积分。`history` 最多保留最近24条，每条有 `kind/by/name/for/at`；`for` 表示原小约定作者，`by` 为实际执行人。双方同类约定由同一真实事件各完成一条，不是两次独立事件。旧存档由 `room()` 补默认值，不修改表结构，不回填虚构历史。

客户端发送 `{"type":"together59","action":"note","revision":0,"text":"回来一起赏花"}` 或 `{"type":"together59","action":"plan","revision":1,"kind":"flower"}`。空字符串清除留言，null 清除计划。作者取服务器身份 `p.id`，不接受客户端指定目标；禁止挑战/同行/约会期间修改，250ms节流，验证字段类型与版本。结果 `together59_result` 只发给请求者，成功后保存并广播 `state`。每人独立修订号避免双方互相覆盖；完成会提升对应卡片修订号。使用 DOM `textContent` 防止留言注入。留言为共享而非私密，私人心意仍使用5.6。客户端 `renderTogether59()` 保留正在编辑的输入/选择，结果成功后以权威状态为准。

### 8.2 成功事件接入

`complete(w,p,kind,t)` 仅由真实成功分支调用，不提供直接“打勾”接口。

| 类型 | 成功触发位置 | 不触发 |
| --- | --- | --- |
| flower | `life.flower_action` 成熟采摘并增加花材后 | 未成熟、背包满、远离花园 |
| pet | `exploration.pet_action` 玩耍/抚摸成功后 | 冷却、距离不足 |
| date | `dates57.handle` 新纪念卡写入后 | 提前保存、重复卡、取消 |
| discover | `collections58.handle` 首次固定点/居民故事收录后 | 重读、旧存档导入、重复获取 |

事件在现有房间锁内执行，与原玩法共用保存，不另外发放资源。完成后清除待办并写真实完成历史，若执行者不是作者则写其私人回家回顾。扩展新类型时同步 `PLANS`、前端标签、导航、成功事件与单元/网络测试，保持长期可重复玩法优先。固定收藏收完后 discover 不再有新目标，可随时收起或选择其他小约定。当前不实现长期日历和无限历史。

### 8.3 动画图集与相位

`tools/art59.py` 调用 `art_rc8.character(..., gait=0..7)` 生成 `v59-walk-{daily|battle}-{outfit}.webp`。每张 1792×672、24 帧，帧224×224：0–7正面、8–15右侧、16–23背面。左侧水平镜像。10日常+5战斗共360帧。旧静态、坐姿、拥抱、共舞、施法等原图集不覆盖，衣橱编号不变。`python tools/art59.py` 可重建，需 Pillow/NumPy；无需新增运行依赖。

`engine.js` 中 `smoothed` 使用实际插值距离与速度判定，0.65单位内直接收敛，速度阈值7；方向迟滞减少斜向闪烁。`walkFrame` 按实际累积位移每12单位推进一帧、96单位一完整周期，步态与渲染位移挂钩，不使用独立定时器。牵手使用共享 `social.distance` 相位及原连接手臂图层，停止切回旧牵手站姿。减少动态效果不播放新步态，保持移动位置反馈；船、车、约会、坐姿与特殊动作不会套用走路帧。脚底基准在图集内保持一致，不再叠加步行上下跳动或随速度缩放。`main.py` 普通移动面对实际合法位移方向（保留原速度、碰撞与寻路）。这仍是风格化2D步态，不是真实 IK 足底锁定；网络预测回调及极端网络抖动需真机进一步验证。

### 8.4 发布检查

`tests/test_together59.py`、`tests/network59.py`、`tests/render59.py` 负责新增功能和步态回归。历史5.8及更早渲染脚本是历史fixture，新增图集的本地映射以5.9脚本为准。部署前确认 Dockerfile 包含 together59.py、保留 banyu-data 卷，且5.9客户端缓存版本59.0（6.0 A1已更新至60.1）。真实手机、Windows Docker、长期实际体验和数值平衡尚未完成。`docs/history/DEVELOPMENT-v5.8.md` 保留上一版本技术说明。


## 10. 6.0 Alpha 1：多房间住宅架构

### 10.1 数据与兼容

旧 `world.interior`（客厅家具）、`world.home53`（客厅主题、库存及修订）原封不动。新增 `world.house60`，旧存档在房间加载时补默认对象 `{"revision":0,"rooms":{}}`。旧存档无新增房间，扩建后写入同一 SQLite JSON 字段；无需 SQL schema 迁移。扩建全局 revision 与新房间各自 revision 分开，跨房间并行编辑互不冲突。示例：

```json
{
  "revision": 2,
  "rooms": {
    "bedroom": {"theme":"rose","revision":0,"starter":[],"furniture":[{"slot":0,"item":"bed","pos":[470,300],"starter":true}]},
    "kitchen60": {"theme":"sage","revision":0,"starter":[],"furniture":[]}
  }
}
```

示例省略其他初始家具。房间ID `interior`（旧客厅）、`bedroom`、`kitchen60`；后两者仅在扩建后可进入。`house60.ROOMS`、`GATES`、`RETURN`、`START` 定义稳定 ID、门与赠送家具。新房间每间15件，家具 slot 仅在本房间唯一。收费家具共享原币/材料，免费标记 `starter` 回收只返本房间库存；不能搬到另一房间。新房间分别赠送床/地毯/灯、餐桌/绿植/地毯。扩建免费、永久，先卧室后厨房，不要求两人在线。

### 10.2 WebSocket 与权限

`type: house60`，`action`、`room`；成功后由 `main.py` 锁内保存、同步收藏并广播普通 state；专用结果 `house60_result` 含 `ok/message`。`use` 为临时姿势，不额外写盘。扩建需处于客厅；编辑/使用只能在对应已解锁房间，挑战及同行禁用。服务端拒绝无效参数和过期 revision。

| action | 字段 | 规则 |
| --- | --- | --- |
| expand | room, revision | 全局住宅修订，免费，依序扩建 |
| theme | room, revision, theme | classic/sage/rose |
| place | room, revision, item, starter, x, y | 10单位网格，350≤x≤850、260≤y≤450，余额/免费库存校验 |
| move | room, revision, slot, x, y | 同房间、合法槽位、可达布局 |
| store | room, revision, slot | 免费返库存、收费返原价 |
| use | room, slot | 100单位内且座位路径可达，无持久化修订 |

客户端复用 `layout53` 编辑器，依据当前场景选取 `world.interior/home53` 或 `world.house60.rooms[scene]`，保持服务器是事实来源。更新家具后旧选择失效，不能客户端自行累加修订。`house60.handle` 的扩建和编辑都写 `exploration.record`、`homecoming.partner_note`；`collections58.sync` 识别新房间家具证据。

### 10.3 场景、移动与渲染

- `navigation.gates(w)` 动态追加双向门。客厅左侧(330,490)通卧室，右侧(870,490)通厨房；新房间从(600,505)返客厅。到达点与门保持距离，验证解锁、近距、可通行性；新房间不进入原快旅SAFE集合，必须经客厅进出。
- `house60.geometry/walkable` 统一房间边界和家具碰撞，`navigation.snapshot` 将相同几何下发给 A*；`house60.valid_layout` 用10单位洪泛检查出口到玩家及固定功能区的可达性，防止家具封死通道、重叠和占用伙伴位置。新增房间的固体家具碰撞仍按圆半径30（与旧房间一致），固定工作台是背景装饰/交互锚点。
- `main.py` 移动、同进程重连位置恢复，`atmosphere.valid`/`companionship.SCENES` 接入新房间；姿势有效性与清理按房间及槽位，移动/切场景时结束姿势。厨房仅开放旧 `life.cook/meal`，仍校验厨房(805,240)距离及食材。旧小屋仍可做饭；宠物默认回客厅，新场景内不自动跟随。
- `engine.js` 按场景过滤旅人并切换独立背景和家具，沿用三套背景与旧家具素材，新增工作台 `v60-kitchen-counter.webp`。房间各自主题独立，5.8家具套装配色仍为全屋共享；灯光、环境音按室内处理，5.9八帧步态不改变。`python tools/art60.py` 使用 Pillow 生成工作台，无运行时依赖。
- 客户端入口 `60.1` 缓存版本，`diorama.js` 的 `house60` 模式、`annex60Status`、世界地图列表；住宅概览可引导走门。房间内若有相同坐标的玩家但不同场景，不能跨场景交互。

### 10.4 发布检查与后续扩展

运行 `python -m unittest discover -s tests -p 'test_*.py'`、`python tests/network60.py`、`python tests/render60.py`、`python tests/render59.py`、`node --check static/diorama.js`、`node --check static/engine.js`。浏览器 fixture 只验证实际渲染和发包，独立双 WebSocket 测试验证真实服务端。日志 `test-results/v60a1-*.log`；报告列出实测状态。Dockerfile 显式 COPY `house60.py`，既有 deploy.bat 和数据卷不变。

新房间 ID 必须稳定；增加房间时维护门、落点、碰撞、背景、HUD、房间目录、场景权限及重连测试。Alpha 2 将优先扩展装修的材质、朝向和家具，而非增加更多同质房间。暂未做跨房间家具转移、全新大尺寸物理碰撞、真实睡眠、多宠物、连续建筑场景、真实手机和 Windows Docker 全量验收。旧版历史文档位于 `docs/history/DEVELOPMENT-v5.9.md`。


## 11. 6.0 Alpha 2：家的模样

### 数据结构与兼容性

`world.home53.finishes` 或 `world.house60.rooms[room].finishes` 为可选对象，字段 `wall/floor/curtain/light/style`；不存在时分别继承旧主题、旧灯光及 `collection58.style`。枚举定义见 `decor60.FINISHES`，蔷薇和海盐家具仍受原图鉴解锁约束。原 `theme` 独立保留，设置单项外观不会覆盖它。所有装修房间独立计数 `revision`。

`world.decor60 = {revision: 0, next_id: 1, storage: []}`，首次载入补默认值，使用原 SQLite JSON，不增加表。储物项 `{id, item, rotation?, starter?}`，保存原件的额外字段但去除原房间 `slot/pos`；id 单调递增，不能由客户端指定。取出分配目标房间空槽，位置重新校验，删除原储物条目。最多45件；普通回收与跨房间搬运完全分离，搬运不改变金币/材料，且免费标记不丢失。跨房间配色以目标房间为准（不是独立家具染色）。`rotation` 缺省0，支持0和90；旧家具不修改，旧版主题/柜子/宠物/留言仍有效。

### 协议

新增 `type: decor60`；服务端统一在 `main.py` 房间锁内调用 `decor60.handle`，成功后收录收藏、保存和广播。响应 `decor60_result` 包含 `ok/message`。失败不消费原件或资源，不发送成功状态。消息字段：

| action | 额外参数 | 校验 |
|---|---|---|
| finish | part, value | 房间revision、枚举、既有套装解锁 |
| rotate | slot | 房间revision、支持类型、布局可达、清理占用坐姿 |
| pack | slot, storageRevision | 双revision、容量、家具存在 |
| unpack | id, x, y, storageRevision | 双revision、储物ID、目标槽、网格、碰撞、可达 |

所有消息需 `room`、整数 `revision`；必须在对应已建房间内、非挑战/同行。操作间隔0.2秒。旧版 `life/layout_*`、`house60` 指令及房间容量15不变。现有碰撞半径30和家具中心间距65保留，旧客厅布局另保护已扩建的两个门锚点。旋转不会改变近似圆形碰撞；侧向座位由 `life.furniture_pose` 使用相应偏移，动画继续使用5.9坐姿素材，未重做侧向身体姿势。

### 客户端、美术和扩展

`diorama.js` 的 `layout53` 模式新增装修下拉框、旋转与实体储物箱。房间和储物修订变化会清除失效选位；服务端仍是最终权威。`engine.js` 的 `drawFinishes60` 以和原房间背景相同的1000×432尺寸叠加透明层；`drawFurniture60` 根据房间风格、0/90方向及纹理存在性选择资产，保持新增方向图原始宽高比。灯光模式影响局部光晕，不改变昼夜或全局照明。墙纸/地板/窗帘不是新3D网格。

新增家具请同时维护 `life.FURNITURE`、客户端 `lifeFurniture`、对应 `rc1-<item>.webp` 图鉴/编辑器素材与引擎预加载；方向资产 `v60-<style>-<item>-side.webp`，支持旋转时同步 `decor60.ROTATABLE` 及客户端允许列表，必要时更新座位规则；房间样式资源 `v60-finish-<part>-<value>.webp`。素材由 `python tools/art60a2.py` 生成，Pillow/NumPy 仅开发时使用。收藏目录自动读取 `life.FURNITURE`，旧解锁不受影响。每次变更缓存入口版本（本次60.2）。不要直接在多个模块重复扣款或修改储物列表。

### 本轮测试与部署

`python -m unittest discover -s tests -p 'test_*.py'`、`python tests/network60a2.py`、`python tests/render60a2.py`、`node --check static/diorama.js`、`node --check static/engine.js`、`node tests/renderer40.test.mjs`。前者包含原有功能及8项A2单元测试；真实双WebSocket验证同步、冲突及SQLite重启；Chromium实际Phaser使用离线状态模拟及发包捕捉。具体结果见 `TEST-REPORT.md`。Dockerfile COPY `decor60.py`，原一键部署及数据卷不变。开发文档与测试报告的A1版本已归档。真机/Windows Docker、完整浏览器端到端、长期经济及全战斗回归尚未验收。


## 12. 6.0 Alpha 3：四季小院

### 12.1 场景、权限和数据

`yard60` 是独立户外场景，不是 `house60.ROOMS` 的室内子房间。`navigation.gates` 增加 home(700,395) → yard60(600,455)，小院(600,505) → home(700,450)。`main.py` 负责普通移动、同进程重连落点和房间锁内业务处理；`navigation.geometry` 发布客户端 A* 的同一组边界及圆形障碍。`atmosphere.valid` 供牵手等双人动作复用。小院固定边界 x225–975/y185–525，中间通道 x600；格位 x340/470/730/860、y235/315/395，行优先编号0–11。固体半径12–24，小径无碰撞；玩家位置检查额外12单位缓冲。格距≥80、出口和中央通道不占格位，因此不需动态迷宫连通性算法。装饰体积是近似圆形，不是逐像素物理。边缘植物及背景装饰纯绘制。

```json
{"yard60":{"revision":0,"season":"spring","next_id":9,"pieces":[{"id":1,"item":"bed","cell":0,"flower":{"kind":"rose","ready":1700000120}}]}}
```

上例仅展示字段，并非完整默认状态。`data(w)` 对旧存档按需初始化8件免费装饰。ID 单调递增；一格一件；花朵成熟使用现实 epoch seconds，移动花坛不改 ready。`flower` 可不存在；空花坛可以收起，有花须先采摘/清理。风格 spring/summer/autumn/winter 为共享手动景观，不与现实月份绑定。收藏摆件验证 `collection58.owned` 中 shell/petfind_shell 或 stone/petfind_stone，免费且不消耗藏品。旧 home44 花卉、garden55 库存及经济数据不迁移。新增数据沿用 SQLite worlds.state，Dockerfile COPY yard60.py。旧版本不能识别新场景，回退先备份再恢复旧快照。

### 12.2 WebSocket 协议

客户端 `type: yard60`，`action` 如下。除 `leave_seat` 外都要求 `revision` 为当前精确整数；服务端验证所在小院、挑战/同行状态、短间隔和参数，不信任客户端位置或解锁。回复 `yard60_result`（ok/message）；成功的持久操作触发 collections58.sync、save、broadcast；座位操作只广播运行时状态。

| action | 额外字段 | 规则 |
|---|---|---|
| season | season | 四个景观 ID，免费切换 |
| place | item, cell | 合法类型、空格、收藏门槛及角色位置 |
| move | id, cell | 保留实体与花朵，空格和碰撞检查 |
| remove | id | 有花或有人使用不能删除 |
| plant | id, flower | 靠近花坛85单位，既有解锁和成熟时长 |
| harvest | id | 成熟且花材容量足够，+2枝，调用 together59.complete 与 life.flower_note |
| clear | id | 靠近有效花坛，主动清理 |
| seat | id | 秋千/长椅，靠近85单位，路径采样无碰撞，两个独立座位 x±23/y+29 |
| leave_seat | 无 | 清除本人的临时 lifePose |

`lifePose` 保持原 `slot:null`，增加 `yardId`、`item:yard_swing/yard_bench`，不写入世界 JSON。移动、进出场景、挑战或同行按原规则清理。`homecoming.sync` 扫描小院实际花朵计时，使用实体ID+花种+ready 去重，两位旅人分别收到真实开花提醒。布局写入手账和伙伴回顾。小院不改变原3处花圃、杂交配方或花束上限，不重复发放经济奖励。

### 12.3 美术、UI 与扩展

`static/engine.js` 的 `drawYard60` 使用14个本地 WebP：4张1000×432逻辑背景（2倍采样）、8类道具图标与场景素材、秋千支架和座板。花坛复用 v55 花卉及萌芽素材；昼夜层复用 drawAtmosphere，庭院灯加入暖色光晕。秋千座板与两位角色的轻微垂直位移同取服务端时间 `sin(now*2.3)`，减少动态效果时停摆；属于装饰性动画而非物理钟摆。种花/布置面板使用真实服务器数据和格位，保留主线横屏/摇杆/点击寻路。新增道具时同步 `yard60.ITEMS/SOLID`、客户端 yardItems、引擎 sizes 与预加载、生成工具及测试。改格位时服务端与两处客户端坐标必须同步维护，不能改变旧编号。当前无任意坐标、任意旋转、真实季节系统、多宠物或庭院新增约会卡。

素材再生成：开发环境 `pip install Pillow CairoSVG`（CairoSVG 可能需系统 Cairo 库）；执行 `python tools/art60a3.py`。部署不执行生成器，不新增运行依赖。入口缓存版本60.3。

### 12.4 验收

单测 `python -m unittest discover -s tests -p 'test_*.py'`；真实联机 `python tests/network60a3.py`；浏览器 `python tests/render60a3.py`（实际 Phaser、离线 fixture、桌面/横屏）；`node --check static/engine.js`、`node --check static/diorama.js`、`node tests/renderer40.test.mjs`。本版测试报告记录实际通过情况和限制；保留旧版文档于 docs/history。真实手机、Windows Docker、完整端到端浏览器联机、长期经济及完整战斗体验尚待实际用户验收。


## 13. 6.0 Alpha 4：独一无二的你

### 13.1 数据与协议

`appearance60.py` 是个人换装的权威入口。SQLite `worlds.state` JSON 新增 `appearance60`：

```json
{"appearance60":{"0":{"active":true,"revision":1,"config":{"hair":"short","hairColor":"chestnut","top":"cardigan","topColor":"mint","bottom":"pants","bottomColor":"denim","head":"none","accessory":"none"}}}}
```

槽位0/1各自有 `active`、`revision`、`config`。旧世界无此字段时首次登录创建默认（inactive），`profiles` 中经典编号继续保留。登录将当前记录深拷贝到 player.appearance60；广播只携带在线角色的副本（world 顶层排除 appearance60），不暴露未在线角色的编辑草稿；本地试穿不发WS。经典 `type:look` 仍使用 `collections58.look_allowed`，合法经典切换关闭自由搭配、保留配置并递增个人修订。旧客户端忽略新增字段，会看到经典回退造型。

```json
{"type":"appearance60","action":"apply","revision":0,"config":{"hair":"short","hairColor":"chestnut","top":"cardigan","topColor":"mint","bottom":"pants","bottomColor":"denim","head":"none","accessory":"none"}}
```

服务端从连接身份确定槽位，不接受指定他人字段；必须匹配完整8字段及枚举白名单，拒绝非法类型、缺项、额外项和旧修订。挑战、战斗、小游戏、邀请、同行与约会中拒绝自定义写入。成功保存→`appearance60_result` (`ok`,`message`)→广播。完全相同的已启用配置幂等处理，不重复产生回顾。记录实际换装到伙伴回家看看，无金币/材料奖励。不改变经典衣橱的解锁；经典旧协议的历史行为保留。`dates57.handle` 存储当时的深拷贝 appearance60，之后换装不改变历史卡片；旧卡无字段仍走旧贴图。

### 13.2 选项及新增规则

| 字段 | 合法值 |
|---|---|
| hair | short, bob, long, bun |
| hairColor | chestnut, ink, honey, rose, silver |
| top | cardigan, sailor, sweater |
| topColor | rose, cream, mint, ocean, lavender, ochre |
| bottom | pants, skirt, dress |
| bottomColor | denim, cream, rose, sage, walnut |
| head | none, bow, beret, sunhat |
| accessory | none, glasses, scarf |

全部自由搭配选项免费。dress 使用 skirt 轮廓并继承上衣颜色；底色选择值保留便于恢复分体衣裙。头饰/帽子一槽，眼镜/围巾另一槽。四季+情侣配色是本地预设、非整套解锁物品；保留当前发型、发色和下装轮廓，每位玩家独立选择后保存。

### 13.3 美术与渲染维护

`tools/art_rc8.py` 的 `character` 增加可选 `custom=(hair,bottom)` 与 `accessory`，原有默认调用与经典素材文件不变。`tools/art60a4.py` 生成8个组合轮廓底图和5个透明配饰图（13×2份：896×896动作表 + 896×224高清试衣图），每张动作表有效57帧，8列8行、每格112×112；高清试衣图4格224×224。所有帧采用相同原224像素姿势锚点缩放；旧战斗/经典图集仍原样加载。生成器需要 Pillow/NumPy，仅开发时运行 `python tools/art60a4.py`，发布包包含已生成资源。

动作帧映射：0–23（front/side/back，各8帧5.9步态）；24–42（原方向帧0–18）；43–56（原组合动作0–13，含牵手、拥抱、舞蹈、正背坐姿）。高清试衣索引24、29、34、55。`engine.js` 的 `appearanceCanvas` 通过标记颜色区分头发蓝、上衣绿、下装品红材质，按颜色表映射明暗，再叠加配饰→头饰；花纹仅绘于上衣标记区域。`appearanceTexture` 使用 Phaser CanvasTexture 添加57个帧，按8字段签名缓存，正常最多8个、避免清除正在使用的纹理；场景渲染选择同一合成图集对应帧，避免每帧重绘服装。DOM试衣镜和纪念卡预览调用单帧合成，不把每张相册图加入游戏纹理缓存。双人袖口使用实际上衣颜色；照片墙使用当时保存的合成造型。

扩展发型/下装轮廓需同步 Python白名单、JS选项与底图命名/生成器；新增配饰要提供完整57帧及高清四视图，确保坐姿变换与原动作一致；新增颜色同步 `appearanceColors60`、客户端名称、Python白名单。新增上衣轮廓而非花纹需要扩展模板维度和缓存策略。避免为每个颜色组合预生成全套图集。注意移动端内存：新增26张素材解码约50MB（未计缓存），仍需真机测量；使用112像素动作帧而非全量224，缓存只为实际穿戴生成。试衣面板支持手机横屏，保存后才改角色；重新打开或恢复当前可解决旧修订冲突。入口缓存60.4。

### 13.4 维护与测试

单测 `python -m unittest discover -s tests -p 'test_*.py'`，真实联机 `python tests/network60a4.py`，浏览器 `python tests/render60a4.py`（桌面1440×900、横屏844×390，实际Phaser、离线fixture）；旧庭院 `python tests/render60a3.py`，`node tests/renderer40.test.mjs` 和 JS语法检查。发布前检查26个图集尺寸、57有效帧（配饰背面无眼镜是合理空帧）和4高清视图。开发文档、README、产品路线及测试报告必须同步。暂不支持骨骼换装、衣服物理、自定义身体、独立鞋袜或多套保存，旧版页面和Three.js实验只支持经典造型。真实手机/Windows Docker/完整浏览器端到端联机及全战斗回归仍需验收。


## 14. 6.0 Alpha 5：家里的小伙伴

### 架构与存档

`pets60.py` 只负责新增宠物档案、行为、校验和状态投影；原宠物仍由 `life.py`、`exploration.py`、`atmosphere.py` 管理，避免旧档案迁移造成数据丢失。`main.room()` 初始化 `world.pets60`，旧存档默认零只新增宠物。新增字段：

```json
{"revision":0,"next_id":1,"pets":[]}
```

每个新增宠物包含 `id`（单调整数）、`species`、`name`、`personality`、`nest`、`accessory`、`affection`、`plays`、`adopted`、`last`（上次互动秒）、`finds`、`gift`（待拆的固定收藏种类或null）、`milestones`（3/10/30次的时间与玩家槽位）。最多两只新增宠物；原有宠物计入三只上限，原有名字/成长/寻宝数据不复制也不清空。`revision` 对新增档案操作做共享乐观锁，防止并行覆盖。室内领养不收费，不提供遗弃或替换操作。

### 联机协议与安全边界

客户端发送 `{"type":"pets60","action":"adopt","revision":0,"species":"dog","name":"豆豆"}`，其他动作均需附 `id` 与当前 `revision`。`touch/play/follow/gift` 需同场景95单位内，`name/personality/nest/accessory` 需在客厅或附近，修改字段用 `value`。服务端检查白名单、名字长度、挑战/同行状态、容量、狐狸探索门槛、经典领巾解锁、独立20秒冷却；拒绝旧修订。返回 `pets60_result {ok,message}`，成功后保存并广播（包括跟随指令的修订号）。所有WebSocket处理仍在现有房间锁内。

实际场景坐标只存在 `r.pets60_runtime[id]`，包括场景、坐标、行为、跟随槽位、下次切场景时间、玩耍截止时间。`atmosphere.step` 以现有约0.24秒节奏调用 `pets60.step`，单次dt上限0.5秒，使用现有场景碰撞检查，X/Y分量分步验证。每约35–43秒根据已扩建房间、在线玩家和世界时间选择目的场景；同场景以锚点附近漫步/迎接/休息，夜间倾向室内；新宠物靠近另一只新宠物时共同玩耍仅为表现，不产生奖励。跟随者可经过海岸家园，进入其他区域或断线会解除。跨场景是离散迁移，不模拟过门路径；不保证宠物在复杂家具布局中总能绕开障碍，阻挡时停下或按规则切场景。无玩家在线不运行宠物模拟；重启不恢复运行时位置或跟随，但所有档案及待拆礼物保留。

`atmosphere.pets60` 是新增宠物运行时状态列表，与旧 `atmosphere.pet` 并存。`engine.js` 使用独立实体键 `pet60-<id>`，复用现有四种宠物造型及闭眼素材、独立小窝、星星玩具；新增紫藤/暖杏领巾共16张WebP，由 `tools/art60a5.py`（Pillow、NumPy，仅开发生成时）生成。色彩为原素材领巾色域重映射，不是新物种、衣服版型或逐帧动物动作。前端 `diorama.js` 的 `pets60` 生活面板支持列表、导航、互动、领养及个别设置；旧宠物可进入旧面板。手机通过更多按钮进入。`static/index.html`/`diorama.js` 缓存版本60.5。

### 系统联动与扩展

第3次和每10次陪伴可生成一个待拆小礼物（固定循环，已有待拆时不覆盖，无离线过期）；`gift` 领取后同步单只宠物 `finds`、原共享 `exploration.pet54.finds` 与收藏图鉴，不能重复领取。新增宠物摸摸/玩耍调用 `together59.complete`，领养、里程碑、收到心意记录旅行手账和伙伴回家回顾。原有宠物成长解锁保持原逻辑，新增宠物不会替代其计数。将来扩展物种时同步 Python物种白名单、JS文案、预载清单、休息图和各领巾配色资源；扩展宠物活动场景须增加已解锁校验、有效锚点和碰撞测试。不采用复杂AI寻路或后台离线奖励。

测试命令：`python -m unittest discover -s tests -p 'test_*.py'`、`python tests/network60a5.py`、`python tests/render60a5.py`。后两项分别验证真实双WS写入/重启及离线fixture的真实Phaser渲染；截图生成在 `screenshots/v60a5/`，不打入发布包。完整边界见 `TEST-REPORT.md`。


## 15. 6.0 Alpha 6：人间烟火

### 15.1 设计与运行结构

A6 日常与旧 `life.RECIPES`（远征餐盒）共用真实食材来源，但不是同一个物品系统。`hearth60.py` 负责家常料理、供餐、阅读与晚安；`main.py` 新增 `type:hearth60` 分支，房间锁内处理、成功后存储并广播，拒绝非法写入。`main.room()` 初始化旧档默认空状态。Dockerfile COPY 新模块；运行依赖、SQLite表、deploy.bat、5分钟昼夜与Phaser不变。`main` 模拟循环清除到期或失效 `lifePose`，不保存动作。角色移动、旧家具搬动、切场景和同行清理沿用原逻辑。

持久化最小结构：

```json
{
  "hearth60": {
    "revision": 0,
    "drafts": {"kitchen60": {"recipe": "fish_stew", "step": 1, "by": [0]}},
    "ready": {"interior": {"recipe": "tea", "by": [0, 1], "at": 1796000000}}
  }
}
```

餐桌家具对象可选字段 `supper60`：`{"recipe":"fish_stew","by":[0,1],"at":1796000000,"eaten":[0]}`；随家具原对象保存，禁止有餐点时回收或装入储物箱（包括经典 `activities.interior_remove`）；移动或旋转时保留料理。两份由槽位0/1各自享用一次，双方完成后移除字段。最后一次用餐的短时姿态保存 `recipe` 仅供画面6秒展示。准备、端上和完成两份记录按实际成功事件写旅行手账与伙伴回顾，既有日志上限不变。没有到期时间、金币材料回馈、亲密度增益或远征Buff。旧档不含上述字段时无需迁移。

### 15.2 WebSocket 协议

所有消息类型 `hearth60`，除 `leave` 外携带当前 `world.hearth60.revision` 整数；成功回 `hearth60_result`（`ok`, `message`）并广播状态，失败不修改料理/资源。房间锁串行化提交；防重复操作间隔0.2秒。除 `leave` 和单纯阅读/休息姿态外，成功共享变更递增全局修订号；因此不同房间并行料理也可能出现一次需要刷新重选的冲突。所有操作需要在住宅内且无挑战/邀请/同行。具体：

| action | 参数与行为 |
|---|---|
| `start` | `recipe`，仅客厅或厨房且距工作台(805,240)95以内；房间只能有一份准备或待端料理 |
| `step` | `step=wash/cut/cook`，严格依次。食材在最终 cook 时重新校验并原子扣减；中间失败不消耗、不退进度 |
| `cancel` | 清除当前准备，未扣食材 |
| `discard` | `confirm:true`，工作台旁确认丢弃完成而未端料理，不退材料 |
| `serve` | `slot` 本房间餐桌，100距离内，把待端料理转移至桌面 |
| `eat` | `slot`，靠近餐桌并通过旧座位/可达性与占用检查，各槽位一次；动作6秒 |
| `clear` | `slot,confirm:true`，明确收拾未吃完的料理，不退款 |
| `read/rain/sleep` | `slot`，沙发/床，sleep仅床；采用既有可达的双人座位、不消耗物品 |
| `leave` | 起身或结束当前生活动作，不修改持久化共享状态 |

`RECIPES` 中8种食物使用已存在的 `life.fish/herbs` 和 `town.tomatoes/wheat`；茶、咖啡无专属库存，作为免费休闲饮品。新增食谱：同步添加 `hearth60.RECIPES`、前端 `hearthRecipes60`、`engine.js` 预加载列表与 `tools/art60a6.py` 中的美术，检查原子扣减、食材不足和存档兼容。新道具不写客户端资源值；不要从客户端接受食材数量或座位坐标。

### 15.3 渲染与音效

`static/diorama.js` 的 `hearth60` 生活面板提供三个标签页，手机从更多进入；旧远征餐盒仍由独立面板处理。家具点击可直接打开餐桌/休息页，旧装修面板仍有家具交互。`static/engine.js` 加载8张 `v60a6-*.webp` 料理图，按家具坐标显示料理与剩余份数，短暂用餐动画结束后清除临时展示。热气和雨窗使用程序绘制，窗玻璃范围与原住宅贴图固定坐标配合；如更换背景，需要同步调整玻璃坐标。雨天室内路由到已有环境雨声，音量在切换曲目时降低；合成洗菜、切配、烹饪、端菜、翻书5个OGG按新动作开始去重播放，要求同时开启音效和环境音，且同场景180范围内。音效合成脚本使用Pillow与FFmpeg，仅开发时需要。关闭减少动态效果时可见动态热气；减少动态效果时热气停止，雨滴固定，继承其他动画规则。

### 15.4 测试及后续边界

实际结果见 `TEST-REPORT.md`。`test_hearth60.py` 8个测试；`network60a6.py` 真实双WebSocket、旧档种子与重启；`render60a6.py` 离线状态驱动实际Phaser桌面和手机横屏，验证食谱界面、发包、桌面料理、阅读/晚安等；`audio_rc7.test.mjs` 更新室内雨声路由测试。美术均为程序合成，动作沿用5.9/6.0A4模板+小道具，不是手绘厨房动画。没有实际洗切物理、躺卧、睡衣、自由配方、跨房间端菜或个体饥饿；未进行真实手机、Windows Docker、实际浏览器端到端联机或长期经济/全战斗验收。Alpha 7 将使用真实生活事件扩展共同时间轴和纪念功能，不应伪造故事或强制每日完成。


## 6.0 Alpha 7 · 岁月有痕（维护增量）

### 数据与迁移

`memories60.data(w)` 在首次读档时初始化 `world.memories60 = {revision, next, timeline, album, letters, cover, full}`。`timeline` 为 `{id: int, source: {kind,title,at,...}, card?: 约会卡深拷贝}`；`next` 单调递增，删除不复用。旧 `exploration.journal` 最近80条和旧 `dates57.album` 仍存在的卡按时间导入，约会ID关联去重；不存在的旧事件不补造。`exploration.record` 在原滚动日志写入前调用归档，保留原逻辑。成功动作才记录；A7额外接入旧花园种植、宠物互动、各人用餐及改变阅读/听雨/晚安姿势等。已知行为人使用服务端槽位，未知历史作者不补造。约会卡保存当时旧造型或自由搭配快照，不随当前衣橱修改。手写日常 `source` 另存真实场景、昼夜天气、同场景在线名单与住宅家具/庭院件数摘要；同场景不等于共同完成某活动，文本由玩家撰写，非游戏验证过的陈述。

容量为5000条时间轴、120页共同珍藏、每个寄信槽位100封（含已打开），均不自动淘汰旧条目。时间轴满后自动记录暂停，现有80条旅行日志仍独立滚动；作者可删除自己手写记录及对应收藏。旧自动归档暂无删除/分卷/导出；长期实际使用前应加入可导出的独立归档表或分段存储，并测试容量和SQLite写入性能。保存备份以保留完整历史。`album` 为独立深拷贝，取消收藏不移除原时间轴。三种免费封面 `rose/sea/wood` 属于共同主题。所有业务写入在原 WebSocket 房间锁内，按唯一ID查重，作者/接收人取登录槽位，不信任客户端传来的身份或场景。

### WebSocket 协议与隐私

客户端 `type: memory60, action: list, request, tab, page, group, year`，页码从0起每页20，分类 `all/home/travel/pet`，年度以UTC为准，0表示所有年份（review必须选具体年份）。`memory60_page` 按原request返回 `data`（或null）；`memory60_result` 包含request/ok/message。写操作：`moment(title,text)`、`pin/unpin(id)`、`remove(id,confirm:true)`、`cover(value)`、`letter(title,text,open_at)`、`open(id)`。`open_at` 为秒级UTC epoch，未来且不超过3660天；本机datetime-local转为时间戳，服务端使用真实时间。收件人只能在到时亲手开启，寄信人可看自己的副本，未开启时收件人仅看寄件人/时间/封存状态。信件正文和标题不得加入 `world` 广播、事件、回顾或日志；`state` 只发送 `memory60` revision/count/albumCount/limit/full。所有完整页是当前连接私发。这里不提供端到端加密，SQLite/备份/服务器管理员可读，公网需HTTPS/WSS、保护令牌与数据库。信件无撤回或自动过期，未实现未来开启推送，打开界面或刷新即可查看。不要将私信重新接入 `exploration.record`。

### 前端和维护

`static/index.html` 中 `memory60Dialog`，`static/diorama.js` 尾部 A7 模块使用请求编号、5秒超时、明确刷新、DOM textContent 安全呈现及固定分页。保留旧 `memoryDialog` 并通过纪念日与愿望按钮进入；旧记忆、心情与愿望数据不迁移也不删除。新手账为CSS纸面样式，复用真实约会卡背景及人物素材（不是新增摄影）。缓存版本60.7。新记录扩展优先在成功提交后调用 `exploration.record`，不记录移动帧、不保存无意义的周期状态，不造情感评分。新类别需同步 `GROUPS` 和 JS `memory60Kinds`。详细实测见 `TEST-REPORT.md`，历史A6文档已归档。Alpha8优先长期存储、浏览器端到端与真机性能、联机鲁棒性、统一美术和体验回归；不宣称已全面生产验收。


## Alpha 8 · 发布准备与长期维护

- `memories60.export_shared(w,t)` 仅返回 `format/version/exported_at/revision/full/cover/timeline/album`，深拷贝共享数据。禁止添加 letters、owners、profiles、room code 或完整 world。导出包含共享个人文字，应由玩家自行保管；不是可恢复游戏的完整备份。
- `memory60 action=export, request=<int>`：已登录槽位请求，锁内获取一致快照、锁外发送 `memory60_export`，`data=null` 表示10秒节流；浏览器使用 Blob 下载，12秒客户端等待。快照限制仍为5000条/120页，无自动删除、扩容、导入或 PDF。
- `main.state(...,shared=...)`：`broadcast` 先构建一次公共快照，再按槽位独立投影 `homecoming`、拼图 symbols；不改变旧状态协议，也不把私有信件放进快照。新增单元测试覆盖隔离与共享快照不可变更；未做大规模压力测试。
- `GAME_ALLOWED_ORIGINS`：空值兼容本地/LAN；非空时只允许逗号分隔的精确 Origin。该设置不是鉴权，非浏览器客户端可伪造 Origin。生产部署应额外限制访问、使用HTTPS和强随机房间码。`BANYU_BIND` 默认0.0.0.0，公网反代时设127.0.0.1；保留端口8000与数据卷 banyu-data。
- 版本管理：main 为可部署主线，dev 可做后续迭代；每次修改维护 README、DEVELOPMENT、TEST-REPORT、CHANGELOG，再创建 Git tag。历史快照重建为导入提交，不宣称原始开发时间线。旧 RC8/RC9 资源测试保留作历史；现版 CI 使用 `preload60a8.test.mjs` 检查10套日常、5套职业、360个预加载条目及文件存在性。
- GitHub Actions 执行 Python、当前 Node、真实双客户端测试与 Docker 构建/健康检查；未在本地环境运行 Docker 或远端 Actions，不自动部署生产。`docs/DEPLOYMENT.md` 为部署入口。
- 发布边界：本次是发布准备增量，未完成全量统一美术、完整浏览器端到端联机、长期经济和真机性能验收；仍为 Alpha，不标记正式生产版。


## Beta 3 动作预览（beta3-animation 分支）

基线：远端 main 的 Alpha 8，尚未包含本地交付的 Beta 1 / Beta 2。不得据此标记完整 Beta 3 或覆盖主线。

- `static/engine.js`：移动判定使用启停迟滞阈值，位移和服务器坐标不变；待机呼吸、宠物休息/玩耍/跟随采用有界的视觉动画，减少动态效果时关闭非必要动画。
- `sharedActivity63`：共同家具活动必须两位旅人处于同一场景、相同有效动作、同一家具类型与槽位（小院使用 yardId），不同活动各自显示。
- `drawSleep63`：只对服务端有效 sleep 姿态绘制被窝表现，依据家具素材和真实座位选择枕位，复用当前造型的正面头部裁切，不更改碰撞或存档。使用独立 sleep63 sprite，离开休息后恢复未裁切的正常人物；没有对应床素材时回退旧坐姿。单床/双人床支持正向和侧向的预设锚点，未实现闭眼图集、真实躺卧身体或盖被动画。
- 验证：`node --test tests/motion60b3.test.mjs tests/audio_rc7.test.mjs tests/renderer40.test.mjs tests/preload60a8.test.mjs`；Python 原有 316 项；`python tests/network60a8.py`。实际 Phaser 离线测试覆盖双人床正/侧向、不同动作、起身、桌面与 844×390 减少动态效果横屏。渲染采用测试状态，非浏览器端到端联机。
- 维护：后续合并完整 Beta 1/2 时保留本分支动作改动，重新执行全量测试；不得以 force push 覆盖远端。


### Beta 3 动作预览 · 第三轮（表情与牵手）

- `directionFor`：统一静止与移动的横向/纵向迟滞判定，避免斜向输入在停止时突然切换角色朝向。
- `blink63` / `closedEyes63`：按角色错开约4.7秒周期的短眨眼；仅在正/侧面、普通静止且无其他动作时生效。复用已加载的站姿画帧，根据原画眼睛坐标修补小范围皮肤并绘制闭合眼线，保留衣物、发型、配饰；素材不匹配时回退原图。睡眠尝试使用闭眼画帧。减少动态效果时禁用周期眨眼，保留静态睡眠表情。纹理缓存上限16，只有没有被实体引用的纹理可回收。
- 牵手：在绘制双方前统一计算两人的视觉插值，依据领队的方向及双方是否仍在移动选取共同步态，使用服务端累计同行距离确定动画帧；不更改服务器坐标、速度或碰撞。连接手臂仅在两个可见实体的屏幕空间间距不超过88单位时绘制。
- `static/index.html` 与 `static/diorama.js` 的脚本缓存版本更新为 `60.8-motion3`，明确为基于 Alpha 8 的动作预览而非完整 Beta 3。
- 新增并保留 `tests/render60b3.py` 可重复的离线 Phaser 渲染回归（需 Playwright + Chromium，支持 CHROMIUM_PATH）。`tests/motion60b3.test.mjs` 覆盖眨眼时序、连接距离和方向迟滞。分支仍不含 Beta 1/2 完整历史，禁止将其视为已完整同步的版本。


## Beta 4.1 · 温柔的日常（动作预览主线）

- `companionship.MODES` 新增 `pat`（4秒）、`cuddle`（12秒）、`goodnight`（6秒）。沿用 `interaction` / `invite_accept` / `invite_reject` / `stop`，不增加客户端可伪造的奖励或位置协议；双方同场景且距离不超过85才能邀请，接受时重新校验，goodnight 仅在 bedroom。发起人不能自行接受；主动移动、退出、断线与场景/碰撞异常结束动作。
- 依偎/晚安复用碰撞安全的靠近、保持、分开编排；摸头由发起者向伙伴头部绘制弯肘与手掌，均沿用现有穿搭和配对动作图集。正常完成通过 `exploration.record` 归档共同回忆，同场景同动作300秒去重；取消不记，金币/材料/亲密度不变。运行态 bond 不写入存档。
- `life.clear_stale_pose`：新增三类 pending 邀请不会中断已有休息姿态；实际接受后 `companionship.start` 清理双方旧姿态，晚安拥抱结束不会自动睡觉。其他忙碌、过期、家具消失规则不变。
- 伙伴互动菜单新增三按钮，卧室才显示晚安拥抱；不显示倒计时，仍可随时结束。缓存 `60.8-romance1`。`tests/test_romance60b4.py`、`network60b4.py`、`render60b4.py` 记录单元、真实双连接、离线 Phaser 验证，CI 增加网络回归。
- 当前远端基于 Alpha 8 + 已合并的 Beta 3 动作预览，完整 Beta 1/2 仍未同步，不创建正式 Beta 4 标签；依偎和晚安是已有拥抱姿态的时长及场景变体，不是全新逐帧身体动画。后续分支经检查后合并 main，不要求用户手动操作，不 force push。


## Beta 4.1.1 · 一个人，也很好（第一轮）

- 单人入口不要求手输房间码。客户端在 localStorage 保存独立随机 128 位小岛标识（S- 加 32 位十六进制）及独立身份令牌；不写入页面分享 URL。原双人房间格式不变，旧客户端缺省 duo。服务端 WebSocket 校验路径与 hello.mode 一致，锁内校验持久化 world.mode、主人上限（solo=1、duo=2）与原有身份令牌。mode 不是根据在线人数推断的；双人房间中一人在线仍为 duo。单人模式是服务器持久化游戏，非离线游戏。清除浏览器存储会失去当前访问凭据；账号恢复、跨设备迁移、solo 转 duo 尚未实现。
- life.solo / required_players 统一人数判断：适配修桥、徒步、town.can_sail、独自发起出海、海上和岛屿宝箱、登陆和返航、洞窟探索；保留位置校验、去重与旧奖励。hearth60 单人餐桌吃完一份清除食物，双人仍保留伙伴份数。memories60 单人给未来自己的信到时主动开启，封存时不返回正文；双人权限保持原样。
- 登录新增“独自生活”“双人家园”，记住上一次模式和双人房间；邀请链接优先双人。更多菜单可返回首页，单人隐藏主要双人互动入口，显示1/1。个人手账复用共享数据结构；部分旧文案和双人专属收藏尚未适配。副本、多人小游戏、真实双人亲密动作仍保留人数要求。
- 自动横屏：触屏竖持时旋转 body 90°，同源 CSSOM 中媒体条件、视口单位及安全区方向映射为逻辑横屏；不改变图片 URL。原生 dialog 位于 top layer，单独旋转居中。Phaser 初始尺寸取 world 容器，移动摇杆、瞄准、点击地图寻路与家具位置编辑通过 logicalPoint / logicalDelta 逆变换。移除横屏拦截和确认按钮；手机不显示全屏按钮。实际横持恢复原样式。浏览器系统方向、地址栏、键盘仍受 OS 控制；PWA manifest 保留 landscape。iOS Safari 等真机与全部弹窗/触控路径仍待验收，不承诺系统级方向锁。
- 新增 tests/test_solo6411.py、tests/network6411.py、tests/render6411.py；CI 加入网络回归。缓存 60.8-solo1。基线 Alpha 8 + 已合并 Beta 3 / Beta 4.1；完整 Beta 1/2 未同步，不创建完整 Beta 4 标签。后续先补足单人副本、小游戏、收集与文案，再推进单/双人骑行。


## Beta 4.1.2 · 自在的小岛（第一轮）

- 继续使用持久化 world.mode 判定 solo；一位旅人在线的 duo 不得进入单人规则。游乐园四种现有小游戏新增 solo 分支，不复制地图与存档结构：餐厅2份订单、自行切配烹饪；竞速按顺序完成2圈；竞技改为收集10颗宝石；机关遗迹两块踏板可先后锁存并独自搬运。单人计时延长30秒，成功奖励及历史记录仍由服务端统一结算；取消/失败无金币。
- main.invite_action 对 solo 直接启动符合距离、场景与忙碌限制的个人挑战；无虚构伙伴及自动接受邀请。个人远征可选原有四职业，单人生命1.25倍、受伤0.8倍、普通敌人数量和生命减少，守卫水晶初始物资提高；四室远征独自确认门、首领单符印破阵，不启用双人连携。支持单人主动结束、原有短时掉线重连。难度系初始参数，尚未完整人工通关与长期经济平衡验收。
- 前端单人旅程指南新增个人远航、游乐园、远征和手账入口；更新小游戏、战斗与海上标题，手机单人进入游乐园自动展开区域菜单。保留既有横屏机制和双人邀请规则；缓存版本60.8-solo2。
- 本地 Python 339/339、Node 11/11、JS 语法、network6412 与 render6412 三种尺寸验证通过。实际浏览器采用构造状态，网络单独测试；新增测试和 CI 网络用例。单人独立纪念卡、收藏条件、其余文案、跨设备存档及 Beta 1/2 完整资源同步仍待完成。此为增量预览，非完整版本发布。


## Beta 4.1.3 · 一个人的诗与远方

- 复用 dates57.SPOTS、路径校验与图集。solo 由持久化 world.mode 决定，不因 duo 一人在线而降级。五处赏景点支持单人安全座位；抵达、解锁、空闲和移动/离线中止仍由服务端校验。沿用 date_invite、date57 协议；solo 无需邀请，duo 仍必须双方确认。
- 赏景满2秒后主动收藏，沿用原纪念卡60张上限（滚动相册）和 memories60 时间轴存档机制。solo 卡记录一位实际旅人、穿搭、地点、昼夜天气及满8秒后的场景片段；不增加金币/材料、不生成虚构玩家，同一会话只能保存一次。旧卡兼容缺省 solo=false。卡片是合成插画而非真实摄影。
- collections58.catalog_item 为 solo 投影旅行收藏的名称、来源与无双人背景图，五个原约会收藏可独自达成；保留原目录 ID、永久已获得记录及照片墙，不改变双人数据。个人纪念树只需1位主人种下，仍按原成长时长及浇水规则。solo 拒绝伙伴信箱、心意角和小约定写入，回家变化计时通知仅发给实际主人。
- 前端旅行入口、赏景选点/导航、个人纪念卡、个人手账/未来信箱及收藏陈列按模式区分；隐藏单人相伴和寄花束入口，回家看看提供个人旅行/手账入口；虚拟横屏独立调整旅行弹窗宽度，缓存60.8-solo3。
- 自动测试：tests/test_solo6413.py、network6413.py、render6413.py。沿用旧版座位与真实天气，未新绘制地图；全部自然收藏的完整玩家流程、残余旧版文案、真实手机/长期平衡、单人存档转换及 Beta 1/2 完整美术待后续验收。


## Beta 4.2 · 与你骑行（第一轮）

- 保留 `interaction` 协议，ride 替代旧海岸乘车。个人小岛直接开始，双人家园必须双方在线、相距85以内并同意；一人在线的 duo 不自动降级为 solo。陆地可骑行范围 home/town/forest/mountain，场景切换自动解除骑行，不传送伙伴。室内、海域、洞窟、游乐园不开放。
- companionship.bike_start/bike_move/bike_people/bike_action：骑行状态保存在运行态 bond（solo/leader/scene/offset/started/distance/remembered）。双人座位水平偏移±44；两人移动轨迹分段通过原地图碰撞校验，每个轴独立尝试，统一速度270；乘客移动不控制车辆。ride_swap 仅当前驾驶者可主动交接，位置不跳变；stop 任一方可下车。断线、场景或姿态冲突清理运行态，不恢复骑行。
- 达到实际累计移动180世界单位且经过至少5秒后记录“独自骑行”或“一起骑行”；每次会话只记一次，同场景300秒去重，不奖励金币/材料。记录进入既有时间轴，非专属旅行卡。无需体力、限时或付费。
- world.bike64 只保存白名单配色 mint/rose/cream/ocean 与布尔 basket。双人使用共同车身配置，驾驶者骑行中可修改；未骑行时可自由设置。旧存档默认薄荷绿与花篮。
- Phaser drawBike64 使用单个 Graphics 实时绘制车架、车轮、辐条、踏板、花篮；复用现有坐姿人物图集与穿搭，不新增二进制资源。车轮/踏板相位取实际移动距离，减少动态效果时固定。初版使用侧向自行车与坐姿叠加，尚非完整四方向踩踏腿部图集；双人外观朝向由座位偏移确定。手机「更多 → 骑行」、PC 顶栏骑行打开独立弹窗；骑行 HUD 提供下车与交接。world25.js 路径检测支持 signed offset；旧船只 true 参数仍为+22。缓存60.8-bike1。
- 新增 tests/test_bike64.py、network64bike.py、render64bike.py，并更新旧 ride 座位间距测试与 CI。已验证基础规则与三尺寸渲染；尚待手机真机、完整骑行碰撞与方向美术、跨场景连续骑行、专属纪念卡。当前仍为增量预览，完整 Beta 1/2 美术未同步，不打正式 Beta 标签。


## Beta 4.3 · 星空之约（第一轮）

- dates57.SPOTS 增加海风烟花台（town 740,445）和海岸风筝草地（home 460,420）。继续使用原有 date_invite / date57、solo 直接开启与 duo 双方确认、地点距离和座位路径验证；移动、断线或其他活动结束当前赏景。任何昼夜均可体验，不消耗物资，不设节日或签到限制。
- date57 action=effect：烟花提供 gold（金色星雨）、rose（蔷薇爱心）、blue（海蓝星星）三种固定形状配色组合，服务端写入 style、at，8秒冷却；客户端按服务端时间显示约6秒的三次粒子绽放。风筝默认 butterfly，支持 star、heart、rabbit，共享当前造型，0.5秒切换冷却；双人分别绘制风筝与线。双方均可在已同意的活动内操作。减少动态效果时使用静态粒子和风筝，无闪屏。
- 烟花实际点亮且至少经过1.5秒、活动至少2秒后才可保存；风筝沿用2秒条件。effect 深拷贝进原纪念卡，原有一次会话一张、60张滚动相册、时间轴、收藏同步机制不变，保存后换造型不修改历史。未主动保存不生成纪念卡，无金币奖励。新增两个旅行收藏。复用 sunset/garden 背景素材，cardArt 做别名；纪念册、收藏墙与手账展示造型符号，游戏内照片墙采用旧背景纹理。不是实景截图。
- 前端旅行/约会入口扩充为七个地点；活动面板选择造型，烟花发射后关闭面板回到风景；保存和结束沿用现有按钮。缓存60.8-sky1。环境音继续沿用原有海岸/天气系统；独立烟花音效与专属插画、完整动态和真机体验仍待精修。
- 新增 tests/test_sky64.py、network64sky.py、render64sky.py；更新旧全图鉴测试和渲染夹具适配新增地点。测试包括单人风筝、双人同意后的烟花事件同步及SQLite重启。当前为增量预览，完整 Beta 1/2 素材仍未同步。


## Beta 4.4 · 只属于我们（第一轮）与首页资源优化

- 原 engine.js preload 清单360项、11,182,284字节（约10.7 MiB），旧 diorama.js 在模块加载时立即创建 Phaser 导致未进入游戏就请求全部纹理。现在 ensureGame64 仅在有效状态 renderStatus 后创建引擎，首次加载显示进度；返回首页隐藏画布，重新进入复用实例；隐藏时跳过0尺寸 resize，恢复可见时调整画布。原资源清单不变，进入游戏后仍全量预加载以保证场景切换完整。HTML隐藏图片使用 loading=lazy；dateImage 动态图片也延迟加载。Phaser JS 本身仍在首页加载。
- CachedArtFiles 仅对 art/ 成功200及304响应设置 public,max-age=3600；保留 Starlette ETag/Last-Modified 和条件请求，HTML/脚本不套用该策略。未使用 immutable，避免固定URL资源长期不更新。实际代理/CDN需保留该响应头，发布后若美术改变可使用版本化URL或刷新缓存。尚未测真实部署端请求瀑布及冷缓存网络速度。
- dates57 新增客厅固定休闲区 cinema(600,415)、dinner(760,420)，共九处活动。沿用服务端距离、碰撞、solo/duo人数、邀请与退出校验。影院提供海风物语/森林漫游/星河旅人三种程序绘制原创循环风景，无第三方视频流；晚餐提供海味晚餐/花园蔬食/甜蜜茶点三种视觉主题，不消耗食材，也不改变原料理系统。临时屏幕、餐桌、烛光与餐点只在活动中显示，不修改实际家具布局。固定区域被家具阻挡时需清理可通行空间。
- 共享 effect.style/at 由服务端校验；切换主题冷却0.5秒，双方均可操作。活动开始2秒后主动收藏，原有60张滚动相册与去重规则保持，增加两种旅行收藏，时间轴及纪念墙联动，复用客厅背景及主题标记。减少动态效果模式静态呈现；独立影片音轨、专属插画、完整沙发依偎动画和烹饪联动未实现。
- 缓存版本60.8-home4；新增 test_home64.py、network64home.py、render64home.py，更新五份旧渲染夹具的首页启动预期及地点数。仍为增量预览，完整Beta 1/2美术资源未同步，手机真机待验收。


## Beta 4.5 · 浪漫留痕（第一轮：风格纠偏与性能）

- 产品定位改为面向成年人和情侣的低压力生活养成：可爱但不幼态化，优先真实生活氛围、自然色彩、留白、动作与光影。暂停堆叠活动；既有单/双人玩法、服务端状态与存档协议不变。本轮没有重绘角色比例、地图、家具图集。
- 静享模式默认开启（localStorage banyu-quiet64，可点击顶栏随时切换），减少远处非当前交互的地图标记、非活动赏景点标记、拥抱/摸头漂浮爱心及装饰粒子。保留实际交互点、导航、当前动作提示、战斗/游乐园标识；活动中默认收起区域与更多菜单，仍可主动展开。UI 改为低对比边框、较方正卡片、温润中性色与文字题签；烛光晚餐换为较深木色桌面，移除不合时宜的脸前餐碗表现，保留原坐姿。
- 首次入岛 Phaser 清单由360项、11182284字节降为347项、10507454字节（减少674830字节，约6.0%）。仅将8张小镇/森林/山脉/洞窟/海域/3个海岛的地图背景移至首次到访加载；5张 v57-date-* 仅DOM使用的封面退出 Phaser 预加载，原DOM按需加载不变。战斗、美术共享图集仍提前加载，避免挑战时缺图。静享模式外围采用渐变而非重复请求模糊地图底图。
- ensureLand64：地图切换等待目标纹理，加载状态显示提示；非零移动命令暂时禁止，已成功加载纹理留在 Phaser 缓存中；同一时刻只提交一个请求组，每个目标最多3次应用层尝试、间隔至少按开始时间计3秒，失败可主动重试或返回首页。Phaser/浏览器自身重试与真实网络时延不在此计数内。保留 Beta4.4 首页延迟初始化及图片缓存。尚未完成全量按地图分包。
- 相册签名仅依赖当前房间、模式及相册数据，不随天气、玩家位置或活动状态刷新整张DOM；其他旅行页仅对实际可见字段比较。缓存版本60.8-calm5。
- 下一轮美术重点：成人化Q版身材比例与姿势、自然材质（木/布/石/光影）、角色与宠物动作；统一原创美术而非增加小图标；保留独处/相伴自由及原有存档。完整美术、音效、踩踏及全资源按需加载仍待完善。完整Beta1/2未同步，仍为增量预览。


## Beta 4.6 · 生活的质感（美术基础第一轮）

- 不增加新玩法。延续面向成年人和情侣的克制生活养成方向。portraitRow66 / portrait66 对原有站姿、普通步行与坐姿的帧执行分段比例重映射，头部区域收窄、躯干和腿部相对伸长；帧名称、底部锚点、渲染外框、角色位置及服务端碰撞不变。支持经典角色与模块化换装，先合成表情再调整比例。战斗、骑行、睡眠、牵手/拥抱、专属手势及旧赏景姿势仍采用原图，避免破坏动作和家具的接触对位。不是完整角色重绘。
- furniture66 / materialPixel66 在原始家具画布上进行确定性低幅色彩和材质处理，按暖棕色区与其他区添加细纹，保持透明度、尺寸、旋转和家园主题选择。室内家具接触阴影替代部分室外式大投影；地毯不参与人物遮挡淡出。未重新设计家具几何形状，原素材均保留。
- 室内夜色阴影随服务器时间增强，非关闭灯光时叠加少量暖色，白天窗边有分层柔光，阴雨减弱；光照不改变真实位置、交互或存档。默认静享模式下减少冗余宠物休息点标签，并把桌面次要功能集中在更多菜单；关掉静享恢复原菜单行为。没有隐藏功能或增加资源请求。
- studioCache66 限制人物帧72张、家具32张，优先复用，容量满时淘汰未被实体引用的最旧纹理；无法分配时回退原图。按需生成 CanvasTexture，不增加二进制素材和 HTTP 请求。缓存版本60.8-studio6。首次入岛仍347项纹理；不宣称真实设备帧率有提升。
- 测试扩展 preload60a8.test.mjs 的比例锚点与色彩确定性检查；新增 render64studio.py，在实际 Chromium/Phaser 构造状态中验证经典/自定义角色、坐姿、步行帧、眨眼、材质复用、菜单、前一版按需地图、相册、影院晚餐与自动横屏。下一轮才进行完整成套原创角色与家居重绘、衣服材质、复杂姿势自然过渡、镜头构图及环境音。完整 Beta1/2 素材仍未同步，此为增量预览。


## Beta 4.7 · 美术重生（第一批原创矢量美术）

- studioPen67/studioRoom67/studioPerson67/studioFurniture67 为新的 Canvas 2D 矢量绘制源码，不再通过旧图像逐行缩放来形成日常人物；旧素材保留作为兼容回退。新人物有三方向、八步态相位、普通坐姿与眨眼，使用现有八项自定义穿搭字段，经典十种 look 映射为新视觉配置。经典原衣饰细节并非逐像素复刻。衣橱自由搭配四方向/坐姿预览同步新画法；历史照片、经典选项缩略图与复杂姿势仍显示旧素材。
- 室内新背景保持原2000×864画布与游戏坐标，客厅/卧室/厨房分别绘制不同墙面装饰，木地板、窗帘、窗景及墙面使用既有饰面数据/主题；新背景生效时不叠加旧饰面纹理。原地形、门口、家具位置/尺度、服务器碰撞和光照逻辑不变。正向沙发、桌子、地毯重绘，其他物件（含床与厨房操作台）及90度旋转图保留兼容纹理，以保护睡眠和料理对位。
- 新纹理按需生成，人物80张、房间3张、家具20张独立有界缓存；不添加二进制图片或HTTP请求，首批预加载仍347项（旧素材仍为特殊动作所需）。普通人物直接生成新纹理，避免同时生成旧自定义图集；失败/容量不足可回退。缓存版本60.8-rebirth7。实际手机内存/帧率未测。
- 本轮只完成美术重生第一批。人物是原创简化矢量角色，并非全量手绘精细图集；拥抱、牵手、睡眠、骑行、战斗、部分手势/操作及户外背景、居民、宠物尚未统一，切换特殊姿态可能出现风格差异。旧照片内容保留。后续应优先统一全动作与家具几何/接触位置，再重画海岸、森林、小镇。完整 Beta1/2 资源仍未同步，增量预览非正式版。

## Beta 4.7.1 · 人物新生

以 Beta 4.7 合并提交 d2f66a7 为基线，只调整客户端美术。`studioPerson67` 输出 224×224 透明 Canvas，站立鞋底 y=216，侧面朝右由既有 flip 翻转，坐姿鞋底 y=207；三方向、8 步态、眨眼和原有配色白名单共享衣橱预览。纹理前缀 person67-471，沿用 80 项缓存上限；不修改服务端、碰撞、座位、联机、存档。当前保留特殊双人互动、骑车、睡眠、战斗原帧；需在真实画面检查与新比例的衔接。此版仍为原创矢量插画，不宣称手绘精灵或完成视觉验收。

## Beta 4.7.2 · 爱有形状

基于 ffa5f22（4.7.1），仅客户端：pairViews 共享插值；personArm472 提供肩、肘、腕像素锚点，pairPoint472 按 Phaser 画面变换转换；pairSide472 判断有效接触手臂，纹理缓存 key 仅增加接触方向，仍上限80；drawContact472 在原 pairArms 层绘制接触动作，原图集保留为异常回退。独立人物、衣橱与赏景仍用同一 224px 渲染器。未修改网络协议、服务器规则、坐标、相机或存档。骑车、卧床睡眠与非双人特殊手势暂未重绘；需浏览器及真机确认接触、遮挡和服装一致性。

## Beta 4.7.3 · 家的温度

基线 c8d1559：修正上一版浮点误差测试。roomFinish473 规范化 inherit，roomWindows473 为背景和窗格特效共享坐标（房间左边 x=100）；studioRoom67 输出2000×864，保留房间轮廓和出入口。studioFurniture67 支持正向 sofa/table/rug/bookshelf/plant/lamp，尺寸取原纹理，prop67 缓存上限20，room67 上限3。床及旋转家具沿用原素材避免影响既有枕位/座位，厨房工作台、炉灶及柜类未重绘。无服务端、存档、玩法修改；浏览器与真机视觉验收尚未完成。

## Beta 4.7.4 · 岛屿如画

基线 d313924。landscapePixel474 逐像素调整四个区域的颜色并叠加确定性细微笔触；studioLandscape474 复制原图及透明度，不改变地图轮廓。studioNature474 原创树/岩石，保留原纹理宽高和 sprite 脚底/深度；建筑只做原图材质统一。land474 缓存4张，nature474 上限16；仍由 ensureLand64 懒加载原图，仅切换地图或缓存缺失时生成，不在每帧重新绘制。landscapePlant474 固定种子，仅地面装饰，无服务端与导航/坐标变更。保留原素材回退。注意新树岩轮廓需真机检查遮挡、地面装饰与路径的视觉关系；不宣称手绘全新地图。海域、探索岛屿、洞窟留待后续。

## Beta 4.7.5 · 光阴有色

基线 d04c719。daylight475 按服务器24小时值循环插值色温、明暗、光照和晨昏阴影；weatherBlend475 分开平滑雨、雾强度；windowBeam475 使用4.7.3窗格坐标，rainPoint475 使用确定性雨滴轨迹。局部光影使用既有 Phaser Graphics 层，雨丝上限64（安静模式36），无新增纹理/网络请求；低动态模式禁用移动雨丝及动态水波，保留静态光照与天气。无服务端、地图、存档及玩法修改。星点仅出现在室内窗格或原观星活动；未创建天空几何、真实反射或物理光照，需实际画面和低端机性能验证。

## Beta 4.7.6 · 视觉诗篇

以168db6d为基线，包含4.7.1至4.7.5全部提交。dailyPose476 保留既有行为规则，仅调整普通非载具人物姿势；睡眠独立头部纹理（12项缓存），不修改床枕坐标。cinemaFrame476 按视口及双人间距计算镜头目标，退场沿旧目标混合，减少动态模式不放大。view476为临时手动观景，不暂停世界，不改变权限；Esc/按钮退出，战斗/小游戏/邀请自动恢复 HUD。renderRatio476 仅控制后备缓冲像素数，省电/均衡/高清上限1/1.5/2及180/360/600万像素；刷新应用设置，不保证具体帧率。保护当前地图纹理免遭缓存驱逐。现有地图、家具、特殊载具、战斗、NPC和纪念卡仍有旧素材，不能声称全画面重绘。Chromium 工作流新增截图报告；需核验 CI、实际画面及真机性能后合并。


## Beta 4.7.6 · 上线验收

发布候选以 PR #17 为唯一整合入口。旧 PR #12–16 的提交已包含，无需逐个合并。CI visual 固定 Ubuntu 24.04 以兼容 Playwright 1.50；实际浏览器 fixture 不替代真实双设备联机。验收清单见 docs/RELEASE-476.md，任何未完成项保持未验收状态。发布说明置于 README 首部。

## RELEASE 02 · 玩家视角

以17a825c为基线，上一轮7eb47c5的test和visual均成功，截图产物包含39张。实际截图显示首页插画与室内矢量素材仍有风格落差，桌面房间占屏较小；indoorFrameR02 按820×433范围适度放大桌面室内，不改变坐标及触控镜头。todayIdeasR02 从实时快照生成最多3项可选建议，仅复用现有面板，忙碌时禁用，双人离线不推荐需双方在场的约会。回家近况不再自动弹窗，保留既有入口与数字提示。无服务端与存档修改。新增 tests/playerR02.test.mjs 及 browser fixture；此轮并非真实玩家行为测试，不能证明留存或审美满意度。

## RELEASE 03 · 第一眼的心动

基线 b71d6dc 的 test/visual 已成功，审阅42张 Chromium fixture 截图（artifact 15582622509）。实际问题为大尺寸收藏框与照片遮盖窗景、墙面重复装饰、观景仍有文本。wallLayoutR03 使用壁面展示坐标，不修改收藏内容；labelScaleR03 将普通字体上限约14 CSS px、地标约16 CSS px，viewR03 仅跳过场景标签和地标绘制，不删除 landmarkHits。背景与人物缓存版本更新；无服务器、存档、碰撞、家具槽位调整。新增2个 Node 用例及浏览器观景/墙饰检查。未全量重画人物或家具；封面仍为独立插画。待新截图检视。

## RELEASE 04 · 万物有灵

基线4a5b49c的四项CI全部通过。motionBudgetR04 控制额外环境层绘制频率及粒子上限，不限制游戏FPS。breezeR04/airR04 跨帧保留，按8/15/24Hz重建，场景切换/减少动态/战斗清空；树木、花草与窗帘沿windR04确定性风场。studioCurtainR04 64×144纹理，三种装修色共享最多3项缓存，room67-r04底图仅在实际运行省略烘焙窗帘，独立绘制固定顶部转轴。clothFrameR04 仅户外独立站立且长发/裙装启用，最多三个变体，仍用80项人物纹理缓存，旧缓存键前缀保持测试兼容。宠物原服务器模式不变，仅姿态变化。新增4项Node测试及浏览器减少动态/窗帘用例。无存档、坐标、玩法或协议变更；非物理布料模拟，实际GPU/CPU与FPS未测。

## RELEASE 05 · 丝滑如初

基线53da0a6：visual曾通过，test因petMotion63 play/social角度2.4°超过既有2°约束失败，恢复2°。createPerfR05使用180样本有界环形数组，帧间隔来自Phaser update时间戳，updateMs只量场景JS（不代表GPU完成耗时）；暂停/无状态/地图加载清空窗口，缓存计数累计。FPS为实测采样而非承诺；fps.limit仅省电30，均衡/高清目标60而不限帧，跟随浏览器刷新。内置Phaser的stepLimitFPS达到阈值后清零累积delta，若硬锁60可能在60Hz屏幕上跳帧，故避免；省电实际帧率也需浏览器和真机验证。applySpriteR05只写变化属性，不更改遮挡/动态覆盖逻辑。地图预计算xPhase/xHash/ySin等保持同一调色公式，测试逐像素比对。外观缓存保护所有挂接纹理，8项满且无可驱逐时沿用调用者回退。Three.js仅实验模式运行RAF；2D性能文本仅面板开启1Hz刷新，关闭/销毁停止。首屏仍保留原资产清单，地图仍懒加载；不冒险延迟战斗资源。没有修改WebSocket频率或碰撞。新增3项Node测试与Chromium性能JSON（fixture、非真实设备/GPU基准）；真机帧率、首屏网络耗时、内存/发热、GPU与Canvas对照待实测。

## RELEASE 06 · 正式启航

基线90c93e4。部署审计确认 compose.yaml 固定 banyu-game / banyu:latest / banyu-data / 8000，deploy.py 会主动探测旧容器并停止替换，新目录或仅更改项目名不安全。新增 standalone compose.preview.yaml：isle-preview / isle-preview-game / isle-preview:rc / isle-preview-data / 127.0.0.1:18000，不使用 deploy.py，不合并两个配置，不改变生产部署或服务端。CI 同时启动测试生产与预览服务，验证两者健康及独立挂载，分别 down 且不删卷。该预览默认仅本机访问。真实旧库副本、双设备、GPU/真机性能未验收，正式合并和 tag 保留人工发布门槛。

RELEASE 06 补充：90c93e4 的 visual artifact 15584438387 已获取，46张PNG、3份JSON，混合样本FPS为4.80/12.41/14.91，不能视作真实GPU数据或性能达标。详情 docs/RELEASE-476.md。增加5秒稳态窗口，单独记录renderer及减少动态状态，不把截图时延混入新窗口。不修改游戏逻辑。

## R07 手机适配与手势缩放

基线4da04e1四项CI通过。手机入口使用 body.hybrid-layout 横向双栏，原虚拟横屏 CSS 单位转换继续生效，软键盘/极短视口允许滚动。createPinchR07 按pointerId管理触点，12 CSS px单击阈值，多指序列直到全部释放均不产生tap，pointercancel/lostcapture/blur/切屏清理；物理触点距离不依赖旋转。wheelZoomR07 归一化deltaMode，Safari gesturechange作为补充。viewZoomR07仅本地镜头，范围0.75–2倍，放大跟随自己而非双指中心；复位恢复原镜头，自动双人镜头在手动缩放时暂停，战斗/挑战/Three.js不允许缩放。原坐标变换worldPoint使用实时camera，无服务器/存档/资源变更。新增3项Node测试及三视口浏览器手势/小屏表单断言；真机Safari和触控板兼容仍需验证。


## R08 实际部署回归

基线5a44e08四项CI通过但用户反馈无效；main仍d2f66a7，若部署main则没有R07。不能确认用户实际运行分支。R08更新版本标识、入口缓存策略、visualViewport尺寸和原生touch/文档wheel输入，缩放按钮常驻可用生活场景。diagnostics只读且不含房间身份/令牌。新增真实HTTP/WS浏览器测试 tests/mobile_live_r08.py，独立临时SQLite，非用户真实设备。保留旧fixture；真实iOS和线上代理缓存未验证。未改游戏规则与存档。


## 2026-12-02 · 主线整合（Beta 4.7.6 / RELEASE 01–06 / R07–R08）

按仓库所有者要求，将 PR #17 作为唯一整合入口合入 main，保留全部历史提交；PR #12–16 已被包含，不重复合并。整合基线 d2f66a7，R08 功能提交 41f81f4。本节为交接摘要，以上各阶段记录为历史，不代表当前分支仍未合并。

- 美术：4.7.1 人物新生、4.7.2 爱有形状、4.7.3 家的温度、4.7.4 岛屿如画、4.7.5 光阴有色、4.7.6 视觉诗篇；日常矢量人物、双人接触、室内材质、地景与昼夜雨雾、观景与双人镜头。特殊战斗/载具等仍保留兼容素材。
- RELEASE 01–06：玩家可选活动入口、轻量引导与回家近况、室内构图、观景标签、风场和动态层、纹理与渲染优化、性能诊断、独立预发布配置及回滚清单。2D 为主，Three.js 实验仅兼容既有设置。30/60 FPS 为目标而非实测保证。
- R07/R08：手机横屏登录紧凑双栏、visualViewport 实际可见尺寸、双指捏合/滚轮/触控板/按钮缩放（相对默认镜头 75%–200%，战斗与挑战及 Three.js 实验模式不启用），单指抬起确认移动。当前页面版本标识「移动适配 R08」，JS/CSS 查询版本 60.8-mobile08；window.banyuDiagnostics() 可只读检查 build、ready、zoom、cameraZoom、zoomAllowed、renderer、视口尺寸，不含房间身份/令牌。
- 缓存回归：41f81f4 常规 test 两项通过、Chromium 构造状态渲染通过；新增真实 HTTP 测试在 GET / 的 no-cache 断言失败，尚未进入实际触控阶段。原因是 StaticFiles 根路径可归一化为 "."；补齐根路径和 HTML 响应的 no-cache,must-revalidate 条件。保留原断言，重新触发 CI；不宣称修复后真实浏览器或 iOS 真机已通过。
- 测试：Node 单测、Python 单测、八项网络回归、Docker 双环境健康与卷隔离、Chromium fixture、真实 Uvicorn HTTP/WS/CDP 输入回归。查看 Actions 对应最终 main SHA，不能以旧版本结果代替。
- 部署：生产使用 main，先备份 SQLite 及配置，再以原有部署文档升级；预览用独立 compose.preview.yaml，18000、isle-preview-data，不使用 deploy.py 替换线上固定容器。合并代码不等于自动上线，不打正式 tag。真实手机单屏、双指及滚轮、帧率/发热、旧库副本与双设备体验仍待验收；如页面没有 R08 标识，先核对部署提交、容器镜像及反向代理/浏览器缓存。


## R09 · 实际体验回归

以 main cdbea27 为基线。R08 test通过，visual真实HTTP桌面和横屏通过，竖持双指超时（job 143357274437），不能宣称全部输入通过。R09 登录重做左封面右卡片、实际可见尺寸、短屏保留必要项；build mobile09。anchoredCenterR09 使用 Phaser 渲染坐标（不除pitch）与归一化逻辑屏幕点，双指开始捕获世界点、移动保持在中点，滚轮以鼠标点为锚；地图边界优先，手动镜头保持至复位或切换场景。按钮以画面中心缩放，不修改服务器坐标。登岛用户激活时请求文档全屏/尝试orientation lock，浏览器拒绝则保留虚拟横屏；iOS Safari不保证强制全屏。地图头部固定，内部可滚动，虚拟横屏用logicalDelta将横向物理拖动映射为逻辑纵向滚动，防止拖动误点。测试新增锚点单测、真实地图滚动/关闭、触点走廊和多步原生手势；真实iPhone/线上环境仍需验证。


## BUGFIX 01 / R10 · 基础交互稳定性

基线 main 73779c7：test 成功、构造状态 Chromium 成功、真实 HTTP 桌面/正常横屏通过（含地图滚动/关闭及缩放），竖持自动横屏双指仍超时（job 143365642452）。未确认具体浏览器底层事件丢失原因；代码审计发现 Pointer Events 和 Touch Events 共用跟踪器且可能重复接管，resize 无条件 resetInput。R10 现代浏览器只用 document capture Pointer Events，TouchEvent 仅不支持 PointerEvent 的兼容分支，UI/摇杆不接管；仅真实布局/方向变化清空输入。只读 diagnostics 增加输入计数用于定位失败（无身份信息），真实测试失败输出 JSON/截图。普通弹窗统一逻辑屏幕最大宽高、现有关闭表单 sticky，邀请确认流程不改变；键盘及预测移动统一阻断所有普通弹窗。地图独立滚动和返回保持 R09。新增真实背包可见关闭检查。无玩法、协议、存档改动。build bugfix10 / 稳定性修复 R10。真机与新 CI 仍待复验，不把 R09 失败标记为通过。


## BUGFIX 02 / R11 · 移动端全面适配

基线 e1257e4：test通过、visual真实桌面与正常横屏通过；竖持双指失败（job 143368871746）。诊断 down=3（地图拖动1+双指2）、accepted=1、zoom=0、cancel=0、layoutReset=1，表明第二触点未被接纳，但没有足够信息断定是button还是命中目标。R11 触摸pointerdown不要求鼠标button=0；已开始场景手势的后续触点可在画布范围内接受非交互覆盖层，仍排除显式按钮/摇杆/输入/弹窗。只读诊断记录最近12次触摸按下的接受/拒绝原因、控件ID、坐标及button；不含个人身份。真实测试按两个连续touchStart模拟两指依次接触，保留真实CDP输入和缩放断言。普通弹窗共12个采用固定返回栏+独立内容滚动区域，既有表单和节点移动而非重建，保留监听、ID、邀请确认和地图特殊布局。虚拟横屏普通滚动使用逻辑轴拖动，排除输入/选择和设计编辑区。新增11个弹窗实际视口几何探测（非所有玩法入口流程），真实地图与背包入口仍测试。缓存60.8-bugfix02，登录标记移动端修复 R11。最新CI与真机仍待验证。

R11补充：提高独立弹窗外壳样式优先级，避免历史 ID 选择器使外层继续滚动；背包存在溢出时执行原生拖动/滚轮并验证滚动后返回。短内容无需滚动。


## 协作约定（用户明确要求，后续长期执行）

每轮开发结束时，提供一个可直接点击的「开始下一阶段」操作按钮，点击即提交对应阶段名称并继续开发；不要要求用户重复手打“开搞”或常规确认。按钮属于聊天交互，不在游戏中新增开发入口。新会话继续开发时，先读取 DEVELOPMENT.md 和 main 最新状态，沿已确定路线执行，优先修复失败回归，提交代码、测试及文档，再提供下一阶段按钮；没有按钮的客户端可使用等价短指令。不得把按钮描述为后台自动开发或绕过发布/敏感操作权限。

## BUGFIX 03 / R12 · 操作与镜头

基线535b6cf常规test成功，Chromium fixture成功；真实浏览器检查尚在运行，未声称R11竖持双指已修复。修正点击寻路的拐角容差（advanceTapR12 检查直达下一路点是否仍可行，避免切进障碍），终点减速、移动目标重新寻路保留原25秒期限及进度，超时/目标变动明确提示；不变更服务端碰撞。双指接纳后清空行走输入、多指手势直到全部释放都禁止移动/自动门户；锚点经过100%时保留手动取景，点击复位才清除锚点并恢复跟随，地图边界和战斗限制仍有效。新增3项路径单测、手势状态单测及真实复位断言。构建 bugfix12，登录标记操作修复 R12。真机和最新CI待验收。

R12补充证据：R11最终visual失败（143373444595）；桌面及正常横屏含普通弹窗几何探测通过，竖持日志显示第一触点命中guideMap按钮而被正确拒绝、第二触点命中CANVAS；此前单纯猜测button值不成立（两者均0）。移动引导保留文字/收起，隐藏重复地图与旅程快捷按钮（主HUD已有入口）；真实手势测试通过真实收起操作释放引导遮挡，再使用原生CDP输入，不放宽真实控件拒绝规则，仍须CI复验。


## BUGFIX 04 / R13 · 联机稳定性

基线 main 479ba69，常规 CI 通过、构造状态 Chromium 通过，真实浏览器仍在运行。双人首次连接先在本地持久化32位随机owner token再发送hello，避免服务端落盘后welcome丢失导致重连申请另一个席位；不改变既有有效token、不自动重放业务动作。当前socket必须先收到有效welcome和包含自身的state才恢复输入，close及时清除socket引用，4001/1008/明确拒绝回登录并保留提示，不自动抢回被替换会话；离线停重试、online/回前台恢复，前台ping给心跳一次响应窗口。diagnostics仅增加连接状态/计数/closeCode，不泄露token或房间码。服务端detach_player_r13在房间锁下统一旧连接替换与正常断线的清理，只有当前socket可以移除角色；保持现有约会/同行/挑战取消和安全位置恢复策略，战斗暂停/恢复沿用既有机制，不新增跨服务器进程位置持久化。新增真实Uvicorn/WebSocket测试 networkR13.py（临时SQLite），覆盖welcome未消费时使用已知token重连、第三人拒绝、旧连接4001、邀请清理、安全位置恢复、伙伴连接及进程重启后owner身份。build bugfix13、登录标记联机修复 R13。最新CI及真实弱网/双设备仍需验收。

R13补充：R12最终两项CI均成功（479ba69，test/visual，含真实桌面、横屏与竖持双指及弹窗回归）。networkR13 初始测试等待临时SQLite中第一主人已提交后再连接第二人，不消费首个welcome；消除测试登录顺序竞态。R13自身检查以最新main为准。


## BUGFIX 05 / R14 · 性能与内存

基线23bbaca常规test已成功（含networkR13），visual仍在运行。首屏不再预载5套战斗职业的10张方向/行走图集，仓库文件合计1,056,846字节（压缩WebP源文件，不等于真实网络/内存节省）；首次进入战斗前按缺失图集批量懒加载，原地图加载提示及三次自动尝试/手动重试继续使用；成功后复用，不重载，不修改服务端模拟。仅延迟战斗图集，其他首屏资产保持兼容。加载期间阻止非零移动和主要主动战斗输入。每2秒检查精灵/标签，连续隐藏15秒才销毁对象并清理对应motion/steps/occlusion，不删除仍被引用的纹理；既有LRU在后续需要空间时可驱逐释放引用的纹理。减少逐帧matchMedia创建，返回首页时暂停已就绪的2D循环，重新登岛唤醒；Three.js实验模式仍有自身循环机制。性能诊断增加纹理source计数和RGBA宽×高×4估算、闲置回收、战斗图集数，估算不是实际GPU显存或JS堆。测试新增延迟加载门槛/去重/复用和对象回收单测。build bugfix14，登录标记性能修复 R14。当前未完成真机温度、长时间GPU内存和生产网络验证；CI以最新main为准。

R14补充：浏览器 fixture 使用真实 Phaser loader 验证生活场景 battleSheets=0、首次按需10张并复用，输出 texture-r14 JSON；真实HTTP测试加入返回首页暂停/重新登岛唤醒及生活场景未请求战斗图集断言。Three.js退出时仅在画布可见时唤醒，避免返回首页反向唤醒2D。主动战斗技能/锁定亦在加载期间阻断。没有真实远征计时与战斗操作实测；首次战斗延迟为新增权衡，保留既有回归。

R14 CI补充：dab9b42 的 visual 在离线脚本初始化失败，脚本只移除 export function，遗漏新增 export const；修正离线模块转换及延迟图集的 data URI 映射，保留真实HTTP模块测试和全部原断言。重新触发CI，尚不视作通过。


## 协作约定补充（2026-12-02，用户明确要求）

后续默认以 main 为唯一开发基线，完成修改、测试和开发文档后直接提交或合并 main，无需再询问是否合并；保留历史、不得强推或删除未合并工作。CI 未完成或失败必须如实记录，优先修复已有回归。合并不等于上线，不自动部署生产或删除存档。每轮结尾继续提供可点击的下一步按钮。

## BUGFIX 06 / R15 · 玩家验收与交接

R14基线6dba35d，Actions 46858981906 的 test 和 visual 均成功：365 Python、56 Node、9真实WebSocket脚本、生产与预览容器健康和独立卷；三种真实HTTP视口登录、地图/背包滚动及返回、原生鼠标/触摸缩放、其他弹窗几何、返回首页暂停/重登恢复、生活场景无战斗图集网络请求；离线fixture真实Phaser加载10张战斗图集并复用。R13网络回归含身份持久化、旧连接替换、第三人拒绝及位置恢复。以上是R14证据，不代表R15自身检查已经通过。

R14 artifact 15593223658（58 PNG，9份JSON）；已抽查桌面与手机登录、房间、卧室、厨房、夜景和竖持缩放。登录控件可见，场景正常；封面与实际美术精细度差距、HUD密集仍存在。预载337项/9,450,608字节，相比R13历史347项/10,507,454字节减少10项/1,056,846字节。5秒稳态Software WebGL采样如下（不同CI机器/时段不可作受控性能对比）：

| 视口 | R13 FPS | R14 FPS | R14 P95 ms | R14 场景JS ms | R14预载至就绪 ms |
|---|---:|---:|---:|---:|---:|
| 桌面 | 3.10 | 6.18 | 316.6 | 0.51 | 1553 |
| 横屏 | 10.58 | 19.87 | 83.4 | 0.48 | 1561 |
| 自动横屏 | 8.33 | 19.32 | 100 | 0.45 | 1670 |

生活场景纹理361 sources，RGBA理论496,593,568字节（约473.6MiB），战斗图集0；加载后10张，短样本不能证明无泄漏。软件渲染FPS低于目标，不能视为真实GPU性能或真机达标；真实iPhone/Android、Safari全屏限制、温度、电量、长跑内存、生产网络、真实旧库副本尚待用户验证。暂不扩大功能范围。

R15新增独立浏览器双人测试 tests/player_live_r15.py（真实Uvicorn、临时SQLite、不同浏览器存储上下文、实际登录/键盘移动、观察服务端快照、单方离线恢复、位置与席位、返回首页及重登、10秒双端省电模式性能采样、实际截图）。不直接修改游戏状态、不记录token，CI新增独立步骤。window.banyuPerformance() 提供按需只读性能摘要，不给高频诊断增加纹理统计开销。版本标记验收版本 R15 / bugfix15。R15新增测试待CI验证；不宣称真人或真机实玩通过。

## STABLE 01 · 最终稳定性复核（2026-12-02）

- 功能冻结，运行时 build 仍为 `bugfix15`，不新增玩法、不修改协议、存档 schema 或部署脚本。
- 基线 [`0e4ded4`](https://github.com/Frica01/banyu/commit/0e4ded4f79ebfcbc2c6602064fbfceafc3169021)： [CI 46863897722](https://github.com/Frica01/banyu/actions/runs/46863897722) 的 test/visual 均 success。已复核实际日志：365 Python、56 Node（0 fail）、9 项真实 WebSocket 回归脚本、JS 语法、Docker 构建、生产/预览健康与不同数据卷均通过。
- visual 实际执行三种视口 Phaser 回归、真实 HTTP 登录/输入/弹窗/暂停恢复及 R15 双人回归；历史 visual 的 `ReferenceError: game is not defined` 在后续 R14/R15 成功运行中未复现，无当前失败项需要修改运行时代码。
- R15 使用同一个 headless Chromium 进程中的两个隔离 BrowserContext、实际 Uvicorn、临时 SQLite、实际 UI 输入及服务端 WebSocket 快照；验证双向移动、单方断网与恢复、席位和位置恢复、返回首页和重登、10 秒省电档并发观察、无 pageerror。不是两台物理设备或两个独立浏览器进程。短采样不能证明长期内存/温度或真实 GPU 帧率。
- CI artifact [15595316560](https://github.com/Frica01/banyu/actions/runs/46863897722/artifacts/15595316560) 已上传（23,270,902 bytes）；截图及性能 JSON 供复核，不将产物存在等同于人工视觉验收。
- 当前可作为独立预览体验候选，非全面生产放行。真实 iOS Safari/微信/Android、两个实体设备、生产 WSS/网络、长时间性能、真实旧库副本升级及备份回退仍未验收。
- 本轮仅修正维护文档与发布入口；新提交 CI 需另行核对，不能用基线 CI 替代。默认 main，不创建新标签、不自动部署。

## 手机优先 · 实际体验反馈修复

用户实际反馈地图及大量列表难以滑动、远征移动轮盘偏小；优先手机，桌面其次。统一地图、普通弹窗、邀请、手册、HUD和嵌套列表的 TouchEvent 滚动，支持真实横屏与虚拟横屏（虚拟横屏也支持物理上下滑），嵌套列表到达边界时向外层传递滚动增量，拖动不触发点击；保留输入框、选择框、布局编辑及场景缩放的原有交互。战斗移动轮盘按逻辑屏高增至120–166px，摇杆行程按实际直径计算，攻击/技能区独立适配；原远征玩法、网络协议、存档、版本号不变。真实HTTP测试扩展地图正反滑动、可滚动弹窗、手册、真实单人远征触摸及移动发送/释放。实际 CI 结果以本提交检查为准；iOS Safari/微信及实体 Android 尚待实机验证。

补充：远征六技能固定三列两行，普攻位于右下、闪避邻近；防御额外塔按钮使用紧凑布局。手势结束仅抑制对应触摸合成点击，不吞掉鼠标/键盘输入；测试等待真实战斗图集加载并检查摇杆/攻击键中心实际命中，以及发出的移动与释放消息。

## MOBILE II · 拇指之下（手机第一平台）

用户补充：点击地面移动角色、点击 NPC/物品靠近并交互、单指滑动场景仅移动镜头；远征方向轮盘固定。实际基线 878ca10 的常规 test 成功，visual 在普通弹窗滑动回归超时（与 179bb84 同类）；旧测试没有输出具体弹窗名称。本轮原生横屏恢复浏览器惯性滚动，虚拟横屏保留统一触摸坐标转换；关闭弹窗只清理本弹窗手势，测试重置滚动位置并记录失败界面。生活场景单指拖动超过12px锁定镜头手势，取消旧寻路而不发送非零移动；两指仍缩放，点击地面/已有可交互目标沿用权威寻路和距离校验。点击目标恢复镜头跟随，手动跟随按钮可重置；地图边界仍由摄像机约束。远征不允许自由拖镜头，摇杆固定左下，技能固定右下，避免 HUD 遮挡；按真实顶部栏尺寸调整面板位置。攻击按住与松手沿用服务端处理，避免一次触摸同时触发 pointerdown 和 click 双重攻击。测试加入真实单指镜头拖动不产生角色移动、实际双指同时摇杆及攻击、原有弹窗和联机检查。未新增玩法/协议/存档字段；当前提交的 CI 与 iOS/Android 实机结果尚待验证。

## MOBILE III · 如臂使指

MOBILE II CI 46870200475：test 与三视口渲染成功，桌面、568×300 真横屏（7个普通弹窗滚动及真实远征双手操作）成功；320×568 虚拟横屏 memoryDialog 滑动失败（scrollTop=0），后续双人测试被跳过。修复虚拟横屏手势所有权：PointerEvent 文档捕获、越过阈值后由实际滚动区捕获指针；旧浏览器使用 TouchEvent 兜底，真横屏保留原生惯性滚动。手机弹窗内旅行日志/回家记录/岁月列表取消嵌套限高。NPC 身体与标记优先于重叠商铺热点，补齐宠物/家具命中、寻路到达容差、移动目标重规划；手机引导同步手势规则。新增只读诊断和真实 HTTP/CDP 断言：实际角色位置、地面点击、花园物品、森林 NPC 交谈、相机中心真实移动、固定摇杆和同时攻击移动、失败截图。CI mobile 独立并行，仍要求完整检查，不让移动端失败阻断双人联机验证。未新增玩法、协议、存档字段或游戏版本号；最新提交 CI 与实体设备验收待实际结果。

## MOBILE IV · 轻装上阵

MOBILE III CI 46871509607：常规测试与渲染、独立双人联机均通过；手机任务真横屏通过地图/捏合/镜头/地面移动断言，花园交互超时，失败截图实际显示角色坐在长椅（并非成功打开花园）。修复优先识别实际可见物体 sprite 的范围，标记/标签关联正确目标，拒绝隐藏标记，按下时记录目标与世界坐标、松手确认同一目标，拖动/捏合不触发点击；真实触摸测试等待相机稳定、选择命中区域内部、记录实际按下目标而非仅靠查询诊断。战斗时隐藏生活顶栏与手册、环境栏，紧凑状态和雷达，保留生命、领主、符印、关卡出口、防御资源及退出；退出恢复生活 HUD。摇杆按下取消挂起的场景手势，活动摇杆/普攻不被场景点击抢占。新增战斗 HUD 恢复及再次触摸取消测试，手机优先、不同视口失败仍继续其他视口但汇总失败，避免前置失败完全掩盖虚拟横屏。未增加新玩法、未改协议/存档/版本号；最新 CI 与实际 iOS/Android 验收以结果为准。

## MOBILE V · 行云流水

MOBILE IV CI 46873306308：test、visual（含真实双人联机）通过；手机真横屏通过地面、相机、六个弹窗、远征双手及连续操作、花园交互；森林 NPC 点击被重排的观景按钮遮挡，虚拟横屏 memory60Dialog 滑动实际落到姓名输入框而被排除。已查看两张失败截图及原始日志。修复手机顶部单行布局，将静享/今天/约会/收藏移入现有更多菜单（桌面恢复原位置），保留地图和观景入口；虚拟横屏单行输入框轻点仍编辑、拖动达到阈值后滚动，保留选择、范围及多行编辑控件。触摸记录增加序号，测试确保是本次真实触摸、等待相机和到达提示稳定，优先选择远离 HUD 的 NPC 可点击区域。增加手机 90 秒、双人 120 秒持续在线采样，输出渲染 FPS、P95、纹理估算、资源数量及可用 JS heap；检查断连和异常资源增长（64MiB/32纹理源为宽松回归阈值，不是设备内存预算）。无新增玩法、协议、存档或版本号；完整 CI 及实体设备长期性能仍以实际结果为准，不自动部署。

## MOBILE FINAL · 随心而动

范围冻结：不新增玩法、不提升运行时版本、不部署。MOBILE V 基线 eb4a0ff，CI 46874426026 的 test 已通过；visual 在旧测试直接点击已移至“更多”的 todayR02 时超时，120 秒双人持续测试被前置失败跳过。更新实际渲染回归：移动端先通过可见更多按钮展开，再点击今天、约会、静享等原有功能，核对入口可用及菜单自动收起；桌面仍使用原可见入口。没有跳过用例、没有放宽门禁、没有修改游戏运行时。MOBILE V 手机任务及最新提交 CI 以实际结果为准。已下载基线三个渲染截图（完整性正常）；上一轮 MOBILE IV 双人 10 秒记录不是长期性能验收，软件渲染 FPS 和纹理 RGBA 理论值不能等同手机真机 GPU、内存或发热。真实 iOS Safari/微信、Android、两台设备持续联机及至少 30 分钟实际游戏待验证；完整自动化门禁通过前不结束手机专项。

MOBILE FINAL 补充：MOBILE V 完整结果（46874426026）：真横屏地面、拖镜头、捏合、七个溢出弹窗、远征双手及触摸取消、花园和森林 NPC、回首页及 90 秒在线采样均通过；桌面通过。虚拟横屏岁月滚动已通过，回忆录 memoryDialog 的拖动实际落在 memoryText 多行编辑框，旧排除规则令 scrollTop 保持 0；并非服务端故障。移除多行框的排除规则，统一轻点编辑/拖动滚动，保留日期、时间、选择及滑块等原生控件；仅在拖动结束后处理意外获得的焦点，已有编辑焦点保留。新回归明确从 memoryText 发出真实触摸，要求实际滚动、诊断命中该字段，另以真实轻点和输入验证编辑能力。缓存资源标识更新，游戏 build 仍为 bugfix15。MOBILE V 90 秒报告七次采样全在线、0 重连，纹理源 362、RGBA 549974076 字节、JS heap 报告 68000000 字节均未增长，软件渲染 FPS 约 7.16–9.46；10 个战斗图集仍驻留，不能认定真实设备内存或发热达标。120 秒双人报告仍缺失（visual 前置失败）；MOBILE FINAL 的完整 CI 尚未确认，不结束专项、不部署。

### MOBILE FINAL 放行复核（2026-12-02）

2f50ab2 / CI [46875698008](https://github.com/Frica01/banyu/actions/runs/46875698008)：test、visual 均通过；三视口 Phaser 与更多菜单真实入口回归通过，120 秒双人在线报告已下载复核（9 次双端采样，期间无额外重连；A/B 纹理 RGBA 491663104/491663120→491663104/491663108 字节，纹理源 351/355→351/352，JS heap 报告 47.4/37.3 MB 不变，软件渲染结束约 6.42 FPS，P95 283.3/250 ms）。同一 headless Chromium 两个独立存储上下文，不等于两台实体手机。手机真横屏完整交互及 90 秒在线通过（362 纹理源、549974076 字节 RGBA 估算不变，JS heap 报告 56.8 MB 不变，0 重连，软件 FPS 15.56–17.83）；虚拟横屏岁月滚动通过，回忆录用例在触摸前因固定85px起点不可用而失败（no swipe target），尚不能认定文本框滚动修复成功。仅修复测试几何准备：先将实际文本框置于可见区，再按真实命中和剩余滚动空间选择方向/距离；仍要求 CDP 真实触摸导致 scrollTop 变化、诊断确认为本次文本框拖动并验证轻点编辑；失败时先截图再关闭弹窗。运行时代码不变、未降低门禁。基线产物 15600033334 / 15600537721 已复核；新提交 CI 尚待结果，手机专项暂不结束。实体 iPhone/Android、微信、30 分钟温控/帧率/内存及真实公网联机仍需验证，不自动部署。

### MOBILE FINAL 放行复核：信箱下拉框

97752cf / CI [46877256398](https://github.com/Frica01/banyu/actions/runs/46877256398)：365 Python、56 Node、网络与 Docker、三视口 Phaser、120 秒双端在线全部通过；真横屏完整操作和 90 秒采样再次通过。虚拟横屏 memoryText 真实 CDP 滑动及轻点输入已经通过，下一处 mailGift 原生 select 被旧排除规则阻断（scrollTop=0）。已核对失败截图及原始日志。只修复此手势：虚拟横屏 select 参与拖动捕获，正常轻点继续走原生选择控件；已结束的真实触摸拖动拦截兼容 mousedown/click，避免误打开选择器，保留日期/时间/颜色/文件/范围控件及桌面原生交互。测试明确从 mailGift 发起真实拖动，验证本次诊断及滚动、值不变，再验证真实轻点可聚焦且不改变值、不关闭信箱。原生选择菜单的真机操作仍待验收。未新增玩法或版本、不部署。最新产物 15600123307 / 15602245671 ZIP 完整性通过；双端120秒9次采样无新增重连，纹理源 A 352→351、B 355→353；RGBA 491663108→491663104 / 491663120→491663112 字节，JS heap 39.6/42.1 MB 不变，末尾软件 FPS 9.77/9.79。真横屏90秒7次采样无重连，362纹理源与549974076字节RGBA估算、76.6MB JS heap不变；软件FPS 21.69→10.22，不代表真机性能达标。最新提交完整CI仍为放行门槛。

### MOBILE FINAL 放行复核：稳定场景命中

09fda4e / CI [46887261626](https://github.com/Frica01/banyu/actions/runs/46887261626)：test/visual 全绿；虚拟横屏 memoryText 编辑滚动、mailGift 滑动/轻点、其余溢出弹窗、固定摇杆、双手战斗及触摸取消通过。mobile 仍失败：真横屏地面触摸实际落在 zoomMinusR08，虚拟横屏退出远征后花园被 HUD 遮挡，尚未完成物品/NPC与90秒采样。仅固定移动端缩放栏三键宽度，避免跟随/百分比文案变化导致热区移动；实际浏览器回归选择远离可见 HUD 的 canvas 命中点，确认触摸前真实 DOM 命中，若目标被遮挡则使用真实缩放、收起区域及拖镜头露出目标，不注入游戏状态、不跳过服务端移动、物品/NPC对话、战斗和持续运行断言。最新产物 15608386380/15607512155 ZIP 校验正常；120秒双端9次采样期间无新增重连，纹理源355→353/354→352，RGBA 491663120→491663112 / 491663116→491663108，JS heap 39.6/37.3MB 不变，末尾软件 FPS 均约4.41，不能认定真机帧率达标。本次未取得新的90秒手机报告（前置失败），不新增玩法/版本、不部署；最新 CI 仍需通过，真机及公网验收未完成。

### MOBILE FINAL 放行复核：修正缩放按钮测试查询

f1fc876 / CI [46889503518](https://github.com/Frica01/banyu/actions/runs/46889503518)：365 Python、56 Node、网络/Docker 已通过，三视口 Phaser 渲染已通过，双人持续联机任务初次复核时仍在执行。手机真横屏和虚拟横屏均通过地面点击、镜头拖动、地图与普通弹窗滚动、远征摇杆及双手操作；虚拟横屏回忆录编辑及信箱下拉框回归再次通过。两种手机视口均在 expose_world_target 的 Locator.is_enabled 查询异常（aria-readonly）退出，尚未进行花园/NPC及90秒采样。仅将该查询替换为真实 HTMLButtonElement.disabled 读取，保持实际按钮点击、镜头操作及全部验收断言不变；未修改运行时、未新增功能/版本、不部署。最新完整CI仍须确认，实体设备验收仍未完成。

## 玩家实机反馈 · 横屏与操作减负（2026-12-02）

基线 9f022f2 / CI 46890269363 三项通过，玩家随后反馈弹框、常驻摇杆、远征出口和 HUD 排版仍影响体验。主游戏统一逻辑横屏宽面板（包含邀请、确认、复制链接），虚拟横屏非模态邀请避免二次旋转；应用内原生 confirm/prompt 替换为同一游戏弹窗，取消不发送操作，确认仍通过原服务端校验。系统输入法与原生选择器属于浏览器/OS，不能保证强制横屏。生活、探索等非战斗不显示或接收摇杆，点击地面/物品移动；远征/守卫保留固定战斗摇杆。服务端清场后自动检查出口距离、存活和全体成员到达（双人都到达才进入下一房间，未清场/暂停/失败/最终房间不得跨越），旧 combat_gate 协议保留兼容。布局将生活缩放移至左下、停止行走居中、可用互动右下，隐藏不可用互动，区域与天气靠边，手册网格整理，保持主要角色活动空间。新增自动过门服务端测试、手机弹窗逻辑横屏和生活摇杆隐藏回归。未新增玩法或升级游戏版本、不自动部署；新 CI 及实体设备验收待实际结果。

## 玩家实机反馈 II · 界面轻量化

ec7e953 / CI [46894172203](https://github.com/Frica01/banyu/actions/runs/46894172203) 三项全绿（367 Python、56 Node、两种手机视口90秒、双人120秒）；已下载实际手机和渲染截图，观察到战斗标题和详情按钮分两行、生命数值与角色名挤在同一文本、天气工具条遮挡高倍镜头及生活弹窗静态标题泛化。仅调整界面：战斗标题/详情一行，名称、职业、HP独立布局（折叠仍显示HP，长名省略），环境音移动至更多并保留桌面原入口，时钟在手机显示时间+天气（无障碍保留昼夜），雨伞及区域保持可达；弹窗标题同步真实 h2，返回键加大。增加默认生活视野实际截图、战斗标题布局/HP及真实花园NPC动态标题断言。未新增玩法/版本、不自动部署；自动过门沿用已通过服务端测试，不宣称实体设备画面或完整远征过门实机验证。新提交 CI 以实际结果为准。

## 玩家实机反馈 III · 自然与舒适

基线 76297cd / CI [46897917108](https://github.com/Frica01/banyu/actions/runs/46897917108)：复核常规任务通过，visual/mobile 仍执行中，未见已完成失败项。生活角色 86→82 世界单位，紧凑生活镜头默认比例小幅拉远（保留地图覆盖、手动缩放与战斗镜头）；伙伴插值略加快，战斗走路优先真实位移、出招/静止使用服务端朝向。昵称按实际渲染文字边界避让，自己名称保留位置、重叠伙伴名称向上避让；不影响坐标、攻击、寻路或联机协议。统一移动端工具按钮、弹窗标题/表单圆角与间距。新增昵称碰撞数学回归、双浏览器长昵称初始截图；新增真实 Uvicorn/WebSocket 单人与双人远征首房清敌、移动过门回归，不注入战斗状态、不发送 combat_gate，不等于完整四房通关或实体设备验收。新 CI 结果以实际日志为准。不增加玩法、不升级游戏版本、不自动部署。

## 玩家实机反馈 IV · 精致入微

67daacc / CI [46898983508](https://github.com/Frica01/banyu/actions/runs/46898983508)：真实单人首房清敌自动过门通过，双人清敌后首位移动过门超时；失败快照时间停留在战斗开始约10秒，测试消费积压状态，双端未持续收包。修正真实 WebSocket 测试为每连接独立持续接收、最新状态驱动，限制快照时差，按服务端时间确认第一位玩家持续等待及第二位到达后双端同步；仍不注入战斗状态、不发送 combat_gate。II 的 mobile 已全绿，下载产物15615327933复核生活/战斗/花园/NPC真实截图：标题重复、对话退出与普通选项层级相同。III 的浏览器任务提交时仍在运行，不能认定已通过。IV：按角色真实渲染边界及景物深度判定遮挡，局部淡化确实遮挡自己/伙伴的前景，保留地图、物理及互动命中；NPC远处只保留原有标识，近处名称简化，非主动提示与人物昵称重叠时隐藏文本，任务详情仍在对话框；生活及NPC重复标题视觉隐藏但保留语义，压缩留白、区分退出和委托按钮。新增前景覆盖数学测试、双浏览器实际昵称边界断言。未新增玩法/版本、不自动部署；最新 CI、真实手机及完整四房验收尚未取得证据。

## 玩家实机反馈 V · 浑然一体

IV 172d0ec / CI [46900121212](https://github.com/Frica01/banyu/actions/runs/46900121212)：常规任务（367 Python、58 Node、真实单人/双人首房清敌自动过门、Docker）通过；visual 三视口及双浏览器长昵称不重叠断言、120秒联机通过。已下载实际 visual 产物15612693985（65文件，CRC正常），双人持续采样9次，新增重连0，纹理源351→351/355→352；检查双方近距离实际截图。III 手机/渲染产物15615568774/15615468628均通过（III常规旧双人脚本失败已在IV修复），IV mobile 查询时尚在执行。V 仅做过渡：新场景到达提示由已绘制的 Phaser 场景触发，离开/进入战斗、断线或返回首页清除旧提示；移动端非减弱动效的场景淡入上限280ms，原桌面与减弱动效策略保留；重复的同一可见通知不重新播放或延长；关闭最后阻塞面板后清除旧键盘/点击目标并刷新缩放控制。真实手机浏览器新增关闭背包/花园/NPC后恢复控件、返回家园默认镜头及到达提示完成断言。未更改玩法、存档、协议或版本，未自动部署。遮挡仅有数学测试与正常场景截图，未专项完成逐个建筑遮挡实机验收；四房完整通关及实体手机仍未验证。最新CI以实际结果为准。

## 实机体验打磨 FINAL · 浑然天成（验收冻结）

V 58eb811 / CI [46901866102](https://github.com/Frica01/banyu/actions/runs/46901866102)：已确认367 Python、58 Node、网络脚本、单/双人首房真实清敌自动过门、Docker全部通过；三视口渲染步骤通过，双浏览器及mobile任务提交前尚未结束。上一稳定基线IV 172d0ec / CI46900121212三项全绿，实际截图及双人长昵称边界报告已复核。FINAL冻结运行时代码、美术、玩法及版本；仅扩展已通过的真实 WebSocket 回归为标准路线休闲难度单/双人四房完整清敌、三次自动过门、首人等待、领主护符阵正常踩点、一次性奖励、自动返回家园、重启后掉落与通关数保留；不注入状态、不发送手动过门。手机浏览器回归增加森林往返后真实地面移动、再次花园交互和返回操作，截图保留。仅测试与开发文档调整，不自动部署。新CI尚待实际结果，不宣称完整通关通过；实体 iOS Safari/微信、Android、30分钟以上发热、帧率、耗电与公网双设备联机仍未验收。发布需以最新完整CI全绿为自动化门槛。

### FINAL 补充：修复弹窗关闭时序

V / 46901866102 最终 test/visual 通过，mobile 三视口均失败于关闭背包后 zoomAllowed 已为真、缩放组件尚未恢复可见的时序检查。已下载V真实双人渲染报告15617740085（65文件，CRC正常；120秒9采样，0新增重连，纹理源349→349/353→350，RGBA约468.7/468.9MiB；末尾软件渲染3.25/3.24 FPS），实际角色截图已复核。只修复上述弹窗恢复问题：监听原生 dialog open 属性变化，在真实打开/关闭状态切换时清理阻塞输入与刷新缩放控件，避免等待排队 close 事件或下一服务端快照；保留关闭滚动清理，回归仍要求实际可见控件（等待上限5秒），未删除断言。FINAL adf4024 / CI46902908851 的完整四房 WebSocket 步骤已返回success，完整任务日志仍待复核；最新提交须重新通过全部门禁。运行时代码仅本次实际失败修复，未扩展玩法/视觉/版本、不部署。


## FINAL PATCH · 恰到好处（2026-12-02）

限定真实手机反馈：手册远征路线/难度/职业使用游戏内横屏选择面板，保留原 select 值及 change 事件；两张已存在的 rc5 WebP 改为主动加载并固定可见尺寸；仅 won/lost 终态隐藏战斗操作与雷达、首次进入清除输入，居中展示可滚动结算，保留中途过门移动及原自动回家；家园区域按钮改紧凑双列、登岛按钮强调。补充真实浏览器手册选择和缩略图解码检查、终态 fixture 截图及恢复断言。基线 main 2eb53ebc / CI 46903626626 全绿；本补丁需独立完整 CI 和截图复核后方可合并及冻结。实体 iOS/Android 和生产网络仍待真实用户验证。浮动轮盘及自动前往属后续建议，未纳入四项限定范围。未改变玩法、协议、存档、战斗数值、运行时版本号；未自动部署。


### FINAL PATCH 补充 · 浮动轮盘与出口寻路

手机远征左下半区按触点显示浮动轮盘、松手/取消即隐藏；边缘限制仅作用于显示位置，移动以真实触点为原点。右手技能位置不变，双指独立捕获。仅四室已清场、出口开放、存活且未暂停时显示“自动前往出口”，按当前权威障碍几何复用 terrainRoute / tapMovement，不发送 combat_gate、不修改服务端或自动战斗。当前房间到达集合范围即停止；手动移动、取消、房间变化、终态、断线/遮挡等清除寻路；下一房间仍由服务端判定全员集合。每个清场房间主动开启，不做跨战斗持续托管。新增真实 CDP 双手浮动轮盘和渲染 fixture 寻路/取消/房间切换回归。CI 与实际截图待确认后合并冻结，不部署、不升级版本。


### FINAL PATCH 实际 CI / 截图复核

b73d8c5 / CI 46910738377：test、visual 全绿；真横屏完整操作及90秒在线通过；虚拟横屏旅程指南逻辑横屏断言失败，阻断后续手册与浮动轮盘实测。已下载并检查 visual 15622291548 / mobile 15619627520（ZIP 完整）。胜败结算截图战斗控件已隐藏；真实真横屏浮动轮盘及选择器截图正常；两个入口旧 rc5 地图底图仍呈浅色空地砖，不能以图片解码成功代替视觉验收。仅修正旅程指南 ID 宽度（逻辑视口变量）、换用仓库已有 v51 遗迹缩略图与水晶图标；保留全部回归门禁并补充尺寸诊断、素材断言。运行时 R15/bugfix15 不变，不部署；新提交完整 CI 和截图待确认，不提前合并或冻结。


### 用户反馈维护 · 全量横屏选项

基线 main d32ec87 / CI 46914509784 全绿。扫描主入口 16 个 dialog、13 个静态 select、2 个日期/时间输入及 wardrobe/life/collection 动态 select；旧版 legacy/reborn 页面无 select/dialog，不改历史入口。统一手机选择面板（保留原 native 字段和值、input/change、disabled/hidden、校验；桌面原生不变）；日期时间使用游戏内数字年月日时分面板，不启动系统日期选择器；所有游戏 dialog 统一逻辑视口尺寸；动态生成/移除控件同步，嵌套选择保留父弹窗，取消不提交。系统键盘、浏览器/OS 自身界面不属于游戏可控弹窗。新增真浏览器静态、动态、日期校验及旧拖动回归，未更改协议、战斗、存档、运行版本号或部署。新 CI 和截图待独立验收后合并，仍保持反馈驱动维护。


横屏选项验收复查（1c4cd89 / 46924020609、46924560973）：test 已通过，push visual 已通过，两组 mobile 同样在直接 showModal 空选择框的布局探针失败。该框必须有真实选项来源，观察器正常关闭孤立框；礼物拖动/选择已通过，实际截图 ZIP 15630032459 / 15629147959 已核验（日期、日期时间横屏均正常；失败截图无孤立弹窗）。仅更正测试入口：断言无来源框关闭，通过实际按钮检查面板、标题、滚动区、返回按钮位置、取消不改值及父框保留，桌面原生控件另行断言。运行代码未改，完整新 CI 尚待验收。


### REBIRTH I · 初见有方向

真实试玩反馈重新开启开发，路线见 REBIRTH-PLAN.md。第一卷六目标服务端权威顺序/事实/房间共享一次性奖励，保留旧存档及原功能无强制。任务入口、任务追踪、移动端更多抽屉与独立战斗 HUD；生活镜头 75–300%。自动寻路复用已有碰撞、移动与步行过门协议，跨场景仅保留预期入口，手动/阻塞取消，NPC、调查、双人船只交互需手动。首阶段不新增养殖/地图，后续 II/III。运行时版本号沿用 R15（资源查询更新），不自动部署。新增服务端及浏览器回归，CI/截图尚待验收。

I 补充验收：地图直接「自动前往」及仅查看路线双入口；真实手机浏览器测试领首个主线奖励、重连保留，300% 实际镜头倍率、森林→家园→小镇两段服务端 enter、手动输入中断；测试未完成不提前合并。

I CI 46932514892 首次常规测试 369 项中 1 项错误：旧共享快照投影仅传 world 无 players；主线投影现在对缺少在线玩家只读且 ready=false，新增回归，不改变正常任务或存档行为。新 CI 待确认。

I 复查 b2a630c / CI 46932613393：test/visual 成功，mobile 三视口在首个任务领取后访问模块内部 state 触发 ReferenceError。已下载两 ZIP（15634940562/15632344882，CRC 均正常），实际查看六张任务及失败现场，均显示第一目标已完成；手机有重复标题、首屏操作栏需滚动。仅修复已确认问题：测试改真实 DOM 进度、任务按钮和寻路控件，保留服务端 enter 帧断言；主线弹窗去重复视觉标题、固定操作栏，新增首屏按钮几何断言。未验收 300% 和连续跨地图实际流程，待新 CI。II 必须在 I 完整验收并合并后开始。


### REBIRTH II · 海岸新生

用户重申滚动开发：不等待 CI 完成才开始下一阶段；新阶段叠加开发分支，下一轮复核已完成 CI，未通过不提前合并 main，不部署。I 6c2ac38 / 46933115182 查询时 test 通过、mobile/visual 运行中，尚无新版截图，II 继续从该提交叠加，不改 I 既有失败门禁。
海岸西侧新增海岸牧场（coastfarm），原 home 坐标不变；导航权威门口、碰撞几何、重连位置与双人同行兼容。鸡/鸭/鱼固定初始数量、免费投喂、90秒成熟、共享一次收获、产物独立存储，99上限、无离线死亡。贝壳、灯塔、草甸一次性发现及旅行手账；居民委托复用真实 NPC 任务和前往定位。采用独立 Phaser 原创 Canvas 地景与有限小纹理，首次进入才创建，无额外资源请求，非逐帧创建；旧地图/战斗/存档不迁移，Three.js 仍实验模式仅家园。地图、更多、旅程指南、场景地标与区域入口。III 再扩展品种、成长、经济和图鉴。新增真实浏览器牧场往返/投喂/委托与服务端防重复及持久化测试；未验收结果以 CI 为准。

II 首轮 CI 46933525075：373 项 Python 中 1 项错误为测试夹具未提供旧 home walkable 所需 bridge 字段，补齐，不修改原碰撞规则。I 视觉产物 15635826914（77 文件 CRC 正常）复核 8 张含真实双浏览器截图，窄桌面顶部动作被裁切；II 增加窄桌面菜单折叠与紧凑布局。新牧场面板仅在状态变化时更新，避免每秒重建按钮；入口使用权威 gate 标记，不重复绘制。新 CI 待确认。


### REBIRTH III · 万物有灵

I CI 46933115182 test/visual/mobile 全绿，下载 15637065821，CRC 正常，检查8张主线/300%/跨图真实截图后合并 main d6de686，PR21 已改 base main。II 46933769380 查询时 test 通过、visual/mobile 运行中，继续滚动开发。
III 共享牧场个体成长、品种与繁殖：初始成年数量保持2/2/3，扩容12/24金币、最大6/6/7，繁殖两成年且消耗2份产物，180秒成熟，每第三次珍稀；不删除个体，不离线死亡，旧字段原样保留。成年数量影响单次产出，99库存上限。图鉴9品种+3地标，首次发现提示；公告栏一次性供货委托与单份交易消耗真实库存，厨房沿用原餐盒效果并新增三食谱，金币可扩容。渲染复用三原始纹理，稀有 tint 与幼年比例，最多19个动物 sprite，非逐帧生成资源；新增只读迁移/繁殖/上限/交易/一次领奖/烹饪测试及真实浏览器图鉴和交易入口截图门禁。尚待新CI，不自动部署。

II 46933769380 完成：test/visual 通过、mobile 虚拟横屏一次地面命中断言失败；下载 15635921412，CRC 正常，复核7张牧场/投喂/委托/失败截图。实际正常横屏与桌面进入牧场、投喂、查看委托及返回成功；虚拟横屏失败发生在旧家园镜头重置后，命中预测和实际点击之间相机仍在过渡（两个世界点相差约14）。测试应在用户可见镜头稳定后选择触控目标，保留真实点击和命中严格断言，不更改游戏碰撞、扩大命中或忽略错误。增加连续稳定帧门禁，重跑 CI。


### REBIRTH IV · 山海有约
I main d6de686 CI 46933931406 全绿。II/III 最新 CI 查询时未完成，III 初版 test 通过。新增 region_journey 权威共享状态，第二卷五步独立于I，5居民故事与独立委托、六区域事实清单和一次性奖励。个人地图未到访灰化，名称路线可见；不改变解锁和快旅规则。NPC 标记、地图详情、主线追踪接入。只读旧档投影，位置、顺序、扣减、奖励由服务端校验。沿用原Phaser、无新纹理、统一横屏弹窗。新增单元与真实浏览器回归，完整CI和实机尚待验收，不自动部署。

IV CI 46934716149: test/visual通过，mobile两个横屏视口领取故事委托超时。下载15637216003，CRC正常，复核6张区域/迷雾及2张失败截图，故事已记录、委托仍可领取；原不同动作共用250ms节流，可能吞掉连续操作。改为有限动作类型分别节流，重复动作给明确提示，原真实浏览器断言保留，新CI待确认。


### REBIRTH V · 未知之旅
第四阶段 CI 46934716149 常规/视觉通过，手机连续听故事→接委托失败；按动作拆分节流修复 6a40301，CI待确认。V依赖该提交。新增听风竹林、失落遗迹、隐秘海湾三相连步行区域；9永久发现、3轮换事件、12秘密图鉴，3稀有动物按昼夜/天气显示；双星宝匣保留双人共同抵达及单人模式，权威近距/状态/周期验证，不重复奖励。九区域探索清单与原奖励机制统一，旧地图坐标与存档不改。新地景与5小纹理首次进入创建，复用缓存，不加网络资源或渲染依赖。浏览器实际路线三新区、图鉴调查、回家截图，单元覆盖 gate、碰撞、共享、时段、事件防重；新CI待验收，实体手机未测，不自动部署。


### REBIRTH VI · 岁月繁荣
IV 修复6a40301 test/visual通过，mobile尚待确认；V 3165beb test通过，其他运行中；main III 46934875693、II 46934857267 全绿。滚动开发继续。VI 新 prosperity 只读投影15个事实成就、5级家园荣誉及五类个人熟练度，服务端成功捕获/收获/繁殖/烹饪/首次发现/居民交付才记录，有限上限，不奖励重复刷取。历史共享成果可直接领取，不虚构个人旧操作归属；双人贡献及共同留影，单人对应独立完成；金币一次性发放，批量销售5份仍同单价、原经济未重新定价。入口任务/更多/区域旅程，无新图片请求，旧存档无需迁移。新增测试及真实浏览器领奖截图，完整CI与实机待验收，不自动部署。


### REBIRTH FINAL · 流连忘返
VI 30889e6 test/visual通过，mobile与PR run及main V CI尚待完成。实际打开V十二张截图及VI视觉产物15638415411（ZIP CRC正常，6张主界面/双人截图）：新区地表平坦、地标重复、初始双人桌面侧栏占据大量视野；区域/牧场标签滚动后不可见。FINAL只打磨：同地景纹理烘焙地表、边缘竹林、遗迹石柱/石板、潮线海草，新增古亭/海蚀拱门两小纹理，旧坐标/碰撞/玩法/存档不变；任务HUD给明确动作提示，到达现有目标可直接互动；初始前三目标桌面手册/区域可折叠、固定牧场/区域标签。修正已钓鱼但卖出/烹饪后主线事实丢失（复用永久鱼拓收藏）。新增真实双人共享首任务断言、独立真实浏览器两卷11目标及成长领奖、前3目标十分钟自动化上限，原mobile和visual全保留。滚动开发，待新CI，不自动部署。不声称物理手机或真实玩家长时试玩通过。

FINAL补充：VI PR CI 46936375650 全绿；下载15639186383，CRC正常，复核7张增长/新区截图（含三视口实际成长领奖），VI视觉15638415411复核6张，合并main 0e6f3d6，PR26改base main。补强独立真实浏览器旅程：不改系统时钟，从鸡舍实际投喂、自然成熟、收获、个人熟练度、自动走到公告栏、出售并验证真实扣减/金币/禁用状态，保留旧测试。新CI未完成，不自动部署。


### 最后一步 · 正式收官（2026-12-03）

- 已验收运行时代码基线 `e8a5d9af597480f0f50199274455e64419390d14`：PR #26 [CI 46939959562](https://github.com/Frica01/banyu/actions/runs/46939959562) test/visual/mobile/journey 全部成功；前序 main `0e6f3d6` [CI 46939850604](https://github.com/Frica01/banyu/actions/runs/46939850604) test/visual/mobile 全部成功。
- 最终移动端产物 [15639879732](https://github.com/Frica01/banyu/actions/runs/46939959562/artifacts/15639879732) 86 张、前序 [15639278799](https://github.com/Frica01/banyu/actions/runs/46939850604/artifacts/15639278799) 83 张截图，ZIP CRC 均正常，已打开缩略总览逐组检查。覆盖登录、横屏及虚拟横屏、滚动选择、浮动摇杆、战斗、生活往返、NPC、首屏任务、牧场、图鉴、交易、三新区与家园成长；日志确认三视口 HTTP/输入/弹窗/暂停恢复及两种移动视口各 90 秒空闲回归通过。未发现新增阻塞问题。最终主线、养殖和视觉产物此前已复核，完整两卷 11 目标、自然成熟和出售通过。
- 本收官提交仅更新维护文档，不改运行时代码、版本、存档、依赖、部署脚本或 CI 门禁。停止滚动开发，不再安排新阶段、主动美术调整或功能扩展；仅在发现可复现缺陷、安全问题或生产阻塞时，经用户要求作最小修复。合并 main 后须检查该合并提交的完整 CI；未结束不能宣称最终 CI 全绿。不自动部署、不新建版本标签。
- 维护入口仍为 README.md、本文与 TEST-REPORT.md；历史阶段中“待 CI”描述保留为历史记录，以本节和实际最终 main CI 为当前状态。实体 iOS Safari/微信/Android、双实体手机、长时温升/内存/性能、真实新手主观体验、长期经济、生产 WSS/实际旧库备份恢复仍需独立验证，自动化通过不等于生产放行。部署由用户自行决定，沿用既有脚本、备份与数据卷。


### 收官后用户指定维护：导航 UI 与原创背景音乐

导航现有距离数字增加“米”显示单位（游戏内部距离，原计算与地图坐标不变）；停止行走移入右侧操作栏，与情境交互分行，预留中央导航宽度，打开弹窗时停止按钮隐藏。暂停寻路与停止行走共用停止逻辑并保留目标，取消导航仍清除目标。新增三视口真实浏览器几何、暂停、恢复、弹窗及取消回归。用户追加原创背景配乐《山海相伴》：16小节约46秒，单声道 Web Audio PCM 一次生成并循环，默认开启，更多菜单独立开关持久化，尊重总音效关闭、后台、断线、返回首页及战斗；受浏览器用户手势限制，无外部音源请求。新增 PCM 测试及浏览器开关测试。当前提交 CI、真实截图及听感仍待验收；不升版本、不部署、不开启新开发阶段。

维护 PR #27 CI 46948686810：test 成功，mobile 三视口均已确认默认音乐播放并关闭成功，但第二次点击前未重开原本自动收起的更多菜单，导致测试超时（非播放失败）。实际下载 15641808317，CRC 正常，复核7张截图（含3张失败现场），确认菜单已收起。仅修正测试为真实重开菜单再开启，保留播放、停止、恢复与导航几何断言，运行时代码不变；新完整 CI 与导航截图待确认。

维护 PR #27 CI 46949967988：test/visual/journey 成功，mobile 三视口音乐开关已成功；移动端测试新增导航探针在短跨图路段截图/重复恢复时正常抵达，导致后续点击已消失按钮、原快旅起点被改变。下载 15643482670，CRC 正常，共63张 PNG，实际复核三张导航及三张失败图；虚拟横屏停止按钮独立，桌面截图另见原中央缩放与导航条叠压。仅修复已观察问题：导航探针独立真实新房间，从家园远距离前往小镇，真实键盘回退保证测试余距，截取真实 Chromium 视口并断言实际可见、无重叠、暂停保留目标、弹窗、恢复及取消；恢复原有旅程测试路线，不削弱断言。桌面导航期间缩放移左避让，不修改距离计算、游戏机制、版本或部署。新CI及实际截图待确认。

### 用户指定导航交互维护

CI 47012619617 取消，同行 push 47012610997 的 Mobile 实际失败：固定 x 回退被地景阻挡、桌面截图时短路线已抵达；常规移动端三视口长程测试在 push 均通过。复核实际导航与失败截图。按用户新要求区分普通 HUD 操作、阻塞弹窗临时暂停（关闭后按当前权威位置恢复，扣除暂停耗时）、手动接管/场景点击和明确停止/取消。保留断线、后台、战斗、邀请、非预期场景变化等原安全中断；不改寻路算法或移动速度。桌面仅在自动导航时接受场景点击接管。回归改为独立真实新房间分项验证，异步 Chromium 实际画面捕获，不要求固定回退坐标，保留原完整旅程和三视口音乐测试。新 CI 与截图待验收，不升级、不部署。

### 导航操作栏稳定性回归

CI 47015674536 的 test/visual/journey 成功，Mobile 在桌面端取消导航点击时按钮不稳定并抵达小镇，随后超时取消；相同提交 push 47015667538 完整成功（包括三视口 stop/modal/scene）。下载实际截图发现原 screencast 在手机上捕获地图弹窗旧帧，桌面为尚未开始移动帧，不作最终视觉通过依据。根因：导航栏使用 max-content 随实时距离和提示换行改变尺寸，取消/暂停按钮随之漂移。固定激活导航栏宽度、文本行高及独立按钮网格，保留单位和提示、避免起停状态重排；实际测试分离截图、暂停恢复与取消，截图使用真实物理视口，校验捕获前后处于导航状态；取消需真实点击且确认仍在原场景，并检查距离更新时按钮坐标不变。Mobile 门禁时限从15至22分钟，避免此前实际完整测试被作业时间上限打断，不降低断言、不改运行版本或部署。新完整CI和真实截图待验收。

### MOBILE UX · 轻盈相伴

用户实机反馈后的专项更新。手机导航栏保留米数、暂停、取消和独立停止键，去掉重复位置及长提示的常驻高度；稳定按钮网格与完整桌面信息保留。顶部按钮靠安全边缘上移。手机远征四键为原普攻、主技能、终极技能、闪避（灵愈师保留回春/复苏），圆形按钮与冷却环，桌面六键及防守建塔保留，服务端技能/冷却/难度不因设备改变；新增四职业能力可用性和治疗复苏测试，数值暂不盲改，待完整通关验证。远征信息缩小靠上、雷达独立、默认折叠战报并保留房间进度。初始家园扩展权威边界与椭圆（旧坐标不迁移），外围自然步道、牵手/骑行碰撞同步；新增只读本地缩略地图，标记本人、同场伙伴、入口、NPC、导航路线，点击原世界地图。此前 main CI 两次桌面截图抵达竞争改为真实长跨图路线与 CDP 实际视口；长按攻击即时发 hold 帧，回归等待真实 WS 消息保留断言。版本、存档格式、部署策略不变。新CI及三视口截图待验收。

PR #28 CI 47029004114：test/visual/journey 通过，mobile 仅横屏第二次 stop 点击超时，日志显示已执行真实点击且 navigationRunning=false、目标 town 保留；使用真实坐标触摸/鼠标及命中/状态断言，避免隐藏按钮后的 locator 完成超时，不降低测试门禁。下载 15683971875，CRC 正常（97文件），查看9张重点截图，发现小地图与任务卡接触、桌面非导航缩放叠压、战斗提示挤入右侧 HUD、CDP 手机截图多余画布边缘；对应修正安全间隔、非导航缩放位置、通知位置、长路线真实 CSS viewport 截图。补充地图/任务栏、通知/战斗栏几何断言，并增加三种输出职业与灵愈师配对的完整休闲四房服务器模拟（仅四键与正常移动/锁敌，无直接修改HP/坐标/房间），实际结果待CI；不宣称普通/困难或所有组合已平衡。未调整技能数值、存档或版本，不部署。

PR #28 CI 47031426242（c82f32d）：387项Python测试、视觉、主线全部通过；四键休闲四房模拟剑卫+灵愈师19.1s、游侠+灵愈师19.9s、元素师+灵愈师18.2s均胜利；15项三视口导航专项及两种手机完整流程通过。Mobile唯一失败是桌面local map overlaps task/topbar。实际下载产物15684436193（CRC正常，80文件），复核8张重点截图，确认手机布局可见、桌面小地图与任务卡交叠，桌面导航帧为跨图加载遮罩（不可视为有效截图）。调整桌面小地图右侧安全距离按真实任务卡宽度计算、顶部按测量后的topbar边缘避让；截图仅接收同一已渲染场景、无加载遮罩、前后均自动导航中的真实CSS视口帧，最多四次，不取消实际游戏移动，不降低断言。未改战斗数值、存档、版本或部署，等待完整CI及有效截图再合并。

### MOBILE UX II · 指尖自由
安卓实机反馈：远征普攻最大、三技能弧形围绕且内移；战斗信息由右侧改为顶部轻量横栏，独立回家按钮常驻，保留双人确认；单人返回家园不是断开连接，登录相关按钮统一命名退出/返回登录，其他生活场景加入家园导航。地图默认大图，点击后按需打开地点详情，独立列表/快旅仍可用，SVG指针坐标逆矩阵处理横竖屏拖动、双指缩放及滚轮；地图不改变旅行权限。安卓微信UA分支采用真实visualViewport定位，顶部安全边缘压缩及静态资源ui=touch2缓存键（非运行版本升级）；实际微信WebView及真机不可由普通Chromium代替。远征角色朝向使用视觉防抖与动作期锁定，不改变服务器移动/碰撞/数值。增加四键尺寸、HUD、回家、地图手势、微信UA模拟与双人同意/拒绝回家测试。此前 main CI 47035589924 全绿。新增远征模式为单独玩法需求，本轮先不引入未经验证的第三方代码或新战斗规则；CI与真实截图待验收，不自动部署。
地图手势自检：从地点子元素转移隐式指针捕获至SVG时，忽略子元素冒泡的 lostpointercapture，防止拖动或双指缩放被提前取消；实际手势仍由CI验证。

### EXPEDITION · 秘境万象
滚动开发：PR #29 140d684 为上游，CI 47041068310 Test 已通过（388 Python / 59 JS），其他作业和截图未完成，不提前合并或重复改动。新分支从该已审查提交继承；上游通过后再合并/同步，保留 main 验收门禁。
新增三个 routeMode（旧 standard/random/classic/defense 不变）：无尽守护复用 dungeon 四键和水晶攻击目标、每5波首领、每3波补给、每波最多7只、12分钟安全上限，按已清波数结算（每3波一个奖励档，上限3档），主动退出须双人确认，个人/双人及难度分开存最高波数。首领试炼三位不同预警风格领主与两处营地，共5室，仅最终胜利结算；秘境寻宝三种随机4室路线，前三室清场后宝匣须活着的双方共同靠近（单人独自），每匣5金币1材料且只在最终通关结算。沿用原服务器输入、冷却、装备、门禁、掉落及地图美术，不引入外部依赖。新增 routeMode/可选 expeditionRecords，不迁移旧存档。补充状态机、邀请冻结、奖励上限、四键实际服务器模拟；新增模式浏览器实测待本分支CI，不升级版本、不部署。

PR #29 同提交 push CI 47041061691：Test/Visual/Journey 通过，Mobile 两个手机视口均因 Locator.is_enabled 的 aria-readonly 查询异常中断于回家按钮检查，实际按钮可见；桌面完整流程及15项导航专项通过。下载15689040098（67文件、CRC正常），查看13张导航/地图/家园顶部/失败现场截图，扇形四键和顶部横栏已显示，地图默认大图与详情按需显示；微信UA模拟家园顶部位置可见。将按钮禁用检查改为直接读取真实 HTMLButtonElement.disabled，保留后续真实点击与家园连接断言；未改变产品逻辑或降低验收门禁。修复后需重新验收完整CI与实际截图，不升级版本、不部署。

同步上游修复 1fa55a6（真实回家按钮检查异常）。新模式增加真实浏览器三视口入口/模式详情、战斗画面截图、攻击及返回家园回归，每模式不伪造房间或服务端状态；实际通关由四键模拟测试独立验证。CI结果待验收。

PR #29 1fa55a6 的 PR CI 47042521018 与 push 47042515240：Test/Visual/Journey 通过，15项导航和桌面完整流程通过；两个手机均失败于旧标题行 offsetTop 断言。产物15690190512共69文件，CRC正常，实查15张重点截图（两手机战斗、失败现场、三视口地图及导航、顶部布局），标题、详情、回家均在横栏内。标题改为 static 后子元素 offsetTop 相对外层定位祖先，不再相对标题行；改用统一视口 getBoundingClientRect 检查全部可见标题/按钮四边，保留1px容差与实际点击门禁。仅修改测试及记录，需完整复验，暂不合并。

### EXPEDITION II · 百炼秘境
PR #30 34451ca CI 47042621856 Test/Visual/Journey通过，Mobile仅继承两个手机标题行旧offsetTop断言失败；三模式×三视口真实入口/攻击/返回家园9次均PASS。下载15688768081（87文件、CRC正常），实查9张模式战斗截图，确认无尽水晶在两手机初始画面靠右技能区；仅该模式出生点调整为水晶前方 x440/560,y440，保留碰撞、技能、难度、存档。同步 PR #29 db63b36 的视口边界断言。继续在PR #30内打磨，不为测试扩展另开重复玩法PR。
扩展四键模拟至3原版+54新模式矩阵（3模式×3难度×单双人×3布局/宝匣路线），无尽目标9波后退出结算，休闲有限路线必须胜利，无尽休闲至少3波，普通/困难明确记录败局而不是强制所有胜利，验证首领三种预警的实际攻击选择（独立fixture），1–50波初始怪物数量/首领/血量曲线及全难度奖励上限和幂等。首领召唤护卫最多额外2只（故实际活动上限9，而非初始生成7）。记录真实结算/受伤/治疗/剩余HP等；矩阵结果待新CI，不能预先宣称所有难度已平衡。不修改其他数值，不升级版本、不部署。

## 滚动开发与延迟验收（2026-12-03，当前有效）

用户确认：不等待前轮CI，下一轮开发中复查前序结果并合并。每轮先查最新HEAD及CI，下载并实查可用截图，仅修复实际失败；未结束或无产物的阶段保持分支/堆叠PR，直接继续已授权开发。通过完整CI、真实截图与约定专项验收的当前HEAD按依赖顺序合并main并检查main CI；禁止跳过门禁、以旧SHA冒充、强推、自动部署。每轮提交并记录状态、测试、实际截图、失败/未测项及一键下一阶段；最后收官需完成最终验收。约定覆盖此前允许CI运行中合并的旧规则。读取AGENTS.md及仓库 .agents/skills/game-development-workflow/SKILL.md（共享源 ROAD FURY XI main 3ef9c25）。

### EXPEDITION III · 炉火纯青
基线5cb9afd push CI 47044366170 Test 395 Python、59 JS全通过；57组日志实际读取。原版3/3胜，新有限路线36/36（首领18、寻宝18，三难度、单双人、三个布局均胜），18/18无尽完成9波后结算。首领休闲/普通/困难用时26–34.7/28.5–31.9/30.2–37.6模拟秒；寻宝15.4–21.1/17.8–22.7/18.3–25.3秒，18组均3匣；无尽57.3–62.1/68.8–69.2/79.4–81.8秒，困难水晶单人72%、双人48%，休闲均100%；试炼双人受伤32–160、治疗0–130，困难42–90受伤、20–66治疗。三首领机制fixture通过，实际模拟也观察到圈/弹幕。策略模拟非真实玩家胜率或实际游玩时长，不据此改职业伤害、首领HP、难度倍率或技能冷却。收益偏差：全匣寻宝35/50/75基础+15金币，比更耗时的试炼+10还高，保守缩小每匣金币5→2、材料1不变（全匣41/56/81金币；试炼45/60/85；经典奖励不变）。无尽三个布局种子此前实测完全重复（布局未影响生成），改为三种安全分布按布局种子与波数轮换，不改HP/速度/数量/奖励上限，补充出生间距、三档全匣结算和幂等断言。再次运行57组矩阵验证；新CI待验收。PR #29 db63b36 的Test/Visual/Journey通过，Mobile尚运行；PR #30基线同提交push Test通过，其他工作与最新三视口截图尚未完整，继续滚动不提前合并。

PR #29 db63b36 CI 47044005003 与 PR #30 7b81746 CI 47045153536/47045147471：Test/Visual/Journey通过；Mobile标题栏、两手机四键及回家已过，虚拟横屏地图海岸牧场被 atlasZoomIn 覆盖，另PR30单次森林walker在相机二次稳定后未命中。实查产物15690765308/15691490079/15691536090（92/106/110文件，CRC正常）共17重点截图，确认地图按钮覆盖节点，森林NPC靠上方HUD。将缩放三键移出SVG至标题栏，不缩小点击目标；三视口新增地图/工具栏无重叠及牧场节点真实命中断言。统一目标查找前等待稳定相机、未命中时重新通过原生缩放/拖动暴露目标，不隐藏HUD、不伪造点击或位置。完整新CI待复验。

### EXPEDITION IV · 并肩同行
基线7b81746 PR CI 47045153536：397 Python/59 JS通过、57组矩阵全部达标；有限新路线36/36胜，原版3/3，无尽18/18完成9波，困难水晶余量18–78%，寻宝41/56/81金币符合预算，不调整战斗数值。Mobile 两次失败分别为虚拟横屏牧场地图节点被缩放工具覆盖、森林NPC目标失效；同步上游7229c49修复（标题栏工具、稳定后命中检查），实际截图记录见前段。
新增独立CI步骤 tests/network_expedition_variants.py，使用真实Uvicorn和两条独立WebSocket在三个干净房间，通过原邀请/准备/移动/四键协议运行；每模式中断B连接、校验暂停期间位置/HP/水晶/波次冻结并拒绝攻击，再使用同token重连核对房间与时限；试炼五房和寻宝四房实际通关，宝匣单人不触发及双人共同收集，门禁须两人，胜利与无尽退出奖励不重复；无尽至少3波、拒绝/同意回家；重启同SQLite后双客户端检查共享金币、材料、个人装备及记录。无注入HP、坐标或奖励；新专项尚待CI实际执行，非公网/实体设备验收。不新增玩法、不升级版本、不部署。

### EXPEDITION FINAL · 携手归来（收官验收，未冻结）
2026-12-03：PR #29 7229c49 PR CI 47048015904 的 Test/Visual 通过，Journey 在首卷收竿后等待「记录」90秒超时；同提交 push 47048006591 Journey 成功。PR #30 0b5e88a push 47048299171 复现相同失败，专项双人联机尚运行。下载15690923133/15690993318（各2文件，CRC正常，失败产物仅首视图及首目标截图，不能判断钓鱼失败根因），实查前者第二张和15691783757（79文件、CRC正常）6张家园/双浏览器截图；新模式三视口实拍尚未完成。仅修改共同旅程回归：真实抛竿后等待权威 fishUntil 和服务端咬钩窗口，仍使用原生点击收竿，必须实际鲜鱼+1并完成两卷及养殖原断言；增加失败现场截图与最小状态诊断。不更改钓鱼规则、不伪造游戏状态、不扩大玩法、不升级、不部署。未完成的 CI、真实新模式截图和联机持久化专项均为冻结阻塞，按依赖顺序合并，不空等。


### PLAYER FEEDBACK · 岛屿有声（2026-12-03）
冻结基线 d73658aa，main CI 47052480791 全绿；用户授权六项安卓微信单人反馈独立专项。缩小战斗普通提示、确认与邀请框，四键重新布置且保持原技能/冷却/数值；补齐普通花盆、纪念花园、商人、小屋、码头、桥及移动宠物的命中，局部交互取消旧导航目标并保留手动相机锚点。原始跳中心现象尚需真实微信验证。家园权威边界由960×470扩大至1130×595，椭圆半径510×270→580×310（理论椭圆面积+30.6%，实际裁剪范围不同），原锚点/存档不迁移；外围环道与区域标识。单人海岸观景座与小院座位居中，双人原左右座保留。已有商人与居民采用客户端间隔37秒、显示3.7秒、附近最多一条生活气泡，不增加任务、奖励或网络消息。新增几何、座位与真实触控四键/花园位置门禁；新CI待验收，不升级运行版本（仅缓存键）、不部署、不提前合并。实体微信WebView、设备发热与美术效果待验收。

提交后自检发现新安卓UA测试替换误命中导航辅助函数，导致 Python 缩进错误；立即修复并仅在三远征测试入口使用UA模拟。补充真实普通花圃点击到达、单人长椅坐标及小院单人坐姿断言。新HEAD完整CI仍需验收。


### PLAYER FEEDBACK II · 岛上烟火（2026-12-03）
PR31 5d7e1358 CI 47058897190 Test 399项中2项失败：test_growth旧(175,145)海面断言和test_navigation35旧119/1081等边界，均为本轮授权扩建坐标；保留桥/池/建筑拒绝断言，改为实际新边界内外、旧边界可行走、跨边界线段及双人长椅精确左右坐标。57组战斗日志仍39胜、18组9波撤退。Journey/Visual已成功；Mobile尚运行。下载并CRC核验旧HEAD截图15697421467/15695582680与当前HEAD 15696094041/15697166006，实查家园、主线、双浏览器及远征fixture：原海岸与新增环道之间露出一圈水色缝，且自动过门按钮横贯战斗HUD。用连续草地带衔接并缩窄过门按钮，保留点击高度；源码确认默认静享开启导致NPC气泡/区域标识被屏蔽，改为默认也允许单条近距离气泡和单个附近区域提示，纯观景模式仍隐藏。增加真实点击商人、关闭对话、自然等待实际Phaser气泡并截图，检查战斗notice几何与非阻断。仍需最新HEAD完整CI与截图；未实测微信实体WebView，不改变战斗/存档/版本或部署。


### PLAYER FEEDBACK FINAL · 烟火人间（实际截图阻塞修复）
86022343 的 push 47060186975 和 PR 47060195243 均四作业成功，399 Python、59 JS、真实双人远征与Docker全绿。下载并CRC核验15698000431/15696979663（各125文件）及15697122588（79文件），实查三模式三视口、四键、普通/纪念花圃、单人长椅、完整海岸、双浏览器。手机自然对白两份产物均显示商人气泡被右上任务栏/屏幕边缘裁切，旧断言只检查Phaser可见标签，不能证明玩家读得到。仅修复气泡位置：缓存真实HUD归一化边界，按相机投影选择附近不相交的可视位置，保留单条、周期、文本及静享规则；增强真实浏览器自然对白断言（完整处于视口且不与HUD相交）。仅更新缓存键、不变运行版本/协议/存档/战斗，不部署。新HEAD需完整CI及实拍通过才合并，不开展额外阶段。


### IMMERSIVE · 沉浸之境（2026-12-03）
基线 main 381c1e56621fec473168db5a26f7fde038caa52d，CI 47067482860 attempt 2 四作业全绿；前次单次四键失败未复现，不改四键。用户授权真实微信反馈三项独立专项。仅前端：登岛/全屏按钮在手势中尝试标准/已有webkit文档全屏，核验document.fullscreenElement，独立应用单列；支持时请求屏幕方向锁，不支持/拒绝维持现有网页横屏，显式点击失败提供系统浏览器提示，不调用未公开微信桥接口。输入焦点期间保留布局方向，按visualViewport缩小量适配编辑区域及滚动，原输入框/输入内容不替换，系统键盘方向仍由OS决定。移动会话用单一History guard接收浏览器popstate，优先编辑失焦、子弹窗/邀请协议、更多/手册/伙伴/观景；远征二次确认复用combat_leave及双人原邀请拒绝/同意；其他地图用原权威入口寻路（海上登岸/返航仍需原互动，活动忙碌须通过原入口结束），家园确认返回登录，登录时向上一级历史放行不持续拦截。断线仍用既有重连/返回登录入口。旧token、存档、WebSocket消息、数值、运行版本不变；仅更新入口缓存键。新增独立immersive CI门禁，真实浏览器历史遍历、安卓微信UA两视口、拒绝全屏能力与视口缩小代理、单人回家/远征/退出再入、双人退出拒绝/同意及重进；未伪造游戏状态。标准API仅保证浏览器许可范围，微信宿主直接关闭WebView、系统退出全屏先于历史、实际输入法方向、真实系统手势尚需实体机，不能承诺系统层拦截或强制全屏。最新完整CI、截图与实体设备验收待确认；不升级、不自动部署、不提前合并。


### IMMERSIVE FINAL · 浑然无界（截图阻塞）
PR32 c824db7d PR CI 47079303257 immersive 成功；真实浏览器日志确认正常横屏Fullscreen/方向锁成功、拒绝能力时保持网页横屏、两视口原生history返回/编辑失焦/单人远征/森林回家/退出重入及双人邀请拒绝和接受成功。下载产物15705607789，CRC正常，8张实拍逐一审查：两个单人确认框正常，键盘仅视口缩小代理，双人退出邀请在虚拟横屏下左侧裁切，不能以功能测试成功冒充视觉通过。仅修正非模态inviteDialog逻辑坐标居中与宽高边界，新增整框、标题、文字及按钮中心命中断言。保留原非模态行为和服务端协议，其他CI仍需完整验收；无升级、部署或额外玩法。

### IMMERSIVE FINAL · 同一验收阶段复查
b18e6fd5 PR CI 47080196606 immersive 成功，Push 47080185260 immersive 在虚拟横屏单人确认退出后等待回家45秒超时；下载并CRC核验15705881828（8张）和15705931733（7张）。PR实际双人非模态邀请完整显示且边界、文字、按钮命中断言通过；Push失败图为战败结算。其余原门禁仍在执行。旧日志未记录实际出站帧，不能断言确切失败根因；源码确认取消/立刻重开确认框时异步close事件可能误清新回调。仅修正确认动作同步取走并执行本次回调，取消不发送，过期close不清理已重开窗口；新增真实WS combat_leave帧计数（取消0、确认恰好1）和超时状态诊断，原等待/实拍/双人协议不放宽。新HEAD需完整CI和实际截图复验后合并，不升级运行版本、不自动部署。

## CI REVOLUTION · 极速交付（2026-12-03，当前有效）

- FAST 检查语法/分类自测，SMART 根据 Git Diff 选择专项组；仅监听 main push 与目标 main 的 PR，同 ref 过时 SMART 自动取消。main 从最近成功 SMART 的可证明祖先累计 diff，覆盖失败/取消轮次；无可靠基线、未知路径、核心/依赖/CI 改动保守回退 FULL。纯文档且无累计待验代码只做工程自测。仅可证明同一完整树、全部原 FULL 作业通过时复用 PR 证据，不算新 SHA 正式发布凭证。
- 低风险且已授权的文档/UI/局部表现改动，先执行可执行的 FAST 基础与必要专项检查、审查 diff 后直接提交/合并 main，不等待远端 CI；下一轮只查询一次前序证据并精准修复失败。未执行不报通过，不绕过已知失败。高风险存档/经济/联机/核心/部署/CI 改动保留必要专项或 FULL 门禁，待合并 HEAD 与证据对应才合并。明确冻结、独立实验、禁止合并优先，不擅自新增阶段。禁止强推与自动部署。
- FULL 保留原全部作业/步骤/测试/产物；手动 Actions → FULL CI → Run workflow（候选分支/tag）或 v*/release-*/candidate-* 候选 tag 触发；不自动发布。正式生产固定干净 SHA，必须该 SHA 独立手动/标签 FULL 成功、原真机/授权/回滚门禁满足且用户批准。SMART 或旧 SHA 不代替发布凭证。
- 生产前登录 gh CLI，在固定干净提交工作树运行 node .github/ci/release-gate.cjs，检查精确 SHA 和 FULL 全部作业；可在 -- 后接明确部署命令，通过才执行。原 deploy 脚本保留供本地/CI，不自动部署，生产不绕过门禁。远端不可读、失败/未完成或不干净一律阻止。保留数据卷、配置、备份及回滚。
- 本节替代历史每次完整 CI 才能合并、main 再全量、反复验收规则；不解除既有冻结、独立实验或正式发布约束。报告已执行、失败和未执行项，不为例行排队要求用户反复点击。

SMART 分组：backend、client、visual、mobile、journey、immersive、docker。规则 .github/ci/policy.json，命令 smart.sh。FULL 包含同期 IMMERSIVE FINAL 新增 immersive 作业，所有原 jobs 原样保留。首次无成功 SMART 基线保守回退 FULL。本轮仅工程配置、规范及测试工具，运行时/版本/玩法不变，不触发生产发布。生产门禁示例：`node .github/ci/release-gate.cjs -- python3 deploy.py`（须手动批准及遵循原部署约束）。首次 CI 待验收。


## ANDROID FINAL · 随身伴屿（2026-12-03）
- 本轮为用户授权的单版本 Android 原生外壳交付，基线 main 34d85921415003e2a4288bbe8b9556c63228adfd，原 IMMERSIVE 完整 CI 47085304853 及 SMART/FULL 47086656109 通过。参考 Frica01/road-fury-xi 6cff43be87b44b9bb03450212769afbbadc5c22b 的 Android 工程、更新器、签名与导入机制，包名独立 com.frica.banyu.android，Android shell versionCode=1，游戏版本不变。
- 原生横屏、系统栏沉浸、刘海/手势安全边距、键盘缩小视口与禁止全屏提取编辑请求，网页复用原 backLayer、远征退出、双人邀请、权威寻路和连接恢复；APK 不请求浏览器全屏、不创建 history guard。首次输入 HTTPS 根地址，未知公网地址不猜测；浏览器存档身份与 APK WebView 隔离，服务器数据不迁移/删除，旧令牌不会凭空导入。生产 URL 及实体设备未验。
- 新增原生品牌图标、加载/网络错误/配置界面、同源导航限制、无特权 JS 桥、证书失败拒绝；固定 GitHub HTTPS 更新源，校验包名、递增版本、大小、SHA256 和当前 APK 签名，用户确认系统安装。保留原服务器、网页端和玩法/协议，禁止自动部署。
- 滚动开发：所有文件集中一次提交，PR SMART 走 FULL fallback（六门禁，新增 android）；浏览器真实单双人 APK 布局与返回、模拟器真实 WebView/HTTP/WS、横屏双方向、输入、返回、前后台、替换安装和实际截图。未运行的项目不报通过。Android debug 测试包独立、不得冒充稳定版，签名密钥仍须所有者在本机复用摩托的 Frica key，通过 setup-signing.ps1 安全配置仓库 Secrets/证书指纹。稳定工作流只在 main 手动执行，下载验签导入后统一交付 downloads 三件套；不能读取密钥或伪造正式签名。本次尚待 CI、签名和实体机验收，不提前冻结。
- 接力：复查本轮 PR 完整六门禁及实际 Android 产物，确认浏览器/模拟器回归通过后按 Skill 合并；仅处理已确认失败项；正式签名 APK、SHA256、更新清单完成后再收官。无后续玩法阶段。


### ANDROID FINAL · 模拟器视觉证据修复
PR #33 初次 CI 47129780075 全部六项门禁通过，Android 候选产物 15734808923 CRC 正常，真实 WebView instrumentation OK (3 tests)，同签名覆盖保留数据标记，APK/浏览器返回及双人协议通过。然而实际四张 2400×1080 截图全部被 Android 首次全屏教学 Viewing full screen 遮挡，且 JS 状态与画面合成可能不同步，视觉验收不能放行。仅修改测试夹具：模拟器预确认系统一次性全屏教学（不修改产品系统提示行为）、实际 Android BACK 按键注入覆盖非 IME 分层返回、等待 WebView visual state 和原生退出提示、确认截图活动窗口属于应用；保留原测试和所有门禁。不修改游戏/Android 运行时代码、签名或版本。不自动部署；同一 ANDROID FINAL 复验，截图清晰后才合并。

### ANDROID FINAL · 截图检测夹具复修
CI 47134459775 Android job 144352738044，构建及同签名覆盖安装通过，系统教学已确认；首次截图因 getRootInActiveWindow() 返回 null 而测试失败（AndroidShellTest.java:66），尚未到真实 BACK 验收，不能认定运行时故障。仅修测试：通过 dumpsys window 的 mCurrentFocus 核实实际应用焦点、保留绘制同步及实拍检查，显式启用 accessibility interactive windows 并遍历原生窗口确认退出提示，保留真实 BACK 按键与原门禁，增加窗口状态诊断。未修改任何产品运行时代码、不升级版本、不部署。

## ANDROID FINAL · 正式签名交付与开发冻结（2026-12-04）
- 实际完成：Android 原生横屏沉浸、刘海/手势安全边距、IME 适配、分层 BACK（先子层/游戏确认再原生退出）、前后台连接恢复、原生品牌加载与 HTTPS 入口、固定签名更新校验。未增加玩法、未改服务器协议、未升级游戏版本。
- PR #33 HEAD 6920c4fdb0618e1bb54516afbe87ca3afa6c9092 CI 47136886101 七作业成功；下载产物 15740676475，四张 2400×1080 无遮挡实际截图目视通过，真实 Android BACK 注入、3 项 instrumentation、测试包同证书覆盖保留数据、原单双人返回协议通过。覆盖安装证据为测试签名包，不冒充生产真机。
- 已合并 main 5b8dc150a3d4b4005e9608faedf36bbd285aaa50，精确 SHA 完整 CI 47140815366 七作业全部通过；所有者配置 Frica 既有签名，正式 Android Stable Signed APK 47145477111 / artifact 15746177901 成功。下载原始产物重新计算 SHA256、独立校验 V2 签名和内容摘要，与 ROAD FURY XI 固定证书一致；本次导入再次使用原 import-signed-apk.py 的 apksigner/aapt 校验，三件套原子提交。
- 正式包 com.frica.banyu.android，Android versionCode=1，1680143 bytes；SHA256 627dd1aa62509d7a27646198b6e0b8d71b570e48334aa5cfa0bc25febd8889e9；证书 SHA256 83621d808df986c94d846dd80dc14ffd47d8defdfd04bccf30e54b72cfeaba23。downloads/BANYU.apk、BANYU-SHA256.txt、android-update.json 一起交付，无重签、无打包重建、无自动部署。导入只在独立一次性分支执行，main 不纳入该工作流；交付提交仅下载文件及文档，运行时代码保持经过完整 CI 的 5b8dc150a3d4b4005e9608faedf36bbd285aaa50，GitHub Actions token 推送不会自动重触发 CI，不将来源 CI 冒充交付 SHA 新的生产门禁。
- 开发正式冻结，仅处理用户确认的实际阻塞；不再开启阶段。首次需要真实 HTTPS 游戏根地址及部署含新 WebView hook 的服务器；APK 与浏览器身份隔离，不能自动继承旧令牌。实体手机输入法、手势、发热、公网及生产发布门禁仍须用户真实验收，不宣称已部署或已完成真机验收。

- 一次性导入作业： https://github.com/Frica01/banyu/actions/runs/47147408779

## APK DELIVERY PATCH · 一键签名发布及网页入口（2026-12-04）
- 用户授权在冻结后的 ANDROID FINAL 仅修正 APK 交付流程与下载入口，不开启新玩法。基线 main 264290bcfa84f4ce607d54f321668c7daefb0481；v1 正式包 SHA256 627dd1aa62509d7a27646198b6e0b8d71b570e48334aa5cfa0bc25febd8889e9 保留原字节，不重签、不重打包、不改变游戏版本或本次 Android versionCode。
- 实际变更：正式签名 workflow_dispatch 仍仅 main 且精确 SHA FULL 验收门禁；保持 Frica Secrets、证书、V2、包名、版本递增、大小及 SHA256 验证；同一作业调用原 import-signed-apk.py，限定只暂存 APK/SHA256/清单，核对远端 main 未变，非强制 fast-forward 原子提交三件套。未来每次正式构建无需手工下载、二次上传或独立导入 workflow；仍保留 artifact 作为审计副本，失败不覆盖旧正式包。下一次实际需要重打包时 versionCode 至少为 2，默认值不是本次升级。
- 玩家可感知：网页登录封面新增绿色「下载安卓 APK」图标链接，保留登岛表单；手机 44px 触达区，APK 原生 WebView 不重复显示下载入口，仍用原生更新器。参考摩托同源下载：FastAPI 只暴露固定三个正式文件 GET/HEAD，APK 附件、JSON 清单、禁止缓存和 nosniff，缺少完整本地包时只向固定 GitHub HTTPS 地址跳转。Docker 携带 downloads；部署的下载包跟随该部署源码快照，未重新部署时不会自动同步容器内容。GitHub main 及原生更新器始终指向最新已发布文件。
- 验收新增：真实 Chromium 手机横屏和虚拟横屏点击下载并核对实际文件大小/SHA、命中区、登岛状态及 native UA 隐藏；HTTP GET/HEAD、非法文件名、缺包 fallback；Docker 下载校验三件套。全部实际 CI、截图及工作流发布路径尚待验证；不以本次改动冒充已上线，保留原门禁，不自动部署，不升级版本，不启动新签名构建。仅本次补丁通过后合并并恢复冻结。


## APK HOTFIX · 畅通无阻（2026-12-04）
- 基线 main 3d6cf7820bfd04de7856eb007cffd5532de449d3，PR #34 已合并；main SMART 47155087803 实际仅 FAST 成功、复用前序证据，不冒充独立 FULL。读取 PR #34 CI 47148817059 最新作业日志：402 Python 测试通过；两手机视口真实 Chromium 下载正式包、SHA256、登录状态与命中成功；Docker 实际 GET 200、sha256sum 与 cmp 通过。重新读取 main 的实际 APK 二进制，计算 1680143 bytes、SHA256 627dd1aa62509d7a27646198b6e0b8d71b570e48334aa5cfa0bc25febd8889e9，与清单一致，ZIP 文件头正常。
- 已确认首页只有同源下载按钮，服务端仅在本地三件套缺失时跳转；用户没有主动备用入口，微信内也没有下载失败操作提示。仅在原按钮旁增加固定 GitHub 正式包备用链接（新标签页、noopener noreferrer），安卓微信 UA 显示系统浏览器操作提示，原生 APK 隐藏两入口和提示。保留原同源直下、服务端白名单、签名、版本、存档、Docker 及所有发布门禁；仅 CSS 缓存键 apkdownload2 更新，不重新构建正式包、不自动部署。无 UA 特权、无微信私有桥、无后台下载或自动外跳。
- 扩展原 immersive 实际浏览器专项：两手机视口验证备用地址/安全属性、提示、真实命中区且不与原下载/登岛重叠，native UA 隐藏；保留实际本地下载及哈希检查。新增断言尚待远端 SMART 执行；不宣称实际微信或公网备用下载通过。当前环境无公网 DNS，生产 HTTPS 地址/反向代理返回尚未提供，不能确认线上失败根因。生产排查可先对比容器 localhost:8000/downloads/BANYU.apk 与公网同一路径的 HTTP 状态、Content-Type、Content-Length、SHA256；若公网异常但容器通过，优先查部署快照和反代。只完成已授权补丁，验收后恢复冻结。


## APK DOWNLOAD II · 一键直达（2026-12-04）
- 基线 main 0983114a92179f229cf0ebff05f3b84d0b6d0e4a，PR #35 已合并，CI 47165229481 复查时 FAST、immersive、visual 成功，mobile 尚运行。参考摩托 `src/ui.js` 的 HEAD 预检：网页首页按钮打开既有横屏 dialog，显式同源 HEAD（no-store、omit credentials、8 秒超时），要求 2xx、APK MIME 和正安全整数 Content-Length；拒绝跳转，分别显示 404/其他 HTTP/MIME/长度/超时/网络异常。成功才开放真实附件链接，失败可重试或手动使用固定官方 GitHub 备用地址；关闭取消请求并废弃旧回调，不在异步回调自动触发下载。原生 APK 不显示入口，微信提示保留。缓存键 apkdownload3，运行时/正式 APK/签名/数值/存档/部署不变。
- 扩展原 immersive 门禁：两手机视口真实 HEAD、真实下载及 SHA256、下载面板真实可见及命中、原生隐藏、微信提示；另用浏览器拦截模拟 404、503、HTML、零大小、跳转、网络失败与重试，模拟不替代实际下载。核心 JS 改动按现有 policy 回退 FULL（包括 Docker 正式包实际 GET/hash/cmp；Android 测试构建不发布或替换正式包）。候选 CI 未完成前不合并；未提供生产 URL，线上根因及实际微信仍未验证。


## CI REVOLUTION II · 精准打击（2026-12-04，候选）
- 基线 PR #36 ee6493db2c441443eaa45dbd5122bf69eaedb32e；前序 main 47165229481 已成功。PR #36 47167118588：FAST 8s、immersive 2m49s（真实 HEAD/GET/hash 和截图）、test 4m35s（Docker 成功）、visual 5m53s；journey 收竿点击超时、Android Launcher ANR 仍为失败，mobile 尚运行。保留原失败证据，待原 CI 完成重跑，不凭新规则将其视为成功。
- 抽出 login-only `static/apk-download.js`，仅调用独立初始化，不修改下载行为；原 CSS/HTML 仍属于共享横屏/入口（不将整个共享文件白名单化）。原 immersive 下载断言逐段移动到共享 `tests/apk_download_checks.py`，原调用保留；新增 `tests/apk_download_live.py` 只打开登录页，在真实 Docker 对两种手机视口及原生 UA 验证。专项执行原 HTTP 单测、Docker 实际三件套/hash/cmp、浏览器正常及异常分支，保留 FULL 原六作业并新增独立 apk 作业供计时。policy 精确路径，混合/未知 FULL；缓存 pip 与 Chromium，仍运行安装及全部被选测试。PR 累计 main 未验变更，main 同树成功 PR 复用必须满足本次完整计划；生产 exact-SHA FULL 门禁不放宽。
- 本轮独立分支以 PR #36 为父，迁移包含 CI/共享 JS 因此必须 FULL；待候选、PR #36 遗留失败和正式包一致性核验。未新增玩法、不升级、不发布正式 APK、不自动部署。专项目标耗时待实际作业日志，不预报成功。

- 同树复用以 FAST 上传的实际 checkout tree 收据 `ci-plan-<attempt>` 为准，不直接信任 Actions 的 PR source head SHA；核验同仓库/run/attempt/tree 与所需作业，旧收据缺失或不匹配则正常执行。共享 index/CSS 及 immersive 上下文改动额外触发 APK 专项，避免漏测依赖。

- CI 47169720400 首轮：独立 APK 作业 132 秒（18:05:19–18:07:31 UTC），实际 Docker HEAD/GET/hash/cmp、两视口及模拟异常、原生 UA 入口隐藏通过；下载检查本身约 7 秒；首次 pip/Chromium 缓存成功保存，命中提速待验证。截图产物 15758071806 目视三张关键截图，无操作阻塞（原重复标题未改）。FAST 13 秒，收据 15758376178 实际 checkout bc117440cdb9173dc2abce82d51b59111332ee9a、tree b97bbe757e620919ae803c12555f40a3eea15dbb，API commit tree 对应，full=true。Journey/Android/test 通过；Visual 离线拼接器剥离 import 但未装载 APK 模块，导致初始化未完成、game undefined；仅补真实模块源码到离线拼接器，不修改游戏或原断言。PR #36 47167118588 首轮 mobile 已成功（15 分钟），完整失败仍保留，已请求原样重跑失败作业。后续完整验收待新 HEAD，不宣称已合并。

- CI 47167118588 attempt 2（同原 HEAD）Journey 再现收竿 locator 稳定性等待 1800ms 超时，日志在 serverNow≈bite+0.04 时已经有正确收竿标签，无 pageerror。仅调整 Journey 自动化：原咬钩服务端时间/标签/启用条件保留，实时几何与 document.elementFromPoint 验证实际按钮命中后用 Playwright 原生 mouse.click（不 force、不 DOM click、不注入游戏状态）；仍须实际鲜鱼入账、完整主线与原时间门禁。未修改运行时或延长咬钩时间。待新 HEAD 验证。


## Game Development Workflow 3.0 · CI REVOLUTION III（2026-12-04，候选）
- 固定通用源 https://github.com/Frica01/road-fury-xi/blob/c1452c689ed5b1998688aa87f44c6f63a16e0c47/.agents/skills/game-development-workflow/SKILL.md（c1452c689ed5b1998688aa87f44c6f63a16e0c47）；完整原文 .agents/skills/game-development-workflow/references/UPSTREAM-3.0.md，项目 Skill、AGENTS、docs/CI-REVOLUTION-III.md 已同步。滚动开发、每轮成果与 CI 选择原因、下一阶段 2–4 项轻量预演、适用时 1–3 张明确非实机的原创动漫演示、一键继续与冻结；本轮纯工程无视觉变化，省略动漫图，无授权下一玩法阶段。
- 前序 #36 CI 47171708346、#37 CI 47171736010 完整成功。#36 已合并 9470341c5481f27256aff252582de715c1b645d7。#37 因两分支 DEVELOPMENT.md 末尾追加冲突，核对 #36 增量仅相同 journey 测试修复与候选完整包含的记录；双亲协调提交 b2fd26201538134c5be1a24ebd2f506e3ffb2e21 与实际 checkout tree 869e3642ac7c904fab9dd99604b813cda25b4df5 字节一致，按同树证据合并 39f763c773e55e75c0a7dfcf85c819c68a6ba571。main CI 47177203827 待核查。独立 APK 132→79 秒，pip/Chromium 实际缓存命中，旧失败由真实新 CI 清除。
- 本轮 CI：新增 audio 独立测试文件路由，运行已有 VM/PCM 断言、无 GPU；FULL 原 test 调用同一音频检查，原七作业及 release-gate 不变。生产音频仍耦合 diorama.js，改核心 FULL。活跃 Node/网络/视觉测试精确路径，未接入历史脚本保守 FULL；player_live_r15.py 为 journey 的真实 import，追加 journey；Docker 镜像/compose 追加 apk，部署单测独立 docker。FAST 自测审计真实 SMART case、入口文件、原 FULL 作业与混合/未知/取消/不同树；迁移首次 FULL。不新增玩法、不升级、不重打正式 APK、不部署。分类自测不等于实际远端专项。


## APK HOTFIX · 路径适配（2026-12-04）
- 用户反馈生产入口使用 /banyu，实际下载应为 /banyu/downloads/BANYU.apk；旧登录下载模块从域名根路径 HEAD，缺少部署前缀。仅在独立 static/apk-download.js 中按当前页面路径计算同源下载 URL，兼容 /、/index.html、/banyu、/banyu/、/banyu/index.html（忽略查询参数及片段），HEAD 成功后真实下载锚点采用完全相同 URL。保留 MIME/长度/超时/错误重试、固定 GitHub 备用及原生隐藏，不改共享 HTML、游戏运行逻辑或正式包。
- APK 专项保留原根路径和错误检查，增加真实本地 HTTP 前缀反代（转发至实际 Docker 服务，根 /downloads/ 故意返回 404），检查三种 /banyu 入口真实 HEAD/GET/哈希，原 immersive 保留共享断言。只选 FAST + apk（不新增 GPU/游戏旅程或模拟器），按用户授权低风险改动直接提交 main。生产反代实际配置及公网下载未独立验；CI 以本次 main 日志为准。不升级、不重打正式 APK、不自动部署、不解除玩法冻结。


## ANDROID HOTFIX · 一键登岛（2026-12-04，候选）
- 用户明确要求参考 ROAD FURY XI 固定 HTTP 网页壳，不要求 HTTPS，不输入服务器地址。生产固定 http://www.xueshanshenjiu.com/banyu/；仅该域允许明文，导航仅允许游戏入口，同域标准 HTTPS 升级可用，证书拒绝/无 JS 权限桥/签名更新源不变。启动、重试均自动连接，移除设置与旧地址读取，保留横屏沉浸、返回、WebSocket、存档及包名。HTTP 非加密，旧 HTTPS WebView 身份不同源；不迁移或删除服务器数据。
- debug 仅用独立模拟器 /banyu/ HTTP 入口，真实 FastAPI 根资源和 WS 保留；新增固定 URL、拒绝恶意主机/端口/路径、旧配置忽略、自动启动无输入断言，原横屏/登录/连接/返回/替换安装门禁保留。上一轮 APK 子路径 CI 47184282959 成功。当前环境公网 DNS 无法解析生产域名，用户已确认网页 APK 下载成功，但不等同新 APK 公网启动验收。
- 原生外壳变化按既有 FULL 门禁验收，不修改游戏运行时、数据、网页版本或现有正式三件套。候选通过后合并 main，再获取精确 main 独立 FULL 证据，原 Frica 签名 versionCode 2 发布三件套；不得用 debug 包代替正式包，不自动部署。尚未完成构建/模拟器/签名/真机，不报告通过。


## MOBILE POLISH · 指尖随心（2026-12-04，候选）
- 通用 Game Dev Studio V4.3 实际加载 craft-ui、craft-mobile-shell、craft-playtest 与权限预检/mobile-ci-matrix；以用户四张正式 APK v2 实机截图为基线（登录/观景/普通远征/塔防），深绿色左/下留边对应旧 MainActivity 对整个 root 的 cutout/mandatory gesture padding；塔防旧 flex wrap 侵入 HP 与操作区域。基线 main b48129b3ae8801a7e2a21873d63b611f18a9c663，正式签名 CI 47259533916 成功，源 SMART CI 47249760001 attempt 2 成功；#40/#41 未合并，暂停实验与迁移。
- 网页候选：统一右侧 3×2 固定中心网格，普通/无尽/试炼/寻宝保持四键，塔防六键增加左列，不改技能含义、冷却、动作消息；普攻最大，圆形命中，保留原浮动摇杆/独立 pointerId，塔防设施独立展开/收起及返回优先关闭，原建造/升级/回收逻辑不变。状态左上、雷达右上、提示独立走廊、控制区右下；根据实际逻辑视口和安全边距避让，完整战斗世界保持可见。CSS/JS 资源查询键 ui=mobilepolish1 仅用于缓存一致性，游戏版本不变。
- 原生候选：参考 ROAD FURY XI 实际 MainActivity，只在 IME 可见时保留底部临时缩减，挖孔/强制手势/可见系统栏按各边 max 通过可信页单向有限数字 CSS 变量传入，按 WebView 物理宽与 innerWidth 换算一次，加载/尺寸/恢复刷新，画面铺满，控件/登录/弹窗安全区与浏览器 env 取 max。不增加 JavascriptInterface、不改 URL、HTTP 信任边界、包名/证书/签名、版本、更新器、玩法、存档、协议。旧 APK+新网页保留原 env/旧壳留边；新壳需配套新网页后才正式发布。
- 保留原 mobile_live_r08.py 的实际普通远征双指 WS、取消和其他模式；追加真实塔防六键、四键中心坐标不漂移、各 HUD/按钮几何及真实命中、展开/选择炮塔/收起、模拟 native inset 与截图。AndroidShellTest 原三个测试不减，增加实际 WebView 与父容器尺寸相等、无非 IME padding、注入四边及 DOM 全屏验证，原横屏/IME/WS/返回/覆盖安装保持。模拟 CSS inset 不代表实体手机；待 GitHub 真实 CI 日志/截图，不报已通过。
- 现行分类器（未迁移 #41）共享 diorama.js 与 MainActivity 原门禁 FULL；本次只用既有 PR 自动 SMART/FULL fallback，绝不扩大 CI 架构、额外触发签名或复活旧 PR。隔离 debug/unsigned 测试包按现有 Android 门禁允许；正式下载三件套保持 v2，不重打正式 APK、不升级版本、不部署、不自动合并高风险未验收候选。


## MOBILE POLISH FINAL · 塔防视觉收尾（2026-12-04，候选）
- PR #42 HEAD 7b2af8b309914b84f11b88f89e398a7cdc9926b8 / SMART 47263740251 attempt 1 的 FAST + 七项 FULL fallback 全部成功，实际 Android 15807964313、Mobile 15808860905 截图目视复核；旧留边消失，普通/塔防共用键位及原双指断言通过。实图仍见小屏设施第三行裁切、水晶与右侧技能重叠，故仅修此二项。
- 设施展开保持原锚点及 148px 宽，四个真实操作改两行两列（40px 高），去掉重复标题占行，不滚动；保留原塔类型、物资、建/升/回收逻辑、键位、摇杆。仅移动端 defense 渲染取景适度拉远并向预留的设施栏/技能区反向构图，依实际演员/水晶坐标及视口计算，不移动任何世界/碰撞/服务器坐标，原生全屏不再改。缓存查询键 mobilepolish2，游戏/正式 APK 版本不变。
- 原 Mobile 断言不减，追加真实展开四按钮可见、无滚动、命中及 Phaser 实际水晶 sprite+ring 投影与战斗 HUD 不重叠（展开/闭合、模拟 native inset）。待新 HEAD CI 与实际截图；未通过不合并，保留原门禁，不改 CI 架构、不恢复 #40/#41、不签名、不自动部署。


## MOBILE POLISH FINAL · 正式冻结（2026-12-04）
- PR #42 最终 HEAD 88cc37138cf69a4d3417434849451382b075afd4，CI 47270421308 attempt 1：FAST + 原七项 FULL fallback 全部 success。Mobile 真实产物 15811629389、Android 15810468480 已下载目视检查。568×300 横屏、320×568 旋转竖屏：塔防展开两行四格完整可见，水晶与设施栏及六键分离，模拟 native inset 下无重叠；普通/塔防共用键位不漂移、浮动摇杆及双指 WS、90s soak 通过；无尽/试炼/寻宝入口与返回通过。Android 2400×1080 登录/家园/返回/退出实图无旧留边，三个原生测试及同证书覆盖安装数据保留通过。证据是浏览器/模拟器，不是实体手机。
- 已合并 main 88d4dcfeda27aa66740eb85e020d7ca234b36237，实际源码树 62ae628270872967708ddf63c45b7590e98d628d 与验收候选相同，main SMART CI 47273882738 success；FAST 成功，按现有同树证据复用机制跳过重复执行。此非独立正式发布凭证。
- 本次收官仅追加本开发文档记录；后续纯文档 CI 按现有累计规则执行。正式 APK 仍为已发布 versionCode 2（SHA256 7509b6b225b513256ada3a1dde4223af67a7b8bb4c2a4b8f4e3580aa99e4a0ab），旧 APK 全屏留边需另行授权重打包才能消除；网页 HUD 待用户自行部署。无玩法/数值/存档/版本/HTTP/CI 架构修改，不恢复 #40/#41，不签名重打正式 APK，不自动部署。开发冻结，不主动开启额外阶段。


## MEMORY REVOLUTION · 记忆永恒（2026-12-04，纯文档）
- 按实际安装 V4.5（含 V4.4 context-management/template/migration 与 V4.5 short-handoff）完成分层文档；观察 main 85ac72af087ad25f17e912b249e17a6c96dff16a / SMART 47273980143 a1 success，#42 已合并同树，#40/#41 未合并、失败/暂停。根 CONTEXT 与精简 AGENTS，原 AGENTS 同 blob 归档，原开发史完整、项目 Skill 仅追加入口说明。源清单/字符/保真映射/接力审查见 docs/history/CONTEXT-MIGRATION-2026-12-04.md。
- 无代码/玩法/数值/协议/存档/版本/APK/CI 架构/部署变化，不改候选。保持冻结，新迁移 commit/CI 待实际回读；原累计门禁，不为补号造提交，无下一阶段。


## APK HOTFIX · 一键更新（2026-12-04，候选）
- 用户实机反馈：重新部署后网页下载 APK 成功，但旧 APP 更新下载弹出「已阻止更新 / timeout」。旧 updater 在下载阶段捕获异常，固定 GitHub Raw，8s连接/12s读取；真实手机 DNS/网络细节未确认。对照 ROAD FURY XI main 310667944dcbb9960c284cc9a08a71530cbe4988 ApkUpdater 的 gameUrl+downloads/，本候选将元数据与 APK 均固定至 GameEntry.startUrl(BuildConfig.DEBUG)+downloads/（生产 http://www.xueshanshenjiu.com/banyu/downloads/，debug 10.0.2.2:8771），不依赖动态网页 URL/元数据 URL，不跟随重定向，不扩大 HTTP 域、TLS/文件/JS 权限，不降低长度、SHA256、包名、严格递增、原证书、系统安装确认；超时提示中文。HTTP 传输可被干扰/阻断，不能替代签名真实性。若服务器缺三件套或返回重定向，原生安全拒绝；部署须配套反代 /banyu/downloads/→后端 /downloads/。
- 正式 v3 已真实交付：签名源 8a357469c6035905568cdc3803aabc3a01d02665 独立 FULL 47276403048 a2 七项成功（a1 Nexus Launcher ANR、仅重跑 Android）；签名 47280210677 success、原证书、三件套 main 6067e2ffe6fed5d09a1b8420f80f2b4c5142585e；v3 仍旧更新器。新增候选仅原生 updater/现有 instrumentation/测试专用代理与文档。复用 CI 已构建 v1/v2 debug APK，测试专用 /banyu/downloads/ 返回真实 v2 包和 hash，使用真实 v1 包签名验证升级，同时拒绝同版本、长度、SHA、不同实际证书；原 3 tests 不减，网页实际正式包 HTTP/Docker/覆盖安装数据/全屏门禁保持。未实际执行新 CI，pending；不声称真机或公网成功。正式包不变；通过后另行授权 v4 签名，旧 v2/v3 用户从网页手工覆盖一次，不卸载、不清数据。#40/#41 保持暂停；不改 CI 架构/玩法/网页版本/存档，不自动部署。


## APK HOTFIX FINAL · 畅通无阻（2026-12-04，源码验收及合并）
- PR #43 HEAD b7cf7b91d6233fba9e79b6faad0b8fa0adf4c8af，SMART 47284816430 attempt 3 成功，FAST + 七项 FULL fallback 全部 success；a1 immersive/Android 失败、mobile cancelled；a2 immersive/mobile 成功，Android Nexus Launcher ANR；a3 原样仅重跑 Android 144912855139 成功，无修改源码/CI/门禁。a2 Mobile 15820942535、Immersive 15820361973 已核查；a3 Android 15821959436 ZIP SHA256 d5a187d6576311b568c9aaa597948a8098483adb6269154b3e68f68b4992c4ad 实际核验一致。
- Android instrumentation OK (3 tests)，186.657s；server.log 实际 /banyu/downloads/ 元数据与 APK HTTP 请求，same-certificate replacement preserved app data；ApkUpdaterTest 真实下载及签名/版本/长度/SHA256 负向门禁通过。四张 2400×1080 原生登录、家园、返回确认、退出/检查更新截图已下载目视检查，画面铺满、控件可见；非公网/实体手机、非正式签名安装证据。
- 已合并 main 53285d077066f03099d04c2ea7268fb0944dc5f9，tree 8c59a723c2dd1966a9132a3b7b7a2ea73d5e7d97 与候选相同；main SMART 47296374477 首次回查仍在运行，未宣称通过。本次仅归档文档，后续累计 SMART 按实际运行状态核验，文档提交自身 SHA 待回读；不以同树/SMART 替代精确 main 独立 FULL。
- 源码 HOTFIX 验收完成，停止主动开发。正式下载仍为 v3，未正式签名/升级网页或 APK/部署，用户 v2/v3 需在另行授权、精确 main 独立 FULL、原签名 v4 构建归档并部署后，从网页覆盖安装一次；不卸载、不清数据。公网 HTTP/真机及正式发布门禁仍未验。#40/#41 保持暂停，无新开发阶段。


## DOMAIN MIGRATION · 轻装启航（2026-12-04，独立候选）
- 用户确认旧服务及全部存档已删除，新域 https://www.frica01.com/banyu/，无需历史兼容。基线 main 673e937c9aa03d4b6d0188f166c765fb6cbba59d；独立 domain-migration-https，不建 PR、不合并 main、不触发 CI。实际工作流检查：SMART 仅 main push/目标 main PR；FULL 手动/调用/指定 tag；签名仅手动。main 47296526912 a2 failure（Android WebView 初始化），47296374477 cancelled，保留未验门禁。
- GameEntry 固定 HTTPS www.frica01.com，默认/443 端口、原三个合法入口，拒绝旧域、HTTP、其他主机、路径及凭据；生产 network security 全域禁止明文；debug 原样。ApkUpdater 现有 updateBase 继承新域 downloads，不修改下载/签名逻辑。同步两原生测试断言及文档。无网页、GPU、玩法、数值、数据库、CI、版本、下载三件套变化。
- 轻量验证：JDK17 编译真实候选 GameEntry，31 项 URL/更新基址断言通过；XML 解析生产禁明文；6 项原后端 origin_allowed 函数断言通过（提取纯函数）；原测试替换锚点核验。公网探针 DNS gaierror -3，未验证线上 HTTPS/WSS/三件套；Android SDK/Gradle/模拟器/instrumentation、FULL 未执行。反代保留同源根静态资源、根 /ws/ 与 /banyu/downloads/ 三件套 200 不跳转；若设置 GAME_ALLOWED_ORIGINS 包含 https://www.frica01.com。新身份从零开始，不读取或复制旧令牌。
- 不升级、不正式签名、不部署，正式 APK 仍 v3，独立候选不是正式包；未来正式发布需另行授权、精确 SHA 独立 FULL 及原签名、真机门禁。候选提交自身 SHA 以实际回读为准；不主动开启额外开发。


## DOMAIN MIGRATION · 域名更正（2026-12-04）
- 用户明确更正生产入口为 https://www.frica01.cn/banyu/，替代上一独立提交 8b023f9acb5ff8675ddecd3f68c59b6d129b9c0c 中误用的 .com；生产仅允许 www.frica01.cn HTTPS，拒绝 .com、旧域、HTTP 和非授权路径/端口。更新器自动继承新入口；生产禁明文 XML、debug、签名/包名不变。若配置 GAME_ALLOWED_ORIGINS，包含 https://www.frica01.cn。
- 实际本地 javac 21 编译更正后的 GameEntry，26 项地址/基址正负向断言通过；公网 curl HEAD 失败（DNS 无法解析），TLS/WSS/downloads/真机/完整 Android 编译未验。保持独立分支，不触发远端 CI、不创建 PR、不合并 main、不升级、不正式签名、不自动部署；原正式 FULL 门禁及主线失败记录保留。自身 SHA 待回读。


## CI REVOLUTION IV · 智能验收（2026-12-04，独立候选）
- 实际累计基线 8a357469c6035905568cdc3803aabc3a01d02665 至域名候选 d98f75cb90d758c3a52e9a990dc7319ab4b02cd9：14 路径，仅文档、Android、下载三件套，无 GPU/玩法改动；旧路径及未成功 main 使原分类 FULL。前序 47296526912 a2 failure 保留。
- 分类与执行分离：原 FULL 风险判定保留，SMART 自动执行独立专项；FULL-required 不自动调用原 FULL，改为短时精确独立 FULL 收据门禁，缺证据明确失败。适用 android-config 仅诊断；新增真实 host 脚本纳入原 FULL Android 步骤，不删除测试/不改 release-gate/签名。
- 本地实际 Node 22 selection 模块 10 个测试场景（fixture 路由表）；JDK21 --release 17 编译经 Git blob SHA 核验的实际 GameEntry、真实断言/更新基址方法片段和生产/调试 XML，32 项 Java 断言通过。完整仓库 clone 因 DNS 不可用，未运行整个 plan.cjs audit、GitHub Actions、Android SDK/模拟器、独立 FULL 或公网。测试不等于迁移放行；完整远端集成尚待授权并验证。
- 独立 ci-smart-manual-full，基于 d98f75cb，main 不变，不建 PR、不触发远端 CI、不升级、不正式签名、不部署。新规则必须首次原 FULL 及新增专项验证通过后才启用；不擅自合并。


## APK PIPELINE · 一键成包（2026-12-04，独立候选）
- main b0ca881ed337d04d46750bfeaf513f065ead5aa5 已包含正确生产域 https://www.frica01.cn/banyu/ 和 CI IV。实际 SMART 47315577798 completed failure：FAST 144981627063 success、Android Config 144981753767 success（日志 32 actual Java assertions、生产/调试 XML）、FULL evidence required 144981753821 failure（无精确 SHA 独立 FULL），没有自动重型测试；历史失败不注销。
- android-stable.yml 默认 auto 或空字符串读取正式三件套 versionCode+1，保留手工严格递增正整数；三件套缺失/哈希、大小、固定证书、旧包实际 v2 签名/包名/版本/非debug不符一律阻塞。旧版必须存在，避免版本重置。统一调用原 release-gate.cjs 精确 clean main SHA 独立 FULL（有效证据复用，不调度），再执行现有 host 域名/更新基址/XML 检查。解析输出只传递给 build/verify/archive 三步骤，原密钥、包名、Gradle/签名/归档脚本不变；推送前仍复查 main，不强推，不部署。
- 本地实测内嵌 Python 版本解析 28/28 夹具用例（mock apksigner/aapt，模拟 APK 字节；实际 SHA/大小/元数据校验、auto V3→V4、手动 4/9、边界/回退/坏签名/旧包信息/缺失拒绝）。不等于真实 APK 签名验证；实际远端 host 证据来自上述 main 运行，而不是本候选执行。当前正式 downloads 版本仍 3；Secrets、真实 SDK/APK 构建/签名/公网/真机/独立 FULL 未执行。工作流仅手动；未发起运行。
- 独立分支 apk-pipeline-auto-version，未合并 main、不建 PR、不触发远端 CI、不升级版本、不正式打包/签名、不自动部署。正式发布必须另行授权及最终精确 SHA 独立 FULL；不绕过首次迁移门禁。自身提交 SHA 以实际回读为准。


## APK V4 · 最小化 CI（2026-12-04，用户授权单次项目例外）
- 实际最新通用 Game Dev Studio V4.7 仍要求正式签名及首次迁移精确 SHA 独立 FULL。用户针对本轮调整要求最小 CI；新增一次性 V4 APK 项目例外，不是通用 Skill V4.8、不声称完成 V4.7 指纹迁移。原 FULL、SMART、全站 release-gate、未来版本不变。
- 固定历史 FULL 47276403048 a2 / 8a357469c6035905568cdc3803aabc3a01d02665 七项实际通过；后续 47296526912 a2 六项成功、Android 失败。main dda4bb8efc0377480cba73a78afa88b080d6f6db 的 FAST/Android Config 成功、独立 FULL 收据缺失；累计实际 24 路径仅 CI/文档/Android 入口更新器和测试/V3 下载归档，游戏运行时、GPU、玩法未改。例外只允许该固定 main 的单一直接子提交、精确 8 路径；任意后续提交、其他路径或非 V4 版本阻塞，固定 V3 元数据和历史 FULL 作业重新查真实 API。
- APK V4 Scoped CI 特定 main push 或手动启动：scope 实际分类自测与基线核查，再原 FULL 的 android、apk 两项完整执行（仅增加 needs: scope），保留 debug/unsigned 构建、模拟器真实 WebView/安装/更新链路/错误证书、截图、Docker/HTTP 下载与校验。没有另外的 GPU/Visual/Mobile/Journey/Immersive 全量作业。SMART 仍可能因整游戏 FULL 收据不足而红灯，不能视为整游戏放行。
- 正式签名先检查原精确 FULL；仅缺失时接受该精确 main 最新可信 APK V4 Scoped CI scope/android/apk 三项全部真实成功，检查 repo/workflow/path/SHA/attempt/jobs、原基线与 main 未移动；限定 auto/空/4，旧版仍须 V3；不接受失败、缺失、运行中或错误范围。原包名、Frica 证书、版本递增、签名和三件套归档保留。正式签名仍为手动，不自动部署。
- 提交前实际执行门禁源码 28 项断言（JS 隔离、模拟 API 数据），对照两个真实工作流作业与原 FULL 除依赖 scope 外完全一致。实际 GitHub 专项、实体机、公网及正式签名尚未验证。用户已授权合并；真实 SHA/run 以回读为准，禁止为补文档制造新提交使单次例外失效。正式 APK 仍 V3。


## LIVING WORLD I · 微缩如画（2026-12-04，独立候选）
- 用户重新解冻四项体验线（微缩世界美术、NPC、任务节奏、自然探索）；实际安装 Game Dev Studio V4.8.1，加载 engine-phaser、craft-assets、style-cartoon、craft-world-ai；当前阶段仅两张代表图海岸牧场/听风竹林，后续 II/III/IV/FINAL 见 docs/LIVING-WORLD.md。核对正式 V4 签名 47330051255 success、源 2990b4a、main 2e138d23c40d9d1689002351c704db416f307f60、SHA256 178c3747b5b2a7a028ea52949559ed34b2626ef027b026f846cdff91f8febdc8；不重打包，不部署；原 V4 单次例外不扩展。
- 历史真实截图（Mobile artifact 15820942535）家园/小镇/竹林目视：竹林平面色块与重复物件，微缩材质不一致。I 实现：复用原 landscape474 像素着色，抽取同一 gradeLandscape474 并在两处现有 CanvasTexture 创建时原地处理；每图 7 簇、84 株低矮植被，固定种子、局部接触阴影、上左暖光、分区淡花色。无新增纹理/图片请求/每帧生成/碰撞/交互；不动其他区域、服务端位置、奖励、存档。更新入口脚本缓存参数 livingworld1，不升级运行时版本。
- 在 JS 隔离从修改后的实际 engine.js 提取函数执行新增 2 项原样测试，共 2859 次断言（画布命令记录器、色彩范围、种子重现、有限密度及未覆盖地图回退），不是完整 Node/Phaser/实际截图。原 landscape474 测试保留，并在原 Mobile 实际地图到达/过场隐藏后增加两张实图取证。容器无法解析 GitHub，不能完整 checkout 或运行实际浏览器；真实截图、实体机、完整回归尚未取得。共享 engine/diorama 属原 FULL 风险且历史累计未满足，现有 SMART 不自动启动 FULL；保留原发布门禁，独立候选先滚动开发，最终实际验收，不用旧截图冒充新截图。
- 本阶段不改 Android、APK 三件套、CI 规则或服务端，不升级、不合并 main、不自动部署。候选 HEAD/PR 以实际回读为准。下一阶段：先复查实际 I 证据，再逐步实施五居民状态机/日程与对话语境，不盲目扩大资产。


## LIVING WORLD II · 人间烟火（2026-12-04，独立滚动候选）
- 恢复 PR #44 原样板 57c825558104fe55a98ba6b2954afe3b68371d5a；SMART 47356824707 FAST、android-config success，FULL evidence required (manual) failure（原独立 FULL 缺失），没有实际样板截图/Phaser 性能数据。没有确认美术代码失败，不扩散美术样板；保留累计真实验收债务，不主动追加 FULL、不修改 CI 规则。
- 五位居民继续原 ID/资产/场景/服务锚点与 85 交互半径；5 个独立作息、walk/work/return/rest 原兼容状态，阿潮夜间归岸；原始折线路线缩为 .38 倍闭合巡游，全天距原服务锚点不超过42。晴雨雾只改变当前标签/语境与雨伞，不改变路线和位置；不锁夜间或天气任务。不引入存档字段、玩家专属 NPC、额外随机源或 AI 依赖。
- server npc_positions 是单一运动权威，所有互动、对话、委托和动态导航仍使用实际 NPC 位置。新增职业/时间/天气语句，保留原两话题、单双人问候与委托状态；渔夫单人航线文案纠正。客户端复用既有坐姿和步态，工作时 effects 层绘制小型锤/篮/绳/笔记/地图提示，雨天同一层撑伞，弱动态停止小幅摆动/火花；每场景最多原居民数量，不增加纹理、资源请求或对象池。此为职业动作提示而非完整骨骼劳动动画。对话标题实时显示 routineLabel，不重打对话文本；cache ui=livingworld2，网页版本不变。
- 实际本地 Python 提取日程代码（原 NPCS/clock、town/navigation 权威碰撞公式夹具）：5昼夜、0.25秒步进 30,005 NPC 状态全部通过，最大步进0.889世界单位；300秒三种显式天气4,500状态通过（位置/状态一致，标签/语句/伞变化）。初版 .4 倍路线超42约束，调整 .38 后复测通过。新增原 test_living52 两项完整项目回归（连续路线、天气、共享对话、只读、单双人）及 Mobile 原对话路径取图；未执行完整仓库 unittest/真实浏览器/双 WebSocket/实体机，GitHub clone DNS 不可用。精确提交 JS 语法检查另行回读，不能将夹具算完整 CI。
- 保留 I 未验收事项、原主线与奖励/存档/双人机制；无 Android/APK/CI/版本修改；保持独立 PR #44 滚动，不合并、不部署、不重打包。下一阶段 III 山海有信，复查 I/II 实际证据，减少任务摩擦而不改变奖励与进度。候选 HEAD/CI 以 GitHub 回读为准。


## LIVING WORLD III · 山海有信（2026-12-04，独立候选）
- 复查 PR44 HEAD 570a56f0939c63b1b757a558cb2c0d8c2ca52aff：47358534420 cancelled（更新 HEAD，FAST success）；最新 47358593608 FAST / android-config success，FULL evidence required (manual) failure。未取得 I 美术实际截图或 II 双人实际证据，保留待验，不因收据缺失修改门禁。无确认代码失败项。
- 第一、二卷共 11 个现有目标使用同一任务投影，自动衔接任务弹窗，保留区域/家园/图鉴入口。HUD 显示自然叙事、交付/资源状态和明确记录奖励；任务弹窗提供本客户端会话内隐藏/恢复引导（不写共享存档）。主线灯塔在实际距离内直接使用原 coastfarm discover，其他牧场入口不变。居民完成对应主线条件后对话内可显式记录，等服务器共享进度推进后才关窗；未确认 2.5 秒允许重试，服务器原幂等与距离校验不变；无自动领取、无新增消息协议/奖励/存档字段。两卷服务端实现及其他玩法未改。
- 实际从修改后 diorama.js 抽取 pure block 执行新增原样 Node 测试逻辑 23 次断言（隔离 JS，非完整 Node 或浏览器）；完整 JS 语法解析通过。原 Journey 测试改走真实灯塔直达、居民主线记录及第二卷入口，保留双卷11目标、10分钟和经济检查；Mobile 新增引导隐藏/恢复、实图检查。真实浏览器与全仓测试未运行；I/II 累计证据缺失，保留原 FULL 门禁。缓存查询 livingworld3（仅客户端入口/CSS，非版本升级）。不合并 main、不打包、不部署。


## LIVING WORLD IV · 野有生趣（2026-12-04，独立滚动候选）
- 恢复 PR44 HEAD 5969a40c8e837cad6e0ff6281747f75737c15fc6，CI 47360188826 FAST/android-config success、FULL evidence required (manual) failure；未见实际代码失败，不修改原门禁。I 样板/II 双人/III Journey 和真实截图仍欠验，不扩散美术样板。
- 复用原四生态动物、三野外动物、九野外发现点及现有事件。13 个原创环境线索按当前服务器 visible、场景、玩家距离 72–180、已发现及 busy 状态选至多一个候选，使用原限频 ambientBubble（NPC 优先、37 秒周期、3.7秒显示、原观景/距离限制）；未出现只描述真实条件，不画假动物，不更改坐标/时间/天气/碰撞。未知宝藏交互提示为隐秘线索，原图鉴寻路保留。已发现动物可从地图点击、附近交互及图鉴再次观察，未出现时不提供观察；已记录非动物仍不可重复领取。无新素材、纹理或循环计时器。
- 复用原 observe/discover 请求及距离/场景/天气/冷却/双星宝匣检查，首次奖励、熟练度、图鉴和事件轮换不变。已收录的野外动物返回原 ok=false（无状态更新）与自然反馈；普通生态动物再次观察走现有 handler 并返回私有 atmosphere_repeat 文本，跳过共享事件、存档与熟练度写入；不增加 schema，不增加重复奖励，不改历史首次发现。事件仍按原 600 秒轮换和幂等规则，不新增限时绝版。
- 真实源 helper 的隔离 JS 测试 27 项断言通过（非完整 Node/Phaser）；两 JS 文件语法解析通过。新增原 unittest 对三野外动物首次/重复、双方、时间/距离、world JSON 不变，以及普通林兔重复只读；Mobile 原海湾发现后检查已领取按钮消失和截图。完整 Python/真实双 WebSocket/Phaser/物理手机、性能及 I/II/III 全部累计证据尚未运行或取得；不得宣称已验收。客户端缓存 ui=livingworld4，版本不变。
- 不合并 main、不改 APK/CI、不开额外 FULL、不部署。下一阶段 FINAL：冻结新增内容，实际累计 FULL 及截图/玩家旅程/双人和性能证据，不放宽门禁；仅修确认失败，保留单独候选。GitHub HEAD/CI 以回读为准。


## LIVING WORLD FINAL · 精准诊断与气泡修复（2026-12-04）
- 原候选 4084df5cc97e7606e7382dca6dff9ed06403f018，独立 FULL 47364438536 a1/a2 5/7；a2 Mobile 仅商人气泡超时（战斗按钮已通过），Android 系统 NexusLauncher ANR 抢占前台。独立诊断 47369250625（90fc72c）Android success、Mobile 原气泡失败；实际下载 15858247499/15857344029 并目视核查 A/B、三战斗场景及 Android home。原 FULL 五成功作业不得冒充新 SHA 收据。
- 真实 568×300、同玩家位置与镜头、原任务框可见时 17 次气泡诊断均 no-clear-candidate（25 个旧候选全被遮挡）；隐藏引导后气泡恢复且原 A 仍失败。根因：固定候选偏移无法越过扩大的任务 HUD，存在合法邻近区域。保留旧候选优先、相同 HUD 避让、单气泡、时序、距离、锚点限制；仅无解时按实际 HUD 边缘及气泡实测尺寸找最近合法位置，最大移动 .35*短边，不隐藏主线、不改超时。实际样本回放 12 项断言通过，计算位置 [0.8910281690140844,0.3994166666666667]，完整 JS 语法解析通过。该回放不是实际浏览器验收。缓存 livingworld4-speechfix，版本不变。
- 原 FULL a2 与诊断 3 模式共12个真实按钮命中通过（攻击60px、其余44px，无重叠），第一次未复现且根因不明，不改 CSS。诊断 Android 3/3、同证书替换与数据保留、实际 home 截图通过；完整 logcat 68条采样均返回，最大总耗时24.309s（含 ActivityScenario 调度，不等于单次 JS 回调）；lastanr 无 ANR。不能据此断言首次 WebView 超时根因已解决，不改原生或超时。
- 仅修气泡生产代码，原 FULL/SMART 及发布门禁不变。独立诊断分支仅做针对性真实小横屏回归，结果待验，不合并该诊断分支；原 PR44 保持冻结功能，最终按精确新 SHA 累计 FULL 及实际设备限制验收。未升级、未重打正式 APK、未部署。


## SOUL REVOLUTION I · 烟火人间（2026-12-05）
- 基线 main 5b8e738abf2dba3475ef85a018343d556024b6b9 tree 942c75325f3170e017e0b9257a905268167c262d，PR44 已合并；候选 FULL 47373507985 a3 7/7，同树；main SMART 47487198739 FAST/Android Config success，精确 main FULL receipt 缺失 failure，按原门禁记录，不冒充正式发布通过。
- 小镇阿岩、小满每天服务器 300s 周期的 125–177s 从原服务锚点沿可行走街道走到 (472,335)/(528,335)，16s 去、20s 面对面轮流说四句、16s 返；两个原创脚本轮换。真实路线最大离锚约127单位，仅会面窗口例外，其他时间保持原42单位限制、其他三位居民原日程不变。固定商店/委托/经济/导航/存档/协议请求不变；原 npc_positions 权威坐标和动态导航可继续交谈。天气只影响伞/文案，不跳坐标；弱动态保留静态面对面，单气泡、距离、HUD 避让、安静模式不变，不增加纹理/计时器/收益。
- 本地独立 Python 会面 helper 和实际 town.walkable 公式夹具：3天0.25s采样7202位置，最大步进1.9832，间距>=56，无碰撞、单说话人；不算全仓测试。修改后完整 JS 语法解析通过。原 test_living52 保留连续、碰撞、旧锚点外部断言并增加共享位置、单双人对话、天气、返回、交替讲话和无存档写入测试；实际全仓/浏览器待验。项目共享 engine 分类 FULL 保持不变。专项实际浏览器证据另行在独立分支取得，不当 FULL 凭证。
- 用户“gogogo”授权 I 解冻，仅独立样板，不修改 main、原 CI、版本、正式 APK、不部署；无确认真实玩家新反馈，产品假设尚待验证。未开发季节、回忆、随机故事或其他居民走访。下一阶段 II 四季有约须按依赖核查 I 证据及现行门禁，保持零限时奖励压力。

## SOUL REVOLUTION II · 四季有约（2026-12-05）
- 独立累计候选 soul-revolution/02-seasons，父 d1774782adc83f0c2d4bb603ba0b1cbcf5910ec6，main 5b8e738abf2dba3475ef85a018343d556024b6b9 不动。I SMART 47490490990 FAST/Android Config success、精确 FULL 缺失 failure；诊断 47490503635 实际8项居民测试通过，真实浏览器最后错误检查 npcTitle（职业/日程而非姓名），改测试等待真实响应并核验 npcName，不改交互生产逻辑，重验待执行；旧失败不注销。
- 使用既有服务器日历，每6个游戏日（30分钟）轮转一季，2小时一完整循环，所有玩家同时间一致；四季仅为表现，家园/小镇/森林/山脉各自最多8处固定地面点缀、轻色调，低动态/经济档保留静态，独立庭院自选景观不覆盖，战斗/其他场景清除。原昼夜、天气、NPC坐标、线索、存档、经济和任务完全保留；五位居民原自然话题追加四季共20句，原提示仍在。HUD显示季节简称，不设倒计时、奖励或季节独占。
- 新增季节边界/重复、居民同季语境、位置及只读不变量测试；候选实际全仓及浏览器、四季截图、手机HUD/Canvas/WebGL待验。当前本地不能直连 GitHub，无完整 checkout；不能宣称已跑新增测试。共享 engine/diorama 和后端影响闭包维持原 FULL，缺精确凭证仍阻塞合并；诊断不代替 FULL。
- 下一 III 岁月留痕：复用已有共同回忆入口，查看实际存档与隐私合同，设计可回顾的季节语境（不得补写虚假历史），不新增限时或重复奖励；先复查 II 及 I 触摸诊断，依赖未验不合并；独立滚动、不升级、不重打APK、不部署。

## SOUL REVOLUTION III · 岁月留痕（2026-12-05）
- 累计候选 soul-revolution/03-memories，父 PR46 17f41d5ccc740df1f729cbad97f188a460c390fd；main 5b8e738abf2dba3475ef85a018343d556024b6b9 不变。II SMART 47493028139 FAST/Android Config 成功、FULL receipt 缺失；诊断 47493125705 回归10+8项通过，居民自然时钟双浏览器14个共同样本/真实触摸成功，artifact 15920678887 三图已下载目视，气泡可读、交谈弹窗正确；四季专项因未打开画质设置读取占位文字失败，未取得四季图，仅在诊断候选修正测试，不改渲染。保留全部旧失败及精确 FULL 门禁。
- 现有 memories60 写入时记录服务器 islandSeason（新自动经历、手写日常、新约会卡），不是当前客户端季节；首次归档只复制约会卡明确已记录的季节，旧历史不补写、不改 ID/原时间/作者/参与者。原时间轴、珍藏、年份、分类、导出、信件权限、容量和幂等不变。四季及未记录季节筛选，卡片色签、年度真实季节计数；庭院季节与岛屿季节分离，不设限时、奖励、签到或假共同经历。新增三项存档/过滤/隐私回归及原约会断言，完整测试和实际浏览器待执行；共享 diorama/后端存档累计 FULL 不降。
- IV 不期而遇：仅在真实现有居民/自然观察系统上开发可选、可重复、无奖励的小故事，复查 III 及 II 诊断，只修确认失败，保留隐私与无强制节奏；不合并、不升级、不重打APK、不部署。未开发 IV。

## SOUL REVOLUTION IV · 不期而遇（2026-12-05）
- 独立累计候选 soul-revolution/04-encounters，父 PR47 7633b715e5291cff8d2add2bbc631cfa971f36b3；main 5b8e738abf2dba3475ef85a018343d556024b6b9 不动。III SMART 47495363217 FAST/Android Config success、FULL receipt 缺失；专项47495477852 三作业 success，12+9逻辑、双客户端真实写入/珍藏/筛选/隐私、四季双渲染器通过。下载 artifact15922531349/15922007950，目视8+2图；四季图为家园季节夹具（自然昼夜不同，非同帧A/B，未覆盖全部场景），手账小横屏固定标题深色对比不足，本轮仅修相关CSS，不修改旧存档或渲染。 
- 五居民新增独立“听一段岛上小事”入口，15条原创日常轶事按晴日/黄昏夜晚/雨雾选择，再附现行季节语境，保留旧两话题与收藏/委托。四种已有自然动物再次观察提供各2种短句，按日/季节确定性轮换，沿用原距离、可见、解锁、忙碌与冷却验证，首次发现原图鉴及奖励语义不变；重复观察仍私发，读故事不写档、不自动生成回忆、不增加新实体/任务/奖励。两项新回归覆盖全部语境、同场单双人、重复和拒绝，原门禁保留。共享后端/diorama/CSS 累计 FULL，不降低。
- FINAL 仅累计验收：复查 IV 精确候选和诊断（新故事、旧居民自然交谈、自然重复、标题对比），检查实际产物、必要全七作业与已有风险，确认失败仅精准修复；不新增功能、不合并main、不升级、不重打APK、不部署。正式独立 FULL 当前须项目已有手动入口/受授权调用，不能由诊断替代。

## HEART REVOLUTION I · 久别重逢（2026-12-05）
- 独立累计分支 heart-revolution/01-homecoming，基于 SOUL PR48 3fd69bf4418f52d4de91fc83aee57b9db0f2c260；其专项 47496298487 四作业/33项/六图已验收（PR48 comment 7434574147）；独立 FULL 47499827566 实际已启动，本轮查到 test/visual/journey/immersive/android/apk 六项成功、mobile 运行中，待复查；不修改 SOUL HEAD，不等待 CI。main 5b8e738abf2dba3475ef85a018343d556024b6b9 保持。
- 现有 homecoming.py 私有收件箱、真实成长事件、心意及 ack 独立性完整保留；服务器 welcome 增加基于原 owners 的布尔 returning，仅发给本连接，不新增登录时间/历史字段；明确回岛且无新手引导、非自动重连/战斗/忙碌时，通过原非阻塞提示问候；无强制弹窗、无登录奖励、无虚假经历。原今天卡片优先呈现实际密封心意（即使消息已确认），回家看看显示现有私有状态，真实在线状态/单双人分支，空消息温和反馈；不读信或打开礼物、不改协议旧字段/存档/收益、不自动送礼。新增 Node 语义断言，保留原后端/WS；实际专项与候选 SMART 待查。因 main/diorama/world25 共享核心与累计 SOUL，保留原精确 FULL，不降低门禁。
- II 心有灵犀：核查已有六种双方同意互动、餐桌/家具与 together59，优先补自然的共同生活体验而非重复建机制；先复查本轮专项及 SOUL FULL，仅修确认失败项，保持碰撞、隐私、单双人、无强制收益；不合并、不升级、不重打APK、不部署。

## HEART REVOLUTION II · 心有灵犀（2026-12-05）
- 独立累计候选 heart-revolution/02-together，父 PR49 c7db95ee72a1b175a5c2a35e8214998036b10ab8；HEART I 47500914765 regression 8 Python+4 Node 成功，homecoming-network 真实七项 PASS（含重启、密封、确认与分别领取），browser 首次回查仍运行中；SOUL FULL 47499827566 六项成功、mobile 运行中，精确 PR48 保留，不等待、不重跑。main 5b8e738abf2dba3475ef85a018343d556024b6b9 不动。
- II 纯客户端复用真实公开 lifePose/scene/slot/item/until 及 supper60.eaten。小屋日常增加单人、离线、不同房间、同房及真实动作语境；同家具两人实际就座才展示共同片刻，餐桌独立份额据真实数据呈现；今天在无进行中约会、真实同室活动时推荐相伴日常，直接对应做饭/餐桌/休息页，原密封心意及活动优先保留。无强制邀请、自动移动/动作、奖励、新历史/字段或后端变更；原双方同意、位置校验、旧食材和错峰份额不改；共同小约定消息补齐图标。新增两项 Node 语义回归，真实 WS 及浏览器专项待验。world25/diorama 共享核心累计 FULL 门禁不降级。
- III 平凡浪漫：核查 dates57 现有九处约会、纪念卡与 homecoming/together59，优先改良真实日常约会选择、自然小惊喜，不新建任务/限时奖励、不自动伪造参与者；复查 II 与前序未闭合证据，仅修确认失败，不合并、不升级、不重打APK、不部署。

## HEART REVOLUTION III · 平凡浪漫（2026-12-05）
- 独立累计候选 heart-revolution/03-romance，父 PR50 ce9714cae9bc7b590802921a5ff2bd578a3bf1d1；SOUL 精确 FULL47499827566 七项成功（PR50账本）；II 47501466428 3/4 成功，24 Python+6 Node、真实做饭/座位/重启份额及同意/取消/回忆四项 PASS；I browser recheck 实际 PASS，artifact15925001985；II 离线拼接浏览器脚本在 $ 未定义时失败，尚未进入产品断言，不降门禁、不改候选来迎合夹具，改用实际 HTTP/模块浏览器复验。main 5b8e738abf2dba3475ef85a018343d556024b6b9 不动。
- III 复用 dates57 九地点、解锁/实时位置/昼夜天气；已到达的地点优先，其次雨雾室内、晴夜观星/烟花、黄昏码头、日间花园等。仅建议，不自动导航/邀请/开始/写回忆，不限时，九地点原序保留，锁定地点导航禁用；双人错峰从约会页面直达原回家看看。窄横屏地点改三列、36px 按钮；原纪念卡仅展示已保存的真实季节（旧未知不推算）。保持原双方同意、活动、存档、奖励和协议；Node 新增语义断言，实际浏览器/WS 专项待验，累计 FULL 保留。
- IV 岁岁相伴：核查原 memories60、纪念卡、时光信箱、季节和共同回顾，优先真实生活回顾、可自愿回看已有记录，不建登录计数/感情评分/虚假回忆/强制任务；复查本轮专项和 II 剩余浏览器，不合并、不升级、不重打APK、不部署。

## HEART REVOLUTION IV · 岁岁相伴（2026-12-05）
- 独立累计候选 heart-revolution/04-years，父 PR51 341cbe24ed22e1da3a9c0bb18b9a09243b1a3e36；III 47503058833 三作业成功，15 Python+7 Node、8 项真实约会 WS PASS，artifact15925008139 七张图与JSON已下载目视（双人阅读实际、九卡、锁定、错峰回顾，隔离家具/坐标夹具，软件WebGL），II 旧离线加载失败已由实际 HTTP 替代补验；未确认新产品失败，不改前序候选。SOUL 精确FULL47499827566 七项成功历史证据保留，不作为新SHA收据。main 5b8e738abf2dba3475ef85a018343d556024b6b9 不动。
- IV 仅客户端：年度回顾改生活书页，可点击实际有记录的春夏秋冬及未知季节，沿原服务器 timeline/year/season 分页筛选，亦可翻阅全年；空白年份不催促/补写；首末收录按服务器既有顺序展示，单条只展示一次，分类计数默认折叠仅供查阅，年度页码修正为1/1。原时间轴/珍藏/纪念卡/封存信/导出与权限、服务器、存档、协议、奖励均不变；明确来信到期可随时打开、无过期。新增 Node 回归，实际浏览器与原信件 WS 回归待验；共享客户端累计 FULL 保留。
- FINAL 心之归处：仅累计验收 I–IV，复查新专项/实际截图、旧证据闭包和精确候选原 FULL 七项；仅修确认失败项；原门禁满足后冻结，不新增功能、不合并main、不升级、不重打正式APK、不部署。缺新独立 FULL 时经现有手动入口接力，不重复盲跑。

## HEART FINAL · 门禁时序修复（2026-12-05）
- 新独立候选 heart-revolution/05-gate-timing，父 PR52 精确 edc550ce331fa75191490cc7bd97630615c1c0e5/tree f8c4211e119e39e13f89af12263e7d5e9de9957a；原FULL47504305017 attempt2 5/7失败保留。专项47509752007真实固定原产品源码，两作业成功；Android artifact15928626404 原3仪器/4截图、10次健康采样、0 ANR、同证书数据保留通过；Mobile artifact15928012488 3真实568×300会话9/9原断言、36/36命中，3生命周期、12图已目视。见PR52账本7436616409，不替代新SHA FULL。
- 仅测试基础设施：原FULL android 入口执行 emulator-health.sh，有界150s等待真实HOME解析、5次正常焦点与真实HOME输入后5次再验；保留原emulator.sh/Java全部安装、覆盖、3仪器及4图，正式门禁对任何启动ANR或健康失败直接失败，不采用未实际执行过的Launcher恢复分支；保存前后窗口/ANR/屏幕，原API35及30分钟不改。Mobile原完整三视口旅程、原44px/位置/命中布尔及原塔防断言不改；直接接入已验只读生命周期观察与有界12s/连续600ms同场景稳定呈现，在同一JS任务执行原命中断言一次，保存每次结果/失败截图/每视口生命周期。不隐藏遮罩、不修改产品、原22分钟不改。
- 保留原FULL七作业、policy/release-gate精确SHA与触发合同，其他五作业不动；CI基础设施变更需新候选完整独立FULL，旧绿组只作历史证据，不拼接收据。先FAST/实际新FULL，七项全部成功及补验产物检查才正式冻结；用户手动接力若缺dispatch，不自动发布。原PR52和main不改，不升级、不合并、不重打正式APK、不部署。
