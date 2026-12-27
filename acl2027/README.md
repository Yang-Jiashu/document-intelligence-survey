# Beyond Correct Answers
### An Evidence-Centric Survey of Multimodal Document Question Answering

[Review PDF](main.pdf) · [Taxonomy](figure.pdf) · [Capability matrix and sources](capabilities.csv) · [Protocol sources](protocols.csv) · [Reference mapping](selection.csv)

The main text, conclusion and limitations occupy eight pages. References start on page 9. Appendix A compares related work and explains selection and coding. Appendix B reports quantitative sensitivity checks. Appendix C derives the coverage rules and proposes tests of reliance on evidence. Appendix D places reasoning and retrieval in historical context.

## Reading the survey

Section 1 relates multimodal document QA to earlier surveys of document encoding, retrieval and evidence management. Figure 1 on page 2 reproduces the 54-work [page reading timeline](reading.pdf). Figure 5 in Appendix D on page 19 is the companion [document reasoning and retrieval timeline](using.pdf). Both are the original vector graphics from pages 3 and 4 of [Beyond OCR](../docs/paper.pdf) (Git blob `0659f10f3c3ec08247393a7519df49b0cc434637`) with fonts embedded. The historical selections and first public paper dates in the timelines belong to that report. They are separate from this survey's bibliography of 90 works.

In both the paper and the standalone timelines, clicking a name opens its source paper. Clicking the year under a highlighted name opens the weight release. The first timeline has 54 paper and 26 release links. The second has 54 paper and 16 release links. The two sets of links are restored on inclusion by `reading.tex` and `using.tex`, since pdfLaTeX normally drops link annotations on imported pages.

Figure 3 on page 4 reuses the [original financial example](../doc/figs/fig13.pdf) with embedded fonts in [fig13.pdf](fig13.pdf). The table on page 12 and Note 7 on page 13 of the constructed report supply the inputs. The calculation on the right is the reference solution. Appendix C specifies which parts a model would see in the proposed tests.

Section 2 introduces source locations, claim support and answer-level annotations. Section 3 presents a taxonomy of operations. A system may perform more than one operation, or revisit the same operation. Figure 2 on page 3 adapts the horizontal layout, branch colors, braces and bulleted groups of the [earlier whiteboard taxonomy](../figs_by_qixingyu/fig11.pdf). The new tree uses the four operations below and gives 26 examples across 13 subcategories, citing 24 works. For evidence location the citations refer to evaluations of the named models.

| Section | Operation | Question |
| --- | --- | --- |
| 3.1 | Evidence representation | Does the encoding preserve the link from a value to its row, year and note? |
| 3.2 | Evidence acquisition | Do both the table and the revision reach the reader? |
| 3.3 | Evidence reasoning | Does the calculation use the revised value? |
| 3.4 | Evidence verification | What can an evaluator check from the submitted records? |

Figure 6 in Appendix D illustrates the three retrieval structures in Section 3.2. The [vector artwork](retrieval.pdf) reproduces Figure 11 of [Beyond OCR, page 25](https://yang-jiashu.github.io/document-intelligence-survey/paper.pdf?v=20261121-affiliations#page=25) from [fig06.pdf](../doc/figs/fig06.pdf) with embedded fonts. Figure 16 of that report informed the layout of Table 3, which reports the CiteVQA reanalysis.

Section 3.5 compares the records exposed by different methods in Table 1. Section 4 discusses applications and benchmarks, including a controlled comparison of two scoring rules. Section 5 analyzes model selection on CiteVQA and DocAttriBench. Section 6 discusses open research problems. Appendix B includes the bounds on joint pass rates and Appendix C defines the sufficient-evidence criterion.

## Build and reproduce

Run from this directory with TeX Live and Python 3.9+.

```sh
latexmk -pdf -halt-on-error main.tex
latexmk -pdf -halt-on-error figure.tex
python3 check_examples.py
python3 compare_rankings.py
```

On Overleaf use pdfLaTeX and BibTeX with `main.tex` as the root. The financial illustration is included through `overview.tex`. The paper and standalone taxonomy share `taxonomy.tex` and `refs.bib`. Both builds use BibTeX for author and year labels. The full-width capability matrix is in `methods.tex`. The additional tables and decision diagram are in `appendix.tex`. The ACL style and bibliography style come from the repository templates.

To check paragraph endings in the numbered review layout, install PyMuPDF and run `python3 check_tails.py main.pdf --threshold 50 --display`. The script measures the width of the final rendered line against the available width for each paragraph and caption. The threshold excludes headings, bibliography entries, table cells and displayed math. Lines before a display are printed separately. Recheck the paragraph and caption counts if the layout or template changes.

## Evidence and protocols

- Table 1 codes 21 specific settings. A denotes the answer, L a location, S a link for checking support, and C an executable computation. D is a direct output and I an intermediate record. Set denotes a whole-answer box collection, NR an undocumented record and -- a check outside the task. [The source ledger](capabilities.csv) records the cited key, URL, locator and qualification behind each row. The codes describe access to a record. They do not certify correct content or universal model support.
- Table 2 compares eleven selected rules. [Protocol sources](protocols.csv) gives a source location and a possible diagnostic for each.
- Table 4 and Figure 4 use constructed regions. The [arithmetic checks](check_examples.py) verify the examples, the general acceptance conditions and the answer-threshold counterexample. The paired edits in Appendix C remain proposals.

## Published scores and model choice

[Reanalysis code](compare_rankings.py) reads [localization.csv](localization.csv) and [scores.csv](scores.csv) without network access or new inference. It uses printed decimal scores and checks the main results with assertions.

- Table 3a compares page recall, box recall, box precision and box F1 in [CiteVQA v2, Table 12](https://arxiv.org/pdf/2605.12882v2#page=22). It uses the same unordered pairs untied on all four metrics in each setting. The published F1 averages are retained. The code also reports comparisons with pairwise tie removal.
- Table 3b follows the 26 Overall pairs for which the page recall and box recall leaders differ. The script joins the models by name to [CiteVQA v2, Table 2](https://arxiv.org/pdf/2605.12882v2#page=7) and records which leader wins on answer score and on Strict Attributed Accuracy (SAA). Eleven pairs favor the page leader on both and ten favor the box leader on both. Four switch from page to box, and the sole answer tie favors the box leader on SAA. These are survey calculations on published rounded scores. SAA itself uses box recall.
- Tables 5, 6 and 8–12 use answer and joint columns from [CiteVQA v2, Table 2](https://arxiv.org/pdf/2605.12882v2#page=7) and [DocAttriBench, Table 5](https://www.bmva-archive.org.uk/bmvc/2026/assets/papers/00662.pdf#page=12). CiteVQA Overall is separate from its three scenarios. DAB pairs count once per eligible subset. A strict reversal requires opposite orderings with neither score tied. The five-point filter applies to the answer gap only.
- Selection loss is the best joint score minus the joint score of the answer winner in the same pool and subset. Means weight the seven DAB subsets equally. A joint co-winner incurs zero loss. The 15 zero-shot rows follow DAB Table 5 headings. The script adds VISA-7B and each MAPPET variant individually and repeats selection after removing each zero-shot model in turn.
- For near-ties, the eligible set includes all systems at most the indicated number of answer points from first. Table 6 averages the smallest and the largest eligible losses separately. These are bounds over possible selections, without a sampling or tie-breaking distribution.
- Table 12 selects one fixed model per criterion on six subsets and reports the signed joint-score difference on the seventh. The holdout affects selection only. Both picks remain unchanged across folds. All differences use unrounded means before display rounding.

## Review scope

Table 7 contrasts the focus of five earlier surveys and two studies on ranking or selection with this narrative review. [The citation map](selection.csv) links the 90 references to the original bibliography and the first section or subsection citing each work in the text or a table, excluding diagram labels. Of 423 source keys, 72 match by key and another four by title after retaining only lowercase ASCII letters and digits. The remaining 14 cited entries are additions. Two original pairs share normalized titles. A key match can preserve an updated title. The ledger records both titles and does not imply systematic screening of every source. All [47 selections from the earlier report](selected-works.csv) remain cited.

This directory is independent of the full report's synchronization script. The repository and this editorial README are not anonymous submission materials.
