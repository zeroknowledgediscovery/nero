# NERO: Nonparametric Entropy-Rate Oracle

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.18487995.svg)](https://doi.org/10.5281/zenodo.18487995)

**How predictable is a passage of prose, and what kinds of patterns make it predictable?** NERO estimates the entropy rate of a text and reconstructs aspects of its predictive structure without consulting a pretrained language model or the model that generated the text.

**Manuscript:** [*Entropy rate and predictive structure of human and machine-generated prose*](tex/main2.pdf), Charles Ross Schmidt and Ishanu Chattopadhyay, University of Kentucky (2026). [LaTeX source](tex/main2.tex).

## Web app and API

- **Web app:** [Analyze an English PDF](https://nero-gp7m2nymma-ue.a.run.app/). Long-form text is recommended. Use your API key to sign in, or request access from the corresponding author.
- **API:** [`POST /api/analyze`](https://nero-gp7m2nymma-ue.a.run.app/api/analyze). Send the PDF as a multipart field named `file`, with `Authorization: Bearer <API key>`. The endpoint returns JSON.
- **Python:** Use the [standard-library client](webapp/nero_client.py) from the repository root. No PyPI package is required.

```python
import os
from webapp.nero_client import NeroClient

client = NeroClient(api_key=os.environ["NERO_API_KEY"])
result = client.analyze_pdf("document.pdf")
print(result["decision"], result["classifier_score"], result["q02"])
```

The result includes the Q02 rate, the classifier score, the letter-by-cutoff profile, and the authorship prediction when available. In the current app configuration, a score **above 0.30** is labeled AI-generated. The displayed uncertainty is evaluated at the document’s own score using held-out calibration data, not at the 0.30 decision cutoff. See the [web app and API guide](webapp/README.md) and [deployment instructions](handoff.md#deploy-the-current-web-app-from-the-clean-checkout).

## Estimation and detection are separate

1. **Entropy rate.** For English text, NERO normalizes the passage to 26 lowercase letters and space. It uses synchronization to reconstruct predictive structure from observed symbol sequences without assuming independence or a fixed finite Markov order. Each letter seeds a reconstruction across 41 occurrence cutoffs. The median of its positive finite estimates is the letter’s rate estimate. **Q02** is the mean of the two lowest letter estimates when all 26 are available, in bits per normalized character. This estimation step uses no authorship labels.
2. **Predictive structure and authorship.** Two texts can have similar estimated entropy rates but different patterns of dependence. The **supervised** detector uses a 5,599-feature representation of the reconstruction profiles, rather than Q02 alone. It is trained on labeled texts, but does not use a pretrained language model at inference.

In the manuscript’s 7,978-document cohort, median Q02 was **1.180** bits per character for human prose and **0.847** for machine-generated prose. The analysis also examines genre, publication date, and French and German translations. On 7,604 documents scored by both NERO and Binoculars, the full profile classifier achieved **0.9996 AUC** in repeated grouped cross-validation, versus **0.9680** for Binoculars. These are results on the study cohort, not a guarantee for new document types or unseen generators.

## Reproduce the paper and inspect the results

**Build the manuscript** with TeX Live, `latexmk`, PGFPlots and TikZ, from the repository root:

```bash
bash tex/build_main2.sh
```

The build reads the committed atlas images and figure tables; it does not rerun the NERO estimator. The [PDF snapshot](tex/main2.pdf) and the [external figure PDFs](tex/Figures/External/) are also available directly.

| Start here | What’s there |
| --- | --- |
| [Classifier and translation validation](results/validation_archive_2026-12-17/README.md) | Grouped cross-validation, GPT-5 holdout, out-of-fold predictions, and French/German shared-window scores and paired reports |
| [5K–80K length sweep](results/classifier_length_sweep/full_5k/README.md) | Per-document scores, coverage and threshold summaries across 13 lengths; full cutoff profiles linked from the data release |
| [Figure inputs and analysis](paper_data/nero_manuscript/) | CSV-backed manuscript figure data and exploratory analyses |
| [Estimator runs](entropy_calibration/) and [notebooks](notebooks/) | Scoring, calibration, feature construction, and analysis workflows |
| [Corpus generation](api_data_collection/) and [human-text categories](human_text_categories/) | Data collection workflows, metadata, and archived materials |
| [Handoff](handoff.md) | Current experiment status and offline reproduction notes |

**To recompute native estimates or run local inference**, use the separately distributed Linux executable. The public repo does not include `bin/nero`, `bin/nero_new`, the core native source, or the fitted web app model and calibration files. The saved analysis tables and predictions can be inspected without those artifacts. See the [binary manual](https://zeroknowledgediscovery.github.io/nero/) and the [local web app guide](webapp/README.md) for runtime requirements.

## License and citation

This repository uses the University of Kentucky’s [non-commercial license](LICENSE), not the MIT License. See that file for terms and commercial-use contact information.

> Schmidt, C. R. and Chattopadhyay, I. (2026). *Entropy rate and predictive structure of human and machine-generated prose*.
