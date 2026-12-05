# CakeHelper · 创意蛋糕店助手

边玩边查配方，不用反复翻攻略。

**v0.3.4（测试版）** · [下载 APK](dist/CakeHelper-v0.3.4.apk?raw=true) · 免费 · 无广告 · 离线运行

## 本次更新

- 具体配方只保留 24 套有完整玩家制作记录的配方：明确盘子、基底、食材顺序，以及原帖列出的产地、收尾店员等条件。
- 删除未经核实的具体配方和自动推导的盘子替代方案。游戏内不再显示证据等级、证据范围选择或待核实配方。
- 馅饼采用用户成功制作的四步配方，兼容旧名称「奶黄派」。已发现的基底不重复推荐解锁。
- 进化条件单独查询，按游戏环境区分；类别规则不自动拼成具体制作步骤。缺少完整配方的环境暂不推荐具体配方。
- 保留个人进度、食材档案、版本切换、制作步骤、收藏及备份。

## 安装

下载 APK 后安装「蛋糕校订」，授予悬浮窗权限。v0.3.4 与 v0.3.3 包名、签名一致，可尝试直接覆盖升级。v0.3.2 及更早版本使用不同包名或签名，请保留旧版，通过「助手 → 备份」迁移记录。

## 使用

在「助手 → 进度档案」选择游戏环境，登记实际拥有的食材、基底和盘子，启用个人档案后查看配方推荐。材料齐全仅表示登记的必要材料已具备，请遵循配方中的其他制作条件。不同版本可能存在差异。

| 历史版本 | 下载 |
|---|---|
| v0.3.3 | [APK](dist/CakeHelper-v0.3.3.apk?raw=true) |
| v0.3.2 | [APK](dist/CakeHelper-v0.3.2.apk?raw=true) |
| v0.3.1 | [APK](dist/CakeHelper-v0.3.1.apk?raw=true) |
| v0.3.0 | [APK](dist/CakeHelper-v0.3.0.apk?raw=true) |
| v0.2.0 | [APK](dist/CakeHelper-v0.2.0.apk?raw=true) |

## 开发

`src/curated.json` 是当前发行配方库；历史数据库 `src/guide.json` 不再打入 APK。维护者可在 [配方整理说明](docs/CURATED-RECIPES.md) 查看原始记录。其他文档中的旧版功能以本页当前说明为准。

```sh
python -m pip install -r requirements.txt
python tools/build.py --key /私有位置/cakehelper-v033-signing.pem
python tools/verify.py dist/CakeHelper-v0.3.4.apk
python -m pip install playwright
for test in tests/test_*.py; do CHROMIUM=/usr/bin/chromium python "$test"; done
```

原生 Java/Kotlin 工程未恢复；构建沿用原始编译宿主。签名私钥不随源码发布。六组浏览器回归测试与 APK 独立校验已通过，Android 真机尚未完整测试。保留的玩家记录并非每条都在同一个国服构建由开发者亲测。遇到错误请提交游戏环境、盘子、完整食材顺序和实际结果。

本项目为非官方玩家辅助工具，不修改游戏数据。游戏名称及相关权利归各自权利人所有。
