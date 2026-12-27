# How does a two-branch graph model make a prediction?



**数据**　内置合成示例

**a　Graph and features**　Same node order

**b　Parallel encoders**　Structure and attributes

**c　Feature fusion**　Concatenate by node

**d　Link decoder**　Score unseen pairs

## 复核事项

- 核对箭头方向与数据依赖。示意方块和色深没有测量含义。

## 构图

沿输入、特征、计算、输出跟踪一个样本。模型框图和效果证据分开。

- A　按信息流横向展开
- B　按阶段分区对照
- C　单栏纵排，沿步骤阅读

首选 A。同一份输入用于全部候选图。
