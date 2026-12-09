---
status: done
---

# 主题扁平化 Design Delta

## Context

两套主题的形态已由 D27 定为低饱和 + 2px 圆角 + 1px 描边，组件实现留在 `obox/ui/components`，主题只提供常量与 QSS，两套套件必须同规则只换色。本次只处理深度线索与参数来源，不动布局与契约。

## Scope

- 主题常量与 QSS（MODIFIED）
- 组件绘制中的投影与写死圆角（MODIFIED）
- 无边框窗口的 DWM 行为（MODIFIED）

## Changes

| 模块 | 改什么 |
|---|---|
| `theme/{light,dark}/theme.py` | 删 `INPUT_BORDER`；`RADIUS_*` 注释写明是唯一来源 |
| `theme/{light,dark}/styles.qss` | 托盘菜单 10/6 → `{{RADIUS_CARD}}` / `{{RADIUS_CONTROL}}`；输入框、选择器描边 → `{{LINE}}`；toast/modal/badge 圆角 → 常量 |
| `obox/ui/palette.py` | `DEFAULTS` 删 `INPUT_BORDER` |
| `obox/ui/components/alert.py` | 删 `QGraphicsDropShadowEffect`；徽标与面板圆角取 `RADIUS_CONTROL` |
| `obox/ui/components/switch.py` | 轨道改直角矩形、滑块改方形，圆角取 `RADIUS_CONTROL`，保留 170ms 滑动 |
| `obox/ui/components/card.py` | 悬停用 `SURFACE_MUTED` 底色；选中保持 `ACCENT_SOFT` + 主色描边 |
| `obox/ui/components/{chart,tag,modal,checkbox,radio,navitem}.py` | 写死圆角改取 `RADIUS_CONTROL` |
| `obox/ui/main_window.py` | 不再向 DWM 要投影，角偏好改直角；侧栏按钮圆角取常量 |
| `obox/ui/picker.py`、`obox/ui/output_panel.py` | 6/4px 圆角与 `INPUT_BORDER` 改 token 与 `LINE` |
| `.agents/skills/obox-theme-dev/references/theme-constants.md` | 同步常量表与托盘菜单圆角（AGENTS.md 强制规则） |

## Decisions

### D59 扁平化以「深度线索」为界，保留 2px 圆角

- 选择：`RADIUS_CONTROL` / `RADIUS_CARD` 保持 2；删除投影，并把散落的 10/6/4px 与胶囊全部收回常量
- 理由：D27 的主形来自参考图；2px→0 的肉眼差远小于清掉投影、浮层大圆角带来的观感变化。扁平化的实质是「不靠投影与描边制造层级」，不是「必须直角」
- 否掉的替代：圆角归零（推翻 D27 的参考图结论，还要再改一次主视觉规范）；只删提醒条投影（保留最重的窗口投影，扁平不成立）

### D59-a 删 `INPUT_BORDER`，描边只留 `LINE`

- 选择：两套 `theme.py` 与 `palette.DEFAULTS` 移除 `INPUT_BORDER`，输入框描边改用 `LINE`
- 理由：两套主题里两色只差约 2%，组件每次都要二选一，是维护成本而不是设计意图
- 否掉的替代：保留两个键但填同一色值（留下没人需要区分的键）

### D59-b 窗口向 DWM 要直角、不要投影

- 选择：不再调用 `DwmExtendFrameIntoClientArea`；改用 `DwmSetWindowAttribute(33, DWMWCP_DONOTROUND)`；失败静默回退
- 理由：无边框窗口的系统投影是全界面最重的深度线索；Windows 11 默认圆角与 2px 内容圆角对不上
- 代价：去掉延展帧后系统不再画 1px 边框；窗口内容本就由 QSS 背景铺满，无可见影响
- 否掉的替代：只关圆角不关投影（投影还在，扁平不成立）

### D59-c 开关改直角

- 选择：轨道为 `RADIUS_CONTROL` 矩形，滑块为方形，保留滑动过渡
- 理由：胶囊是整套控件里唯一的例外形状；扁平化后与方形复选框、方形单选的语言一致
- 否掉的替代：保留胶囊（圆角体系里唯一的例外）

### D59-d 卡片悬停走底色

- 选择：悬停底色 `SURFACE_MUTED`；选中底色 `ACCENT_SOFT` 加主色描边
- 理由：悬停改描边会让描边同时承担「可点」与「已选」两种语义；扁平体系里状态一律用底色
- 否掉的替代：保留悬停描边（选中与悬停无法区分）

### D59-e 配色柔和以「降饱和」为主，不动明度层级

- 选择：主色 light #2f6bee → #4f72c4、dark #5b8def → #6e93d8；危险色 #d93026 → #b8554e、#ef4444 → #c4615d；成功与警告同比例降饱和；`ACCENT_SOFT` 与 `SLIDER_TRACK` 跟着走
- 理由：界面生硬感来自高饱和而不是对比度。把四个语义色压到饱和度 63% 以下，同时保住「白字铺在主色/危险色上」的对比度（light ≥ 4.5、dark ≥ 3.0），明度层级和文字可读性都不动
- 代价：主色不再与参考图逐像素一致，D27 里的色值被本次覆盖
- 否掉的替代：整体提亮（dark 下白字对比更差）；降饱和同时压明度（按钮发脏、失去可点感）

## Baseline Diff

| 基线 | 变化 |
|---|---|
| `spec.md` | MODIFIED 主题视觉规范 / 卡片描边 / 视觉统一 / 自绘标题栏 / 间距与密度参数 / 提醒条组件；ADDED 扁平化形态、描边单一来源、柔和配色 |
| `design.md` | ADDED D59；D27 补一句「扁平化以深度线索为界，圆角仍取常量；主色改由 D59 的柔和口径给出」 |
| `docs/arch.md` | 主题节补「圆角与描边只取常量、无投影」；窗口节补 DWM 直角无投影 |
| `README.md` | 主题说明补扁平口径 |

## Risks / Rollback

| 风险 | 应对 |
|---|---|
| 去掉窗口投影后窗口与桌面边界变弱 | 内容区已有 1px 分隔与底色差；必要时给窗口描 1px `LINE` |
| DWM 属性在 Win10 不支持 | 异常静默回退，窗口仍显示，只是圆角交给系统 |
| 删 `INPUT_BORDER` 影响外部主题套件 | 只删宿主默认值；第三方套件多给一个键会被 `set_active` 忽略，不缺键就不报错 |
| 托盘菜单圆角从 10 收成 2 显得生硬 | 与其它浮层一致；截图复核后如仍生硬再单独评估 |
