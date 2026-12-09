---
status: done
---

# Tasks

## 任务清单

| ID | 任务 | 方式 | 涉及文件 | 对应需求 | 依赖 | 完成判据 | 状态 |
|---|---|---|---|---|---|---|---|
| T1 | 运行期日志 | 主 Agent | `obox/app.py` | 运行期诊断日志 | - | 数据目录生成 logs/obox.log，含 program_dir | 完成 |
| T2 | 宿主日志 | 主 Agent | `obox/extensions/supervisor.py` | 运行期诊断日志 | T1 | spawn/输出/退出/错误四类信息入日志 | 完成 |
| T3 | 扩展根缺失提示 | 主 Agent | `obox/app.py`、`obox/i18n.json` | 安装版程序目录定位 | T1 | 安装态缺目录时 toast + 错误日志 | 完成 |
| T4 | 版本号 | 主 Agent | `obox/__init__.py`、`pyproject.toml` | - | - | 保持 1.0.1 | 完成 |
| T5 | 测试 | 主 Agent | `tests/test_diagnostics.py` | 运行期诊断日志 | T1、T3 | 3 个用例通过 | 完成 |
| T6 | 安装树实测 | 主 Agent | `tmp/install/obox`、`tmp/probe.log` | 安装版程序目录定位 | T1 | spawn 行 program_dir=安装目录；三扩展 storage 生成 | 完成 |

## 任务详情

### T1 运行期日志
- 步骤：`configure_logging(data_dir)` 用 RotatingFileHandler(1MB×3) 写 `<data>/logs/obox.log`；`run()` 在 resolve 后调用并记录 program_dir/data_dir；`start()` 记录主题根与两个扩展根
- 验收：源码态启动一次，日志首行含 `obox 1.0.2 启动：program_dir=… data_dir=…`

### T2 宿主日志
- 步骤：supervisor 加 LOGGER，记录宿主 program 与两个扩展根、`[host]` 输出、退出码、进程错误（不记 token）
- 验收：日志出现 `宿主启动：program=… 系统扩展=… 用户扩展=…`

### T3 扩展根缺失提示
- 步骤：`_check_extension_roots`，安装态下 `program_dir/extensions` 不存在时 `notify_warning` + `LOGGER.error`；i18n 四语言加 `notify.extensions.missing`
- 验收：测试断言四语言齐全；源码态不触发（非安装态）

### T4 版本号
- 步骤：先升 1.0.2，按用户裁决改回 1.0.1 并覆盖发布
- 验收：`python -m obox.main --version` 输出 1.0.1

### T5 测试
- 步骤：日志落盘、handler 幂等、提示键四语言三个用例
- 验收：`pytest -q tests/test_diagnostics.py` 3 passed

### T6 安装树实测
- 步骤：`build_exe` → 组 `tmp/install/obox`（obox.dist + themes + extensions）→ 以 `OBOX_DEBUG_LOG`/`OBOX_DATA_DIR` 跑 `obox.exe --exit-after 10`，读日志与 storage
- 验收：spawn 行 `program=<install>\obox.exe`、`--system-dir <install>\extensions`；`storage/` 出现 app/extensions/settings 三个 `.obox`

## 测试策略

单测覆盖日志与提示键；安装态用等价目录树实测，不依赖 NSIS 与本机安装。

## 自检

- [x] 需求有任务覆盖
- [x] 验收可执行
- [x] 依赖无环
