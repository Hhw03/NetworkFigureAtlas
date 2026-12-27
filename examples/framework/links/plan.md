# Which collaborations form next?

**数据**　内置合成示例

**1　Past collaborations**　9 个节点，15 条训练边。

**2　Shared collaborators**　以 AB 为例。每个共同邻居贡献其度数的倒数，和为 1.0833。

**3　Rank unseen pairs**　21 对训练期未连边的节点按分数降序排列。前五为 AB、BH、AG、BF、CI。

**4　Check future links**　前五名中有 3 对在留出期新增。共有 4 条新增边。

## 复核事项

- 先用训练图排序，再读取留出边。分数并列时按节点对字母顺序排列，并列组内的先后没有统计意义。
- A 版将第 3、4 步放在同一坐标系。方块是新增边，空心圆是未新增的候选，竖虚线分隔前五名和其余候选。B、C 版的最后一图用实线与虚线区分命中与漏掉的新增边。
- 示例用于解释算法。它不构成泛化性能证据。

## 构图

沿输入、特征、计算、输出跟踪一个样本。模型框图和效果证据分开。

- A　训练网络、局部贡献、所有候选的排名与验证
- B　四步分区对照
- C　单栏纵排，沿步骤阅读

首选 A。同一份输入用于全部候选图。

## 图稿尺度

标签 Arial，数字 Times New Roman。最终嵌入字体见各版 proof.json。

按对象选用下列参数。spacing 表示最近邻中心距与节点直径之比的目标，其余单位为 pt。图幅和碰撞限制优先。

- edge_pt　0.8405
- diameter_pt　10.6671
- letter_pt　7.1708
- spacing　2.4015
- axis_pt　0.3567
- tick_pt　7.2906

完整的测量来源、论文数、四分位数和取值范围见 plan.json 的 style.calibration。
