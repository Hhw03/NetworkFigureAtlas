# 三张原创框架图

三个示例均由仓库中的 Python 程序生成。links 用一个合成的九人合作网络演示如何使用资源分配指标，model 画双分支编码，control 画配对消融。后两张只解释步骤，不报告实验成绩。每个子目录有一份可修改的输入和三种排版。

## 构图参考

只参考下列论文的表达方法。没有使用论文原图或论文结果数据。图号以实际查看的版本为准。

- [NC007 · PMC10866871 · Fig. 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10866871/#Fig1)　Sequential stacking link prediction algorithms for temporal networks ([DOI](https://doi.org/10.1038/s41467-024-45598-0))。把历史输入与目标时期分开，输入中只保留过去可见的信息。　[许可记录](https://creativecommons.org/licenses/by/4.0/)。
- [KDD012 · arXiv:1806.01973v1 · Fig. 1](https://arxiv.org/pdf/1806.01973v1#page=2)　Graph Convolutional Neural Networks for Web-Scale Recommender Systems ([DOI](https://doi.org/10.1145/3219819.3219890))。在网络和模型内部沿用同一个节点的身份标记。　[许可记录](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)。
- [TKDE010 · arXiv:2106.09876v2 · Fig. 2](https://arxiv.org/pdf/2106.09876v2#page=5)　Anomaly Detection in Dynamic Graphs via Transformer ([DOI](https://doi.org/10.1109/TKDE.2021.3124061))。区分输入、变换及评分，明确验证何时发生。　[许可记录](https://creativecommons.org/licenses/by/4.0/)。

按 DOI 去重的被引信息见 [sources.json](sources.json)。不同文章的 Crossref 索引时间不同，不能视作当前统计。
