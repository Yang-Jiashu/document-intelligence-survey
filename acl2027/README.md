# Beyond the Answer
### A Survey of Evidence Grounding in Multimodal Document QA

[Read the paper](main.pdf) · [View the taxonomy](figure.pdf) · [Browse the 47 additional sources](selected-works.csv) · [Inspect evaluation protocols](protocols.csv)

This independent review draft uses eight pages through the conclusion and limitations. The references begin on page 9. The 88 entries in `refs.bib` are cited in the text. The manuscript follows one financial correction through page representation, retrieval, reasoning, and evaluation.

## Build

Run these commands from this directory with a standard TeX Live installation.

```sh
latexmk -pdf -halt-on-error main.tex
latexmk -pdf -halt-on-error figure.tex
python3 check_examples.py
python3 compare_rankings.py
```

For Overleaf, upload this directory and set `main.tex` as the root document with pdfLaTeX and BibTeX. Both the manuscript and the standalone figure use `taxonomy.tex`. Edit that file to revise the drawing. The ACL style and bibliography style are copies of the repository templates.

## Scope of this revision

The 41 references in the first compact draft are joined by 47 selections from the full report's bibliography. The additions cover page representation and grounding (17), retrieval and iterative evidence access (17), and reasoning over tables and text (13). These counts describe the section where each addition is cited. They are not a systematic screening flow or a measure of field prevalence.

`selected-works.csv` retains the source keys for comparison with the full report. Keys can retain a preprint year or an earlier title even when the bibliography cites a later publication. For instance, `wang2024garlic` is cited as PECAN. The source bibliography and the full report have not been edited.

## Evidence and checks

- Table 1 compares selected scoring rules. The accompanying CSV identifies the source passages.
- Table 2 uses constructed inputs. The Python script checks the arithmetic and threshold cases. It does not invoke models or official evaluation software.
- Table 3 reanalyzes published rankings. The source values in [scores.csv](scores.csv) come from [CiteVQA v2, Table 2](https://arxiv.org/pdf/2605.12882v2#page=7) and [DocAttriBench, Table 5](https://www.bmva-archive.org.uk/bmvc/2026/assets/papers/00662.pdf#page=12). CiteVQA uses Ans. and SAA from the same column group. DocAttriBench uses Acc_txt and Acc for each subset, excluding the Avg column. The model groups follow the respective papers.
- [compare_rankings.py](compare_rankings.py) compares every unordered pair within each setting at the displayed precision. It drops ties in either measure and checks how many pairs reverse. The sensitivity analysis keeps answer gaps of at least five points. A separate check restricts DocAttriBench to its 15 zero-shot systems. CiteVQA Overall is a separate column group, never added to its scenarios. DocAttriBench counts pairs once per eligible subset. These comparisons share models and are descriptive. No new model evaluations were run.
- Section 5 proposes tests that still need empirical validation.

This working draft is independent of the full report's synchronization script. Review citations, preprint status, template requirements, anonymization, and AI-assistance disclosures before submission. The repository and this editorial README are not anonymous submission materials.
