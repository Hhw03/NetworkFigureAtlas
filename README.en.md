# Network Figure Atlas

[简体中文](./README.md) · **English**

Network Figure Atlas helps you create figures for complex network research in Codex. Give Codex your research question and data, and it can select visual references from 6,810 figures from research papers and preprints and plot your results in Python.

[**Browse the gallery ↗**](https://hhw03.github.io/NetworkFigureAtlas/) · [Updates and data](https://hhw03.github.io/NetworkFigureAtlas/updates.html) · [Sources and citations](docs/sources.md)

## Updates

**December 29, 2026 · v1.5.0** — The gallery now includes [1,433 new framework diagrams](https://hhw03.github.io/NetworkFigureAtlas/#framework), one per paper. This brings the number of figures available for preview from 5,377 to **6,810** and the number of papers from 1,307 to **2,740**.

| New category | Figures | What to look for |
| --- | ---: | --- |
| [Model architectures](https://hhw03.github.io/NetworkFigureAtlas/#framework?type=模型架构) | 428 | Connections between modules, feature propagation, and multiple branches |
| [Algorithm workflows](https://hhw03.github.io/NetworkFigureAtlas/#framework?type=算法流程) | 894 | Inputs, outputs, training steps, and inference steps |
| [Research workflows](https://hhw03.github.io/NetworkFigureAtlas/#framework?type=研究流程) | 111 | Data collection, processing, and experimental validation |

The 933 journal figures come from Nature (26), Science (3), other Nature journals (687), Science Advances (109), PNAS (106), and Cell Systems (2). The 500 conference figures come from ICCV (178), CVPR (166), ICML (48), ACL (44), NeurIPS (37), and ICLR (27).

Selection began with a review of titles and captions, followed by a visual review of thumbnails in batches. Each figure was assigned to one of the three categories automatically based on its title and caption. For conference papers, previews use the authors’ arXiv manuscripts. Figure numbers and DOIs refer to those versions. The figure inventory also links to the conference papers. Citation counts are not yet available for this release.

[Breakdown by category across 25 sources](https://hhw03.github.io/NetworkFigureAtlas/updates.html#v1-5-0) · [Download the figure inventory (CSV)](https://hhw03.github.io/NetworkFigureAtlas/docs/frameworks-v1.5.0.csv) · [Selection and verification methods](skills/network-figure-atlas/references/provenance.md)

**December 26, 2026** — A review of 5,023 direct links restored 110 previews. This update also added 261 figures from author manuscripts. Another 17 records remain in the archive for traceability and do not appear in the gallery.

## Examples

![Search for community structure, save two reference figures, copy the prompt, and supply an edge list to generate a network diagram and an adjacency matrix](docs/gallery.gif)

**Community structure.** When the karate club split, 11 of the original 78 friendships spanned the two factions. Each black cell in the upper-right block of the adjacency matrix represents one of those friendships.

![The karate club network and its adjacency matrix. Blue and red indicate the observed factions, and black cells mark friendships between them.](examples/community/figure.png)

**Network percolation.** As edges accumulate, the largest connected component grows. The second-largest component first grows and then shrinks. The simulations cover three random graph sizes, with 256 runs per size.

![Fractions of nodes in the largest and second-largest connected components as a function of expected degree for three graph sizes](examples/percolation/figure.png)

**Link prediction.** In a synthetic collaboration network of nine people, a score based on shared collaborators ranks 21 candidate pairs. Three of the top five pairs collaborate in the next period.

![Past collaborations, resource allocation scores, and validation in the next period. Three of the top five predictions are correct.](examples/calibration/measured.png)

## How to use the atlas

1. Open the gallery and click **♡** on figures you want to use as references.
2. Click **Copy for Codex (复制给 Codex)** in the upper-right corner and paste the prompt into Codex.
3. Attach your data or a paragraph from your methods section. Describe what you want readers to notice.

You can also send Codex the following prompt along with your data.

```text
Install and use network-figure-atlas from https://github.com/Hhw03/NetworkFigureAtlas.
Choose figures from the literature that fit my research question and data.
Create my figure and provide editable SVG and PDF files plus the Python source code.
```

## License

The original code in Network Figure Atlas is available under the [MIT License](LICENSE). The original rights holders retain copyright in paper figures, thumbnails, and third-party data. Before citing or reusing a figure, check the [sources and licenses](docs/sources.md) and the permissions for the original paper.
