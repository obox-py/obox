---
status: done
---

# 安装态扩展扫描 Design Delta

## Context

HEAD=v1.0.1 已含 US-0017 的 exe 路径修复。本次用本仓库安装树实测：program_dir 等于安装目录，宿主实参同源，三个系统扩展全部激活，说明路径推导本身没坏。坏在"出问题时无证据"：主程序没有日志配置，宿主输出打到被禁用的控制台，扩展列表为空时看不出扫的是哪儿。

## Scope

- 运行期日志（ADDED）
- 扩展根缺失的界面提示（MODIFIED 安装版程序目录定位）
- 版本号

## Changes

| 模块 | 改什么 |
|---|---|
| `obox/app.py` | 新增 `configure_logging`（RotatingFileHandler，数据目录 `logs/obox.log`）；`run()` 启动即写 program_dir/data_dir；`start()` 记录主题根与两个扩展根并检查系统扩展目录；`_on_extensions_ready` 逐扩展记录 id/状态/来源 |
| `obox/extensions/supervisor.py` | 加 `LOGGER`：记录宿主 program 与两个扩展根、宿主输出、退出码、进程错误 |
| `obox/i18n.json` | 新增 `notify.extensions.missing`（四种语言） |
| `obox/__init__.py`、`pyproject.toml` | 1.0.1 → 1.0.2 |
| `tests/test_diagnostics.py` | 日志落盘、handler 幂等、提示键四语言 |

## Decisions

### D60 诊断信息落到文件，不靠控制台

- 选择：`configure_logging` 在数据目录建 `logs/obox.log`（1 MB × 3 份轮转），默认开启；控制台输出保留但不再是唯一出口
- 理由：安装包用 `--windows-console-mode=disable` 打包，`print(..., file=sys.stderr)` 在安装态没有接收方；用户能拿到的只有文件
- 代价：数据目录多一个日志目录，最多 4 MB
- 否掉的替代：只在 `OBOX_DEBUG_LOG` 存在时写（用户不会设置）；把宿主输出弹成对话框（打扰、且每次启动都会弹）

### D60-a 保持 1.0.1 覆盖发布（用户裁决）

- 选择：不改版本号，重新构建并以 v1.0.1 覆盖发布
- 理由：对外链接与下载地址都指向 1.0.1；覆盖发布比升号少一轮宣传改动
- 代价：下载过旧包的用户仍无法凭版本号分辨，只能靠 logs/obox.log 首行与安装时间判断
- 缓解：日志首行带构建时间与程序目录，Release 说明里写明「1.0.1 已重新构建」

### D60-b 扩展根缺失走启动提示

- 选择：安装态下 `program_dir/extensions` 不存在时，界面 toast 一次并写错误日志
- 理由：空扩展列表与"扩展都加载失败"在界面上不可区分；给出路径能直接指向装错目录/装错包
- 否掉的替代：只在日志里写（用户不会主动看）；每次启动弹模态框（过重）

## Baseline Diff

| 基线 | 变化 |
|---|---|
| `spec.md` | ADDED 运行期诊断日志；MODIFIED 安装版程序目录定位（补宿主同源与缺失提示） |
| `design.md` | ADDED D60 与两条子决策 |
| `docs/arch.md` | 可观测性节补日志文件位置与内容 |
| `README.md` | 排障节补日志路径与版本 1.0.2 |

## Risks / Rollback

| 风险 | 应对 |
|---|---|
| 日志泄露敏感路径 | 只记路径与状态，不记 token、管道名以外的内容；宿主参数里的 token 不写入 |
| 轮转占盘 | 1 MB × 3，超出丢弃 |
| 源码态测试被日志污染 | `configure_logging` 幂等，测试用临时目录并在 finally 里移除 handler |
