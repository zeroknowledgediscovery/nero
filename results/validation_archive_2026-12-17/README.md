# NERO completed validation outputs

- [Grouped classifier cross-validation](classifier/grouped_cv): 7,978 documents in 6,191 connected groups; 7,604 common documents for the Binoculars comparison. Contains fold and pooled AUCs, feature list, protocol and **23,934** out-of-fold prediction rows across three repetitions.
- [GPT-5 leave-one-generator-out](classifier/gpt5_logo): fold audits, matched AUC tables, protocol and **16,236** out-of-fold prediction rows. GPT-5 was excluded from fitting in this experiment; this is not the pooled in-distribution result.
- [French/German shared-window translation scores](translations/shared_window): **2,912 document-seed records**, 728 pairs per seed (20261212 and 20261213), 2,748 strict all-letter complete profiles and no recorded errors. `report/` uses method-specific eligibility; `report_common/` requires common valid NERO pairs. The local source-path column in `scores.csv` contains basenames only; hashes and other result fields are retained. These reports do not represent the unfinished independent-per-cutoff run.

The prediction files are gzip-compressed CSVs. Use `gzip -dc` or load directly with pandas. This archive contains results and protocols, not the core executable, fitted weights, raw source texts, or bulk reconstruction caches. See [the project handoff](../../handoff.md) for what remains.

Compressed prediction SHA-256:
```
2bdcba12b92cd246af5f18c7112a77af2069d58f76de3d977ae5f3f8bf676db8  classifier/grouped_cv/cv_oof_predictions.csv.gz
adcac3ab98132bdc3249bb55db061dd2d65e1b88e87f9995a1a8b0ff02ca534d  classifier/gpt5_logo/logo_oof_predictions.csv.gz
```
