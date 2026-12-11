---
status: done
---

# 扩展页 i18n 绑定 增量架构分析

## 变更背景

扩展管理页的状态与来源文案显示 `{{i18n.manage.status.active}}`。源码级 i18n 替换正常，坏在数据绑定求值结果没有二次翻译；同时 `o-for` 区域重建产生的新绑定从不执行。

## 待修改模块

| 模块 | 改动 | 影响面 |
|---|---|---|
| `obox/ui/builder.py` | build 结束前统一 apply；Binding 带初始 data | 所有视图装配 |
| `obox/ui/template.py` | Binding 数据源；ViewHandle.refresh 用实时绑定集 | 绑定与区域刷新 |
| `tests/test_i18n_binding.py` | 四个回归用例 | 测试 |

## 直接关联模块

| 模块 | 是否动 | 理由 |
|---|---|---|
| `obox/app.py` | 否 | 源码级替换与视图装配顺序正确，i18n 已注册 |
| `obox/i18n.py` | 否 | `translate` 未命中返回原文，行为符合需求 |
| `extensions/management/*` | 否 | 扩展传的就是约定占位符，问题在宿主 |
| `obox/ui/components/*` | 否 | 组件只负责 set_text，不感知 i18n |

## 接口与依赖变化

- `Binding.__init__` 增加可选 `data` 参数（默认空字典，向后兼容）
- 无新依赖

## 时序图（必需）

```mermaid
sequenceDiagram
    participant App as assemble_view
    participant B as Builder
    participant R as Region(o-for)
    participant H as ViewHandle
    App->>App: i18n.translate(html source)
    App->>B: build(nodes, data)
    B->>R: 区域构建，追加绑定
    B->>B: 对全部绑定 apply（首屏翻译）
    App->>H: attach(bindings, regions)
    Note over H: 视图数据后到
    H->>R: refresh（签名变化则重建）
    H->>B: 遍历 builder.bindings
    H->>H: binding.view = self；apply（翻译新值）
```

## UML 图（必需）

```mermaid
classDiagram
    class Builder {
        +data
        +build(nodes)
        -_maybe_binding()
    }
    class Binding {
        +scope
        +data
        +translator
        +view
        +apply()
    }
    class Region {
        +build()
        +refresh()
    }
    class ViewHandle {
        +data
        +refresh()
    }
    Builder --> Binding
    Builder --> Region
    Region --> Builder
    ViewHandle --> Region
    ViewHandle --> Binding
```

## 对整体架构的影响

绑定执行时机从「只在数据更新时」变成「装配完成即执行一次，更新时再执行」，组件与 i18n 的边界不变；区域重建不再产生"孤儿绑定"。

## 风险与回滚

| 风险 | 应对 |
|---|---|
| 首屏 apply 覆盖组件初始值 | Binding 带初始 data；collapse 用例覆盖 |
| 重复 apply 的性能 | 仅在 build 与 refresh 各一次 |
| 回滚 | 两处改动互相独立，可分别还原 |
