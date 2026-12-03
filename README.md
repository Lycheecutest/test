# 蛋糕助手 CakeHelper v0.3.0

开罗《创意蛋糕店》的离线攻略悬浮窗。基于用户提供的 v0.1.5 APK 恢复，保留原始 190 条攻略（19 加成、24 进化配方、5 示例、10 食材分类、132 按盘配方）和 10 种盘子；未修改原始数据库或对其游戏真实性作新的验证。

## v0.3.0 新功能

- **助手 / 配方推荐**：根据目标（包括比赛）、盘子、基底、搜索和个人档案状态过滤 132 套已有配方；自动选择兼容盘，按明确缺失、未知条件、玩家分享来源与装饰次数排序。不是全局最优数值搜索。
- **进度档案**：记录食材、基底、盘子的已解锁 / 未解锁 / 未登记状态；支持批量设置、食材等级记录、各盘独立升级、空盘先淋功能状态。等级只作记录，不推断数值。
- **进化路线**：利用 24 条已有进化示例计算最少制作轮次，展示每一轮的基底、步骤、盘子、来源与条件。`p10` 大芭菲进化与原始 `r16` 关联；没有合成未知配方。每轮需要重新制作，后续轮次不重复要求已在前一轮获得的基底。
- **有限加成提示**：基于原攻略的糖浆加成、超级糖浆和栗子蛋糕加成规则给出相邻食材候选提示，不保证触发，不推算甜度、食感、分量、利润或比赛胜率。
- **专注制作**：大字下一步、指定盘子、进度、撤销和重做；与原配方步骤状态共享。
- **多食材筛选**：同时包含和排除多种食材；常用别名归一化，蓝莓固体与蓝莓酱分开；可选仅显示档案条件齐全的配方。
- **备份与迁移**：JSON 文本备份、确认导入档案/收藏/制作进度；旧版全局升级只迁移到旧版选定的盘子，旧版单食材筛选转为包含条件。用户未登记的解锁状态不视作缺失。

所有功能离线运行；继续沿用原版编译后的 Android 悬浮窗宿主，没有新增网络权限。原生 Java/Kotlin 工程未恢复；未实现截图 OCR、屏幕捕获、自动操作游戏、完整属性模拟或新配方全局优化。原版数据仍可能存在汉化/游戏版本、产地与基底变化等条件差异。

## 项目结构

- `src/guide.html`、`guide.css`、`guide.js`：界面及原攻略功能。
- `src/planner.js`：档案、推荐、进化路线、有限规则提示和专注制作。
- `src/guide.json`、`plates.json`：原始数据，保持不变。
- `tools/build.py`：生成内联离线页面、重打包并签名 APK。
- `tools/verify.py`：独立校验 APK v2 签名、摘要、ZIP CRC、DEX 校验值。
- `tests/test_ui.py`、`tests/test_planner.py`：浏览器交互回归测试。
- `original/`：原始 APK；`dist/`：版本安装包。

## 构建和测试

Python 3.10+，安装 `requirements.txt`。构建不需要 Android SDK。使用原 v0.2.0 签名私钥才可覆盖安装该版本；请勿把私钥提交到仓库。构建脚本会在指定密钥不存在时生成新密钥，生成的新签名 APK 无法覆盖旧签名 APK。

```sh
python -m pip install -r requirements.txt
python tools/build.py --key /安全路径/cakehelper-signing.pem
python tools/verify.py dist/CakeHelper-v0.3.0.apk
python -m pip install playwright
# 安装 Chromium 并指定实际路径（默认 /usr/bin/chromium）
CHROMIUM=/usr/bin/chromium python tests/test_ui.py
CHROMIUM=/usr/bin/chromium python tests/test_planner.py
```

可选：`CAKE_SCREENSHOTS=/已存在的目录` 生成测试界面截图。v0.3.0 默认包名与 v0.2.0 相同（`com.cakehelper.guide20`），versionCode=8，版本名 0.3.0，保留原宿主 DEX。v0.1.5 原版使用另一包名，可以并存。不要卸载 v0.2.0 后再升级，否则可能丢失本地记录。若使用非同一签名密钥，Android 会拒绝覆盖安装。

## 验证状态

Chromium 浏览器运行旧版回归测试和新增档案/推荐/路线/备份/筛选/持久化/窄屏测试通过；APK 独立签名和完整性检查通过。Android 真机安装与悬浮窗权限、WebView 持久化等仍待实测。未使用官方 Android SDK / apksigner。玩家分享不代表官方确认，规则推导需游戏内核实。
