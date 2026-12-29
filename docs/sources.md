# 论文图库

目前收录 2,755 篇论文的 6,894 条图源，其中 2,740 篇的 [6,810 张图可以直接预览](https://hhw03.github.io/NetworkFigureAtlas/)。我们先按论文汇总图幅和用色，尽量减少单篇文章图数过多带来的影响。另从 16 种来源选了 42 个例子，写成[读图笔记](../skills/network-figure-atlas/references/reading.json)。

[算法框架图](https://hhw03.github.io/NetworkFigureAtlas/#framework) 收录 1,433 篇论文，每篇一张。模型架构突出模块与连接，算法流程展示输入到输出，研究流程串联数据采集、处理与验证。标签根据图注和论文题名生成，复合图可能同时包含方法与实验结果。

按来源浏览　[Nature Communications](https://hhw03.github.io/NetworkFigureAtlas/#venue=Nature%20Communications)　[Communications Physics](https://hhw03.github.io/NetworkFigureAtlas/#venue=Communications%20Physics)　[PRL](https://hhw03.github.io/NetworkFigureAtlas/#venue=PRL)　[PRE](https://hhw03.github.io/NetworkFigureAtlas/#venue=PRE)　[PNAS](https://hhw03.github.io/NetworkFigureAtlas/#venue=PNAS)　[IEEE TKDE](https://hhw03.github.io/NetworkFigureAtlas/#venue=TKDE)　[IEEE TPAMI](https://hhw03.github.io/NetworkFigureAtlas/#venue=TPAMI)　[KDD](https://hhw03.github.io/NetworkFigureAtlas/#venue=KDD)　[PVLDB](https://hhw03.github.io/NetworkFigureAtlas/#venue=VLDB)

[统计方法与读图建议](../skills/network-figure-atlas/references/figure-design.md)　·　[七种用途的配色](../skills/network-figure-atlas/references/palettes.json)　·　[来源与许可](../skills/network-figure-atlas/references/provenance.md)

## 首页演示中的论文插图

演示以本项目的图库页面为基础，选择 *Nature Communications*，搜索「社团发现 网络拓扑图」。九张缩略图均从下列论文的 PMC 开放版本读取，版权归各论文作者，原文标明 [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)。动图对网页画面做了缩放、裁切、滚动衔接和色彩压缩，加上鼠标及操作说明。原论文作者未参与本项目的推荐或背书。

| 图库编号 | 作者与年份 | 论文 | 原图 |
| --- | --- | --- | --- |
| NC014 | Franz Kaiser, Vito Latora, Dirk Witthaut (2021) | [Network isolators inhibit failure spreading in complex networks](https://doi.org/10.1038/s41467-021-23292-9) | [Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8149673/#Fig4) |
| NC009 | Jiachen Sun, Ling Feng, Jiarong Xie, Xiao Ma, Dashun Wang, Yanqing Hu (2020) | [Revealing the predictability of intrinsic structure in complex networks](https://doi.org/10.1038/s41467-020-14418-6) | [Fig. 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6989503/#Fig1) |
| NC007 | Xie He, Amir Ghasemian, Eun Lee, Aaron Clauset, Peter J. Mucha (2024) | [Sequential stacking link prediction algorithms for temporal networks](https://doi.org/10.1038/s41467-024-45598-0) | [Fig. 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10866871/#Fig1) |
| PMC7275079F1 | Martinet LE, Kramer MA, Viles W, Perkins LN, Spencer E, Chu CJ, Cash SS, Kolaczyk ED (2020) | [Robust dynamic community detection with applications to human brain functional networks](https://doi.org/10.1038/s41467-020-16285-7) | [Fig. 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7275079/#Fig1) |
| PMC8891270F3 | Baek EC, Hyon R, López K, Finn ES, Porter MA, Parkinson C (2022) | [In-degree centrality in a social network is linked to coordinated neural activity](https://doi.org/10.1038/s41467-022-28432-3) | [Fig. 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8891270/#Fig3) |
| PMC6026212F2 | Zitnik M, Sosič R, Leskovec J (2018) | [Prioritizing network communities](https://doi.org/10.1038/s41467-018-04948-5) | [Fig. 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6026212/#Fig2) |
| PMC6026212F4 | Zitnik M, Sosič R, Leskovec J (2018) | [Prioritizing network communities](https://doi.org/10.1038/s41467-018-04948-5) | [Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC6026212/#Fig4) |
| PMC9700742F3 | Contisciani M, Battiston F, De Bacco C (2022) | [Inference of hyperedges and overlapping communities in hypergraphs](https://doi.org/10.1038/s41467-022-34714-7) | [Fig. 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9700742/#Fig3) |
| PMC9700742F1 | Contisciani M, Battiston F, De Bacco C (2022) | [Inference of hyperedges and overlapping communities in hypergraphs](https://doi.org/10.1038/s41467-022-34714-7) | [Fig. 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9700742/#Fig1) |

点选的两张图为 PMC6026212F2 和 PMC9700742F3。动图节选了网页复制的提示词。输入步骤为示意，最后展示的网络图由 [Python 程序](../examples/showcase.py) 根据[空手道俱乐部边表](../examples/community/karate.csv) 绘制。三张示例图的原始数据、模拟设定和参考文献见[示例说明](../examples/)。

## 图源和致谢

网页从原站加载图片，加载失败时会跳过该图。67 条仅能定位到 PDF 的记录，以及 17 条以文字为主或内容重复的记录，仍可由原收藏和索引查到。索引记录图号、版本、论文出处和许可信息。图库展示时从原站加载图稿，首页动画中出现的缩略图另列在上方。引用统计采用 2026 年 12 月 26 日的 Crossref 论文被引快照，无法据此推断一张图被使用了多少次。需要转载或改编时，请逐图核实原文署名及授权。

维护图库时，可运行 `python tools/check_gallery.py` 检查图号、出处、去重和各来源的可预览数量。加 `--online` 会从原站读取所有展示图，核对文件并解码，耗时和流量较大。更新索引后用 `--write` 重算[统计清单](../skills/network-figure-atlas/references/catalog.json)和网页的期刊数据。

100 个 Python 模板和 500 组合成示例单独列出，未计入论文图库。选图功能参考 [AgentFigureGallery](https://github.com/Dsadd4/AgentFigureGallery)，绘图和输出检查参考 [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/scientific-visualization) 与 [Nature 的作图说明](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)，网页设计参考 [Gemini 的界面分析](https://getdesign.md/gemini/design-md)。运行 `python tools/build_pack.py --out outputs/pack --limit 5` 可将前五个模板导出为兼容 AgentFigureGallery 的示例包，去掉 `--limit 5` 则导出全部模板。
