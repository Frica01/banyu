# ANDROID FINAL · 随身伴屿

## 架构与使用
- Java/Android WebView，Android 8.0+（minSdk 26），target 34，compile 35，JDK 17 / AGP 8.9.2 / Gradle 8.11.1；复用 ROAD FURY XI 的 FileProvider、签名校验、构建和本地签名初始化，不复制游戏数据或公网地址。
- 包名 com.frica.banyu.android，独立 Android versionCode 从 1 起递增；预览包 .test 独立安装，网页游戏运行时版本不变。
- 首次进入原生品牌加载页，填写真实 HTTPS 根地址并保存；现有服务使用绝对 /ws 和静态资源路径，故不能任意填子目录。未知生产 URL 不猜测。不允许普通 HTTP、外部跳转、SSL 忽略、文件访问、JavaScriptInterface 或网页调用本机安装器。仅 debug 本地模拟器 10.0.2.2:8771 允许 HTTP，不随正式版发布。
- Activity sensorLandscape、原生隐藏系统栏、刘海/手势安全边距，WebView 输入连接请求不全屏提取编辑，IME insets 暂时缩小可用区域；厂商输入法可忽略请求。原生前后台暂停输入、恢复现有连接、保留身份；不自动刷新活动，不改变 WebSocket 协议、存档和玩法。
- UA BanyuAndroid 只作为布局提示，不作为可信权限。网页不再请求浏览器全屏/旋转或合成返回历史。Activity 先处理 IME，再调用同一个 backLayer，远征和双人邀请复用原协议，登录才弹原生退出确认；退出确认的应用设置含更新和服务器地址。旧网页部署未包含新 hook 时显示兼容提示，不静默关闭进行中的游戏。
- App WebView 的 localStorage 与微信/浏览器相互隔离；不会自动搬运浏览器身份令牌。旧服务器数据不删除，已占满双人房间和旧单人身份的跨容器恢复需要原有身份迁移能力，不能承诺自动继承。不要清除 APK 数据或更换包名/签名。
- 应用更新使用固定 GitHub HTTPS downloads，检查包名、严格递增 versionCode、32 MiB 上限、SHA256、安装包当前签名；系统安装器要求用户明确许可及确认。网页更新无需重新安装 APK，服务器部署仍由用户操作。

## 最终门禁
一次提交全部变更，PR SMART 因核心/CI 修改走 FULL fallback，保留原五项 FULL 并新增 android 作业；不为各模块反复触发 CI。Android job 构建候选调试版、unsigned release、instrumentation，API35 模拟器真实游戏后端、两方向原生窗口、WebView 登录、输入失焦、退出层、后台/前台、替换安装保留数据、真实截图。浏览器原测试仍验收单/双人协议和历史。实体机/真实输入法/系统手势/生产 HTTPS 不等于模拟器；待实际复核。

## 稳定签名
在已安装摩托签名脚本所需 JDK 和 gh 的所有者 Windows 电脑，以相同本地 Frica keystore 绑定本仓库，**不上传私钥到聊天或 Git**：
```powershell
powershell -ExecutionPolicy Bypass -File android/tools/setup-signing.ps1 -Repository Frica01/banyu
```
已有签名不使用 -Initialize；如果确实没有任何旧 key，由所有者初始化并备份一次。Secrets: FRICA_ANDROID_KEYSTORE、FRICA_ANDROID_KEY_PASSWORD；变量 FRICA_ANDROID_CERT_SHA256。仓库连接器无法检查或读取这些秘密。正式签名只在 main 手动 [Android Stable Signed APK](https://github.com/Frica01/banyu/actions/workflows/android-stable.yml) 工作流，填写大于已发布 versionCode 的版本号（首版已交付，下一次需要构建时使用 2）。工作流从精确验收 SHA 构建、Frica 签名、验证、调用原导入脚本并将三件套一次性提交 main，无需下载后手工上传或额外导入工作流。保留 Actions artifact 供审计；任何校验失败或 main 已移动都阻止发布，禁止强推。仅正式 APK 发布，不触发生产部署。

下方命令保留为离线人工应急工具，日常发布无需执行：
```bash
python android/tools/import-signed-apk.py signed --apksigner /path/to/apksigner --aapt /path/to/aapt --signer-sha256 <owner-certificate-sha256>
```
校验包名、版本、签名、SHA、大小；三个文件一起提交 downloads。不得用临时 debug key 冒充稳定包，不自动部署。正式发布/生产还需固定干净 SHA 的独立 FULL CI 及用户真机确认，遵循现有 release-gate。
