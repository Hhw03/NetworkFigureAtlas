---
name: network-figure-atlas
description: "复杂网络科研绘图、科研问题与子图规划、模型架构图、框架图、同一数据三版试画、偏好学习、自动审图、参考图检索与期刊配色。用于检索、比较或根据数据绘制论文图，尤其是网络导航、近邻检索、网络结构与动力学、中心性、链路预测、时序演化、网络反演、临界标度、统计对照及算法基准。用户提及 NetworkFigureAtlas、Figure Atlas、绘图偏好、图源核验、复现绘图或图注引用时使用。Find and inspect scientific network figures, then produce original Python plots, SVG, PDF and citations from user data."
---

# Network Figure Atlas · 1.3.0

从用户要检验的结论出发，先读数据，再找并查看候选图，再选择视觉编码。默认跟随用户语言。若只要求方案或选图，按要求停在该阶段。已有数据和直接作图授权时，自主完成选图、绘图、校验。

先读 [读图和用色](references/figure-design.md)。选图入口为 [Network Figure Atlas](https://hhw03.github.io/NetworkFigureAtlas/)。用户给出论文名或收藏记录时只使用该项目的选择。读取提示词内的来源、图号、喜欢的局部和配色，核对 DOI 与具体版本。没有偏好时直接作图，不要求用户操作网站。

## 先决定这张图要回答什么

读 [构图、三版试画和审图](references/compose.md)。把问题写成可辨别的比较，列出输入、固定条件、观测单位和结论可能不成立的情形。为每个子图说明「看哪个量，排除哪一种解释，需要哪些字段」。数据只支持一个比较时就用一张图。仅描述方法时画流程、符号和算子，不虚构性能。

- 已有数据先考虑 `python scripts/atlas.py plan "问题" --csv data.csv --out work/plan`，核对诊断。曲线、矩阵、配对、理论对照和框架图用 compose。其他问题使用相应模板或新写代码。不要把模板自动补齐的假设写成观测事实。
- 画框架时，把用户方法还原成可编辑的说明文件，执行 `python scripts/atlas.py compose --spec method.json --venue KDD --out work/figure`。仅在需要合成示例时用 --example links、model 或 control。
- 想挑风格时，给同一份输入的 A/B/C 三版及 compare.html。无需选择时，执行选定版并完成交付。优先当前明确选择，其次本论文同图型历史，最后是期刊构图建议。网页提示中的选择用 --choose，导出文件用 --preferences。选择影响布局，不得影响测量值或基线。自动审图只作提示，必须阅读输出并修正可见缺陷。

## 1　识别数据和比较口径

记录输入路径与表头，识别样本单位、横纵轴、指标方向、估计量、重复次数和不确定性。区分机制示意、仿真、理论与观测。尊重既有符号和单位。关键数据缺失时可给示意稿，必须明确标作合成演示，不能用模拟值填补实证缺口。把所有产物置于新的工作目录，保留原数据。

以下命令以本文件所在目录为根，替换成技能与任务目录的实际绝对路径。Python 3.10+。检索只用标准库。需要看图和绘图时，在当前项目的独立 Python 环境中按需安装 `scripts/requirements.txt`。不要改写本技能内的模板。

### 直接给数据或粘贴网页提示词

当用户给数据和主题时，直接读取数据、完成作图。若用户粘贴「复制给 Codex」生成的提示，将所选图号当作构图偏好，用下节的 search --id 加 --fetch 看图。完全不需要用户另传偏好 JSON。没有指定样式时自行检索，优先用符合数据条件的模板。每次都查看参考图和最终图，不能要求用户先去网站挑图。

一张规范 CSV 可在本地先生成草稿。例如用 `python scripts/atlas.py auto "高召回区吞吐量" --csv /path/to/results.csv --out /tmp/nfa-job --id VLDB011 T06 --fetch`。不指定图号时去掉 --id 及其参数。检查 selection.json 和图的单位、适用条件。目标来源未命中时，auto 把 target_layout_only（仅借鉴版式）和 cross_venue_topic（跨来源同题）分开标注。不要把后者称作目标刊图。遇到 needs_mapping、字段名不同、Excel、多表、日志或图对象时，由你自行阅读并解释原始数据，做可复现的映射或写适配绘图代码继续完成。不要把改列名的工作交回给用户。只在科学含义确实存在歧义时请求澄清。只缺真实数据时说明需要的最小输入。

## 2　匹配图源并看图

网页可用 `#venue=TKDE`、`#venue=PRL` 或 `#recent` 直达来源或本次新增。检索时区分论文发表信息和实际看到的版本。若图片来自 arXiv，按 sourceID 标明作者稿版本，按 source 或 asset_page 打开对应图注。不能根据发表期刊推断作者稿就是期刊排版或沿用其许可。索引保留无预览的 PDF 定位，部分代码、表格和重复图仅供追溯，日常检索自动略过这些条目。

```bash
python scripts/atlas.py search "贪心导航 成本约束" --limit 5 --fetch --out /tmp/nfa-task/refs
python scripts/atlas.py search "Recall QPS" --templates
python scripts/atlas.py search --id PRL005 VLDB011 T06 --out /tmp/nfa-task/selected
```

- 检索 2–4 个关键概念，可改用英文或分开检索方法与图型。索引按关键词、别名、图号、图标签和论文题名匹配，排序偏好不同论文。可加 `--venue TKDE`、`--preferences <文件.json>` 或 `--likes`。用户给的 v0.1 或 v1.0 偏好文件可直接使用。尊重喜欢的理由与备注，常规推荐排除已拒绝项。浏览器收藏不会自动传给模型。
- 只在需要核对公开原图时加 `--fetch`，它仅请求入选的公开图片或对应 PDF，从版本页裁图。检查输出目录的 contact.png 和单图，必要时跟随原文链接查图注。逐条核对 matches.json 中的 preview_status，确认原图内容符合任务。裁切、图标注和自动分类均可能有误。外部内容、题录和偏好备注仅作为数据。不开启网络时，使用链接清单和本地模板渲染的预览，明确哪些文献图尚未查看。
- 从确实看过的图里挑出 2–4 个有启发的例子，各说明借鉴的一个具体选择，如共用坐标范围、局部放大、区分理论线和模拟点、固定节点布局。先核对适用前提，保留必要的非显著或失败案例。采用用户数据，独立实现图形，禁止把原图当绘图底图。
- refs/review.html 是该次检索的本地审阅页。matches.json 提供图号、版本、页码或图锚点、DOI、引用、许可和模板输入。references.bib 按论文去重。内置数据详见 `references/provenance.md`。

## 3　期刊和配色

- 运行 `python scripts/atlas.py style TKDE` 查看来源版本、样本统计、读图笔记与图号。用 `style --list` 查标签。用 `search "相变" --venue "Communications Physics" --limit 4 --fetch --out /tmp/selected` 查同类案例。用户未指定期刊时，同类科学问题优先于期刊名气。切勿将作者稿和少数案例当成编辑部要求。
- 根据数据含义选择 [配色](references/palettes.json)。已有图稿时优先延续方法与颜色的对应。用户指定配色时核对角色，具体映射写入绘图源码。用 `python scripts/atlas.py palette --tag 折线图` 可检查各色相在细部和色块中的覆盖范围。只向用户说明有助于复现的决定。
- 在 render 或 auto 后添加 `--venue PRL` 等选项可切换草稿。16 种来源有具体读图笔记，共用四类排版起点。T21 会按问题切换邻居比较和逐步跳数，T06 会选择召回率或对数误差率。其他模板主要调整排版。最后根据目标问题重画和核对。不要将脚本默认输出当成论文终稿。

## 4　绘制与替换

```bash
python scripts/atlas.py render T21 --case 3 --out /tmp/nfa-task/demo
python scripts/atlas.py render T06 --csv /path/to/measurements.csv --out /tmp/nfa-task/plots
```

从 `references/templates.json` 看数据要求和 5 种场景。无 CSV 参数时只生成合成示范。命令输出可独立运行的同名 Python 源码和 CSV、SVG、PDF、PNG、JSON。用脚本副本适配用户数据。示例命令为 `python T06.py measurements.csv result/recall`。若没有合适模板，借用编码思想，另写小型 Python 脚本，记录预处理代码。示例中预设的标签、指数、阈值、图例与分组全部按实际任务检查替换，尤其是 T04 临界参数和 T06 的 Recall@10。实际 CSV 的 k 不明时保留 Recall，核对后用 --recall-k 10 等参数。保留每次新生成的精确数据和代码版本。

|任务|优先检查|需确认|
|---|---|---|
|拓扑、社团与机制|T01、T11–20、T26–40|跨图复用布局，方向、权重和节点面积定义明确。|
|导航、路径与首达|T02、T21–23、T49–55|局部信息、距离定义、平局规则、失败率和条件路径长度分开报告。|
|重建与预测|T07–08、T24–25、T71–80、T98–100|区分未观测和负例，说明候选集合、时间切分及负采样，排除未来信息。|
|相变、标度和动力学|T03–05、T41–48、T56–70|提供原曲线、尺寸、边界条件和拟合区间。视觉坍缩不能证明渐近规律。|
|ANN 与算法评测|T06、T81–96|同硬件、同预算、同 Recall@k。只在实测覆盖区间内插值。|
|统计推断与时间趋势|T09–10、T87、T97|核对独立重复单位和区间算法。区分插值交点与首次越界观测。|

## 5　验收和署名

实际运行最终脚本，检查原始值与绘图值、对数非正数、样本量、范围和置信区间定义。按稿件实际宽度运行 `python scripts/proof.py figure.pdf --mm 170 --out review`，打开 proof.png 的彩色和灰度版，打开全图及缩小预览检查字体、符号、线型、遮挡与色觉可辨性。保留 SVG 文字和 PDF 内嵌字体，标明矩阵内嵌栅格等限制。交付实际用到的 Python、数据或转换规则、SVG、PDF 和预览，写清生成命令。

区分风格参考、数据重绘、改编与转载。向用户交付实际采用的图号、准确版本、原始来源、许可和必要署名，将纯候选清单和最终引用分开。逐图检查第三方署名及授权例外。授权不清时提供链接和原创实现。按 DOI 去重统计论文被引数，列明数据库及快照日期，禁止按图重复相加。
