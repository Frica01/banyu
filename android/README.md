# ANDROID FINAL · 随身伴屿

## 架构与使用
- Java/Android WebView，Android 8.0+（minSdk 26），target 34，compile 35，JDK 17 / AGP 8.9.2 / Gradle 8.11.1；复用 ROAD FURY XI 的 FileProvider、签名校验、构建和本地签名初始化，不复制游戏数据或公网地址。
- 包名 com.frica.banyu.android，独立 Android versionCode 从 1 起递增；预览包 .test 独立安装，网页游戏运行时版本不变。
- main DOMAIN MIGRATION 已合并：固定生产入口 https://www.frica01.cn/banyu/，启动自动连接，不读取旧服务器配置、不提供手动输入。生产主页面仅允许该精确 HTTPS 主机、默认端口或显式 443、/banyu、/banyu/、/banyu/index.html；全域禁止明文 HTTP，保留系统 TLS 校验、文件访问限制及无 JavaScriptInterface。debug 独立使用 http://10.0.2.2:8771/banyu/，不访问生产。用户确认旧服务和全部存档已删除，新环境从零开始，不兼容旧域名、不迁移身份；未改服务器数据库。正式 v3 仍为旧入口。
- Activity sensorLandscape、原生隐藏系统栏、刘海/手势安全边距，WebView 输入连接请求不全屏提取编辑，IME insets 暂时缩小可用区域；厂商输入法可忽略请求。原生前后台暂停输入、恢复现有连接、保留身份；不自动刷新活动，不改变 WebSocket 协议、存档和玩法。
- UA BanyuAndroid 只作为布局提示，不作为可信权限。网页不再请求浏览器全屏/旋转或合成返回历史。Activity 先处理 IME，再调用同一个 backLayer，远征和双人邀请复用原协议，登录才弹原生退出确认；退出确认仅保留检查更新。旧网页部署未包含新 hook 时显示兼容提示，不静默关闭进行中的游戏。
- App WebView 的 localStorage 与浏览器及不同 origin 隔离；新环境生成新身份，不复制旧令牌。保持原包名与签名以支持日后覆盖安装。
- 应用更新使用固定游戏入口的 downloads（生产 https://www.frica01.cn/banyu/downloads/，debug 独立模拟器）；不跟随重定向或元数据提供的 URL，HTTPS 使用系统证书验证，仍以原签名为安装信任门禁；检查包名、严格递增 versionCode、32 MiB 上限、SHA256、安装包当前签名；系统安装器要求用户明确许可及确认。网页更新无需重新安装 APK，服务器部署仍由用户操作。

## 最终门禁
CI IV 已合并 main：自动 SMART 不再启动 FULL；高风险缺独立 FULL 证据时明确阻塞。原 FULL 七项及 Android 模拟器门禁保留。Android job 构建候选调试版、unsigned release、instrumentation，API35 模拟器真实游戏后端、两方向原生窗口、WebView 登录、输入失焦、退出层、后台/前台、替换安装保留数据、真实截图。浏览器原测试仍验收单/双人协议和历史。实体机/真实输入法/系统手势/生产 HTTP 不等于模拟器；待实际复核。

## 稳定签名
在已安装摩托签名脚本所需 JDK 和 gh 的所有者 Windows 电脑，以相同本地 Frica keystore 绑定本仓库，**不上传私钥到聊天或 Git**：
```powershell
powershell -ExecutionPolicy Bypass -File android/tools/setup-signing.ps1 -Repository Frica01/banyu
```
已有签名不使用 -Initialize；如果确实没有任何旧 key，由所有者初始化并备份一次。Secrets: FRICA_ANDROID_KEYSTORE、FRICA_ANDROID_KEY_PASSWORD；变量 FRICA_ANDROID_CERT_SHA256。仓库连接器无法检查或读取这些秘密。正式签名只在 main 手动 [Android Stable Signed APK](https://github.com/Frica01/banyu/actions/workflows/android-stable.yml) 工作流，APK PIPELINE 候选支持默认 auto（或留空），从已归档三件套读取严格合法的 versionCode 并 +1；高级用户可指定更大的正整数。正式 v3 已归档，自动解析将得到 4，但仅是下次获授权的构建版本，不是本轮升级。候选工作流直接复用 release-gate.cjs 的精确 main SHA 独立 FULL 证据，不启动测试；先运行现有 host 地址/更新基址/XML 检查、验旧包证书/v2/包名/实际版本/非debug/长度/SHA/校验文件，再从精确验收 SHA 构建、Frica 签名、验证、调用原导入脚本并将三件套一次性提交 main，无需下载后手工上传或额外导入工作流。保留 Actions artifact 供审计；任何校验失败或 main 已移动都阻止发布，禁止强推。仅正式 APK 发布，不触发生产部署。

下方命令保留为离线人工应急工具，日常发布无需执行：
```bash
python android/tools/import-signed-apk.py signed --apksigner /path/to/apksigner --aapt /path/to/aapt --signer-sha256 <owner-certificate-sha256>
```
校验包名、版本、签名、SHA、大小；三个文件一起提交 downloads。不得用临时 debug key 冒充稳定包，不自动部署。正式发布/生产还需固定干净 SHA 的独立 FULL CI 及用户真机确认，遵循现有 release-gate。

## 新域名部署核对（候选）
- 反代保留 /banyu/、同源根资源、根 /ws/ 的 WSS Upgrade，以及 /banyu/downloads/ 三件套直接返回 200（不得跳转）；若配置 GAME_ALLOWED_ORIGINS，包含 https://www.frica01.cn（无路径）。正式下载当前仍是 v3。新服务公网 DNS/TLS、WSS、三件套和真机尚未实测通过；不得提前签名或部署。

- APK PIPELINE 当前仅独立候选，尚未合并 main 或执行正式工作流；不能在主线旧入口误选 auto。三件套/旧版校验失败或版本无效即阻塞，不重置版本历史。正式签名材料未读取，公网未验。


## APK V4 · 最小化 CI（2026-12-04，用户授权单次项目例外）
- 实际最新通用 Game Dev Studio V4.7 仍要求正式签名及首次迁移精确 SHA 独立 FULL。用户针对本轮调整要求最小 CI；新增一次性 V4 APK 项目例外，不是通用 Skill V4.8、不声称完成 V4.7 指纹迁移。原 FULL、SMART、全站 release-gate、未来版本不变。
- 固定历史 FULL 47276403048 a2 / 8a357469c6035905568cdc3803aabc3a01d02665 七项实际通过；后续 47296526912 a2 六项成功、Android 失败。main dda4bb8efc0377480cba73a78afa88b080d6f6db 的 FAST/Android Config 成功、独立 FULL 收据缺失；累计实际 24 路径仅 CI/文档/Android 入口更新器和测试/V3 下载归档，游戏运行时、GPU、玩法未改。例外只允许该固定 main 的单一直接子提交、精确 8 路径；任意后续提交、其他路径或非 V4 版本阻塞，固定 V3 元数据和历史 FULL 作业重新查真实 API。
- APK V4 Scoped CI 特定 main push 或手动启动：scope 实际分类自测与基线核查，再原 FULL 的 android、apk 两项完整执行（仅增加 needs: scope），保留 debug/unsigned 构建、模拟器真实 WebView/安装/更新链路/错误证书、截图、Docker/HTTP 下载与校验。没有另外的 GPU/Visual/Mobile/Journey/Immersive 全量作业。SMART 仍可能因整游戏 FULL 收据不足而红灯，不能视为整游戏放行。
- 正式签名先检查原精确 FULL；仅缺失时接受该精确 main 最新可信 APK V4 Scoped CI scope/android/apk 三项全部真实成功，检查 repo/workflow/path/SHA/attempt/jobs、原基线与 main 未移动；限定 auto/空/4，旧版仍须 V3；不接受失败、缺失、运行中或错误范围。原包名、Frica 证书、版本递增、签名和三件套归档保留。正式签名仍为手动，不自动部署。
- 提交前实际执行门禁源码 28 项断言（JS 隔离、模拟 API 数据），对照两个真实工作流作业与原 FULL 除依赖 scope 外完全一致。实际 GitHub 专项、实体机、公网及正式签名尚未验证。用户已授权合并；真实 SHA/run 以回读为准，禁止为补文档制造新提交使单次例外失效。正式 APK 仍 V3。
