# Network Figure Atlas

**简体中文** · [English](./README.en.md)

Network Figure Atlas 是一款面向复杂网络研究的 Codex 绘图工具。给出研究问题和数据，Codex 就能从 6,810 张论文插图中选取参考，用 Python 画出你的图。

[**打开论文图库 ↗**](https://hhw03.github.io/NetworkFigureAtlas/)　·　[更新记录与数据](https://hhw03.github.io/NetworkFigureAtlas/updates.html)　·　[图源与引用](docs/sources.md)

## 更新记录

**2026-12-29 · v1.5.0**　新增 [1,433 张算法框架图](https://hhw03.github.io/NetworkFigureAtlas/#framework)，每篇论文选取一张。图库可预览插图由 5,377 张增至 **6,810 张**，覆盖论文由 1,307 篇增至 **2,740 篇**。

| 新增分类 | 图数 | 适合参考 |
| --- | ---: | --- |
| [模型架构](https://hhw03.github.io/NetworkFigureAtlas/#framework?type=模型架构) | 428 | 模块连接、特征传递与多分支设计 |
| [算法流程](https://hhw03.github.io/NetworkFigureAtlas/#framework?type=算法流程) | 894 | 输入输出、训练和推理步骤 |
| [研究流程](https://hhw03.github.io/NetworkFigureAtlas/#framework?type=研究流程) | 111 | 数据采集、处理与实验验证 |

期刊图共 933 张，来自 Nature（26）、Science（3）、Nature 系列子刊（687）、Science Advances（109）、PNAS（106）和 Cell Systems（2）。会议图共 500 张，来自 ICCV（178）、CVPR（166）、ICML（48）、ACL（44）、NeurIPS（37）和 ICLR（27）。

先按题名和图注初筛，再分批查看缩略图。三个子类由题名和图注自动划分。会议预览采用 arXiv 作者稿，图号和 DOI 对应该版本。逐图清单另列会议论文链接。本批暂未统计被引量。

[查看 25 个来源的分类统计](https://hhw03.github.io/NetworkFigureAtlas/updates.html#v1-5-0)　·　[下载逐图清单（CSV）](https://hhw03.github.io/NetworkFigureAtlas/docs/frameworks-v1.5.0.csv)　·　[筛选与核验方法](skills/network-figure-atlas/references/provenance.md)

**2026-12-26**　复查 5,023 个直链，恢复 110 张预览，新增 261 张作者稿插图，保留 17 条不参与展示的记录供追溯。

## 绘图示例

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

## 许可

Network Figure Atlas 的原创代码采用 [MIT 许可](LICENSE)。论文插图、缩略图和第三方数据的版权归原权利人所有。引用或复用前请核对[图源与许可](docs/sources.md)及原论文的授权条件。
