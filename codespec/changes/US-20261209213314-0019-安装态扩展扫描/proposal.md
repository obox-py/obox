---
status: done
---

# 安装态扩展扫描 · 系统扩展从安装目录加载

## 背景

安装包安装后，安装目录 `extensions\` 下自带的系统扩展（app、settings、management）没有被加载，界面上看不到它们。用户怀疑运行时没有正确定位可执行文件路径，导致 `program_dir` 指错、扫描根落空。

## 已核实的现状

| 事实 | 证据 |
|---|---|
| 本机注册表里的 obox 1.0.1 **不是本仓库打的包** | 卸载项 Publisher=`example.com`、卸载器 `Uninstall obox.exe /allusers`、位置 `C:\Program Files (x86)\obox`；本仓库 nsi 写的是 Publisher=`obox`、`uninstall.exe`、`$PROGRAMFILES64\obox` |
| 该安装目录已不存在 | `Test-Path "C:\Program Files (x86)\obox"` 为 False |
| 本机没有本仓库的安装产物 | 无 `build/`、无 `dist/` |
| `%LOCALAPPDATA%\obox` 只有存储，没有扩展 | 仅 `storage\*.obox` 与 `extensions\disabled.json` |
| `%APPDATA%\obox` 是另一个 Electron 产品的数据目录 | `config.json` 键为 `ui.themeMode`/`window.mica`，扩展用 `manifest.json`+`index.js` |
| 代码链（HEAD=v1.0.1，已含 US-0017） | `resolve()` 用 `sys.executable` 的父目录作 `program_dir`；`Supervisor` 传 `--system-dir <program_dir>\extensions`；host 先扫 `<data>\extensions`，再扫 `<program_dir>\extensions` |
| 宿主失败默认不可见 | `_drain` 把宿主输出打到已禁用的控制台；状态只经 `state_changed` 文案上报 |

## 目标

- 装完即用：安装目录 `extensions\` 下的系统扩展被扫到并激活
- 装错包 / 装错位置 / 扩展形态不对时，用户能看见具体原因，而不是"扫不到"
- 复现与验证可重复：本仓库自己打包装一次，目录、日志、扩展状态三处对得上

## 范围

**做：**

- 用本仓库 `build_installer.py` 的安装树（`obox.dist` + `themes` + `extensions\{app,settings,management}`）做一次安装态实测，记录 `program_dir`、宿主实参、扩展状态
- 安装态启动失败的可见性：宿主启动/退出/加载失败写进日志文件，并在扩展列表里体现
- 安装树里系统扩展只留 `extension.pyd` 的形态做一次加载验证
- 版本号：本次修复若影响发布物，升 `__version__`，避免新旧包同号

**不做：**

- 不改扩展清单格式与 `ExtensionContext` API
- 不改主题与组件
- 不引入新的第三方依赖

## 需求草案

1. 安装态 `program_dir` 必须等于 `obox.exe` 所在目录，系统扩展目录由此派生
2. 宿主子进程必须用同一个 `program_dir` 下的 `obox.exe` 启动
3. 宿主启动失败、退出或扩展加载失败时，宿主侧原因必须落到可读日志
4. 扩展目录不存在或为空时，界面上给出明确提示（指向应放置的目录）
5. 系统扩展只提供 `extension.pyd` 时也能激活
6. 安装树不依赖本机已有安装，能在干净目录里复现

## 关键取舍

- **先取证再改**：本机那个包与仓库无关，不据此改代码；结论必须来自本仓库自打包
- **日志优先于弹窗**：宿主失败原因写文件，界面只给状态与路径，避免每次启动都弹窗
- **版本号必须动**：用户分不清"1.0.1 旧包"与"1.0.1 修复包"是这次问题的放大器

## 与基线的冲突

- 基线「安装版程序目录定位」只写到 `program_dir` 推导，没写"宿主实参必须同源"与"失败可见"
- 基线「扩展运行」没规定扩展目录缺失时的提示

## 假设

- 本仓库 `build_installer.py` 的安装树结构与 NSIS 产物一致（本机没有 makensis，用等价目录树代替）
- Nuitka 构建可完成（后台进行中）
