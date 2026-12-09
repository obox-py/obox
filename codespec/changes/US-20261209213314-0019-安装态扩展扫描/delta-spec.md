---
status: done
---

# 安装态扩展扫描 Spec Delta

## Purpose

安装包装完后系统扩展扫不到时，用户与开发者都要能拿到"扫的是哪个目录、为什么没加载"的证据；程序目录与宿主实参必须同源。

## ADDED Requirements

### Requirement: 运行期诊断日志

obox SHALL 把运行期关键事实写进数据目录的 `logs/obox.log`：每次启动一行程序目录与数据目录、主题根与两个扩展根、宿主进程启动参数、每个扩展的 id、状态与来源；宿主退出或启动失败 SHALL 记录退出码与原因。日志 SHALL 默认开启，单文件上限 1 MB、保留 3 份，不依赖环境变量。

#### Scenario: 装完即可自查
- **WHEN** 安装态启动 obox 后打开 `%LOCALAPPDATA%\obox\logs\obox.log`
- **THEN** 能看到 program_dir、系统扩展根、用户扩展根，以及每个扩展是 active 还是 failed

#### Scenario: 宿主起不来
- **WHEN** 宿主进程启动失败或启动后退出
- **THEN** 日志记录进程错误或退出码，而不是只有界面上的一句状态

## MODIFIED Requirements

### Requirement: 安装版程序目录定位

安装态 obox SHALL 以可执行文件所在目录作为 program_dir；源码态 SHALL 使用仓库根；OBOX_PROGRAM_DIR 仍优先。系统扩展、主题、宿主 `--system-dir` 与宿主可执行文件 SHALL 都从同一个 program_dir 派生。安装态 program_dir 下的 `extensions` 不存在时，SHALL 在界面上提示该路径并记录错误日志。

#### Scenario: 安装版找系统扩展
- **WHEN** obox.exe 位于安装目录且同级有 extensions/app、extensions/management、extensions/settings
- **THEN** 启动后宿主扫描到这三个系统扩展并激活

#### Scenario: 伪造 exe 路径
- **WHEN** 测试中把 sys.executable 指向临时目录的 obox.exe
- **THEN** resolve().program_dir 等于该临时目录

#### Scenario: 系统扩展目录缺失
- **WHEN** 安装态启动而 program_dir 下没有 extensions 目录
- **THEN** 界面提示该路径，日志记下同一条错误

## Impact

- `obox/app.py`：日志配置、启动时记录路径与扩展状态、扩展根缺失提示
- `obox/extensions/supervisor.py`：宿主启动、输出、退出与进程错误进日志
- `obox/i18n.json`：新增四语言提示键 `notify.extensions.missing`
- `obox/__init__.py`、`pyproject.toml`：版本升到 1.0.2，新旧包可区分
