# 在 Codex 中使用

把下面这段话连同数据或方法描述一起交给 Codex。若已经在图库选好了参考图，直接使用「复制给 Codex」生成的文字即可。

```text
请从 https://github.com/Hhw03/NetworkFigureAtlas 安装并使用 network-figure-atlas。
根据我的研究问题和数据选取论文插图作参考，画出可编辑的 SVG 和 PDF，保留 Python 源码。
```

也可以先把仓库下载到本机，在仓库根目录运行 `python install.py --project /path/to/project`。把路径换成作图项目的实际目录，再在该项目中使用。

## 在本地重画

下载完整仓库后，在根目录运行。需要 Python 3.10 或以上版本。每次作图使用一个新目录。

```bash
python -m pip install -r skills/network-figure-atlas/scripts/requirements.txt
python skills/network-figure-atlas/scripts/atlas.py compose --example links --venue KDD --out outputs/links
python skills/network-figure-atlas/scripts/atlas.py compose "在相同预算下比较成功率" --csv examples/paired_budget.csv --x work --y success --group algorithm --facet corpus --baseline Base --at 20 --out outputs/budget
```

先打开 `outputs/links/compare.html` 看三版。修改方法时，可以从[双分支模型](../examples/framework/model/framework.json)或[消融设计](../examples/framework/control/framework.json)另存一份 JSON，改好后用 `--spec method.json` 替换 `--example links`。只想检查输入和作图思路时，把 `compose` 换成 `plan`。

| 想做什么 | 在输出目录中看哪里 |
| --- | --- |
| 核对样本、比较基线和缺测 | `plan.md` 和 `plan.json` |
| 看同一份输入的不同排法 | `compare.html`，选好可以导出偏好，下次作图加 `--preferences FigureAtlas_Preferences.json` |
| 改图或重画 | 例如 `B/figure.svg`，在输出目录中运行 `python replay.py B` |
| 检查印刷效果 | `B/proof.png` 和 `B/proof.json`，按栏宽看彩色与灰度版。带标记的框架图还会核对 SVG 边色、线宽和不透明度 |

三版比较支持框架图、曲线、配对数据、矩阵和理论对照。其他任务可以用 `auto` 匹配原有的 100 个模板，也可以用 `render` 指定模板。[构图与字段说明](../skills/network-figure-atlas/references/compose.md)列出了各类输入的要求。九种期刊和会议的预设用于试排，投稿前仍须核对出版方的要求。

## 检查环境和取图

```bash
python install.py --project .
python skills/network-figure-atlas/scripts/atlas.py doctor
python skills/network-figure-atlas/scripts/atlas.py style TKDE
python skills/network-figure-atlas/scripts/atlas.py palette --tag 折线图
python skills/network-figure-atlas/scripts/atlas.py search --id NC007 KDD012 TKDE010 --fetch --out outputs/refs
python tools/test_composition.py
```

安装脚本把绘图工具复制到本项目的 `.agents/skills`，遇到同名目录会保留已有安装。去掉 `--fetch` 可以离线查题录。联网取图后，在 `review.html` 中读图，在 `matches.json` 中核对取图结果。`references.bib` 按 DOI 合并。
