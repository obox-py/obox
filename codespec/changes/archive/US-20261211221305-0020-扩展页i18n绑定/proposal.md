---
status: done
---

# 扩展页 i18n 绑定 · 数据值里的占位符首屏与重建都要替换

## 背景

扩展管理页三个系统扩展卡片的右侧状态与副标题显示 `{{i18n.manage.status.active}}`、`{{i18n.manage.origin.source}}` 原文（截图 tmp/1.png）。页面标题、按钮、搜索框正常翻译，说明 HTML 源码级的 i18n 替换没问题；坏的是**数据值**里的占位符。

## 已核实的现状

| 事实 | 证据 |
|---|---|
| 源码级替换正常 | `app.py` 装配前对 HTML 调 `i18n.translate(source, owner)`，标题/按钮因此正确 |
| 数据值不替换 | `tmp/probe_page.py`：`ext-status-app.obox -> '{{i18n.manage.status.active}}'`，同页 `ext-title -> '扩展'` |
| i18n 已注册、可解析 | `i18n.resolve("extensions.obox", "manage.status.active")` 返回「活动」 |
| 绑定从不生效 | `ViewHandle.bindings` 是 `attach()` 时的快照；`o-for` 区域重建产生的新绑定只进 `builder._bindings`，永不 apply |
| 首屏也不 apply | `Builder.build()` 结束时不执行绑定，组件保留 `resolve_text` 求值后的占位符字符串 |

## 目标

- 数据值里的 `{{i18n.<id>}}` 在首屏渲染与 `o-for`/`o-if` 区域重建后都被替换
- 未注册的占位符保持原文，不显示空白
- 不改变既有绑定的求值语义（`value`、`checked`、`path`、文本表达式）

## 范围

**做：**

- `obox/ui/builder.py`：build 结束前对全部绑定执行一次 apply；绑定带上初始 data
- `obox/ui/template.py`：`Binding` 持有初始 data 作为无 view 时的求值源；`ViewHandle.refresh` 遍历 builder 当前全部绑定并重设 view
- `tests/test_i18n_binding.py`：四个用例覆盖首屏、未知占位符、拼接后缀、区域重建

**不做：**

- 不改 i18n 注册表、扩展清单与 oml 语法
- 不改 HTML 源码级替换（已正确）
- 不改组件契约与主题

## 需求草案

1. 首屏渲染时，数据绑定里的 i18n 占位符必须被替换
2. 视图数据后到、区域重建产生的新绑定同样要被替换
3. 未注册的占位符保留原文
4. 拼接在普通文本里的占位符也要替换
5. 既有 `value`/`checked` 绑定在首屏 apply 后语义不变

## 关键取舍

- **在 build 末尾统一 apply**：比在每个组件构造处翻译更集中，且同时修好 `o-if` 区域
- **Binding 持有初始 data**：无 view 时用 build 时的数据求值，避免把 `{{v}}` 求成空串覆盖真实值

## 与基线的冲突

- 基线「模板指令与值绑定」只写"表达式在文本与属性中绑定数据"，未规定绑定结果里的 i18n 占位符要在何时替换

## 假设

- 扩展视图的 i18n 在视图装配前已注册（`_on_extensions_ready` 先注册后建视图）
