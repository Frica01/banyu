# Git 仓库、部署与存档保护

## 首次发布（Git bundle）
从交付的 `banyu-history.bundle` 克隆到新目录（不是覆盖已有目录）。当前目标 `https://github.com/Frica01/banyu.git` 在交付时查询为空仓库且为公开仓库；确认你愿意公开源码、美术和文档后再推送。若后来已存在提交，先 fetch 并人工合并，不使用 force push。

```bash
git clone banyu-history.bundle banyu
cd banyu
git remote set-url origin https://github.com/Frica01/banyu.git
git push -u origin main
git push origin --tags
```

使用本机已有 GitHub 登录、Git Credential Manager 或 SSH 密钥，不把 token 写入命令、源文件或聊天。需要后续开发分支时：`git switch -c dev`、`git push -u origin dev`。导入历史来自实际已交付 ZIP 快照，提交时间是重建时刻，不是各版原始开发时间。未来每次修改使用真实提交；CI 通过后再合入 main 和标记 tag。GitHub Actions 只测试和构建，不自动修改你的生产服务器。

## 云服务器（Docker Compose v2、Python 3）

```bash
git clone https://github.com/Frica01/banyu.git
cd banyu
# 已复核的 R15 运行时基线；后续仅切换到完整 CI 通过的明确提交
git checkout --detach 0e4ded4f79ebfcbc2c6602064fbfceafc3169021
cp .env.example .env
# 修改 .env: BANYU_BIND=127.0.0.1 与 GAME_ALLOWED_ORIGINS=https://你的域名
python3 deploy.py
curl --fail http://127.0.0.1:8000/healthz
```

当前仓库已发布。以上固定提交是已核对的 R15 运行时基线，不是对生产上线的授权；正式部署前须完成真机、旧库副本与恢复验证。保留 `banyu-data` 数据卷。`deploy.py` 在升级前备份并检查旧数据库，失败时停止危险迁移；新容器健康失败不等于自动回滚。Windows 本地继续双击 `deploy.bat`，默认端口8000可供局域网体验。生产建议仅绑定127.0.0.1，通过 HTTPS 反代至本机8000；防火墙仅对外开放必要端口，反代需开启 WebSocket upgrade，例如 Nginx HTTPS server 内：

```nginx
location / {
    proxy_pass http://127.0.0.1:8000;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_read_timeout 120s;
}
```

需要先配置自己的域名和有效 TLS 证书。Origin 检查只提供浏览器来源约束，不是身份验证。当前房间码可被知道它的人尝试占用空槽位；建议长随机房间码、限制外网访问/反代认证（需兼容手机与WebSocket），公开面向陌生玩家前需增加账号、创建房间授权、滥用限制及独立安全验收。运行单个 Uvicorn worker；当前内存世界状态不支持多实例横向扩容。不要把 SQLite 数据放到 GitHub。

## 更新

```bash
git fetch origin --tags
git checkout <已验收版本标签>
python3 deploy.py
```

不要执行 `docker compose down -v`。使用 `docker compose ps`、`docker compose logs --tail 100 game` 检查。回退源码前确认目标旧版本能读取新存档；必要时从经过验证的升级前备份恢复，不直接覆盖唯一数据。线上备份含隐私文字及身份令牌，须受访问控制、加密存储，不提交代码仓库。

## 回忆导出
游戏内「岁月 → 导出回忆」下载共同日记、时间轴和纪念册 JSON，不含任何时光信或原始数据库。该文件仅供珍藏，不是完整存档、无自动导入；不要公开分享包含私人内容的导出文件。完整备份继续使用既有 `backup.py`。


## 当前 R15 / STABLE 01 独立体验验收

先查看 [R15 基线完整 CI](https://github.com/Frica01/banyu/actions/runs/46863897722)、[main 最新检查](https://github.com/Frica01/banyu/actions?query=branch%3Amain) 及 `docs/RELEASE-476.md`。**新目录并不代表隔离**：`deploy.py` 会探测并替换 `banyu-game`/8000 端口容器及迁移 `banyu-data`。不得用它启动共享 Docker 主机上的预览版。请使用下面独立配置；如需旧存档，只能使用经过验证的独立副本。正式上线仅使用已经审查并合入的明确提交或标签；记录升级前提交、备份位置及健康检查。GitHub Actions 不会自动部署服务器。保留生产 `.env`，不要从示例覆盖真实配置。


### 独立预发布环境（Windows / Linux）

```bash
docker compose -f compose.preview.yaml config --quiet
docker compose -f compose.preview.yaml up -d --build --wait
curl --fail http://127.0.0.1:18000/healthz
```

访问 http://127.0.0.1:18000/ 。配置使用独立项目 isle-preview、容器 isle-preview-game、镜像 isle-preview:rc、卷 isle-preview-data，并仅绑定本地回环地址。不要改变卷名为生产卷；不要将两个 Compose 文件合并使用。远程主机可经 SSH 隧道访问，或在受信任的独立测试机另行配置 HTTPS/WSS；当前默认不对外开放。手机真机需独立网络测试环境，不可把生产库直接挂入预览。

停止预览但保留数据：`docker compose -f compose.preview.yaml down`。不加 `-v`。正式部署仍需完整验收、明确提交与有效备份。

### STABLE 01 预览操作（不接触生产存档）

```bash
git clone https://github.com/Frica01/banyu.git banyu-preview
cd banyu-preview
git checkout --detach 0e4ded4f79ebfcbc2c6602064fbfceafc3169021
docker compose -f compose.preview.yaml up -d --build --wait
curl --fail http://127.0.0.1:18000/healthz
```

当前固定基线已通过 Docker 生产与预览同时健康、不同数据卷的 CI 验证。两个隔离 Chromium 上下文的联机测试通过，但本地预览默认只绑定回环地址；两台设备实测需受保护的独立 HTTPS/WSS 测试环境。生产升级前记录原 Git SHA、镜像及备份路径，验证旧库副本及恢复；`deploy.py` 的健康检查失败不会自动回滚。不要删除卷、覆盖真实 .env、直接挂载生产库或公开备份。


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


### APK 下载与子路径反代
网页入口 `/banyu/`（以及 `/banyu` 或 `/banyu/index.html`）自动预检并下载 `/banyu/downloads/BANYU.apk`；根入口 `/` 仍为 `/downloads/BANYU.apk`。反代须将 `/banyu/downloads/` 转至后端 `/downloads/`，允许 HEAD/GET，保留 APK MIME、Content-Length 和 Content-Disposition；推荐 HTTPS。此补丁仅适配 APK 下载路径，不宣称整个游戏资源/WebSocket 可任意迁移到子路径，保持现有可运行代理规则。安装包三件套由 Docker COPY 随镜像发布，无需重打包。正式发布门禁不变。
