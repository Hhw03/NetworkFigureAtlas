# 1.0 数据说明

索引含 5,200 个不同的 DOI 与图号组合，涉及 1,240 篇论文、181 种来源标签。首批 200 张是人工选图。其余 5,000 张经 Europe PMC 论文检索、PMC Open Data 版本化全文和插图链接核对、图注关键词筛选及图片解码、尺寸、SHA-256 去重后入选。自动生成的中文主题与图型是检索提示，不能代替阅读原图。按文章级许可筛选新增来源，共 4,952 张 CC BY，48 张 CC0。排除了图注中有明显单独版权提示的候选，仍须逐图查看原文。
    
按需求使用 scripts/atlas.py，避免把整个索引载入模型上下文。figures-*.jsonl 用 key 关联 papers-*.jsonl。source 指定实际版本、页码或图锚点，url 指向正式发表 DOI。bbox 是 PDF 页面上的点坐标。asset_sha256 仅用于核对从公开档案取得的图片。cites 为截至 2026-12-26 采集的 Crossref is-referenced-by-count，indexed 是记录的索引日期。按论文去重合计 134,287，中位数 23，存在索引滞后和数据库覆盖差异。该统计不反映图片使用次数。

外部数据各自遵守原始条款。检索来源包括 [Europe PMC](https://europepmc.org/RestfulWebService)、[PMC Open Data](https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/)、[Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/)、arXiv 及 PVLDB。代码和模拟数据独立编写。工作流程参考了 [AgentFigureGallery](https://github.com/Dsadd4/AgentFigureGallery)。正文图稿、论文数据以及读者偏好均未打包。
