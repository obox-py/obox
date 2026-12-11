---
status: done
---

# Tasks

## 任务清单

| ID | 任务 | 方式 | 涉及文件 | 对应需求 | 依赖 | 完成判据 | 状态 |
|---|---|---|---|---|---|---|---|
| T1 | 首屏执行绑定 | 主 Agent | `obox/ui/builder.py` | 数据值里的占位符被替换 | - | 首屏文本已翻译 | 完成 |
| T2 | 绑定数据源 | 主 Agent | `obox/ui/template.py`、`obox/ui/builder.py` | 区域重建后仍然翻译 | T1 | value 绑定不被空数据覆盖 | 完成 |
| T3 | 刷新用实时绑定集 | 主 Agent | `obox/ui/template.py` | 区域重建后仍然翻译 | T2 | 重建出的卡片已翻译 | 完成 |
| T4 | 回归测试 | 主 Agent | `tests/test_i18n_binding.py` | 全部 | T1、T3 | 4 例通过 | 完成 |
| T5 | 真实页面复核 | 主 Agent | `tmp/probe_page.py` | 数据值里的占位符被替换 | T3 | 扩展页显示「活动」「源码」 | 完成 |

## 任务详情

### T1 首屏执行绑定
- 步骤：`Builder.build()` 在组件 attach 之后遍历 `self._bindings` 执行 `apply()`
- 验收：`tests/test_i18n_binding.py::test_binding_value_is_translated_on_first_render`

### T2 绑定数据源
- 步骤：`Binding` 增加 `data`，`apply` 在无 view 时用它与 scope 合并；builder 创建绑定时传 `self.data`
- 验收：`tests/test_collapse.py` 三个用例仍通过

### T3 刷新用实时绑定集
- 步骤：`ViewHandle.refresh` 遍历 `builder.bindings` 并设置 `binding.view = self`
- 验收：`test_region_rebuild_translates_new_bindings`

### T4 回归测试
- 步骤：首屏翻译、未知占位符保留、拼接后缀、区域重建四例
- 验收：`pytest -q tests/test_i18n_binding.py` 4 passed

### T5 真实页面复核
- 步骤：源码态启动 obox，切 `extensions.main`，打印 `ext-status-*` 与 `ext-meta-*`
- 验收：输出「活动」与「obox · 1.0.0 · 源码」

## 测试策略

单测覆盖绑定执行路径；真实页面用临时脚本抓组件文本，不依赖截图人工比对。

## 自检

- [x] 需求有任务覆盖
- [x] 验收可执行
- [x] 依赖无环
