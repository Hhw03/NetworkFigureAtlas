# 图源核对与引用

截至 2026 年 12 月 29 日，完整索引有 6,894 个互异的 DOI 与图号组合，覆盖 2,755 篇论文、202 种来源标签。公开页可浏览 2,740 篇论文中的 6,810 张图。各来源的数量见 [catalog.json](catalog.json)。

## 2026 年 12 月 29 日新增的[算法框架图](https://hhw03.github.io/NetworkFigureAtlas/#framework)

本批从 25 个来源收录 1,433 篇论文，每篇取一张。期刊图 933 张，从 Europe PMC 题录定位至 PMC 公开版本的 XML 图注和原站文件。会议图 500 张，候选来自 [Paper Copilot](https://github.com/papercopilot/paperlists)、[NeurIPS 2025 题录匹配](https://github.com/prakashkagitha/neurips2025_papers) 和 [arXiv 年度题录](https://huggingface.co/datasets/bluuebunny/arxiv_metadata_by_year)，按题名与作者稿匹配。实际图号和图注取自 arXiv HTML。会议记录的 url 指向会议或 OpenReview 条目，doi 对应 arXiv 预印本，作者稿的图号和许可可能与正式版不同。

按题名和图注初筛，再分批检查缩略图，排除纯结果图、表格与缺少方法信息的示意图。复合图可能同时展示结果。三个子类按图注和题名自动归类，尚未逐篇精读或逐图核验复用授权。文件仅保留原站链接和索引，逐图解码并按 SHA-256 去重，图幅与配色统计基于预览。此次没有采集新增论文的被引量。

## 2026 年 12 月 26 日维护

- 重新读取原有 5,023 个直链，核对解码结果和 SHA-256。89 个首次访问遇到限流的链接在重试后通过。另从 59 份 PDF 检查 177 处定位，对照同版作者稿恢复了 110 个完整插图链接。67 条只有 PDF 定位或独立子图的记录继续保留在索引里。
- 从 82 篇论文的作者稿中另选 261 张。核对正式论文的刊会、题名、作者与 DOI，并按网页上的版本号、图号和锚点记录出处。恢复和新增的 371 个图片链接均复查了响应类型、解码和文件摘要。
- 按缩略图分组浏览，结合低对比度、文字密度和相似图筛查，将 15 张代码、文字表格或界面截图和 2 张重复图留在索引里，退出选图页。未对全部图注逐字复核。与各论文原文相同，少数示意图包含必要的文字或公式。远端资源可能发生变化，加载失败时网页跳过相应图卡，原有收藏仍可追溯。

## 数据与版本

最初从九种来源精选 200 张。随后 5,000 张来自 Europe PMC 检索和 PMC Open Data 版本化全文，经过图注关键词筛选、图像解码、尺寸检查和文件去重。按文章级许可分为 4,952 张 CC BY 和 48 张 CC0。已排除图注明示单独版权的候选。中文标签仅供检索，仍须核对图注及单独署名。

figures-*.jsonl 与 papers-*.jsonl 通过 key 关联。早期记录的 url 是正式论文 DOI 链接，source 是实际读图版本的图注锚点或 PDF 页码。作者稿以 sourceID 标明 arXiv 版本，正式出版图号可能不同。bbox 以 PDF 点为单位。asset 是原站直链，asset_sha256 用于校验下载内容。asset_page 记录作者稿网页图注。许可和证据链接随稿件记录，引用不能替代必要的转载或改编授权。

cites 是核对日采集的 Crossref is-referenced-by-count，indexed 是记录的索引日期。按 DOI 去重后，12 月 26 日的 1,322 篇论文合计被引 137,330 次，中位数 22 次。索引存在滞后，数据库覆盖也有差异。这些数字不表示图被使用的次数。

外部数据各自遵守原始条款。检索来源包括 [Europe PMC](https://europepmc.org/RestfulWebService)、[PMC Open Data](https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/)、[Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/)、arXiv 及 PVLDB。代码和模拟数据独立编写。工作流程参考了 [AgentFigureGallery](https://github.com/Dsadd4/AgentFigureGallery)。正文图稿、论文数据以及读者偏好均未打包。
