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
