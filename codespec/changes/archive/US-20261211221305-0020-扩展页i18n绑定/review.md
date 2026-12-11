---
status: done
---

# Review

## 评审包

| 项目 | 内容 |
|---|---|
| 变更范围 | 绑定执行时机、绑定数据源、区域刷新、回归测试 |
| 规格依据 | `delta-spec.md` 1 条 MODIFIED（模板指令与值绑定） |
| 验证证据 | `pytest -q` 413 passed / 10 skipped；真实扩展页文本已翻译 |

## 意见清单

| ID | 档位 | 位置 | 问题 | 证据 | 结论 |
|---|---|---|---|---|---|
| R1 | 严重 | `builder.py` | 首屏不执行绑定，占位符泄漏到界面 | 截图 tmp/1.png 与 probe 输出 | 接受：build 末尾 apply |
| R2 | 严重 | `template.py` | 区域重建的新绑定是孤儿，永远不执行 | `handle.bindings` 里没有 `item.status` | 接受：refresh 用实时绑定集 |
| R3 | 一般 | `template.py` | 首屏 apply 引入 value 绑定被空数据覆盖的回归 | `test_collapse` 红 | 接受：Binding 带初始 data |
| R4 | 建议 | 测试 | 原有用例只覆盖数据后到的路径，没有首屏断言 | 无 | 接受：新增四个用例 |
| R5 | 建议 | 性能 | 每次 refresh 遍历全部绑定 | 代码 | 接受：与区域数量线性，视图规模可忽略 |

## 回归

- `.venv\Scripts\python.exe -m pytest -q` → 413 passed, 10 skipped
- `.venv\Scripts\python.exe -m pytest -q tests\test_i18n_binding.py` → 4 passed
- `tmp\probe_page.py` → `ext-status-*` 显示「活动」，`ext-meta-*` 显示「obox · 1.0.0 · 源码」

## 结论

- 严重：剩余 0 条（R1、R2 已修）
- 一般：R3 接受并已修
- 建议：R4、R5 接受并落实
