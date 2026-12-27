# How does a two-branch graph model make a prediction?

**数据**　内置合成示例

**a　Graph and features**　Same node order

**b　Parallel encoders**　Structure and attributes

**c　Feature fusion**　Concatenate by node

**d　Link decoder**　Score unseen pairs

## 复核事项

- 核对箭头方向与数据依赖。示意矩阵只表示维度，不填入虚构的测量值。

## 构图

沿输入、特征、计算、输出跟踪一个样本。模型框图和效果证据分开。

- A　按信息流横向展开
- B　按阶段分区对照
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
