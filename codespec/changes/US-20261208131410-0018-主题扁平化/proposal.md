---
status: done
---

# 主题扁平化 · light 与 dark 去深度线索

## 背景

US-0002 已把两套主题定成低饱和、2px 圆角、1px 描边，主体已经接近扁平，但细节仍留着早期风格的残留：

- `obox/ui/components/alert.py` 给提醒条正文挂 `QGraphicsDropShadowEffect`（文字投影）
- `obox/ui/main_window.py` 用 `DwmExtendFrameIntoClientArea` 换系统投影，并把窗口角偏好设为圆角
- 圆角散落成多档：托盘菜单 10/6、文件选择器 6/4、图表工具按钮 4、侧栏按钮 10、开关是高度二分之一的胶囊
- 描边分成两套色：`LINE` 与 `INPUT_BORDER`，两套主题里的色差只有 2% 左右，却要维护两个键

结果是一套界面里混着几档圆角、两套描边色，还带投影，与「低饱和、去描边」的基调自相矛盾。

## 目标

- 两套主题的深度线索归零：提醒条与窗口都没有投影
- 圆角只由 `PALETTE` 的 `RADIUS_CONTROL` / `RADIUS_CARD` 驱动，删掉散落值
- 描边只由 `LINE` 一套颜色驱动，删掉 `INPUT_BORDER`
- 状态反馈走底色：卡片悬停改底色，不再改描边
- light 与 dark 规则完全一致，只换颜色

## 范围

**做：**

- `theme/{light,dark}/theme.py`：删 `INPUT_BORDER`，常量注释补扁平口径
- `theme/{light,dark}/styles.qss`：托盘菜单圆角收回 `RADIUS_CARD`/`RADIUS_CONTROL`，输入框描边改 `LINE`
- `obox/ui/components/alert.py`：去掉文字投影
- `obox/ui/main_window.py`：窗口不再向 DWM 要投影，角偏好改直角
- `obox/ui/components/switch.py`：胶囊轨道改直角轨道 + 方形滑块
- `obox/ui/components/card.py`：悬停改底色
- `obox/ui/{picker,output_panel}.py`、`obox/ui/components/{chart,tag,modal,checkbox,radio,navitem}.py`：写死圆角改取 token
- `obox/ui/palette.py`：默认值删 `INPUT_BORDER`
- `.agents/skills/obox-theme-dev/references/theme-constants.md`：同步常量表与托盘菜单圆角
- 新增/更新测试与 `scripts/verify_ui.py` 截图

**不做：**

- 不推翻 2px 圆角主形（US-0002 依据参考图定的结论）
- 不改布局、间距、控件高度、字体与配色色值
- 不改组件标签、状态、事件与容器契约
- 不动扩展侧的 QSS 白名单与装配逻辑

## 需求草案

1. 两套主题的界面不得出现投影：提醒条无文字投影，窗口无系统投影
2. 所有圆角取自 `RADIUS_CONTROL` / `RADIUS_CARD`，不得写死像素
3. 输入框、卡片、表格与浮层的静态描边统一用 `LINE`
4. 卡片悬停用 `SURFACE_MUTED` 底色，选中用 `ACCENT_SOFT` 底色加主色描边
5. 开关轨道为直角矩形、滑块为方形，不再是胶囊
6. Windows 上窗口为直角、无系统投影，拖动与缩放行为不变
7. 两套主题同一套规则，切换后只有颜色不同

## 关键取舍

- **保留 2px 圆角**：扁平化改的是深度线索与一致性，不是主形；改 0 会推翻 US-0002 的参考图结论，收益只在 2px 的肉眼差
- **删 `INPUT_BORDER` 而不是留着**：两套主题里它和 `LINE` 的差没有视觉意义，留着只会让下一个组件再选一次色
- **窗口去 DWM**：无边框窗口的系统投影是这套界面里最重的深度线索，与扁平基调正面冲突

## 与基线的冲突

| 基线条目 | 冲突 |
|---|---|
| `主题视觉规范` | 只写圆角 2px，未写「不得有投影」「半径与描边只取常量」 |
| `视觉统一` | 还写着圆角 10-12、卡片 16-20，与现状 2px 矛盾；且未提扁平 |
| `卡片描边` | 写「选中与悬停时用主色描边」，与「悬停走底色」冲突 |
| `自绘标题栏` | 写「Windows 上启用系统阴影与圆角」，与去投影、直角冲突 |
| `间距与密度参数` | 场景写控件高 38，实际常量是 32 |

## 假设

- Windows 11 下 `DwmSetWindowAttribute(hwnd, 33, DWMWCP_DONOTROUND)` 能关掉圆角，失败时静默回退成方角
- `scripts/verify_ui.py` 的现有场景覆盖提醒条、卡片与托盘菜单，可作回归证据
