---
status: done
---

# 安装态扩展扫描 增量架构分析

## 变更背景

安装包装完后系统扩展扫不到。实测安装树（本仓库 `build/install`）后确认路径推导与扫描链路正常，缺的是"失败可见"：主程序无日志配置，宿主输出落在被禁用的控制台。

## 待修改模块

| 模块 | 改动 | 影响面 |
|---|---|---|
| `obox/app.py` | `configure_logging`、启动路径记录、扩展根检查、扩展状态记录 | 启动流程与日志 |
| `obox/extensions/supervisor.py` | 宿主启动/输出/退出/进程错误进日志 | 进程管理 |
| `obox/i18n.json` | `notify.extensions.missing` 四语言 | 提示文案 |
| `obox/__init__.py`、`pyproject.toml` | 版本 1.0.2 | 产物版本 |
| `tests/test_diagnostics.py` | 日志与提示键测试 | 测试 |

## 直接关联模块

| 模块 | 是否动 | 理由 |
|---|---|---|
| `obox/runtime.py` | 否 | program_dir 推导已正确，实测 program_dir=安装目录 |
| `obox/extensions/host.py` | 否 | 扫描与激活逻辑正常，安装树三扩展全 active |
| `obox/extensions/loader.py` | 否 | 扫描根与 manifest 校验正常 |
| `installer/obox.nsi`、`scripts/build_installer.py` | 否 | 安装树含 themes 与 extensions，结构与预期一致 |

## 接口与依赖变化

- 无新依赖；新增 `<data>/logs/obox.log`
- `run()` 在构造 `OboxApp` 前多一步日志初始化，失败不影响启动
- 版本号 1.0.1 → 1.0.2

## 时序图（必需）

```mermaid
sequenceDiagram
    participant Main as run()
    participant RT as runtime.resolve
    participant Log as obox.log
    participant Sup as Supervisor
    participant Host as obox --extension-host
    Main->>RT: resolve()
    RT-->>Main: program_dir, data_dir
    Main->>Log: configure_logging(data_dir)
    Main->>Log: 写 program_dir/data_dir
    Main->>Sup: start()
    Sup->>Log: 宿主 program 与扩展根
    Sup->>Host: --system-dir <program_dir>/extensions
    Host-->>Sup: status 帧（扩展列表）
    Sup-->>Main: extensions_ready
    Main->>Log: 每个扩展 id/状态/来源
```

## UML 图（必需）

```mermaid
classDiagram
    class RuntimePaths {
        +program_dir
        +data_dir
        +system_extensions
    }
    class Diagnostics {
        +configure_logging(data_dir)
        -obox.log
    }
    class Supervisor {
        +_spawn()
        +_drain()
        +_on_finished()
    }
    class OboxApp {
        +_check_extension_roots()
        +_on_extensions_ready()
    }
    RuntimePaths --> OboxApp
    Diagnostics --> OboxApp
    Diagnostics --> Supervisor
    OboxApp --> Supervisor
```

## 对整体架构的影响

不改模块边界。新增一个只写不读的诊断出口，把原本丢失在控制台的宿主信息落到文件。

## 风险与回滚

| 风险 | 应对 |
|---|---|
| 日志写入失败影响启动 | `mkdir`/handler 异常不阻断启动 |
| 路径信息被外泄 | 只记路径与状态，不记 token |
| 版本号变动导致包名变化 | 发布脚本按 `__version__` 生成产物名，属预期 |
