# Paper Build And Review

This directory contains the LaTeX draft for the position paper. The current draft is an
author-review scaffold backed by the frozen audit evidence package. Before submission,
human authors must substantially rewrite and approve the final prose.

Regenerate evidence assets before building the paper:

```bash
make assets
make reviewer-package
make adjudication-report
```

Build the PDF with:

```bash
make paper-pdf
```

The PDF target writes build outputs to `paper/build/`. It uses `tectonic` when
available, otherwise `latexmk`; if neither engine is installed, it exits with a clear
message. Generated tables and figures are synced into `paper/generated/` by `make
assets`; that directory is ignored by Git and should be recreated from structured data.

Final submission checks:

- title, abstract, and introduction state the position;
- the introduction includes the position in bold text;
- alternative views remain in the main body;
- the mini-audit is described as illustrative, not a prevalence estimate;
- the PDF is double-blind and within the NeurIPS page limit;
- `docs/submission_rationale.md` is used for the OpenReview track-rationale field, not
  inserted into the paper;
- `docs/ai_use_disclosure.md` is revised by the authors to match final manuscript
  preparation.
