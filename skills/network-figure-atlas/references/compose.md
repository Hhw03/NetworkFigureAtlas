# 从研究问题到作图

第一遍只做判断。写下要比较的对象、固定的条件、独立观测单位和可能推翻主张的观察。打开实际数据，核对一个小样本和边界情形。第二遍才决定面板。优先保留能改变判断的对照。用户已经提供方法和数据时，直接完成绘制，不要停在方案或要求先选择。

需要单独比较字体变化时，可在相同 compose 命令上加 `--font-only` 并使用新输出目录。默认启用实测参数。用 `--profile 文件路径` 指定本地重算的 calibration.json。正式导出时用 `--strict-fonts` 检查 Arial 和 Times New Roman。没有字体时显示的候选字体与实际嵌入字体要分开说明。

## 先看一个具体的分歧

- 如果一个算法在平均值上更高，先检查数据集、划分或预算改变时是否还成立。主图显示实测值。有配对键再加差值。不要用整体均值替代不同网络的结果。
- 如果用户关心临界行为，先保留原始尺度和系统尺寸。只有理论给定或另有估计时，再加坍缩图和指数。不要从拟合的视觉效果写出相变结论。
- 如果想解释机制，把局部输入、中间量和输出连到同一对象。确认真正决定结果的那一步。验证信息不能回流到训练图。结构示意图与实测效果分开标明。
- 如果只想展示一种方法，删除没有证据支撑的性能面板。区分方法描述、合成算例和真实实验结果。不要把图里的装饰性块高写成测量值。

## 实际调用

在项目内使用新的输出目录。以下示例省略命令前的 python scripts/atlas.py。

| 输入 | 命令示例 |
| --- | --- |
| 只作方案 | plan "同等召回率下谁更快" --csv results.csv --baseline B --at 0.99 --out analysis/plan |
| 表头明确的检索比较 | compose "比较不同方法" --csv results.csv --baseline B --at 0.99 --venue TKDE --out analysis/compare |
| 自己的列名 | compose "比较成本曲线" --csv sample.csv --x budget --y quality --group algorithm --facet corpus --baseline Base --out analysis/cost |
| 消融实验 | compose "移除组件后是否一致下降" --csv paired.csv --mode paired --out analysis/pair |
| 展示方法 | compose --spec method.json --venue KDD --out analysis/design |
| 从选择重画 | compose "配对差值" --csv paired.csv --preferences FigureAtlas_Preferences.json --choose B --out analysis/next |

先核对 plan.json 中的问题、字段、诊断、比较基线和缺项，再查看 compare.html、所选版的 figure.png 和 proof.png。plan.md 是简短的阅读说明。plan 只审输入。compose 为同一份输入产生三套 SVG、PDF、PNG 和缩印检查。目录内直接执行 python replay.py B 可以重画一版。输入文件经过摘要校验，改数据需重新 compose。拿到仅有提示词的偏好时把选项转成 --choose 和 --venue。保留用户明确指定的基线，缺数据的比较应舍弃。

- 曲线支持长表或多列 y。指定 --group 后只放一列 y。分面最多 8 个，分组最多 8 个。横坐标使用数值。分组内不能有重复横坐标。--at 只检查实测点，不插值。--baseline 只在完全一致的横坐标上比较原始差值。某一组没有共同观测时，报告原因。A 共轴、B 按组展开、C 强调实测点。
- 配对表需要 run、full、ablated，可按 dataset 分组。同一 run 的两个值必须确实来自同一次实验。A 看每对变化，B 按输入顺序核查，C 比较对角线。差值面板都显示每个样本。矩阵需要 dataset、method、score，空缺留空。理论对照需要 degree、theory、mean，可选 low、high。区间是什么须核对原始资料。
- 原有 100 个模板继续用 render 或 auto。自动构图直接支持的表型有限。needs_mapping 时，利用现有模板或另写映射完成有依据的绘图，保留映射源码。别把列名匹配视为科学定义相同。例如同一 source、target 表可能表示无向合作，也可能是有向依赖。
- 按研究对象核查后，再用 search 找论文图。检索只返回候选。每个用于构图的参考都要打开，保存作者稿版本、图号和 DOI。脚本中的来源预设是针对已有读图笔记设计的起点。栏宽、字体和颜色可按任务调整，不能表述为官方格式。

## 画一张可以改的框架图

给方法作图时，先从用户描述中识别输入、共享条件、分支、汇合和验证。用 --spec 传入从材料整理的 JSON。每个阶段由图形、标题、说明组成。支持 3 至 5 个阶段。仅用含义匹配的图形。对于回路、交叉连接、多个目标或专门的算子，取输出的 framework.py 副本，另写 icon 和连线，不要把不相干的图标换个名字交付。

```json
{
  "kind": "schematic",
  "title": "Does a feature improve prediction?",
  "stages": [
    ["split", "Time split", "Hold out the future"],
    ["compare", "Remove B", "Match the training set"],
    ["test", "Test both models", "Same cases and order"],
    ["paired", "Paired change", "Full minus ablated"]
  ]
}
```

可选图形包括 graph（示意网络）、features（网络和特征）、encode（双分支）、fuse（按行合并）、predict（两端点打分）、split、compare、test、paired。text 允许用 operations 字段指定步骤，例如 {"2":"Normalize"}。长文本请写在图注里。中文标签需本机支持中文字体。

用 --example links、model 或 control 生成可改的 framework.json。这些都是合成示范。links 按训练边计算资源分配指标，从未连边的节点对选前五，再与新增边对照。自定义时，给出 5 至 14 个大写单字母节点及坐标，train 和 test 均用两字符边标识。选择有 1 至 4 个共同邻居的非边作为讲解对象。示意图不支持多重边、定向边和重复的历史边。真实大图需先在全图上计算，再单独抽取能解释的局部，注明展示范围。

### 同一张图只给一种含义的边一种画法

普通网络边在示意图中统一用纯黑、不透明的实线，线宽由[测量结果](calibration.md)和节点大小决定。强调色默认用 `#D00000`，可在 JSON 顶层用 `"accent": "#000000"` 切到黑白，或指定另一个不透明的十六进制颜色。需要靠颜色区别的类型还要有冗余的形状、位置或文字标识。JSON 中的颜色优先于导入的分类配色。图谱中统计的常见颜色只作参考。

links 的 A 版把排名和验证放在同一幅散点图，横坐标是先按分数降序、同分再按字母顺序得到的展示位置。对应的完整序列在 plan.json 的 calculation.order 中。方块表示之后出现的边，圆圈表示留出期内未出现的边。竖虚线只隔开前五个位置。如果并列跨越第五位，plan.json 中的 calculation.cutoff.hit_range 列出改变同分顺序后可能的命中数范围。受版面所限，只有能避开数据点、图例、分界线的标签才放进图中。需要时可用 `rank_title` 修改合并后的标题。B、C 版保留四步，展示前五对和新增的边。双分支示意图中网格表示张量的形状，不填假数值。

## 偏好怎样生效

A、B、C 在不同任务中含义不同。每次比较只记一票，重选替换原票，撤销可删除。按图型分别计票，平局取最近选择，明确指定的 --choose 优先。历史不代表所有用户的审美，也不改变数据、结论或图源证据。网页一键复制会附上偏好，JSON 可迁移。本地 compare.html 选择后下载 JSON，交给下一次 compose。没有投票时按来源或通用版式建议，不声称已经了解用户。选择落在浏览器或用户导出的文件中，不会自动同步到其他设备。

## 审图

proof.json 会列出疑点。检查字号、字体嵌入、文字相交、灰度下线形相同的近似色、已登记的框架箭头压字和网络边穿点。T21 另检查直线是否掠过第三个节点。任意 PDF 只有 PDF 层检查。自动判定可能漏报、误报。检查 proof.png 并在副本上修正，必要时重新作图。不得用改变数据或删掉反例的办法消除冲突。

对有边标记的框架图，compose 还会在导出后读取 SVG 的实际描边属性，结果在 proof.json 的 edge_strokes 中。同一条边在两个面板出现就会被数两次。这个计数不等于实际网络的边数。只在本工具标记的结构边上检查纯黑、线宽、透明度和一致性。新增边另作一组，按同组颜色和透明度检查。图中的点、填充及历史模板的任意连线不在这项自动检查内。栅格预览边缘会因抗锯齿出现混合像素，判断线色要看矢量属性。

```bash
python scripts/proof.py output/A/figure.pdf --svg output/A/figure.svg --mm 174 --out output/review --strict
```

原始程序还会检查带标记的排名注释与分界线、点和图例是否相撞。单独传入文件时没有源代码的几何信息。外部编辑器若删除了分组标记，需人工核对，不能据此认定检查通过。
