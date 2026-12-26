# Network Figure Atlas

[打开图库](https://hhw03.github.io/NetworkFigureAtlas/)　·　[期刊画法](https://hhw03.github.io/NetworkFigureAtlas/#styles)　·　[配色](https://hhw03.github.io/NetworkFigureAtlas/#colours)　·　[Python 模板](https://hhw03.github.io/NetworkFigureAtlas/#templates)　·　[在 Codex 中使用](skills/network-figure-atlas/SKILL.md)

在一个空间网络中，一条信息从 S 传到 T 只需要 7 步。如果每个人都把信息传给自己认识的人中离 T 最近的那一个，为什么反倒走了 8 步？

![同一空间网络上的两条路径，以及分叉处的八个邻居到目标的距离和最少跳数](examples/navigation/routes.svg)

左图中，两条路径的前三步完全相同。到了节点 29，贪心导航选择了节点 44，而图中的最短路经过节点 3。

我们把节点 29 的 8 个邻居都画在右图中。节点 44 离 T 最近，从它出发却至少还要走 4 步。节点 3 稍远，走 3 步就够了。也就是说，信息从节点 29 传到节点 44，虽然在空间上接近了目标，在网络上却仍然离目标有 4 步之遥。

如果只画左图，我们可以知道信息在哪里绕了路。为了进一步了解为什么会绕路，右图把传递者当时知道的空间距离和他并不知道的网络距离放到了一起。

这是一个[可以重算的合成例子](examples/navigation/)。至于贪心导航在这张网络上平均多走多少步，还需考察其他起点和终点。

## 换一个问题，图也要跟着变

比较近邻检索算法时，我们常把召回率和每秒查询数画在一起。下面这组模拟数据中，四种方法谁最快并不难判断。稍难回答的是，随着召回率提高，原来较慢的方法 C 在什么时候超过了 B？

![两组模拟数据上的吞吐量曲线及各方法相对于 B 的吞吐量差异](examples/recall/recall.svg)

下排画出了各方法相对于 B 的吞吐量变化。代表 C 的三角形第一次出现在零线上方，左图是在召回率为 99.5% 时，右图则要到 99.8%。这只是[给定的十个测量点](examples/recall/)中首次观察到的反超。两条曲线究竟在哪里相交，凭这组数据还不能确定。

我们整理这份图库，起初就是想知道，别人遇到相似的问题时，选了哪几个量，怎样把它们放在一起，又舍去了哪些细节。

## 用自己的数据画图

可以直接把数据交给 Codex，告诉它你想比较什么。例如，附上一个含有各方法召回率和查询吞吐量的表格，再发给它这样一段话。

> 请使用 https://github.com/Hhw03/NetworkFigureAtlas 中的 network-figure-atlas，读取我上传的数据。我想知道，召回率超过 99% 后，几种方法的相对表现是否发生了变化。请查找并查看相近的论文图，保留各数据集的差异。给我可编辑的 SVG、PDF、能重画这张图的 Python 代码、图注和参考图出处。

有喜欢的画法，也可以先到[图库](https://hhw03.github.io/NetworkFigureAtlas/)点一下爱心。打开图卡，可以记下喜欢的地方。选好期刊和配色，再点「复制给 Codex」。粘贴时附上数据就可以了。

写下一篇文章时，点「新论文」给它取个名字。「我的收藏」按原论文归类，同一篇文章的几张图会排在一起，可以查到图号和 DOI。复制提示词或一键取消收藏时，网站都会留下一份[收藏记录](https://hhw03.github.io/NetworkFigureAtlas/#history)。恢复记录会另建收藏夹，已有的选择会保留。

收藏只保存在当前浏览器。换设备或换网址时，在「我的收藏」中导出当前论文的 JSON，在新页面导入即可。作图数据直接交给 Codex，无需上传到图库。

## 从论文中能学到什么

[Communications Physics 的几个例子](https://arxiv.org/pdf/2603.22089v2#page=4)中，有的作者保留完整的参数范围，再放大临界区。读者既能看出不同规模网络在局部的差异，也能判断这个局部占整个参数范围的多大一段。[IEEE TKDE 的一个例子](https://arxiv.org/pdf/2106.09876v2#page=11)则把不同数据集并排放置。同一方法在各个数据集上是否都占优，可以逐一比较。

配色也取决于所问的问题。第一张图中，我们只关心两条路在哪里分开，大部分边用浅灰色就够了。第二张图要反复辨认同一算法，因此各面板都沿用相同的颜色和点形。把图印成黑白，仍能循着方块和三角形找到 B 和 C。

目前可以直接浏览 [5,377 张图](https://hhw03.github.io/NetworkFigureAtlas/)，来自 1,307 篇论文。[这次新选的 261 张](https://hhw03.github.io/NetworkFigureAtlas/#recent)中，有几组图回答了前面提到的问题。比如在 [PVLDB 的这个例子](https://hhw03.github.io/NetworkFigureAtlas/#VLDB042)中，两种搜索从同一个点出发，走过的路径和最后找到的点有什么不同？再看[同一召回率下的吞吐量](https://hhw03.github.io/NetworkFigureAtlas/#VLDB041)，就能从一次搜索转到许多次查询的统计结果。

按来源浏览　[Nature Communications](https://hhw03.github.io/NetworkFigureAtlas/#venue=Nature%20Communications)　[Communications Physics](https://hhw03.github.io/NetworkFigureAtlas/#venue=Communications%20Physics)　[PRL](https://hhw03.github.io/NetworkFigureAtlas/#venue=PRL)　[PRE](https://hhw03.github.io/NetworkFigureAtlas/#venue=PRE)　[PNAS](https://hhw03.github.io/NetworkFigureAtlas/#venue=PNAS)　[IEEE TKDE](https://hhw03.github.io/NetworkFigureAtlas/#venue=TKDE)　[IEEE TPAMI](https://hhw03.github.io/NetworkFigureAtlas/#venue=TPAMI)　[KDD](https://hhw03.github.io/NetworkFigureAtlas/#venue=KDD)　[PVLDB](https://hhw03.github.io/NetworkFigureAtlas/#venue=VLDB)

完整索引保留了 1,322 篇论文的 5,461 条图源。为了避免一篇文章的图太多而左右统计，图幅、着色范围和色相都先按论文汇总。我们还从 16 种来源选取 42 个实例，写下了[读图笔记](skills/network-figure-atlas/references/reading.json)。有些论文展示的是作者稿，图号、字体和排版可能与出版稿有所不同。投稿时仍须查阅期刊说明。

[统计方法与读图建议](skills/network-figure-atlas/references/figure-design.md)　·　[七种用途的配色](skills/network-figure-atlas/references/palettes.json)　·　[来源与许可](skills/network-figure-atlas/references/provenance.md)

## 在本地重画

下载仓库后，在根目录运行以下命令。需要 Python 3.10 或以上版本。安装脚本只复制本项目的绘图工具，遇到同名目录会保留原有安装。

```bash
python -m pip install -r skills/network-figure-atlas/scripts/requirements.txt
python install.py --project .
python skills/network-figure-atlas/scripts/atlas.py doctor
python examples/navigation/routes.py
python examples/recall/recall.py
```

如果只想选图或试用模板，可以直接运行下面的命令。`auto` 根据表头和题目生成初稿。遇到 `needs_mapping` 时，需要根据各列的实际含义转换数据。正文中的两幅图在初稿上又作了调整，完整代码见[导航](examples/navigation/routes.py)和[检索](examples/recall/recall.py)。

```bash
python skills/network-figure-atlas/scripts/atlas.py style "Communications Physics"
python skills/network-figure-atlas/scripts/atlas.py palette --tag 折线图
python skills/network-figure-atlas/scripts/atlas.py search "贪心导航 成本约束" --limit 5 --fetch --out outputs/refs
python skills/network-figure-atlas/scripts/atlas.py auto "导航路径" --csv examples/navigation/T21.csv --venue PRL --out outputs/nav
python skills/network-figure-atlas/scripts/proof.py outputs/nav/plot/T21.pdf --mm 170 --out outputs/review
```

去掉 `--fetch` 可以离线查题录。联网取图后，可在 `review.html` 中看候选图，在 `matches.json` 中核对取图结果。`references.bib` 按 DOI 合并。最后一条命令把图按 170 毫米宽排成彩色和灰度两版，实际使用时请换成所需栏宽。

## 图源和致谢

网页从原站加载图片，加载失败时会跳过该图。67 条仅能定位到 PDF 的记录，以及 17 条以文字为主或内容重复的记录，仍可由原收藏和索引查到。仓库保存图号、版本、论文出处和许可信息，第三方图稿留在原站。引用统计采用 2026 年 12 月 26 日的 Crossref 论文被引快照，无法据此推断一张图被使用了多少次。需要转载或改编时，请逐图核实原文署名及授权。

维护图库时，可运行 `python tools/check_gallery.py` 检查图号、出处、去重和各来源的可预览数量。加 `--online` 会从原站读取所有展示图，核对文件并解码，耗时和流量较大。更新索引后用 `--write` 重算[统计清单](skills/network-figure-atlas/references/catalog.json)和网页的期刊数据。

100 个 Python 模板和 500 组合成示例单独列出，未计入论文图库。选图功能参考 [AgentFigureGallery](https://github.com/Dsadd4/AgentFigureGallery)，绘图和输出检查参考 [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/scientific-visualization) 与 [Nature 的作图说明](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)，网页设计参考 [Gemini 的界面分析](https://getdesign.md/gemini/design-md)。运行 `python tools/build_pack.py --out outputs/pack --limit 5` 可将前五个模板导出为兼容 AgentFigureGallery 的示例包，去掉 `--limit 5` 则导出全部模板。
