---
status: done
---

# 扩展页 i18n 绑定 Design Delta

## Context

视图装配分两步：先把 HTML 源码里的 `{{i18n.*}}` 整体替换（`app.assemble_view`），再交给 `Builder` 解析绑定。第二步只做数据求值，不翻译结果，于是数据值里的占位符原样落到组件上。绑定的 apply 只在 `ViewHandle.refresh` 里发生，而 refresh 用的是 `attach()` 时的绑定快照，`o-for` 区域重建产生的新绑定不在快照里。

## Scope

- 绑定执行时机（首屏 + 区域重建）
- 绑定求值数据源

## Changes

| 模块 | 改什么 |
|---|---|
| `obox/ui/builder.py` | `build()` 在 attach 后对 `self._bindings` 逐条 apply；创建 Binding 时传 `data=self.data` |
| `obox/ui/template.py` | `Binding.__init__` 增加 `data` 参数，`apply` 在无 view 时用它求值；`ViewHandle.refresh` 改为遍历 `builder.bindings` 并重设 `binding.view` |
| `tests/test_i18n_binding.py` | 首屏翻译、未知占位符保留、拼接后缀、区域重建四例 |

## Decisions

### D61 绑定在 build 结束时统一执行一次

- 选择：`Builder.build()` 末尾对全部绑定 apply，而不是在每个组件构造时单独翻译
- 理由：首屏与区域重建走同一条 `Binding.apply` 路径，翻译逻辑只留一处；`o-if` 区域也顺带修好
- 代价：build 阶段多一轮绑定求值，视图装配耗时略增（毫秒级）
- 否掉的替代：在 `_build_node` 里对 attrs 文本做 translator 替换（只修静态文本，修不到数据值）；在组件 set_text 里兜底翻译（每个组件都要知道 i18n，破坏组件与宿主的分层）

### D61-a 绑定自带初始数据，避免无 view 时求值成空

- 选择：`Binding` 增加 `data`，`apply` 在 `view is None` 时用它与 scope 合并求值
- 理由：`_loop_scope` 会把 data 键从 scope 剔除，build 阶段 view 尚未建立，若不补数据源，`{{v}}` 会求值失败或被当成空串，覆盖组件真实值（collapse 子组件的 value 绑定就是这么被踩的）
- 代价：Binding 多持有一份初始 data 引用（浅拷贝）
- 否掉的替代：build 阶段跳过 value/checked 绑定（首屏这些绑定同样需要生效）

### D61-b refresh 以 builder 当前绑定为准

- 选择：`ViewHandle.refresh` 遍历 `builder.bindings`（实时集合），并把每条绑定的 view 指回自己
- 理由：区域重建会把新绑定追加到 builder，快照方式永远漏掉它们；重设 view 让新绑定拿到最新数据
- 代价：每次 refresh 遍历全部绑定，与区域数量线性相关
- 否掉的替代：在 `Region.build` 里自行 apply 新绑定（重复实现，且拿不到 view 数据）

## Baseline Diff

| 基线 | 变化 |
|---|---|
| `spec.md` | MODIFIED 模板指令与值绑定：补「求值结果里的 i18n 占位符在首屏与区域重建后都替换」 |
| `design.md` | ADDED D61 与两条子决策 |
| `docs/arch.md` | 组件装配节补绑定执行时机 |
| `README.md` | 无用户可见变化，不改 |

## Risks / Rollback

| 风险 | 应对 |
|---|---|
| 首屏 apply 覆盖组件构造值 | 绑定数据源补初始 data，并有 collapse 用例兜底 |
| 重复 apply 带来额外开销 | 只在 build 与 refresh 各一次，视图规模下可忽略 |
| 未注册占位符被翻译成空 | `translate` 未命中返回原文，测试覆盖 |
