---
status: done
---

# 扩展页 i18n 绑定 Spec Delta

## Purpose

数据绑定求值出来的文本里若含 `{{i18n.*}}`，必须在首屏与区域重建时都替换，不能把占位符泄漏到界面。

## MODIFIED Requirements

### Requirement: 模板指令与值绑定

OML 与内联片段 SHALL 支持 o-for、o-if 与值绑定：o-for="item in items" 按列表重复元素（作用域内可用 item 与 index），o-if="expr" 按条件渲染；双花括号包裹的表达式在文本与属性中绑定数据；表达式支持点路径、length、字面量与 ==、!=、>、< 比较；i18n 引用优先解析，未解析的保持原样。绑定求值结果里的 `{{i18n.<id>}}` SHALL 在首屏渲染与 o-for/o-if 区域重建后都被替换；未注册的占位符保持原文。

#### Scenario: 列表与条件
- **WHEN** 片段写 o-for 遍历三项并配合 o-if
- **THEN** 渲染三份元素，条件不成立时不渲染

#### Scenario: 数据值里的占位符被替换
- **WHEN** 视图数据里的字段值是 `{{i18n.manage.status.active}}`，且该扩展已注册这条文案
- **THEN** 首屏渲染出的文本是译文，不是占位符

#### Scenario: 区域重建后仍然翻译
- **WHEN** 视图数据后到，o-for 区域因此重建出新卡片
- **THEN** 新卡片里的数据值同样替换成译文

#### Scenario: 未注册的占位符
- **WHEN** 数据值里的 `{{i18n.manage.status.missing}}` 没有注册
- **THEN** 文本保持该占位符原文，不变成空串

## Impact

- `obox/ui/builder.py`：build 结束前统一 apply 绑定；绑定带初始 data
- `obox/ui/template.py`：`Binding` 增初始 data；`ViewHandle.refresh` 遍历当前全部绑定并重设 view
- 扩展与主题无需改动；`o-for` 区域外的行为不变
