# Beyond OCR: A Survey of Document Intelligence

**Preprint · 21 November 2026 · 72 pages**

Authors: JiaShu Yang, Chi Zhang, Ning Zhang, Xingyu Qi, Jie Wu, Lingxu Chen, Jiani Guo

[Project website](https://yang-jiashu.github.io/document-intelligence-survey/) · [Paper PDF](https://yang-jiashu.github.io/document-intelligence-survey/paper.pdf) · [Research progress](https://yang-jiashu.github.io/document-intelligence-survey/research.html)

## Source edition

The published [preprint and citation](https://yang-jiashu.github.io/document-intelligence-survey/survey.html) supersede the 10 November TeX sources in this checkout. The following overview describes the 65-page source edition, *From Structured Perception to Multimodal Question Answering*.

Document intelligence connects page-content recognition with reasoning over document evidence. This survey examines how information is preserved—or lost—across layout analysis, OCR, table understanding, text-based retrieval-augmented generation, and vision-language models for document question answering.

The survey organizes representative approaches through five complementary axes:

- **Input representation**
- **Context span**
- **Evidence granularity**
- **Inference control**
- **Validation**

It treats modular, OCR-free, and agentic systems as complementary design choices, with evidence preservation and verification as a shared research agenda.

## Repository layout

```text
├── acl_latex.tex        # ACL-formatted manuscript wrapper
├── sections/            # Shared literature-chapter sources
├── doc/                 # Main manuscript, sections, figures, and bibliography
├── docs/                # Project website and downloadable paper
├── scripts/             # Source synchronization, build, and update tooling
├── configs/             # Research and benchmark source configuration
├── tests/               # Offline regression tests
└── supplementary/       # Historical and supplementary material
```

## Build the manuscript

A TeX Live installation with `latexmk` is required. From the repository root:

```bash
bash scripts/build_paper.sh
```

The validated PDF is written to `.build/paper/main.pdf`. The build synchronizes shared sources, compiles with pdfLaTeX/BibTeX, and checks unresolved citations and references.

For a linked preview of the source edition, install `pypdf` and run `bash scripts/build_paper.sh --download`. This also produces `.build/paper/paper.pdf` with verified links in the embedded chronology. Manuscript pull requests get a downloadable PDF preview. The Pages download remains the separately reviewed `docs/paper.pdf`. Run `python3 scripts/check_paper_release.py` to check its citation metadata against the website.

To synchronize manuscript sources without compiling:

```bash
python scripts/sync_paper_sources.py
```

See [the manuscript guide](doc/README.md) for editing rules, figure generation, and the alternative ACL build.

## Preview the website

```bash
cd docs
python3 -m http.server 8080
```

Open `http://localhost:8080`. See [the website guide](docs/README.md) for deployment, data updates, and source-health behavior.

## Tests

The regression tests use local fixtures and mocked requests; they do not require API keys:

```bash
python -m unittest discover -s tests -p 'test_*.py'
node tests/test_sota_status.js
node tests/test_sota_deployment.js
node tests/test_research_ui.js
```

## Scope and verification

The website distinguishes curated survey content from automatically discovered research progress and benchmark snapshots. Source dates and verification states are retained when refreshes fail; unavailable or stale data should not be interpreted as newly verified results.
