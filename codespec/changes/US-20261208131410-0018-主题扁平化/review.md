---
status: done
---

# Review

## 评审包

| 项目 | 内容 |
|---|---|
| 变更范围 | 两套主题常量与 QSS、组件绘制（alert/switch/card/checkbox/radio/navitem/chart/tag/modal）、窗口 DWM 行为、调色板删键、主题技能文档 |
| 规格依据 | `delta-spec.md` 的 2 条 ADDED、6 条 MODIFIED |
| 验证证据 | `pytest -q` 402 passed / 10 skipped；`ruff check --select F,E9` 通过；`tmp/pics/flat_{light,dark}.png` 与托盘菜单截图 |

## 意见清单

| ID | 档位 | 位置 | 问题 | 证据 | 结论 |
|---|---|---|---|---|---|
| R1 | 严重 | `obox/ui/components/alert.py` | 去掉文字投影后，dark 下提醒条是硬编码浅色底 + 浅色正文，文字基本看不见 | `tmp/pics/flat_dark.png` 改前截图 | 接受：底色改语义色 14% 透明铺底、正文取 `TEXT`，同步改 `test_alert.py` |
| R2 | 一般 | `spec.md` 提醒条组件 | 基线写「浅色底 + 白色文字」，与实现、与本次行为都不符 | `alert.py`、改后截图 | 接受：并入 MODIFIED，收尾合并替换该节 |
| R3 | 一般 | `obox/ui/app_window.py` | 任务只列了 `main_window.py`，扩展应用窗口还有一份 DWM 延展，会留着系统投影 | grep `DwmExtendFrameIntoClientArea` 两处 | 接受：两处一起收 |
| R4 | 建议 | `obox/ui/main_window.py` | 侧栏按钮悬停底色 `rgba(0,0,0,0.05)` 在 dark 下几乎不可见 | 代码，dark 截图 | 部分接受：属配色问题，不在本次范围，记入遗留 |
| R5 | 建议 | `scripts/verify_ui.py` | 脚本依赖未入库的 demo 扩展，本仓库跑到一半中断，无法作为本次回归证据 | 运行输出 `ComponentNotFound: demo.chenzhi/demo-status` | 接受处理方式：改用 `tmp/flat_shot.py` 出两套截图；`verify_ui` 完整回归记入遗留 |
| R6 | 建议 | `theme/{light,dark}/theme.py` | 删 `INPUT_BORDER` 后，第三方套件若仍带该键 | `palette.set_active` 只收 `DEFAULTS` 的键 | 接受风险，无需改动 |
| R7 | 严重 | `theme/{light,dark}/theme.py` | 主色与语义色饱和度过高（84% / 83%），扁平化后界面反而更生硬，用户直接反馈「色彩需要柔和」 | 用户反馈 + 改前截图 | 接受：四个语义色降到 ≤63% 饱和，白字对比度 light ≥4.5、dark ≥3.0，补「柔和配色」需求与测试 |

## 回归

- `.venv\Scripts\python.exe -m pytest -q` → 402 passed, 10 skipped
- `.venv\Scripts\python.exe -m ruff check obox theme tests scripts extensions --select F,E9` → All checks passed
- `.venv\Scripts\python.exe scripts/build_theme.py` → light、dark 两个 pyd 产出
- `.venv\Scripts\python.exe tmp\flat_shot.py` → `tmp/pics/flat_{light,dark}.png`、`flat_{light,dark}_tray.png`（速览场景顶部留 84px 给提醒条浮层）
- `.venv\Scripts\python.exe tmp\real_shot.py {light,dark}` → `tmp/pics/real_{light,dark}_{home,settings}.png`，真实主窗口外壳无重叠
- 截图复核：提醒条无投影、托盘菜单直角、开关为直角轨道 + 方形滑块、卡片描边 1px、主色与危险色明显更柔

## 结论

- 严重：剩余 0 条（R1、R7 已修）
- 一般：R2、R3 接受并已修
- 建议：R4 记入遗留，R5 处理方式已接受，R6 无需改动
