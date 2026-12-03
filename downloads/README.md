# 伴屿 Android 安装包

此目录仅允许验收通过、Frica 所有者持续签名的正式 APK 以及匹配的 SHA256 和更新清单。候选包、临时调试签名、密钥、测试截图不放在此目录。

正式首版已交付（versionCode 1）：[BANYU.apk](BANYU.apk)、[SHA256](BANYU-SHA256.txt)、[更新清单](android-update.json)。来源 main 5b8dc150a3d4b4005e9608faedf36bbd285aaa50，完整 CI 47140815366、签名 CI 47145477111；Frica 证书 SHA256 83621d808df986c94d846dd80dc14ffd47d8defdfd04bccf30e54b72cfeaba23。

APK 首次使用需要真实 HTTPS 游戏根地址（不使用摩托项目地址）；游戏服务器部署和 APK 构建独立。详见 android/README.md。

日常 APK 发布由 main 的 Android Stable Signed APK 工作流在验收、签名和校验通过后一次性提交三件套；实际当前版本与 SHA 以 android-update.json 和 BANYU-SHA256.txt 为准，历史首版信息只用于追溯。网页部署会携带当时的完整 downloads，未重新部署的容器不会自动替换安装包；GitHub main 是最新正式下载及原生更新源。不需要手工搬运产物。
