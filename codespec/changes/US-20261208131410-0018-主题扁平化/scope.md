---
status: done
---

# Scope

## 可改

- `theme/light/theme.py`、`theme/dark/theme.py`
- `theme/light/styles.qss`、`theme/dark/styles.qss`
- `obox/ui/palette.py`
- `obox/ui/main_window.py`、`obox/ui/app_window.py`、`obox/ui/title_bar.py`、`obox/app.py`（仅调色板默认值与兜底色）
- `obox/ui/picker.py`、`obox/ui/output_panel.py`
- `obox/ui/components/alert.py`、`switch.py`、`card.py`、`chart.py`、`tag.py`、`modal.py`、`checkbox.py`、`radio.py`、`navitem.py`、`input.py`
- `tests/test_theme_flat.py`（新增）、`tests/test_alert.py`、`tests/test_palette.py`、`tests/test_theme_kits.py`、`tests/test_components.py`、`tests/test_card.py`（配色断言）
- `.agents/skills/obox-theme-dev/references/theme-constants.md`
- `codespec/specs/spec.md`、`codespec/specs/design.md`、`docs/arch.md`、`README.md`（仅收尾合并）
- `.theme/`（构建产物）

## 明确不动

- 组件标签、状态、事件、容器契约；`obox/ui/registry.py`、`builder.py`、`parser.py`
- 扩展运行期与 `extensions/*` 的任何代码
- 布局、间距、控件高度、字体、配色色值（除删除 `INPUT_BORDER`）
- `theme/*/provider.py`、`theme.json`、`theme/_build/*`
- 安装包与 CI 配置

## 越界处置

停手报告路径与理由；确需越界时先更新本文件与 `task.md` 再动手。
