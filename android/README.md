# ANDROID FINAL · 随身伴屿

## 架构与使用
- Java/Android WebView，Android 8.0+（minSdk 26），target 34，compile 35，JDK 17 / AGP 8.9.2 / Gradle 8.11.1；复用 ROAD FURY XI 的 FileProvider、签名校验、构建和本地签名初始化，不复制游戏数据或公网地址。
- 包名 com.frica.banyu.android，独立 Android versionCode 从 1 起递增；预览包 .test 独立安装，网页游戏运行时版本不变。
- DOMAIN MIGRATION 独立候选：固定生产入口 https://www.frica01.com/banyu/，启动自动连接，不读取旧服务器配置、不提供手动输入。生产主页面仅允许该精确 HTTPS 主机、默认端口或显式 443、/banyu、/banyu/、/banyu/index.html；全域禁止明文 HTTP，保留系统 TLS 校验、文件访问限制及无 JavaScriptInterface。debug 独立使用 http://10.0.2.2:8771/banyu/，不访问生产。用户确认旧服务和全部存档已删除，新环境从零开始，不兼容旧域名、不迁移身份；未改服务器数据库。正式 v3 仍为旧入口。
- Activity sensorLandscape、原生隐藏系统栏、刘海/手势安全边距，WebView 输入连接请求不全屏提取编辑，IME insets 暂时缩小可用区域；厂商输入法可忽略请求。原生前后台暂停输入、恢复现有连接、保留身份；不自动刷新活动，不改变 WebSocket 协议、存档和玩法。
- UA BanyuAndroid 只作为布局提示，不作为可信权限。网页不再请求浏览器全屏/旋转或合成返回历史。Activity 先处理 IME，再调用同一个 backLayer，远征和双人邀请复用原协议，登录才弹原生退出确认；退出确认仅保留检查更新。旧网页部署未包含新 hook 时显示兼容提示，不静默关闭进行中的游戏。
- App WebView 的 localStorage 与浏览器及不同 origin 隔离；新环境生成新身份，不复制旧令牌。保持原包名与签名以支持日后覆盖安装。
- 应用更新使用固定游戏入口的 downloads（生产 https://www.frica01.com/banyu/downloads/，debug 独立模拟器）；不跟随重定向或元数据提供的 URL，HTTPS 使用系统证书验证，仍以原签名为安装信任门禁；检查包名、严格递增 versionCode、32 MiB 上限、SHA256、安装包当前签名；系统安装器要求用户明确许可及确认。网页更新无需重新安装 APK，服务器部署仍由用户操作。

## 最终门禁
一次提交全部变更，PR SMART 因核心/CI 修改走 FULL fallback，保留原五项 FULL 并新增 android 作业；不为各模块反复触发 CI。Android job 构建候选调试版、unsigned release、instrumentation，API35 模拟器真实游戏后端、两方向原生窗口、WebView 登录、输入失焦、退出层、后台/前台、替换安装保留数据、真实截图。浏览器原测试仍验收单/双人协议和历史。实体机/真实输入法/系统手势/生产 HTTP 不等于模拟器；待实际复核。

## 稳定签名
在已安装摩托签名脚本所需 JDK 和 gh 的所有者 Windows 电脑，以相同本地 Frica keystore 绑定本仓库，**不上传私钥到聊天或 Git**：
```powershell
powershell -ExecutionPolicy Bypass -File android/tools/setup-signing.ps1 -Repository Frica01/banyu
```
已有签名不使用 -Initialize；如果确实没有任何旧 key，由所有者初始化并备份一次。Secrets: FRICA_ANDROID_KEYSTORE、FRICA_ANDROID_KEY_PASSWORD；变量 FRICA_ANDROID_CERT_SHA256。仓库连接器无法检查或读取这些秘密。正式签名只在 main 手动 [Android Stable Signed APK](https://github.com/Frica01/banyu/actions/workflows/android-stable.yml) 工作流，填写大于已发布 versionCode 的版本号（正式 v3 已归档；本次修复候选后续若获授权，使用 4）。工作流从精确验收 SHA 构建、Frica 签名、验证、调用原导入脚本并将三件套一次性提交 main，无需下载后手工上传或额外导入工作流。保留 Actions artifact 供审计；任何校验失败或 main 已移动都阻止发布，禁止强推。仅正式 APK 发布，不触发生产部署。

下方命令保留为离线人工应急工具，日常发布无需执行：
```bash
python android/tools/import-signed-apk.py signed --apksigner /path/to/apksigner --aapt /path/to/aapt --signer-sha256 <owner-certificate-sha256>
```
校验包名、版本、签名、SHA、大小；三个文件一起提交 downloads。不得用临时 debug key 冒充稳定包，不自动部署。正式发布/生产还需固定干净 SHA 的独立 FULL CI 及用户真机确认，遵循现有 release-gate。

## 新域名部署核对（候选）
- 反代保留 /banyu/、同源根资源、根 /ws/ 的 WSS Upgrade，以及 /banyu/downloads/ 三件套直接返回 200（不得跳转）；若配置 GAME_ALLOWED_ORIGINS，包含 https://www.frica01.com（无路径）。正式下载当前仍是 v3。新服务公网 DNS/TLS、WSS、三件套和真机尚未实测通过；不得提前签名或部署。
