---
status: done
---

# 主题扁平化 增量架构分析

## 变更背景

两套主题已经接近扁平，但投影与散落的圆角、描边分别由不同模块各自决定，导致同一界面出现多档形态。本次把「形态参数」收成单一路径：主题给常量，组件与 QSS 只读常量，窗口不再向系统要投影。

## 待修改模块

| 模块 | 改动 | 影响面 |
|---|---|---|
| `theme/light/theme.py`、`theme/dark/theme.py` | 删 `INPUT_BORDER`；`RADIUS_*` 注释写明唯一来源 | 调色板键集合 |
| `theme/{light,dark}/styles.qss` | 托盘菜单与 toast/modal 圆角取 token；输入框描边改 `LINE` | 全局 QSS |
| `obox/ui/palette.py` | `DEFAULTS` 删 `INPUT_BORDER` | 组件取色 |
| `obox/ui/components/alert.py` | 删文字投影；徽标与面板圆角取 token | 提醒条绘制 |
| `obox/ui/components/switch.py` | 直角轨道 + 方形滑块 | 开关绘制 |
| `obox/ui/components/card.py` | 悬停改底色 | 卡片绘制 |
| `obox/ui/components/{chart,tag,modal,checkbox,radio,navitem}.py` | 写死圆角改 token | 局部绘制 |
| `obox/ui/main_window.py` | DWM 直角、不申请投影；侧栏按钮圆角取 token | 窗口外观 |
| `obox/ui/picker.py`、`obox/ui/output_panel.py` | 写死圆角与 `INPUT_BORDER` 改 token 与 `LINE` | 选择器与输出面板样式 |
| `.agents/skills/obox-theme-dev/references/theme-constants.md` | 同步常量表 | 技能文档 |

## 直接关联模块

| 模块 | 是否动 | 理由 |
|---|---|---|
| `obox/ui/kit.py` | 否 | 只负责加载 provider 与 QSS，键减少不影响装配 |
| `obox/app.py` | 否 | 通过 `palette.set_active(provider.palette)` 注入，未知键本来就忽略 |
| `theme/{light,dark}/provider.py` | 否 | `load_stylesheet` 按 `PALETTE` 替换占位符，删键后模板里不再出现该键即可 |
| `obox/ui/modal_dialog.py`、`obox/ui/tray.py` | 否 | 只依赖 QSS 里的对象名，圆角由主题决定 |
| `tests/` | 是 | 补扁平断言与 `INPUT_BORDER` 缺失断言 |

## 接口与依赖变化

- 调色板键少一个：`INPUT_BORDER`（破坏性，但仅限宿主内部常量）
- 调色板值变化：`ACCENT` / `ACCENT_SOFT` / `DANGER` / `SUCCESS` / `WARNING` / `SLIDER_TRACK` 两套都降饱和；键集合不变，宿主 `palette.DEFAULTS` 与标题栏兜底色同步
- `theme.py` 其余键与 `SPACING`、`CONTROL_HEIGHT`、字体不变
- 组件标签、状态、事件与容器契约不变
- 无新依赖；Nuitka 构建脚本不变

## 时序图（必需）

```mermaid
sequenceDiagram
    participant App as OboxApp
    participant Kit as kit.load_provider
    participant Pal as palette
    participant Comp as 组件 paintEvent
    participant DWM as dwmapi
    App->>Kit: load_provider(kit)
    Kit-->>App: provider(palette, stylesheet)
    App->>Pal: set_active(provider.palette)
    App->>App: setStyleSheet(provider.stylesheet)
    App->>Comp: 重建视图
    Comp->>Pal: RADIUS_CONTROL / RADIUS_CARD / LINE
    Comp->>Comp: 无投影绘制
    App->>DWM: SetWindowAttribute(角偏好=直角)
```

## UML 图（必需）

```mermaid
classDiagram
    class Palette {
        BACKGROUND
        SURFACE
        LINE
        RADIUS_CONTROL
        RADIUS_CARD
    }
    class ThemeConstants {
        light
        dark
    }
    class FlatPainters {
        ButtonWidget
        CardWidget
        SwitchWidget
        AlertComponent
    }
    class WindowChrome {
        MainWindow._apply_dwm_flat()
    }
    ThemeConstants --> Palette : PALETTE
    Palette --> FlatPainters : 只读常量
    Palette --> WindowChrome : 直角无投影
```

## 对整体架构的影响

形态参数的来源从「主题常量 + 组件写死值 + QSS 写死值」三处收敛为「主题常量」一处；组件与主题的边界不变，扩展侧无感。

## 风险与回滚

| 风险 | 应对 |
|---|---|
| 第三方套件仍提供 `INPUT_BORDER` | `set_active` 忽略未知键，不缺键即可运行 |
| DWM 调用在旧系统失败 | `try/except` 静默回退，窗口仍可用 |
| 误删仍被引用的键 | 全仓 grep `INPUT_BORDER`，删除后跑全量测试与 `check_all.py` |
