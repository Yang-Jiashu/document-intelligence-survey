# Beyond Correct Answers
### An Evidence-Centric Survey of Multimodal Document Question Answering

[Review PDF](main.pdf) · [Taxonomy](figure.pdf) · [Capability matrix and sources](capabilities.csv) · [Protocol sources](protocols.csv) · [Reference mapping](selection.csv) · [Bibliographic checks](reference-audit.csv)

The main text, conclusion and limitations occupy eight pages. References start on page 9. Appendix A compares related work and explains selection and coding. Appendix B reports quantitative sensitivity checks. Appendix C derives the coverage rules and proposes tests of reliance on evidence. Appendix D links the timeline entries to their sources and illustrates three retrieval structures. Appendix E gives diagnostic questions, identifies the provenance of the tables and checks sensitivity to score differences and thresholds.

## Reading the survey

Section 1 distinguishes the records available to a reader from the architectures that manage evidence across pages. Section 3.5 contrasts a page reference that can disappear from the final answer in DocLens with a link that can survive in the answer and disappear in scoring. Exchanging two sentence citations preserves their union and can break both claim-to-source links. Section 5 measures pairwise ranking reversals and the cost of choosing by answer quality within a fixed candidate pool. Figure 1 on page 2 places 30 [models and systems](reading.pdf) along the scroll from [Beyond OCR](../docs/paper.pdf), Figure 2. Read the rows right, left and right, taking the upper entry in each pair first. The timeline reuses the decorative ribbon and [selected logos](logos/README.md). Each entry shows a project, family or organization mark beside the name. The symbol after each name and the background color identify the operation illustrated in Sections 3.1–3.4. The symbols also distinguish the roles in grayscale. Table 15 lists the corresponding uses and dates. A single role highlights the example's use in the survey. A model can perform several operations.

Click a name or logo to open the corresponding paper. [Timeline data](timeline.csv) gives the dates, roles, arXiv identifiers and bibliography keys. Table 15 in Appendix D maps the 30 entries to 28 of the 90 cited studies. Dates refer to the first arXiv submission of the cited study. GPT-5.4 and Gemini 3.1 Pro Preview use the date of CiteVQA. VISA-7B and MAPPET-8B use the date of DocAttriBench. These dates can differ from model release dates.

[Figure 3 on page 4](fig13.pdf) redraws the [original financial example](../doc/figs/fig13.pdf) as a two-page report. The table on page 12 and Note 7 on page 13 supply the inputs. Correcting profit from 96 to 104 changes the increase in margin from three to two percentage points. The bottom row holds the two-point answer fixed and varies the citations. Appendix C withholds the reference calculations and citation checks in the proposed tests.

Section 2 distinguishes a claim and its cited sources from the content they provide. It defines B as the percentage passing the answer check and J as the percentage passing both checks. With common weights, B − J is a share of all evaluated questions. Section 2 crosses answer correctness with whether the supplied sources suffice to recover the reference answer. The values +2 pp and +3 pp describe two possible changes in operating margin. The same complete set of sources can enable a reader to correct an erroneous claim. A box match alone cannot certify support or model reliance. Section 3 presents a taxonomy of operations. A system may perform more than one operation, or revisit the same operation. [Figure 2 on page 3](figure.pdf) keeps the branching structure of the [earlier whiteboard taxonomy](../figs_by_qixingyu/fig11.pdf). Its four questions connect the operations to the financial example in Figure 3. It groups 26 rows under 13 subcategories and cites 24 studies. Names and logos open the papers. In the review PDF, the author and year link to the bibliography. For the two model pairs under evidence location, the references point to their evaluations.

| Section | Operation | Question |
| --- | --- | --- |
| 3.1 | Evidence representation | Does the encoding preserve the link from a value to its row, year and note? |
| 3.2 | Evidence acquisition | Do both the table and the revision reach the reader? |
| 3.3 | Evidence reasoning | Does the calculation use the revised value? |
| 3.4 | Evidence verification | What can an evaluator check from the submitted records? |

Figure 5 in Appendix D illustrates the three retrieval structures in Section 3.2. The [vector artwork](retrieval.pdf) reproduces Figure 11 of [Beyond OCR, page 25](https://yang-jiashu.github.io/document-intelligence-survey/paper.pdf?v=20261121-affiliations#page=25) from [fig06.pdf](../doc/figs/fig06.pdf) with embedded fonts. Figure 16 of that report informed the layout of Table 3, which reports the CiteVQA reanalysis.

Section 3.5 compares the records exposed by different methods in Table 1. Section 4 discusses applications and benchmarks, including a constructed example comparing two scoring rules. Section 5 analyzes model selection on CiteVQA and DocAttriBench. Section 6 derives a conditional bound on box-check failures from published aggregate scores. Appendix B includes the bounds on joint pass rates and Appendix C defines the sufficient-evidence criterion.

## Build and reproduce

Run from this directory with TeX Live and Python 3.9+.

```sh
latexmk -pdf -halt-on-error main.tex
latexmk -pdf -halt-on-error figure.tex
pdflatex -halt-on-error -jobname=fig13 report-example.tex
python3 check_examples.py
python3 compare_rankings.py
```

To edit the timeline, update `timeline.csv` and run `python3 build_timeline.py` before compiling the manuscript. This optional step needs PyMuPDF, ReportLab, Ghostscript and the original `../docs/paper.pdf` (Git blob `0659f10f3c3ec08247393a7519df49b0cc434637`). To supply a different path to that PDF, pass it as the first argument. The script generates the vector artwork in `reading.pdf`, the links for pdfLaTeX in `reading.tex` and the rows of Table 15 in `using.tex`.

On Overleaf use pdfLaTeX and BibTeX with `main.tex` as the root. The manuscript and the standalone financial illustration share the TikZ source in `overview.tex`. The paper builds directly from this source, with no separate graphics build required. The paper and standalone taxonomy share `taxonomy.tex` and `refs.bib`. Both builds use BibTeX for author and year labels. The full-width capability matrix is in `methods.tex`. The additional tables and decision diagram are in `appendix.tex`. The ACL style and bibliography style come from the repository templates.

To check paragraph endings in the numbered review layout, install PyMuPDF and run `python3 check_tails.py main.pdf --threshold 50 --display`. The script measures the width of the final rendered line against the available width for each paragraph and caption. The threshold excludes headings, bibliography entries, table cells and displayed math. Lines before a display are printed separately. Recheck the paragraph and caption counts if the layout or template changes.

## Evidence and protocols

- Table 1 codes 21 specific settings. A denotes the answer, L a location, S a link for checking support, and C an executable computation. D is a direct output and I an intermediate record. Set denotes a whole-answer box collection, NR an undocumented record and -- a check outside the task. [The source ledger](capabilities.csv) records the cited key, URL, locator and qualification behind each row. The codes describe access to a record. They do not certify correct content or universal model support.
- Table 2 compares eleven selected rules. [Protocol sources](protocols.csv) gives a source location and a possible diagnostic for each.
- Table 4 and Figure 4 use constructed regions. The [arithmetic checks](check_examples.py) verify the examples, the general acceptance conditions and the answer-threshold counterexample. The paired edits in Appendix C remain proposals.

## Published scores and model choice

[Reanalysis code](compare_rankings.py) reads [localization.csv](localization.csv) and [scores.csv](scores.csv) without network access or new inference. It uses printed decimal scores and checks the main results with assertions.

- Table 3a compares page recall, box recall, box precision and box F1 in [CiteVQA v2, Table 12](https://arxiv.org/pdf/2605.12882v2#page=22). It uses the same unordered pairs untied on all four metrics in each setting. The published F1 averages are retained. The code also reports comparisons with pairwise tie removal.
- Table 3b follows the 26 Overall pairs for which the page recall and box recall leaders differ. The script joins the models by name to [CiteVQA v2, Table 2](https://arxiv.org/pdf/2605.12882v2#page=7) and records which leader wins on answer score and on Strict Attributed Accuracy (SAA). Eleven pairs favor the page leader on both and ten favor the box leader on both. Four switch from page to box, and the sole answer tie favors the box leader on SAA. These are survey calculations on published rounded scores. SAA itself uses box recall.
- Tables 5, 6 and 8–14 use answer and joint columns from [CiteVQA v2, Table 2](https://arxiv.org/pdf/2605.12882v2#page=7) and [DocAttriBench, Table 5](https://www.bmva-archive.org.uk/bmvc/2026/assets/papers/00662.pdf#page=12). CiteVQA Overall is separate from its three scenarios. DAB pairs count once per eligible subset. A strict reversal requires opposite orderings with neither score tied. Table 8 applies its five-point filter to the answer gap only. Figure 6a instead filters both recall gaps on the 188 pairs in Table 3a.
- Selection loss is the best joint score minus the joint score of the answer winner in the same pool and subset. Means weight the seven DAB subsets equally. A joint co-winner incurs zero loss. The 15 zero-shot rows follow DAB Table 5 headings. The script adds VISA-7B and each MAPPET variant individually and repeats selection after removing each zero-shot model in turn.
- For near-ties, the eligible set includes all systems at most the indicated number of answer points from first. Table 13 averages the smallest and the largest eligible losses separately. These are bounds over possible selections, without a sampling or tie-breaking distribution.
- Table 12 selects one fixed model per criterion on six subsets and reports the signed joint-score difference on the seventh. The holdout affects selection only. Both picks remain unchanged across folds. All differences use unrounded means before display rounding.

### Reading the score comparisons

- Table 6 compares the two leaders among the same 20 CiteVQA candidates. Selecting GPT-5.4 by mean answer score instead of Gemini-3.1-Pro-Preview by Strict Attributed Accuracy (SAA) costs 14.3, 22.8 and 16.5 SAA points in the three settings. The separately reported Overall row gives 17.0 points. It reuses those questions.
- DAB retains examples linked to a single page and filters ambiguous attributions (§3.4). The SlideVQA and MMLongBench-Doc results refer to the DAB subsets. They do not measure performance on the full original tasks or on the constructed two-page report.
- Appendix B.4 enumerates all 3,876 pools of 15 candidates from the same 19 DAB rows. The minimum, next distinct value, median and maximum mean losses are 0.11, 3.04, 8.47 and 19.47 points. Only the original zero-shot pool attains the minimum. The summaries hold under either tie rule in the 14 pools with tied answer leaders.
- Table 14 assumes a common set of questions and weights for mean answer accuracy A and joint pass rate J on a 0–100 scale. If B is the answer pass rate, B − J is the share passing answers and failing boxes. With nearest-tenth rounding, max(0, 2A − 100 − J − 0.15) lower-bounds this share in percentage points. The bound is positive for 48 of 133 cells. It concerns a single model and cannot determine how much of a change in rank comes from the evidence check.

### What can be reproduced from the published tables

- Table 8 separates the split sizes reported in each benchmark’s Table 1 from the eligible model-pair counts in each comparison. CiteVQA covers 1,897 questions. The seven DAB test subsets contain 10,535 questions. These totals describe the benchmarks. The exact number of scored answers per model may differ.
- In the [DocAttriBench protocol](https://www.bmva-archive.org.uk/bmvc/2026/assets/papers/00662.pdf#page=10), text similarity must exceed 0.5 and numerical answers match exactly. Matching follows descending IoU with IoU > 0.5. More than half the reference spans must match and box F1 must exceed 0.5 for joint credit. CiteVQA uses IoU ≥ 0.5 for box recall and allows either relevance or crucial recall to satisfy its attribution criterion.
- For each subset and each pool we keep the source settings fixed and compare the reported answer mean and joint pass rate. We do not change the document, rerun a model, or assume identical input resolutions. Appendix C proposes separate tests with edited evidence.

### Additional checks in Appendix E

- The main analysis keeps the published CiteVQA Overall scores. In a separate check, `scenario_check` weights each of the three scenario scores by 987, 487 and 423. Seed2.0-Pro’s SAA is 43.68 to two decimals, versus 44.1 reported Overall. Rounding each recomputed score to the table’s precision before ranking gives the same answer and joint leaders and the same two counts, 26/188 and 40/188. The calculation does not identify the original aggregation weights.

- Figure 6a reuses the 20 CiteVQA models. The page and box recall orderings differ for 26/188 pairs. Restricting both gaps to at least 1, 2, 3, 4 and 5 points gives 17/176, 12/161, 7/144, 3/128 and 2/118. Deleting one model at a time gives rates between 21/169 and 26/169 under the original tie filter. Different pairs share models and evaluation items. These checks describe the published table. There is no bootstrap over model pairs.
- Figure 6b uses the same 133 DAB cells as Table 14. It counts cells where the published means force a positive lower bound on the share exceeding a stricter answer threshold while failing the original box criterion. At cutoffs 0.50, 0.55, 0.60, 0.65 and 0.70, the counts are 48, 41, 30, 11 and 0. A zero lower bound leaves the true rate unknown. Item-level scores are required to rescore the benchmark at a new cutoff.
- The diagnostic questions in Table 16 refer to the constructed financial example. The public aggregates used here cannot reveal which documents or answer types account for any observed gap. We do not report item-level confidence intervals, significance tests or human failure labels.

## Review scope

Table 7 contrasts the focus of five earlier surveys and two studies on ranking or selection with this narrative review. [The citation map](selection.csv) links the 90 references to the original bibliography and the first section or subsection citing each work in the text or a table, excluding diagram labels. Of 423 source keys, 72 match by key and another four by title after retaining only lowercase ASCII letters and digits. The remaining 14 cited entries are additions. Two original pairs share normalized titles. A key match can preserve an updated title. The ledger records both titles and does not imply systematic screening of every source. All [47 selections from the earlier report](selected-works.csv) remain cited.

[Bibliographic checks](reference-audit.csv) lists the source and scope for each of the 90 cited works. The last two authors of PreciseDoc occur in different orders across records. The citation uses the initial arXiv submission (2606.24118v1). The audit distinguishes first submission dates from publication years. Table 15 links each entry to its dated arXiv record.

This directory is independent of the full report's synchronization script. The repository and this editorial README are not anonymous submission materials.
