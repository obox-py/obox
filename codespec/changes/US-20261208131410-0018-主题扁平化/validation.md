---
status: done
---

# Validation

## 问题清单

| ID | 档位 | 位置 | 问题 | 证据 | 处理 |
|---|---|---|---|---|---|
| V1 | 严重 | spec.md `视觉统一` | 写着圆角 10-12、卡片浮层 16-20、控件高 38，与现状 `RADIUS_*=2`、`CONTROL_HEIGHT=32` 矛盾，按基线开发会做出两套形态 | `theme/*/theme.py` 与 `tests/test_palette.py` 断言 2/32 | 已改：MODIFIED 为「取套件常量，当前 2px」与「高度取 CONTROL_HEIGHT」 |
| V2 | 一般 | spec.md `卡片描边` | 写「选中与悬停时用主色描边」，与本次「悬停走底色」冲突 | `obox/ui/components/card.py` 现状是悬停改描边 | 已改：悬停底色、选中底色加描边 |
| V3 | 一般 | spec.md `自绘标题栏` | 写「Windows 上启用系统阴影与圆角」，与去投影、直角冲突 | `obox/ui/main_window.py` 现调 `DwmExtendFrameIntoClientArea` | 已改：直角且不申请投影 |
| V4 | 一般 | spec.md `主题视觉规范` | 只约束配色与圆角数值，没有「不得有投影」「描边只取 LINE」这类形态约束，扁平化无处落地 | `alert.py` 有文字投影、QSS 用 `INPUT_BORDER` | 已改：补扁平条款，并 ADDED `扁平化形态`、`描边单一来源` |
| V5 | 建议 | `theme-constants.md` | 技能文档写着托盘菜单圆角 10，改后会失真 | 技能文档第 25 行 | 已列入 T6 同步 |
| V6 | 建议 | 第三方套件 | 外部套件若仍提供 `INPUT_BORDER`，宿主删键后会怎样 | `palette.set_active` 只接受 `DEFAULTS` 的键 | 无需处理：多给的键被忽略，不缺键即可运行 |
| V7 | 建议 | 界面观感 | 托盘菜单圆角从 10 收到 2 可能偏硬 | 截图 `tmp/pics/flat_light_tray.png` | 已复核：可接受，不再回头 |
| V8 | 严重 | `alert.py` | 去掉文字投影后，dark 下提醒条用硬编码浅色底 + 浅色正文，文字不可读 | 截图 `tmp/pics/flat_dark.png` 改前几乎无字 | 已改：底色改语义色 14% 透明铺底、文字取 `TEXT`；MODIFIED 提醒条组件 |
| V9 | 一般 | 基线与实测 | 基线「提醒条组件」写「浅色底 + 白色文字」，实现与本次行为都不是这样 | `alert.py` 现状、截图 | 已改：收尾合并时替换该节 |
| V10 | 建议 | `app_window.py` | 扩展应用窗口另有一份 DWM 延展，任务只列了 `main_window.py` | grep `DwmExtendFrame` 两处 | 已改：两处一起收 |
| V11 | 严重 | `theme/{light,dark}/theme.py` | 主色与语义色饱和度过高（#2f6bee 84%、#d93026 83%），界面观感生硬，与基线「低饱和」的初衷不符 | 用户反馈「色彩需要柔和」；`tmp/pics` 改前截图 | 已改：四个语义色降到饱和度 ≤63%，白字对比度 light 4.63/4.72、dark 3.08/4.03；ADDED 柔和配色并加测试 |

## 遗留

- 侧栏图标按钮的悬停底色是 `rgba(0,0,0,0.05)`，dark 下几乎不可见；属于配色问题，不在本次扁平化范围
- `scripts/verify_ui.py` 依赖未入库的 demo 扩展，本仓库跑不到底；本次改用 `tmp/flat_shot.py` 出两套截图，`verify_ui` 的完整回归留待有 demo 扩展的环境
