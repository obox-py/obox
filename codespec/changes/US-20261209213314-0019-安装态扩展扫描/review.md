---
status: done
---

# Review

## 评审包

| 项目 | 内容 |
|---|---|
| 变更范围 | 运行期日志、宿主日志、扩展根缺失提示、版本号、诊断测试 |
| 规格依据 | `delta-spec.md` 1 条 ADDED、1 条 MODIFIED |
| 验证证据 | `pytest -q` 409 passed / 10 skipped；源码态日志实测；安装树实测 spawn 行与 storage |

## 意见清单

| ID | 档位 | 位置 | 问题 | 证据 | 结论 |
|---|---|---|---|---|---|
| R1 | 严重 | 排障链路 | 用户报"扫不到扩展"，但代码侧没有任何可查痕迹：主机无日志、宿主输出落空控制台 | 全仓 grep 无日志配置；`--windows-console-mode=disable` | 接受：补 `logs/obox.log` |
| R2 | 一般 | 安装态目录缺失 | 空列表无法区分"没装"与"装了但没找到" | 代码无检查 | 接受：toast + 错误日志 |
| R3 | 一般 | 版本号 | 1.0.1 同号新旧包并存是本次误判的放大器 | tag/`__version__` | 用户裁决：保持 1.0.1 覆盖发布，靠日志与 Release 说明区分 |
| R4 | 建议 | 日志内容 | 写入宿主 argv 会把 token 记进文件 | supervisor `host_args` 含 token | 接受：只记 program 与两个扩展根 |
| R5 | 建议 | 测试隔离 | `configure_logging` 改根 logger，可能污染其它用例 | 实现向 root 加 handler | 接受：测试 finally 里移除新增 handler |

## 回归

- `.venv\Scripts\python.exe -m pytest -q` → 409 passed, 10 skipped
- `.venv\Scripts\python.exe -m obox.main --version` → obox 1.0.1
- 源码态启动（offscreen）→ `%LOCALAPPDATA%\obox\logs\obox.log` 含 program_dir、两个扩展根、宿主 program、三条 `扩展 …：active`
- 安装树 `tmp/install/obox` 实测 → spawn 行 `program=<install>\obox.exe`、`--system-dir <install>\extensions`；`tmp/profile/storage` 生成 app.obox/extensions.obox/settings.obox

## 结论

- 严重：剩余 0 条（R1 已修）
- 一般：R2、R3 接受并已修
- 建议：R4、R5 接受并落实
