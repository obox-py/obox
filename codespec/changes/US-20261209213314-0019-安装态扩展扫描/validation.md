---
status: done
---

# Validation

## 问题清单

| ID | 档位 | 位置 | 问题 | 证据 | 处理 |
|---|---|---|---|---|---|
| V1 | 严重 | 本机安装 | 用户装完扫不到系统扩展 | 安装实测 program_dir 正确、三扩展 active；用户那台注册表里 Publisher=example.com、卸载器 `Uninstall obox.exe /allusers`、`Program Files (x86)\obox`，与本仓库 nsi 不一致 | 结论：装的是别的包；本变更补"可自查"与"版本可辨" |
| V2 | 一般 | `obox/app.py` | 主程序没有任何日志配置，宿主输出 `print` 到已禁用的控制台 | 全仓 grep 无 `basicConfig`/`FileHandler` | 已改：`configure_logging` 落 `logs/obox.log` |
| V3 | 一般 | 扩展根缺失 | 安装态 `program_dir/extensions` 不存在时界面只显示空列表 | 代码路径 `_check_extension_roots` 原先不存在 | 已改：toast + 错误日志 |
| V4 | 一般 | 版本号 | 修复后仍叫 1.0.1，新旧包无法区分 | `__version__` 与 tag 都在 1.0.1 | 用户裁决：保持 1.0.1 覆盖发布，Release 说明标注重新构建 |
| V5 | 建议 | 基线「安装版程序目录定位」 | 只写 program_dir 推导，未写宿主实参与失败可见 | spec.md 该节 | 已改：收尾合并补两句 |
| V6 | 建议 | NSIS | 本机没有 makensis，无法打真包 | `Test-Path` 两处均为 False | 用等价目录树实测；真包构建留待有 NSIS 的环境 |

## 遗留

- 本机没有 NSIS，`dist/obox-1.0.1-*-setup.exe` 未产出；改由 CI 在 tag 上打真包
- 本机注册表残留的第三方 obox 卸载项未清理，建议用户在控制面板卸载那个包后再装 1.0.2
