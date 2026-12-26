# 高召回区的近邻检索吞吐量

数据来自合成示例 T06_3.csv。各面板共用坐标，两组语料、四个索引、十档召回率，共 80 条记录。CSV 只写了 recall，沿用通用 Recall 标记。图中数值无实证含义。

上排按对数刻度显示每秒查询数。横轴用从左向右递减的对数误差 1 − Recall 定位，标签换回召回率百分数。99% 的竖虚线把两个十倍误差区间等分。右半段 99% 至 99.9% 若用线性召回率只占数据跨度的 9.09%。如遇 100% 召回率，应改画线性轴，避免丢失零误差点。

下排放大最接近的三条曲线之间的差异。以 B 为参照，显示 100 × (QPS(i) / QPS(B) − 1)，i 为 A 或 C。0 线代表与 B 相等。Index D 已在上排清晰分离。各语料十档召回率下，Index D 的示例吞吐量均最高。Index C 在 Corpus A 的 99.5% 首次高于 Index B，在 Corpus B 则要到 99.8% 才首次高于 B。两者在 99.5% 的相对差分别为 +5.91% 和 −1.59%。这里比较给定采样点，连线仅方便读图。没有重复测量、显著性检验或精确交点估计。

## 英文图注

**Query throughput at high recall on two synthetic corpora.** The upper panels show all 80 operating points. Recall increases from left to right on a reversed logarithmic scale of 1 − Recall. The vertical dashed lines mark 99% recall. The lower panels show the relative throughput of indexes A and C against index B at the same recall, computed as 100 × (QPS(i) / QPS(B) − 1). Lines connect sampled points as visual guides.

## 复现与检查

在本目录运行 `python recall.py T06_3.csv recall`。使用 Python 3.10 以上、NumPy 和 Matplotlib，测试版本分别为 NumPy 2.3.5、Matplotlib 3.10.8。字体为 Liberation Sans 和 Liberation Serif。画布宽度选择 178 mm，作为双栏通栏示例。绘图程序按本例数据结构验证字段、共同取点、有效范围、重复值及绘图数值。SVG 保留文字，PDF 嵌入 TrueType 字体。此处的尺寸及配色均为本图选择。

## 视觉参考

- TKDE011，Liu 等，[Anomaly Detection in Dynamic Graphs via Transformer](https://doi.org/10.1109/TKDE.2021.3124061)，[arXiv:2106.09876v2，第 11 页图 5](https://arxiv.org/pdf/2106.09876v2#page=11)，作者稿 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。按数据集并列分面。
- VLDB011，Wang 等，[A Comprehensive Survey and Experimental Comparison of Graph-Based Approximate Nearest Neighbor Search](https://doi.org/10.14778/3476249.3476255)，[PVLDB 2021 出版版，第 1973 页图 7](https://www.vldb.org/pvldb/vol14/p1964-wang.pdf#page=10)，[CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)。共用图例，对数纵轴比较高召回区吞吐量。

两篇论文只提供版式和编码参考。所有数据和绘图代码独立于文献，未复制或改编原图。横坐标变换与相对差值面板为本例的绘图决定。
