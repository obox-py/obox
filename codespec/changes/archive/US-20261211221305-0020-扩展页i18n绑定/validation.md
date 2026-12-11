---
status: done
---

# Validation

## 问题清单

| ID | 档位 | 位置 | 问题 | 证据 | 处理 |
|---|---|---|---|---|---|
| V1 | 严重 | `obox/ui/builder.py` | `build()` 不执行绑定，数据值里的 i18n 占位符原样落到组件 | `probe_page` 输出 `{{i18n.manage.status.active}}` | 已改：build 末尾统一 apply |
| V2 | 严重 | `obox/ui/template.py` | `ViewHandle.refresh` 只 apply `attach` 时的绑定快照，`o-for` 重建的新绑定永不执行 | 视图数据后到时卡片不翻译 | 已改：遍历 `builder.bindings` 并重设 view |
| V3 | 一般 | `obox/ui/template.py` | 绑定在无 view 时只用 scope 求值，而 `_loop_scope` 已剔除 data 键，首屏 apply 会把 `{{v}}` 求成空 | `test_collapse` 子组件 value 变空 | 已改：Binding 持有初始 data |
| V4 | 建议 | 基线「模板指令与值绑定」 | 未规定绑定结果里的 i18n 占位符何时替换 | spec.md 该节 | 已改：收尾合并补一句与两个场景 |
| V5 | 建议 | 文档 | 无用户可见行为变化，README 不需要改 | - | 不改 |

## 遗留

- 未在 PyQt5 绑定下单独复跑本组用例；全量 `pytest` 只覆盖默认 PySide6，CI 矩阵会在 PR 上跑 PyQt5
