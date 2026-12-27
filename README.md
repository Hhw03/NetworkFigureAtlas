# Network Figure Atlas

[试画框架图](https://hhw03.github.io/NetworkFigureAtlas/#studio)　·　[打开自己的 CSV](https://hhw03.github.io/NetworkFigureAtlas/#studio-data)　·　[按论文选图](https://hhw03.github.io/NetworkFigureAtlas/)　·　[Python 模板](https://hhw03.github.io/NetworkFigureAtlas/#templates)　·　[在 Codex 中使用](skills/network-figure-atlas/SKILL.md)

把论文中的一段方法或一份实验表交给 Codex，说清楚希望读者从图中看出什么。可以直接出图，也可以先用同一份材料试画三版。每版都能改，画图的 Python 程序和输入一起保留。

## 一张框架图要讲清楚哪一步？

九位作者，过去有过 15 对合作关系。现在想知道，余下的 21 对中，谁最可能在下一期开始合作？

[![从已有合作网络中取出 A 与 B 的共同合作者，逐一算分，给未合作过的节点对排序，最后用下一期新增边验证](examples/framework/links/A.svg)](https://hhw03.github.io/NetworkFigureAtlas/#studio)

A 和 B 有三位共同合作者 C、D、E。D 只同两个人合作过，E 却同四个人合作过。按照资源分配指标，D 对这次预测的贡献是 E 的两倍。把三个人的贡献加起来，A 和 B 得到 1/3 + 1/2 + 1/4 ≈ 1.08，在 21 对中排第一。这个数用来排序，不能当作概率。

图 c 把 21 对候选按得分排好，再用方块标出下一期确实合作了的四对。虚线左边是前五名，命中了三对。漏掉的 D 和 I 只得了 0.2，与另外九对同分。图上同分时按字母排序，先后次序没有预测意义。这张合成网络只用来解释方法。

[换一种排法](https://hhw03.github.io/NetworkFigureAtlas/#studio)　·　[可编辑 SVG](examples/framework/links/A.svg)　·　[矢量 PDF](examples/framework/links/A.pdf)　·　[输入与留出边](examples/framework/links/framework.json)　·　[参考论文、图号和许可](examples/framework/)

### 把圆点缩小一点，字还放得下吗？

上图的黑边原来是 0.68 pt，节点直径是 13.71 pt。我们从 73 篇论文的 200 张图中逐张检查可测的部分。能用来量小型示意网络的只有 16 篇、19 张。把边宽、明度、节点大小和间距放在一起考虑，这张图的边改为 0.84 pt，带字节点改为 10.67 pt。数字用 Times New Roman，英文用 Arial。这样的取舍是否合适，最好把同一张图放在一起看。

[切换原版、只换字体和实测校准版](https://hhw03.github.io/NetworkFigureAtlas/calibration.html)　·　[测量过程与局限](skills/network-figure-atlas/references/calibration.md)　·　[复用提示词](skills/network-figure-atlas/references/calibration-prompt.md)

**换成自己的方法**　把方法段落和下面这句话一起发给 Codex 就可以了。

> 请用 https://github.com/Hhw03/NetworkFigureAtlas 里的 network-figure-atlas，给我附上的方法画一张论文框架图。选一个样本，沿着它从输入走到输出。分支在哪一步合并，哪些数据只用来验证，都请画清楚。给我能修改的 SVG、PDF、Python 源码和图注，列出实际看过的参考图。没有提供的实验结果请留空。

如果方法中有两条分支，可以看[网络结构和节点属性如何合并](https://hhw03.github.io/NetworkFigureAtlas/#studio-model)。如果想解释一个模块有没有用，可以看[怎样安排配对消融](https://hhw03.github.io/NetworkFigureAtlas/#studio-control)。每个例子都可以下载当前版的 Python 文件，改完输入，直接运行就能重画。要印黑白版，在脚本读入 `spec` 后加一行 `spec["accent"] = "#000000"` 即可。

## 预算相同时，哪种方法成功率更高？

[打开「我的 CSV」](https://hhw03.github.io/NetworkFigureAtlas/#studio-data)，点「试用示例数据」。把预算固定在 20，在 red 和 blue 两个数据集之间切换。

[![同一预算下的成功率与相对基线的差值。右图在预算 20 处只有基线的一次测量，下方没有对应的差值。](examples/paired_budget.svg)](https://hhw03.github.io/NetworkFigureAtlas/#studio-data)

在 red 上，Local 的成功率是 67%，Base 是 61%，相差 6 个百分点。换到 blue，Base 有记录，Local 在预算 20 下没测。即使把相邻点连起来，也不能把线上的读数当作这次实验的结果。

因此，下排只画两种方法都测过的位置。blue 上只有预算 40 能直接比较，此时 Local 反而低了 2 个百分点。这个例子用 [14 行合成数据](examples/paired_budget.csv)，可以逐行核对。[构图程序](skills/network-figure-atlas/scripts/composition.py)会列出共同观测、缺失的目标值，以及差值变号的区间。

**换成自己的数据**　选择本地表格，指定横轴、纵轴和分组。不同数据集可以分开看。选好基线，输入想核对的横坐标，即可查看实测值和差值。网页预览支持带列名的 UTF-8 CSV，最多 5,000 行、2 MB。较大的数据可以交给本地程序处理。

## 把喜欢的画法带到下一张图

在[三版试画](https://hhw03.github.io/NetworkFigureAtlas/#studio)中点小图切换布局。选好后点「用这版复制」，把提示词和材料一起交给 Codex。也可以先去[论文图库](https://hhw03.github.io/NetworkFigureAtlas/)点爱心，写下喜欢的细节，再选[期刊画法](https://hhw03.github.io/NetworkFigureAtlas/#styles)和[配色](https://hhw03.github.io/NetworkFigureAtlas/#colours)。

- 同一份输入只记一次选择。改选会覆盖原选择，点「选择记录」可撤销。框架图和曲线分别记录，下一次同类图优先采用这篇论文里选得最多的布局，票数相同时看最近一次。
- 写另一篇文章时，点「新论文」。收藏按原论文归类，能查到图号和 DOI。复制提示词或一键取消收藏前的选择可以从[收藏记录](https://hhw03.github.io/NetworkFigureAtlas/#history)恢复。
- 本地 CSV 在浏览器中读取。复制时可以带上列名、基线名、指定的横坐标和布局，数据文件需另附。偏好保存在当前浏览器，换设备时在「偏好」里导出、导入 JSON。

## 在本地重画

下载完整仓库后，在根目录运行。需要 Python 3.10 或以上版本。每次作图使用一个新目录。

```bash
python -m pip install -r skills/network-figure-atlas/scripts/requirements.txt
python skills/network-figure-atlas/scripts/atlas.py compose --example links --venue KDD --out outputs/links
python skills/network-figure-atlas/scripts/atlas.py compose "在相同预算下比较成功率" --csv examples/paired_budget.csv --x work --y success --group algorithm --facet corpus --baseline Base --at 20 --out outputs/budget
```

先打开 `outputs/links/compare.html` 看三版。修改方法时，可以从[双分支模型](examples/framework/model/framework.json)或[消融设计](examples/framework/control/framework.json)另存一份 JSON，改好后用 `--spec method.json` 替换 `--example links`。只想检查输入和作图思路时，把 `compose` 换成 `plan`。

| 想做什么 | 在输出目录中看哪里 |
| --- | --- |
| 核对样本、比较基线和缺测 | `plan.md` 和 `plan.json` |
| 看同一份输入的不同排法 | `compare.html`，选好可以导出偏好，下次作图加 `--preferences FigureAtlas_Preferences.json` |
| 改图或重画 | 例如 `B/figure.svg`，在输出目录中运行 `python replay.py B` |
| 检查印刷效果 | `B/proof.png` 和 `B/proof.json`，按栏宽看彩色与灰度版。带标记的框架图还会核对 SVG 边色、线宽和不透明度 |

三版比较支持框架图、曲线、配对数据、矩阵和理论对照。其他任务可以用 `auto` 匹配原有的 100 个模板，也可以用 `render` 指定模板。[构图与字段说明](skills/network-figure-atlas/references/compose.md)列出了各类输入的要求。九种期刊和会议的预设用于试排，投稿前仍须核对出版方的要求。

<details>
<summary>安装到项目、查找原图、检查运行环境</summary>

```bash
python install.py --project .
python skills/network-figure-atlas/scripts/atlas.py doctor
python skills/network-figure-atlas/scripts/atlas.py style TKDE
python skills/network-figure-atlas/scripts/atlas.py palette --tag 折线图
python skills/network-figure-atlas/scripts/atlas.py search --id NC007 KDD012 TKDE010 --fetch --out outputs/refs
python tools/test_composition.py
```

安装脚本把绘图工具复制到本项目的 `.agents/skills`，遇到同名目录会保留已有安装。去掉 `--fetch` 可以离线查题录。联网取图后，在 `review.html` 中读图，在 `matches.json` 中核对取图结果。`references.bib` 按 DOI 合并。

</details>

## 论文图库

目前收录 1,322 篇论文的 5,461 条图源，其中 1,307 篇的 [5,377 张图可以直接预览](https://hhw03.github.io/NetworkFigureAtlas/)。我们先按论文汇总图幅和用色，尽量减少单篇文章图数过多带来的影响。另从 16 种来源选了 42 个例子，写成[读图笔记](skills/network-figure-atlas/references/reading.json)。

按来源浏览　[Nature Communications](https://hhw03.github.io/NetworkFigureAtlas/#venue=Nature%20Communications)　[Communications Physics](https://hhw03.github.io/NetworkFigureAtlas/#venue=Communications%20Physics)　[PRL](https://hhw03.github.io/NetworkFigureAtlas/#venue=PRL)　[PRE](https://hhw03.github.io/NetworkFigureAtlas/#venue=PRE)　[PNAS](https://hhw03.github.io/NetworkFigureAtlas/#venue=PNAS)　[IEEE TKDE](https://hhw03.github.io/NetworkFigureAtlas/#venue=TKDE)　[IEEE TPAMI](https://hhw03.github.io/NetworkFigureAtlas/#venue=TPAMI)　[KDD](https://hhw03.github.io/NetworkFigureAtlas/#venue=KDD)　[PVLDB](https://hhw03.github.io/NetworkFigureAtlas/#venue=VLDB)

[统计方法与读图建议](skills/network-figure-atlas/references/figure-design.md)　·　[七种用途的配色](skills/network-figure-atlas/references/palettes.json)　·　[来源与许可](skills/network-figure-atlas/references/provenance.md)

## 图源和致谢

网页从原站加载图片，加载失败时会跳过该图。67 条仅能定位到 PDF 的记录，以及 17 条以文字为主或内容重复的记录，仍可由原收藏和索引查到。仓库保存图号、版本、论文出处和许可信息，第三方图稿留在原站。引用统计采用 2026 年 12 月 26 日的 Crossref 论文被引快照，无法据此推断一张图被使用了多少次。需要转载或改编时，请逐图核实原文署名及授权。

维护图库时，可运行 `python tools/check_gallery.py` 检查图号、出处、去重和各来源的可预览数量。加 `--online` 会从原站读取所有展示图，核对文件并解码，耗时和流量较大。更新索引后用 `--write` 重算[统计清单](skills/network-figure-atlas/references/catalog.json)和网页的期刊数据。

100 个 Python 模板和 500 组合成示例单独列出，未计入论文图库。选图功能参考 [AgentFigureGallery](https://github.com/Dsadd4/AgentFigureGallery)，绘图和输出检查参考 [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/scientific-visualization) 与 [Nature 的作图说明](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)，网页设计参考 [Gemini 的界面分析](https://getdesign.md/gemini/design-md)。运行 `python tools/build_pack.py --out outputs/pack --limit 5` 可将前五个模板导出为兼容 AgentFigureGallery 的示例包，去掉 `--limit 5` 则导出全部模板。
