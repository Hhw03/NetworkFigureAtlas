# 从自己的方法和数据出发

把论文中的一段方法或一份实验表交给 Codex，说清楚希望读者从图中看出什么。可以直接出图，也可以先用同一份材料试画三版。每版都能改，画图的 Python 程序和输入一起保留。

## 一张框架图要讲清楚哪一步？

九位作者，过去有过 15 对合作关系。现在想知道，余下的 21 对中，谁最可能在下一期开始合作？

[![从已有合作网络中取出 A 与 B 的共同合作者，逐一算分，给未合作过的节点对排序，最后用下一期新增边验证](../examples/framework/links/A.svg)](https://hhw03.github.io/NetworkFigureAtlas/#studio)

A 和 B 有三位共同合作者 C、D、E。D 只同两个人合作过，E 却同四个人合作过。按照资源分配指标，D 对这次预测的贡献是 E 的两倍。把三个人的贡献加起来，A 和 B 得到 1/3 + 1/2 + 1/4 ≈ 1.08，在 21 对中排第一。这个数用来排序，不能当作概率。

图 c 把 21 对候选按得分排好，再用方块标出下一期确实合作了的四对。虚线左边是前五名，命中了三对。漏掉的 D 和 I 只得了 0.2，与另外九对同分。图上同分时按字母排序，先后次序没有预测意义。这张合成网络只用来解释方法。

[换一种排法](https://hhw03.github.io/NetworkFigureAtlas/#studio)　·　[可编辑 SVG](../examples/framework/links/A.svg)　·　[矢量 PDF](../examples/framework/links/A.pdf)　·　[输入与留出边](../examples/framework/links/framework.json)　·　[参考论文、图号和许可](../examples/framework/)

**换成自己的方法**　把方法段落和下面这句话一起发给 Codex 就可以了。

> 请用 https://github.com/Hhw03/NetworkFigureAtlas 里的 network-figure-atlas，给我附上的方法画一张论文框架图。选一个样本，沿着它从输入走到输出。分支在哪一步合并，哪些数据只用来验证，都请画清楚。给我能修改的 SVG、PDF、Python 源码和图注，列出实际看过的参考图。没有提供的实验结果请留空。

如果方法中有两条分支，可以看[网络结构和节点属性如何合并](https://hhw03.github.io/NetworkFigureAtlas/#studio-model)。如果想解释一个模块有没有用，可以看[怎样安排配对消融](https://hhw03.github.io/NetworkFigureAtlas/#studio-control)。每个例子都可以下载当前版的 Python 文件，改完输入，直接运行就能重画。要印黑白版，在脚本读入 `spec` 后加一行 `spec["accent"] = "#000000"` 即可。

## 预算相同时，哪种方法成功率更高？

[打开「我的 CSV」](https://hhw03.github.io/NetworkFigureAtlas/#studio-data)，点「试用示例数据」。把预算固定在 20，在 red 和 blue 两个数据集之间切换。

[![同一预算下的成功率与相对基线的差值。右图在预算 20 处只有基线的一次测量，下方没有对应的差值。](../examples/paired_budget.svg)](https://hhw03.github.io/NetworkFigureAtlas/#studio-data)

在 red 上，Local 的成功率是 67%，Base 是 61%，相差 6 个百分点。换到 blue，Base 有记录，Local 在预算 20 下没测。即使把相邻点连起来，也不能把线上的读数当作这次实验的结果。

因此，下排只画两种方法都测过的位置。blue 上只有预算 40 能直接比较，此时 Local 反而低了 2 个百分点。这个例子用 [14 行合成数据](../examples/paired_budget.csv)，可以逐行核对。[构图程序](../skills/network-figure-atlas/scripts/composition.py)会列出共同观测、缺失的目标值，以及差值变号的区间。

**换成自己的数据**　选择本地表格，指定横轴、纵轴和分组。不同数据集可以分开看。选好基线，输入想核对的横坐标，即可查看实测值和差值。网页预览支持带列名的 UTF-8 CSV，最多 5,000 行、2 MB。较大的数据可以交给本地程序处理。

## 其他图型

[浏览 Python 模板](https://hhw03.github.io/NetworkFigureAtlas/#templates)。100 个模板各有 5 组示例输入，均为合成数据。把示例替换为自己的数据前，先核对字段、单位和分组含义。可用 `auto` 匹配模板或用 `render` 指定编号。

```bash
python skills/network-figure-atlas/scripts/atlas.py render T01 --csv examples/community/karate.csv --out outputs/network
```

首页的网络图在 T01 的基础上按栏宽调整了字号和线宽。[重现首页排版](../examples/)时请用随附的脚本。
