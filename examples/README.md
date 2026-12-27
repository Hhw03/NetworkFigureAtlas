# 首页的三张图

想换自己的数据，先把对应的 CSV 或 JSON 给 Codex，说明哪一项比较最重要。要在本地复现，下载仓库，在根目录运行以下命令。建议使用 Python 3.10 或更新版本，输出放在一个新目录里。

```bash
python -m pip install -r skills/network-figure-atlas/scripts/requirements.txt
python examples/showcase.py --out outputs/showcase
python skills/network-figure-atlas/scripts/atlas.py compose --example links --venue KDD --out outputs/links
```

前两张图用 [showcase.py](showcase.py) 调用图库的绘图和版式工具。第三张由 `compose` 生成，首页展示 A 版。加 `--strict-fonts` 可检查系统是否安装了 Arial 和 Times New Roman。公式中的数学字形另用 STIX。

## 社团结构

![同一网络的节点和邻接矩阵](community/figure.png)

[边表](community/karate.csv) · [SVG](community/figure.svg) · [PDF](community/figure.pdf)

左图的布局只用连边计算，颜色表示俱乐部分裂后的实际归属。右图把同组成员排在一起，组内先按度从大到小排列，再按编号排序。两组各 17 人，组内分别有 35 和 32 条边，组间有 11 条边。无向边在矩阵中对称出现两次，数一个非对角分块内的黑格就够了。

数据来自 [Zachary（1977）](https://doi.org/10.1086/jar.33.4.3629752) 的空手道俱乐部研究。使用 [NetworkX 3.7 的图数据](https://networkx.org/documentation/stable/reference/generated/networkx.generators.social.karate_club_graph.html)，节点编号加一，忽略权重。A 对应 Mr. Hi，B 对应 Officer。参考了 [Zitnik M, Sosič R, Leskovec J（2018），Fig. 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6026212/#Fig2) 的社团着色与 [Contisciani M, Battiston F, De Bacco C（2022），Fig. 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9700742/#Fig3) 的组别比较。这里展示已有分组，没有运行社团发现算法。

要替换边表，请沿用 `u,v,group_u,group_v`，两组用 A、B 标记。每对整数编号只写一次，孤立点无法单靠这份边表表示。运行时加上 `--edges my_edges.csv`。

## 网络渗流

![三种系统规模中，最大与第二大连通分量随期望度的变化](percolation/figure.png)

[模拟程序](percolation/simulate.py) · [汇总数据](percolation/components.csv) · [SVG](percolation/figure.svg) · [PDF](percolation/figure.pdf)

对每个规模独立生成 256 条随机图演化轨迹，同一条轨迹上的边逐步加入。在期望度为 $c$ 时，每条可能的边以 $p=c/(N-1)$ 的概率独立存在。每个点为最大或第二大连通分量所占节点比例的样本均值。误差为均值上下各一个标准误，部分误差棒小于符号。右图的线连接相邻的模拟点，竖虚线标在 $c=1$。

黑色实线为 $N$ 趋向无穷时的解。当 $c$ 不超过 1 时取零，超过 1 时取 $S=1-\exp(-cS)$ 的正根。理论见 [Newman、Strogatz 与 Watts（2001）](https://doi.org/10.1103/PhysRevE.64.026118)。分面排布参考了 [Kryven I（2019），Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC6345799/#Fig4)。这里模拟普通随机图，所有数值均由随附程序产生。

```bash
python examples/percolation/simulate.py --out outputs/components.csv
python examples/showcase.py --simulation outputs/components.csv --out outputs/rebuilt
```

## 链路预测

![资源分配指标对九人网络的候选连边排序](calibration/measured.png)

[示例输入和留出边](framework/links/framework.json) · [SVG](framework/links/A.svg) · [PDF](framework/links/A.pdf) · [构图参考与许可](framework/)

九位作者，过去有过 15 对合作关系。现在想知道，余下的 21 对中，谁最可能在下一期开始合作？

A 和 B 有三位共同合作者 C、D、E。D 只同两个人合作过，E 却同四个人合作过。按照资源分配指标，D 对这次预测的贡献是 E 的两倍。把三个人的贡献加起来，A 和 B 得到 1/3 + 1/2 + 1/4 ≈ 1.08，在 21 对中排第一。这个数用来排序，不能当作概率。

图 c 把 21 对候选按得分排好，再用方块标出下一期确实合作了的四对。虚线左边是前五名，命中了三对。漏掉的 D 和 I 只得了 0.2，与另外九对同分。图上同分时按字母排序，先后次序没有预测意义。这张合成网络只用来解释方法。

[更多模板和自己的 CSV](../docs/templates.md) · [论文来源与演示署名](../docs/sources.md)
