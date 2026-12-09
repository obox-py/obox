---
status: done
---

# Scope

## 可改

- `obox/app.py`
- `obox/extensions/supervisor.py`
- `obox/i18n.json`
- `obox/__init__.py`、`pyproject.toml`
- `tests/test_diagnostics.py`（新增）
- `codespec/specs/spec.md`、`codespec/specs/design.md`、`docs/arch.md`、`README.md`（仅收尾合并）

## 明确不动

- `obox/runtime.py`、`obox/extensions/host.py`、`obox/extensions/loader.py`
- `installer/obox.nsi`、`scripts/build_installer.py`、`scripts/build_exe.py`
- 扩展清单格式、`ExtensionContext` API、主题与组件
- 用户数据目录结构（除新增 `logs/`）

## 越界处置

停手报告路径与理由；确需越界时先更新本文件与 `task.md` 再动手。
