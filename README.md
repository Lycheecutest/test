# 蛋糕助手 CakeHelper v0.2.0

基于用户提供的 v0.1.5 APK 恢复的离线攻略悬浮窗。保留原始 190 条攻略（19 加成、24 进化配方、5 示例、10 食材分类、132 按盘配方）以及原始备注、来源和兼容盘数据，未对游戏数据真实性作新的验证。

## 更新内容
- 紧凑卡片、清晰操作层级，保留加成、配方、食材、收藏、按盘 5 个页面。
- 各页面独立搜索和筛选；按原盘、用途、来源、升级容量、具体食材精确筛选，支持步骤数排序。
- 制作步骤可勾选，进度持久化，空盘先淋的步骤单独列出。保留收藏。
- 食材分类中的具体食材可反查按盘配方；搜索使用预建索引和逐帧合并。
- 无网络权限；沿用原版悬浮窗原生宿主。

## 文件说明
`src/guide.html`、`guide.css`、`guide.js` 为可编辑界面及业务逻辑；`guide.json`、`plates.json` 为数据；`tools/build.py` 生成单文件离线页面并重打包 APK；`original/` 保存 v0.1.5 的原始 APK。原生 Java/Kotlin 工程未恢复，重建仍使用原始编译 DEX 与二进制 manifest。并非完整的原始 Android 项目。

## 构建
```sh
python -m pip install -r requirements.txt
python tools/build.py --key /安全路径/cakehelper-signing.pem
python tools/verify.py dist/CakeHelper-v0.2.0.apk
```
默认包名 `com.cakehelper.guide20`，显示名称“蛋糕新版”，与旧版并存，避免新签名覆盖安装失败。新版的收藏与进度独立，旧版不会被覆盖；保管好签名私钥，下次更新使用同一私钥。不要提交私钥。`--same-package` 仅在具备原始签名身份时使用。

## 测试与限制
使用 Chromium 进行界面测试（存储模拟）：初始渲染、制作进度、收藏、独立搜索、食材反查、来源筛选、排序、窄窗口布局及 JS 异常检查。APK 通过独立 v2 签名、内容摘要、ZIP CRC 和 DEX 校验。未在 Android 真机安装或实测悬浮窗；没有 Android SDK，未使用官方 apksigner。原始玩家分享不代表官方验证，规则推导需游戏内核实。

可选 UI 测试（需 Chromium 与 Playwright）：`python tests/test_ui.py`。
