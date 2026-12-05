# 开发与构建

[返回项目首页](../README.md)

## 项目结构

```text
src/
  guide.html / guide.css / guide.js   攻略界面及逻辑
  planner.js                       档案、推荐、路线、制作模式
  guide.json                       校订攻略及证据等级
  catalog.json                     图鉴、版本证据与补充示例
  plates.json                      盘子数据
tools/
  build.py                         离线页面、APK 重建与签名
  patch_host.py                    已知原生宿主 DEX 修补
  verify.py                        APK 独立完整性检查
tests/                             浏览器交互与数据回归测试
original/                          用户提供的原始 APK
dist/                              各版本 APK
```

本项目从用户提供的 v0.1.5 APK 恢复前端与数据，沿用并修补其编译后的 Android 悬浮窗宿主。**不是完整的原始 Java/Kotlin 工程。** 原生层修补依赖指定原始 APK 的 DEX 结构及哈希。

## 本地构建

Python 3.10+；当前重建脚本无需 Android SDK。

```sh
git clone https://github.com/Lycheecutest/test.git
cd test
python -m pip install -r requirements.txt
python tools/build.py --key /安全路径/cakehelper-signing.pem
python tools/verify.py dist/CakeHelper-v0.3.3.apk
```

当前默认包名为 `com.cakehelper.guide21`，版本名 0.3.3，versionCode 11。本次未取得旧版签名私钥，故采用独立包名与新签名，不可覆盖旧版。构建脚本在密钥文件不存在时生成新密钥；该新签名不能覆盖已发布 APK。对外维护应使用受保护的原签名密钥，禁止把私钥提交到仓库。默认构建会写入 dist 下当前版本文件，开发测试可使用 `--out` 指定不同路径，避免覆盖发布产物。

## 测试

安装 Playwright 与 Chromium，按实际环境设置浏览器路径：

```sh
python -m pip install playwright
CHROMIUM=/usr/bin/chromium python tests/test_ui.py
CHROMIUM=/usr/bin/chromium python tests/test_planner.py
CHROMIUM=/usr/bin/chromium python tests/test_overlay_picker.py
CHROMIUM=/usr/bin/chromium python tests/test_catalog.py
CHROMIUM=/usr/bin/chromium python tests/test_versions.py
CHROMIUM=/usr/bin/chromium python tests/test_recipe_audit.py
```

可设置 `CAKE_SCREENSHOTS` 为已存在的目录输出测试截图。以上是历史构建记录中的测试命令，并非每次文档更新自动运行的 CI。

## 发布检查

1. 确认数据库变更的来源、适用环境与验证状态；保留已有资料，不随意混合版本。
2. 更新版本号及更新日志，运行浏览器回归与 APK 完整性校验。
3. 用同一签名身份构建发布 APK，检查签名、摘要、ZIP CRC 和 DEX 校验值。
4. 在真实 Android 设备核查覆盖升级、悬浮窗权限、输入、顶部工具栏、小屏触控及存档迁移。
5. 更新首页下载路径及兼容说明，保留旧 APK 便于定位问题。

目前 v0.3.3 的完整真机验证尚未完成；未使用官方 Android SDK/apksigner 做验证。旧版 v0.3.0 有用户真机反馈，v0.3.1 修补了相关问题。

更多细节见 [历史技术记录](DEVELOPMENT-HISTORY.md)。
