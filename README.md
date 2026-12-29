# Network Figure Atlas

Network Figure Atlas 是一款面向复杂网络研究的 Codex 绘图工具。给出研究问题和数据，Codex 就能从 6,810 张论文插图中选取参考，用 Python 画出你的图。

[**打开论文图库 ↗**](https://hhw03.github.io/NetworkFigureAtlas/)

[**算法框架图 ↗**](https://hhw03.github.io/NetworkFigureAtlas/#framework)　从 25 种期刊与会议中选取 1,433 张图，每篇论文保留一张。可按模型架构、算法流程、研究流程筛选，也可搜索模型名或 DOI。

![在论文图库搜索社团结构，收藏两张参考图，复制提示词并附上自己的边表，得到网络图与邻接矩阵](docs/gallery.gif)

**社团结构**　空手道俱乐部分裂后，原来的 78 对朋友中有 11 对分属两派。矩阵右上角的每个黑格对应其中一对。

![同一份空手道俱乐部数据的网络图与邻接矩阵，蓝红表示实际分组，黑色方格表示跨组关系](examples/community/figure.png)

**网络渗流**　随着连边增加，最大连通分量不断长大，第二大连通分量却先增后减。三种规模的随机图各模拟了 256 次。

![三种规模的随机图中，最大与第二大连通分量的节点占比随期望度变化](examples/percolation/figure.png)

**链路预测**　在这个九人的合成网络里，根据共同合作者给 21 对候选排序。排在前五的，有三对在下一期开始合作。

![合成算例中，从历史合作、资源分配得分到下一期验证，前五对命中三对](examples/calibration/measured.png)

## 怎么用

1. 打开图库，看到喜欢的图就点 **♡**。
2. 点右上角的 **复制给 Codex**，把提示词粘贴到 Codex。
3. 附上数据或方法段落，告诉它你想让读者看出什么。

也可以直接把下面这段话和数据一起发给 Codex。

```text
请从 https://github.com/Hhw03/NetworkFigureAtlas 安装并使用 network-figure-atlas。
根据我的问题和数据选取论文插图作参考，给我可编辑的 SVG、PDF 和 Python 源码。
```
