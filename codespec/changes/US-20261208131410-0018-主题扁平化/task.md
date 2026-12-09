---
status: done
---

# Tasks

## 任务清单

| ID | 任务 | 方式 | 涉及文件 | 对应需求 | 依赖 | 完成判据 | 状态 |
|---|---|---|---|---|---|---|---|
| T1 | 主题常量与 QSS 扁平化 | 主 Agent | `theme/light/theme.py`、`theme/dark/theme.py`、`theme/{light,dark}/styles.qss` | 扁平化形态、描边单一来源 | - | 两套 theme.py 无 `INPUT_BORDER`；QSS 无写死圆角（除 token） | 完成 |
| T2 | 宿主调色板与引用收口 | 主 Agent | `obox/ui/palette.py`、`obox/ui/components/input.py`、`obox/ui/output_panel.py`、`obox/ui/picker.py` | 描边单一来源 | T1 | 全仓 grep `INPUT_BORDER` 为空 | 完成 |
| T3 | 组件绘制去投影与圆角收口 | 主 Agent | `obox/ui/components/{alert,switch,card,chart,tag,modal,checkbox,radio,navitem}.py` | 扁平化形态、卡片描边 | T1 | 组件内无 DropShadow；写死圆角改 token | 完成 |
| T4 | 窗口直角无投影 | 主 Agent | `obox/ui/main_window.py`、`obox/ui/app_window.py` | 自绘标题栏 | T1 | 两处都不再延展 DWM 帧；角偏好为直角 | 完成 |
| T5 | 扁平化回归测试 | 主 Agent | `tests/test_theme_flat.py` | 全部 ADDED/MODIFIED | T2、T3、T4 | 新增用例通过，全量 pytest 绿 | 完成 |
| T6 | 主题技能文档同步 | 主 Agent | `.agents/skills/obox-theme-dev/references/theme-constants.md` | 描边单一来源 | T1 | 常量表与托盘菜单圆角同步 | 完成 |
| T7 | 构建与双主题界面验证 | 后台任务 | `.theme/`、`tmp/pics/*` | 扁平化形态 | T4、T5 | build_theme 成功，两套截图产出 | 完成 |
| T8 | 配色柔和化 | 主 Agent | `theme/{light,dark}/theme.py`、`obox/ui/palette.py`、`obox/ui/title_bar.py`、`obox/app.py`、`tests/test_{palette,theme_kits,alert,components,card}.py` | 柔和配色 | T1 | 四个语义色饱和度 ≤63%，白字对比度达标，全量测试绿 | 完成 |

## 任务详情

### T1 主题常量与 QSS 扁平化
- 步骤：两套 `theme.py` 删 `INPUT_BORDER`，把 `RADIUS_*` 注释改成「唯一来源」；`styles.qss` 里托盘菜单 10px/6px → `{{RADIUS_CARD}}`/`{{RADIUS_CONTROL}}`，toast、modal、badge、slider、scrollbar 圆角改取常量，输入框与选择器描边改 `{{LINE}}`
- 验收：`grep -n "border-radius: [0-9]" theme/*/styles.qss` 只剩 token 引用

### T2 宿主调色板与引用收口
- 步骤：`palette.DEFAULTS` 删 `INPUT_BORDER`；`input.py`、`output_panel.py`、`picker.py` 的描边改 `palette.LINE`，写死圆角改 `palette.RADIUS_CONTROL`/`RADIUS_CARD`
- 验收：`grep -rn INPUT_BORDER` 无结果

### T3 组件绘制去投影与圆角收口
- 步骤：`alert.py` 删 `QGraphicsDropShadowEffect`；`switch.py` 轨道 `RADIUS_CONTROL` 矩形、滑块方形；`card.py` 悬停改 `SURFACE_MUTED` 底色；`chart/tag/modal/checkbox/radio/navitem` 写死圆角改 token
- 验收：`tests/test_alert.py`、`tests/test_card.py`、`tests/test_components.py` 通过

### T4 窗口直角无投影
- 步骤：`_apply_dwm_shadow` 改名 `_apply_dwm_flat`，去掉 `DwmExtendFrameIntoClientArea`，改 `DwmSetWindowAttribute(33, DWMWCP_DONOTROUND)`；侧栏按钮 10px 圆角改 token
- 验收：源码里不再出现 `DwmExtendFrameIntoClientArea`；窗口截图无投影

### T5 扁平化回归测试
- 步骤：新增 `tests/test_theme_flat.py`，断言两套 `theme.py` 与 `palette.DEFAULTS` 都不含 `INPUT_BORDER`、`RADIUS_*` 为 2、`CARD_BORDER` 与 `LINE` 同值、`alert` 组件不挂投影、`switch` 尺寸不变
- 验收：全量 pytest 通过

### T6 主题技能文档同步
- 步骤：`theme-constants.md` 删 `INPUT_BORDER`、把托盘菜单圆角改成「取常量」、补扁平口径
- 验收：`check_all.py` 通过

### T7 构建与双主题界面验证
- 步骤：`python scripts/build_theme.py`；`python scripts/verify_ui.py`（light、dark）
- 验收：两套 pyd 产出；截图目录有 light/dark 产物

## 测试策略

单测覆盖常量集合与组件绘制属性；界面用 `verify_ui` 出两套截图人工比对。真实安装包不做本变更的验证。

## 自检

- [x] 需求有任务覆盖
- [x] 验收可执行
- [x] 依赖无环
