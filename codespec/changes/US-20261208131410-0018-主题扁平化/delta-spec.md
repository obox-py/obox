---
status: done
---

# 主题扁平化 Spec Delta

## Purpose

把 light 与 dark 两套主题的深度线索清干净：去掉投影，把散落的圆角与描边收回单一来源，状态反馈改用底色。

## ADDED Requirements

### Requirement: 扁平化形态

两套主题 SHALL 遵守同一套扁平规则：界面不出现投影；所有圆角取自套件常量 `RADIUS_CONTROL` 与 `RADIUS_CARD`；静态描边只取 `LINE`；状态反馈用底色，不用描边或抬升。开关 SHALL 使用直角轨道与方形滑块，圆角取 `RADIUS_CONTROL`，不再是胶囊。

#### Scenario: 圆角只有一个来源
- **WHEN** 渲染按钮、输入框、卡片、托盘菜单、图表工具按钮与开关
- **THEN** 各自的圆角等于套件的 `RADIUS_CONTROL` 或 `RADIUS_CARD`，界面上不出现第二档圆角

#### Scenario: 无投影
- **WHEN** 触发提醒条，并观察窗口与对话框边缘
- **THEN** 提醒条正文没有文字投影，窗口与对话框没有系统投影

### Requirement: 描边单一来源

输入类控件、卡片、表格与浮层的静态描边 SHALL 使用 `LINE`；`INPUT_BORDER` 从两套主题的调色板与宿主默认值中移除。焦点与选中状态 MAY 使用主色。

#### Scenario: 输入框与分隔线同色
- **WHEN** 渲染输入框与紧邻的卡片描边
- **THEN** 两者颜色相同，都取自 `LINE`

## MODIFIED Requirements

### Requirement: 主题视觉规范

light 与 dark 套件 SHALL 按参考图统一视觉：主色 #4f72c4 / #6e93d8，页面与卡片底色、分隔线、文字与辅助文字分级，控件圆角 2px、控件高度 32，按钮区分 primary/secondary/ghost/danger，复选框与单选为方形，标签实心主色、label 为灰底。配色 SHALL 柔和（见「柔和配色」）。两套套件 SHALL 保持扁平：不使用投影，圆角与描边只取套件常量，层级只用底色差、分隔线与留白建立。

#### Scenario: 两套主题一致
- **WHEN** 切换 light 与 dark
- **THEN** 同一组件的形状、间距一致，只换颜色

#### Scenario: 去掉投影后层级仍可读
- **WHEN** 在 light 与 dark 下各看一遍列表页与提醒条
- **THEN** 卡片与页面、输入框与卡片都能靠底色差与 1px 分隔线区分，不依赖投影

### Requirement: 柔和配色

两套套件的配色 SHALL 柔和：主色与语义色（`ACCENT` / `DANGER` / `SUCCESS` / `WARNING`）的饱和度不超过 63%；白字铺在主色与危险色上的对比度，light 不低于 4.5，dark 不低于 3.0。降饱和不得以牺牲可读性换取。

#### Scenario: 饱和度上限
- **WHEN** 读取两套主题的 `ACCENT`、`DANGER`、`SUCCESS`、`WARNING`
- **THEN** 四个颜色的饱和度都不超过 63%

#### Scenario: 白字仍清晰
- **WHEN** 主按钮与危险按钮铺白字
- **THEN** 对比度 light ≥ 4.5、dark ≥ 3.0，按钮文字可读

### Requirement: 卡片描边

卡片组件 SHALL 在 light 与 dark 两套套件中绘制四边等宽、圆角 `RADIUS_CARD` 的 1px 描边：描边中心对齐整数设备像素（按 devicePixelRatio 计算内缩），颜色 `CARD_BORDER`；悬停时用 `SURFACE_MUTED` 底色表达，选中时用 `ACCENT_SOFT` 底色加主色描边。

#### Scenario: 四边等宽
- **WHEN** 显示任意卡片
- **THEN** 左右与上下描边宽度一致，圆角处无缺口或加粗

#### Scenario: 悬停不变描边
- **WHEN** 鼠标移入可点击卡片
- **THEN** 描边颜色保持 `CARD_BORDER`，底色变为 `SURFACE_MUTED`

### Requirement: 视觉统一

每套套件 SHALL 提供统一主题：层级用背景色差、字号与留白建立；输入类控件默认带 1px `LINE` 淡边框，其它控件默认不描边；控件与卡片圆角都取套件常量（`RADIUS_CONTROL`、`RADIUS_CARD`，当前 2px）；不使用投影；切换套件后外壳与内容区同时变化。

#### Scenario: 圆角与边框
- **WHEN** 渲染任意一套套件的输入框、卡片与表格
- **THEN** 圆角取自套件常量，静态描边为 `LINE`，层级靠底色差与留白

#### Scenario: 切换后整体变化
- **WHEN** 从 light 切到 dark
- **THEN** 顶栏、侧栏、底部栏与内容区一起变为深色

### Requirement: 提醒条组件

组件库 SHALL 提供提醒组件：type 取 info、warn、error，底色由语义色（`ACCENT` / `WARNING` / `DANGER`）按 14% 透明度铺在页面底上，文字取 `TEXT`，左侧同色图标、右侧文本，不使用投影；position 取 top 或 bottom，offset 指定与窗体上下边缘的距离（px）；显隐由 visible 状态控制，默认隐藏。

#### Scenario: 三种类型
- **WHEN** 片段分别写 type 为 info、warn、error
- **THEN** 依次渲染语义色淡底与同色图标，文字为正文色，两种主题下都清晰可读

#### Scenario: 顶部与底部定位
- **WHEN** position 为 top、offset 为 24，或 position 为 bottom、offset 为 40
- **THEN** 前者距窗口顶边 24px，后者距窗口底边 40px，宽度随窗口变化

### Requirement: 自绘标题栏

窗口 SHALL 使用无边框窗口与自绘标题栏：左侧显示应用图标（保持原色，不重染）与标题，右侧提供最小化、最大化/还原、关闭；支持拖动标题栏移动窗口、双击切换最大化、拖拽窗口边缘缩放、右键弹出系统菜单；Windows 上窗口为直角，且不向系统申请投影。

#### Scenario: 直角无投影
- **WHEN** 在 Windows 11 上启动 obox 并观察窗口边缘
- **THEN** 四角为直角，窗口外没有系统投影，拖动与边缘缩放照常可用

### Requirement: 间距与密度参数

套件 SHALL 暴露间距参数（视图边距、组件间距、控件高度），装配器与组件按参数取值，不写死固定像素值。

#### Scenario: 间距由套件驱动
- **WHEN** 装配一个扩展视图
- **THEN** 视图边距 20、组件间距 16，切换套件后间距随套件变化

#### Scenario: 控件高度
- **WHEN** 渲染按钮、输入框与下拉框
- **THEN** 高度取 `CONTROL_HEIGHT`（当前 32），与留白参数匹配

## Impact

- 调色板少一个键（`INPUT_BORDER`），两套 `theme.py` 与宿主 `obox/ui/palette.py` 同步删除
- 提醒条底色改为语义色透明铺底，不再硬编码浅色值；dark 下文字从不可读变为可读
- 组件绘制与 QSS 只认 `RADIUS_*` 与 `LINE`，不再有写死像素与第二套描边色
- `obox/ui/components/switch.py`、`card.py`、`alert.py` 的绘制逻辑变化，标签/状态/事件契约不变
- `obox/ui/main_window.py` 不再向 DWM 要投影与圆角
- `.agents/skills/obox-theme-dev/references/theme-constants.md` 必须同步（AGENTS.md 强制规则）
