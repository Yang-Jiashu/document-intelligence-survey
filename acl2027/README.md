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
```

For Overleaf, upload this directory and set `main.tex` as the root document with pdfLaTeX and BibTeX. Both the manuscript and the standalone figure use `taxonomy.tex`. Edit that file to revise the drawing. The ACL style and bibliography style are copies of the repository templates.

## Scope of this revision

The 41 references in the first compact draft are joined by 47 selections from the full report's bibliography. The additions cover page representation and grounding (17), retrieval and iterative evidence access (17), and reasoning over tables and text (13). These counts describe the section where each addition is cited. They are not a systematic screening flow or a measure of field prevalence.

`selected-works.csv` retains the source keys for comparison with the full report. Keys can retain a preprint year or an earlier title even when the bibliography cites a later publication. For instance, `wang2024garlic` is cited as PECAN. The source bibliography and the full report have not been edited.

## Evidence and checks

- Table 1 compares selected scoring rules. The accompanying CSV identifies the source passages.
- Table 2 uses constructed inputs. The Python script checks the arithmetic and threshold cases. It does not invoke models or official evaluation software.
- Table 3 compares published results within each study. No new model evaluations were run.
- Section 5 proposes tests that still need empirical validation.

This working draft is independent of the full report's synchronization script. Review citations, preprint status, template requirements, anonymization, and AI-assistance disclosures before submission. The repository and this editorial README are not anonymous submission materials.
