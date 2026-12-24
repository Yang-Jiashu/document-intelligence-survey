# Beyond Correct Answers
### A Survey of Evidence Grounding and Evaluation in Multimodal Document Question Answering

[Read the paper](main.pdf) · [Taxonomy](figure.pdf) · [Score inputs](scores.csv) · [Localization inputs](localization.csv) · [Protocol sources](protocols.csv)

The review draft has eight pages through the conclusion and limitations. References start on page 9. The three appendices cover source selection, quantitative sensitivity checks, and proposed tests of reliance on evidence.

## Build and verify

Run these commands from this directory using TeX Live and Python 3.

```sh
latexmk -pdf -halt-on-error main.tex
latexmk -pdf -halt-on-error figure.tex
python3 check_examples.py
python3 compare_rankings.py
```

For Overleaf use pdfLaTeX and BibTeX with `main.tex` as the root. The full-width comparison table lives in `methods.tex`. The paper and the standalone figure share `taxonomy.tex`. The extra tables and the decision diagram are in `appendix.tex`. The ACL style and bibliography style are copies of the repository templates.

## What the tables measure

- Table 1 covers 21 systems. Its final column names an audit question for each example. Appendix A identifies source studies and distinguishes logged intermediate records from citations in the answer.
- Table 2 compares eleven selected rules. [Protocol sources](protocols.csv) gives a location and a proposed diagnostic for each.
- Table 3 and Figure 3 use constructed regions. [Arithmetic checks](check_examples.py) verifies the examples, the general acceptance conditions, and the answer-threshold counterexample.
- Table 4 compares the published page recall, box recall and box F1 columns in [CiteVQA v2, Table 12](https://arxiv.org/pdf/2605.12882v2#page=22). We retain the reported per-question F1 average. Precision may credit auxiliary regions. The script also compares identical sets of pairs untied on all three measures.
- Tables 5 to 8 reuse the answer and joint columns in [CiteVQA v2, Table 2](https://arxiv.org/pdf/2605.12882v2#page=7) and [DocAttriBench, Table 5](https://www.bmva-archive.org.uk/bmvc/2026/assets/papers/00662.pdf#page=12). Candidate groups follow the headings printed in Table 5 of the latter. The 15 zero-shot rows exclude VISA-7B and the three MAPPET variants.
- [Ranking analysis](compare_rankings.py) compares distinct models within a setting and drops ties in either score at the reported precision. The five-point filter applies only to answer differences. CiteVQA Overall is separate from the three scenarios. DAB counts a pair once per eligible subset. These are descriptive comparisons of published metrics. They cannot isolate the effect of adding an evidence test when the answer metric is also thresholded.
- Selection loss is the best joint score minus the joint score of the answer winner in that same subset and pool. The seven losses have equal weight. The script recomputes all 15 leave-one-out cases and both possible losses in the one answer tie. There are no new model evaluations.

## Bibliography and scope

The 90 cited entries include 86 retained from the earlier 88-work draft, including all [47 selections from the longer report](selected-works.csv). The revision adds SMuDGE, Wallat et al. on citation faithfulness, MultAttnAttrib, and VELD-QA. It removes the separate Donut and Qwen2.5-VL background citations. BibTeX keys can reflect a preprint year or a former title. This is a narrative review. Counts do not estimate how frequent any method or error is.

This directory is independent of the full report's synchronization script. The repository and this editorial README are not anonymous submission materials.
