# Network Figure Atlas · v1.0

用自己的数据绘制复杂网络论文图。项目包含 5,200 条图源、1,240 篇论文、100 个 Python 绘图模板与 500 组独立的合成输入，每个模板可重放五个场景。检索和绘图在本地完成。预览论文图时才访问公开的原始资料。

![合成网络中的一次贪心绕行](examples/navigation/routes.svg)

[查看完整演示](examples/navigation/README.md)　·　[查看任务与表头](skills/network-figure-atlas/references/templates.json)　·　[核对来源与权利](skills/network-figure-atlas/references/provenance.md)

## 直接交给 Codex

将整个项目所在文件夹交给 Codex，或者给出 GitHub 地址。可直接复制下面这段话。

> 请读取 NetworkFigureAtlas 项目中的 skills/network-figure-atlas/SKILL.md，按其中的指引查看实际参考图，用我附上的数据和研究主题直接完成绘图。自动适配字段，先核对比较口径与单位。交付 SVG、PDF、PNG、可复跑的 Python 源码和引用清单。

也可以双击本地 index.html，选择喜欢的模板，点击「复制给 Codex」，粘贴后带上你的数据和主题。网页预览为 100 个模板的第一组数据，点击图片可多选。无选择时由 Codex 自动判断。网页选择只保存在当前浏览器。

## 安装或直接运行

只需复制完整的 `skills/network-figure-atlas`。本地安装可执行 `python install.py`，复制到用户的 `.agents/skills` 目录。加 `--project .` 可只装在当前仓库。已有同名目录会保留，不会被自动覆盖。安装脚本不访问网络。也可在本项目根目录直接使用下面的命令。

```bash
python -m pip install -r skills/network-figure-atlas/scripts/requirements.txt
python skills/network-figure-atlas/scripts/atlas.py doctor
python skills/network-figure-atlas/scripts/atlas.py search "贪心导航 成本约束" --fetch --out outputs/refs
python skills/network-figure-atlas/scripts/atlas.py auto "导航路径" --csv examples/navigation/T21.csv --id PRL001 --out outputs/nav
python skills/network-figure-atlas/scripts/atlas.py render T06 --case 2 --out outputs/ann
```

要求 Python 3.10 以上。无网络时去掉 --fetch 即可查题录和模板。--fetch 会下载入选的原始图像或从对应 PDF 页裁图，生成本地 contact.png、review.html、matches.json 和按 DOI 去重的 references.bib。查看 preview_status 区分已取图和不可用条目。单图授权和第三方署名需要回原文核实。不要提交下载的图片、个人偏好或研究数据。

auto 根据 CSV 表头和主题匹配模板，生成需要复核的草稿。任意表格的预处理、单位检查和模型选择由 Codex 结合实际任务完成。遇到 needs_mapping 时根据实际语义编写转换代码，不会悄悄切到演示数据。render 可用 --csv 代替 --case。导出同名 .py、.csv、.svg、.pdf、.png 及溯源 .json，复制生成的代码和 CSV 到任意目录即可再次执行。路径与计算均可编辑，矩阵等密集对象可能为栅格。

## 数据范围

首批 200 张人工选图保留原编号，含 Communications Physics、IEEE TKDE 等九种来源。扩充的 5,000 张按关键词和质量规则筛选，依据 PMC 正文许可选择 CC BY 或 CC0 文章，配套版本锚点、图号、可读图片与校验值。自动标签用于定位，具体内容以读图为准。5,200 张不含演示图。Crossref 论文被引快照采集于 2026-12-26，按 DOI 去重。单篇被引数不等同于单张图的复用次数。项目未分发第三方论文插图。

## 与 AgentFigureGallery 一起用

选图和偏好设计参考 [Dsadd4/AgentFigureGallery](https://github.com/Dsadd4/AgentFigureGallery)。运行 `python tools/build_pack.py --out outputs/pack` 可在本地渲染全部 500 个演示并生成 reference_candidate_index.v1 索引。只试几个例子可加 --limit 5。兼容包只含原创模板和合成输入，论文图保留为独立的引用索引。为适配读取器设置的统一质量字段不代表审美评分。

界面参考 [getdesign.md 的 Gemini 设计分析](https://getdesign.md/gemini/design-md)。代码不依赖第三方设计文件，不包含品牌标识。
