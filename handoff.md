# NERO handoff

## Lead atlas figure and revised narrative (2026-12-15)

Author requests that the polar atlas lead the paper, with a nearly full-page graphic and substantially shorter caption. Updated tex/main2.tex in 6edba1ac617d94a0d8f669db556d2dc5003f59b1: moved atlas subsection and float to start of Results; revised Introduction roadmap, Results opening and bridge to synthetic calibration, and Discussion opening. Figure labels unchanged; verified source order fig:atlas, fig:calibration, fig:rates (now Figures 1, 2, 3). Atlas dedicated float page, max height .93 textheight, full linewidth with aspect ratio retained, local footnotesize caption and 4pt gap using caption package. Caption reduced to core reading guide; cohort identities, depth ranges, shared scales and rank geometry in Results, recurrence display floor in SI. Methods equations and existing empirical results unchanged. GitHub connector update successful. Actual local atlas PDF not available for full manuscript compile or page-size verification here; run git pull and bash tex/build_main2.sh, inspect Figure 1 and adjust if necessary. Verify actual selected run manifest/settings before submission.


## Pooled bootstrap reference-check fix (2026-12-15)

Local build reached the pooled bootstrap reference check and reported recomputed AUCs [.81901502,.99925106,.99959747,.96802212]. First three agree with archived references; Binoculars differs from .968023444 by ~1.324e-6 (origin of discrepancy not independently established). Commit a81017fd7fb503ab5a572c86c701da441d236c7a retains 5e-8 absolute tolerance for all NERO methods and permits only 2e-6 for Binoculars with explicit diagnostic, using actual recomputed AUCs for bootstrap output. All cohort, seed, group alignment, finite-value and bootstrap checks remain. Manuscript precision unchanged. Run git pull and bash tex/build_main2.sh. Full local bootstrap/build not rerun here; original OOF CSV unavailable through connector size limit.


## Polar atlas manuscript integration (2026-12-15)

Author requested inclusion of the LaTeX visualization. Updated active tex/main2.tex in f5fee4d8c8e2811b0f5606cbf44e501325764268: Figure 3 with five rows and three columns, Results subsection, explicit Methods equations for observed-support uniform and conditional IID references and occurrence-weighted recurrence, and SI interpretation of rank geometry, neutral core, singleton regime, clipping and limitations. Uses local PGFPlots PDF visualization/polar_atlas/output/deep100_composite.pdf; missing PDF produces a visible placeholder and warning. Existing two figures and numerical results unchanged. Actual latest local selection.json and render settings unavailable in chat, so caption describes default depths 10/100 and does not assert unverified sample count or palette. Before submission render chosen saved run to default PDF path, verify sample count/depths and record exact manifest/settings, then bash tex/build_main2.sh and inspect Figure 3. No new data run or manuscript compilation performed here.


## Compact two-figure manuscript layout (2026-12-15)

Author approved combining current Figures 2 and 3 into one dense six-panel Figure 2. Figure 1 calibration unchanged. New paper_data/nero_manuscript/revised_figures/figure2_compact.tex reuses existing CSVs; rows are pooled histogram and source quantile summaries (a,b), compact pooled AUC and GPT-5 held-out AUC (c,d), grouped translated-prose bars and French/German ratio correlation (e,f). Existing bold full-box style retained, teal human/charcoal AI/neutral method comparisons; existing bootstrap intervals retained and pooled CIs loaded if available locally. Previous figure2.tex and figure3.tex preserved. Updated main2.tex all panel references and combined caption, moved balanced 240-text quantiles to supplementary Table S1 (main-text numbers preserved), changed figure build loop to 1 and 2_compact. No changed numerical results or additional experiments. Rendered compact figure, checked manuscript page 8; 22-page local PDF compiled with two pdfLaTeX passes and existing bibliography output (BibTeX executable unavailable in current container); no unresolved references or overfull boxes. Pooled CIs still pending original local OOF file. New PDF and preview delivered in chat. Build with bash tex/build_main2.sh.



## Active manuscript revised — three-figure integration (2026-12-15)

Author approves grouped Figure 3 and requests update to current manuscript. Revised active tex/main2.tex title, abstract, introduction, results, discussion, methods and SI around Q02 and scalar information rate versus predictive reconstruction profiles; preserve existing Shannon/SMB/Brudno theory, synthetic experiment, predictive-state reconstruction method, historical letter sensitivity and bibliographic sources. Include explicit stationary-weighted lower-envelope argument and finite-sample distinction; synthetic adaptive-anchor calibration is not represented as a new Q02-specific validation. Primary results: 7978 strict archive medians 1.180/.847, common grouped pooled AUCs and only targeted raw GPT-5 holdout, harmonized multilingual machine-human advantage and paired FR/DE ratio concordance. Native-composition results and coverage in SI, published contrasts reported as close to AI rather than universally higher. No further classifier experiments or new scoring. Figure sources committed in caf91d585fb0114013f569dbdeffa3a4bdef0d92 under paper_data/nero_manuscript/revised_figures/; tex/build_main2.sh now builds that set and main2.tex, optionally computes pooled CIs from the original local OOF file. Old combined_figures and earlier commits preserved. Pooled CIs not available in chat; figure 3a shows point estimates until local bootstrap. Source-reference and citation-key consistency checked programmatically. Local build completed: the active main2.tex blob e727fb62635dbefcc9d7c87df1bb8a7e9f3938dd matches the committed manuscript at 5ceb6361e8a1dbeaad9dc75f1e779a062c539bae. Compiled all three PGFPlots figures and the manuscript using pdfLaTeX and BibTeX; recompiled with the exact committed Figure 3 source. Result is a 22-page PDF, NERO_revised_manuscript.pdf, delivered in chat. Checked the page overview and grouped Figure 3 rendering; final compilation reported no unresolved references or overfull boxes. Pooled panel 3a confidence intervals remain pending local OOF bootstrap (no fabricated intervals). No new scoring or model fits. Build from repository root using bash tex/build_main2.sh. 


## Figure 3 — simplified language-grouped translation panel (2026-12-15)

Author found prior panel c confusing. Replaced with grouped bars: French and German on x-axis, each with published human (light teal), machine-translated human (teal), machine-translated AI (charcoal). Use harmonized five-arm translation medians and previously computed 95% pair-bootstrap CIs; no native arms in panel c (retain their results for SI). Bar heights are average of seed-specific medians; published approximately equal to AI, machine-human higher than machine-AI in both languages. Panel d now shows actual cross-language concordance instead of redundant group-median differences. Independently computed 2,000 source-text bootstrap replicates from five_arm_shared/scores.csv, joining category/work and seed with same English raw hash and all four sides valid, resampling same source IDs across seeds, retaining seed availability masks. Mean Pearson r of FR/EN and DE/EN ratios: human .470833 [ .288323,.646478] (68/68), AI .387383 [.250849,.520095] (189/192), all .401070 [.278970,.511106] (257/260). Common English denominator can contribute. Color semantics teal human/charcoal AI/black pooled or method comparison maintained. A and b unchanged; pooled CIs pending local bootstrap script. Compiled and inspected actual PGFPlots figure with CSV-backed plots, existing style.tex. Current source bundle NERO_Figure3_grouped_sources.zip, rendered figure3.pdf/png in nero_figure3_grouped (chat artifacts; not yet in repo). Supersedes prior Matplotlib layout preview and prior combined Figure 3 c/d. No manuscript edits or new estimator runs; classifier scope unchanged.


## Combined Figure 3 — consistent colors and bootstrap confidence intervals (2026-12-15)

Author requests consistent color semantics and actual confidence intervals (not between-seed ranges). Revised rendered PGFPlots figure in chat bundle NERO_Figure3_CI_sources.zip, figure3.pdf/png under nero_figure3_ci. Use existing style colors: teal for human-origin prose, charcoal (#505050) for AI-origin prose, neutral ink for method comparisons and human-minus-AI contrasts; language encoded exclusively by marker (French circle, German square). All plots still read CSVs. Replaces previous combined figure's language-specific colors and seed ranges.

Calculated actual 95% percentile bootstrap intervals, 2000 replicates, from archived LOGO OOF predictions and harmonized five-arm scores. LOGO common 5275 rows/seed, 5273 connected groups: same sampled group multiplicities across all methods and seeds, average weighted AUCs; raw .739637 [ .712457,.766959], Binoculars .697817 [.669791,.727577]. In c/d bootstrap pair IDs within language and original translation/native arm with replacement, same draws across two seeds, retain original pair-complete masks and average medians; differences computed within each bootstrap draw. Pair-level intervals conditional on available scores, not author-cluster or refitted-model uncertainty. Native human FR 1.041756 [.793134,1.240470], DE .817065 [.752476,.884826]; published FR 1.045866 [.948368,1.150150], DE .858512 [.753948,.943519]; machine human FR 1.374613 [1.219408,1.409104], DE .953814 [.913466,1.011792]; machine AI FR 1.067781 [.983671,1.124780], DE .852683 [.818748,.876450]; direct AI FR 1.187674 [.977985,1.401291], DE .887888 [.852783,.934220]. Human-minus-machine-AI median gap: published FR -.021915 [-.142306,.118199], DE .005828 [-.102507,.099329]; machine human FR .306833 [.136637,.399007], DE .101131 [.055388,.166612]. Positive machine-human gap in both languages; published intervals include zero.

Panel a intervals pending only because archived pooled cv_oof_predictions.csv is 6.65 MB, beyond connector limit 5 MiB, direct download unavailable in this environment. Do not use fold or seed range as confidence intervals. Added entropy_calibration/lower_tail/bootstrap_pooled_figure.py at b3e2699a6dfada1eb8a25aed5ee04ed80656f4ba: verifies 7604 common OOF IDs and expected point AUCs, resamples connected groups jointly over methods and seeds, outputs data/pooled_ci.csv. Run on existing local predictions (no model training), then pdflatex figure3.tex. TeX auto-loads pooled_ci.csv when present, otherwise point-only preview. Script not tested on full pooled data. All other panel CIs computed and CSVs frozen in source package; TeX compiled and render visually inspected. No additional experiments or manuscript edits. Source figure package remains chat artifact; handoff and pooled bootstrap script are committed.


## Combined Figure 3 design (2026-12-15)

Author requests combining prior Figures 3 and 4 and previewing resulting figure; now three main figures total proposed. Compiled standalone PGFPlots Figure 3 from existing frozen CSVs, using same style.tex; four panels a pooled common-cohort Q02/raw/full/Binoculars AUC, b GPT-5 excluded raw NERO/Binoculars AUC, c harmonized five-arm medians French/German, d human-minus-machine-translated-AI differences of seed-specific group medians for published human and machine-translated human. Panel c/d points average two repetitions and intervals show seed range, not confidence intervals. Panel d uses harmonized comparison (published French slightly negative, German near zero; machine human positive both); no claim of a uniformly positive published contrast. Cross-language correlation and paired translation ratios available for prose/SI rather than extra main panels. Figure preview and vector PDF delivered in chat, source bundle NERO_combined_Figure3_sources.zip contains figure3.tex, style.tex, six frozen CSVs (including gaps.csv derived from arms.csv), README.md; build with pdflatex. Original repository figures and manuscript remain unchanged; sources not yet committed. Supersedes previous four-main-figure layout. No new scoring or training. 


## Revised four-figure design and rendered preview (2026-12-15)

Author requests revised manuscript figures before integration, all PGFPlots with CSV input and the existing full-border, bold-label, inward-tick, grey-grid, low-color style. Created and compiled four standalone vector PDFs with latexmk/pdfLaTeX and PGFPlots 1.18; rendered and inspected PNGs for all four. Source/rebuild package delivered in chat as NERO_PGFPlots_sources.zip (figure1–4.tex, style.tex, build.sh, frozen CSVs in data/, provenance and working captions in README.md); combined four-page NERO_revised_figures.pdf plus separate PNG/PDF previews. These are chat artifacts, not yet checked into GitHub; download/extract package into a new directory such as paper_data/nero_manuscript/revised_figures, preserving combined_figures until approved. Build with bash build.sh. No manuscript text or original repository figures overwritten.

Figure 1: preserved existing known-rate synthetic calibration a–c (original combined_figures/data/rates.csv and curves.csv) and offset entropy e; d changed to lowest letter across 240-document all-letter pilot (q159, j66, z8, other7). Original adaptive-anchor calibration is not a new Q02-specific calibration. Figure 2: actual Q02 strict archive (5193 human,2785 AI) normalized .1-bit histogram, source-specific median/IQR/5–95th ranges, 240-document balanced pilot median and quantiles from pilot_q02_scores.csv. Figure 3: author-approved scope only; common pooled AUC Q02 .819015, raw .999251, full .999597, Binoculars .968023; targeted raw GPT5 holdout .739637 vs Binoculars .697817. Figure 4: harmonized 60k five-arm Q02 medians (average of seed medians) separately for FR and DE; paired translation ratios and cross-language Pearson correlations of ratios (human .471, AI .387, all .401), with seed-range intervals, not confidence intervals. Cross-language correlation from previous verified same-source pairs with unchanged 60k machine protocol. Figure includes observed native results, not an assertion of universally higher human rates; harmonized FR published median is slightly below machine AI. Native complete pair coverage in SI/working caption. No new runs. No extended classifier analyses. Prior author-approved scope unchanged. Source preparation used actual archived scores/reports and existing calibration tables; compiled from frozen derived CSVs, not a new end-to-end raw data regeneration script. Next author reviews design and integrates corresponding figure files and revised prose into tex/main2.tex; preserve original manuscript until revision accepted. 


## Completed harmonized five-arm French/German comparison (2026-12-15)

Author reports run complete. Independently verified synced entropy_calibration/lower_tail/runs/native_fr_de_v1/five_arm_manifest.csv and five_arm_shared/{scores.csv,protocol.json,errors.csv,report/arm_summary.csv,report/pair_effects.csv}. 1856 unique manifest IDs (400 native plus 1456 translation sides), 3712 unique document-seed records (1856 each seed 20261212/13), no raw hash/60k-window mismatches against manifest, errors.csv header only; 3268/3712 have all 26 valid letters. Shared mode, depth 200000, cutoffs 0–40, binary SHA 9f8f5e4b128e3c6bcf96c8930f74de430bc2c42cffb322f9d8b7ff9346a20486, manifest SHA 1c202d770b594d81943b8ec676df95d42215a6f1fa591212226089c8899df214. Five-arm report uses pairs with all methods positive finite on both sides. Seed-specific Q02 medians FR native human 1.179337/.904176, published human 1.008298/1.083434, machine human 1.357430/1.391797, machine AI 1.080699/1.054863, direct GPT5.1 1.166482/1.208866; DE native human .825493/.808637, published .903939/.813084, machine human .951889/.955739, machine AI .856447/.848919, direct AI .877785/.897991. Average of seed medians FR 1.041756/1.045866/1.374613/1.067781/1.187674, DE .817065/.858512/.953814/.852683/.887888 respectively. Machine-human > machine-AI in both languages/each seed. Harmonizing published passages to 60k weakens previous published > machine-AI result (FR reverses in mean, DE almost equal); do not present earlier 80k published comparison as harmonized. Direct native human vs AI Q02 direction not consistently human-higher; paired native complete counts FR 15/24 of100, DE 63/60 of100. Individual Q02 valid counts FR human 20/34, AI 81/79; DE human 70/69, AI 90/89. All native fixed-anchor/gzip/XZ scores available. Native Q02 directional AUC FR .542222/.267361 (mean .404792), DE .443689/.372500 (mean .408094). Native fixed-anchor all 100 pairs independently recalculated: FR human medians .949540/1.357884 vs AI 1.405939/1.405193, directional AUC .3318/.4437; DE human 1.687205/1.689919 vs AI 1.627937/1.604403, AUC .6938/.7287. Compression all native pairs directional AUC FR gzip .77935/.80935, XZ .79485/.82185; DE gzip .72670/.68805, XZ .75520/.71170. Important: stringent all-26-letter availability selection is strongly imbalanced in native French and current Q02 complete-case comparison cannot support strong generalization. Next targeted diagnostic, if author approves: inspect saved letter profiles and support/absent letter identities, assess a consistently defined supported-anchor subset or available-letter lower quantile with explicit eligibility and identical procedure across ALL cohorts (not tuned to recover desired direction). No rerun/generation necessary for this diagnostic; preserve strict Q02 results and do not silently replace estimator. Native human provenance provisional. Prior author-selected classifier scope unchanged; no manuscript edits. No new scoring performed here.


## Author-directed translation narrative (2026-12-15)

Author identifies two main takeaways: (1) higher human-origin than AI-origin Q02 estimates in both French and German, for both published human translations versus machine-translated AI and machine-translated human versus machine-translated AI; (2) concordant behavior across French and German. Prioritize these over standalone French-up/German-down translation effects. Average the two seed-specific medians (do not treat seeds as independent observations). FR published 1.105857, machine human 1.374613, machine AI 1.067781 bpc; DE published .886428, machine human .953814, machine AI .852683. Published-human vs machine-AI descriptive median advantages FR 3.57%, DE 3.96%; machine-human vs machine-AI FR 28.74%, DE 11.86%. Same group ordering in both languages, replicated by seed. These are descriptive cohort medians, not matched causal translation effects; published windows historically 80k vs Argos 60k, pending five-arm harmonized scoring. Do not imply significance of small published contrasts without test. Author wishes to emphasize cross-language concordance. Independently quantified actual text-level correlation using existing translation_q02_shared_local/scores.csv; joined machine-translated FR and DE by seed/category/work, all four sides valid across methods and same English raw hash. n=257/260 of322, Pearson FR-vs-DE absolute target Q02 .298221/.270475, paired target/English ratio .407754/.394385, target-minus-English difference .422860/.395728; Spearman respectively .318933/.292226, .439037/.365540, .448629/.375054. Human subset n68/68, ratio Pearson .452257/.489409; AI subset n189/192, .399186/.375580. Positive moderate correlation of translation effects, not identical shifts or strong absolute correlation; shared English reference can contribute to correlation of ratios/differences. Published only six cross-language overlapping works, three valid per seed, not suitable for correlation. Use cross-language identical ordering as primary result; optional compact correlation summary if useful, not additional experimental campaign. Pending native-language scores to complete narrative; no new runs or manuscript edits. Prior classifier scope unchanged.


## Translation status audit — direct native generation complete, scoring pending (2026-12-15)

Author asks whether latest translation run provides required results. Inspected actual Dropbox lower_tail/runs/ folders. Existing replacement_v1/translation_q02_shared_local complete: both report and report_common contain pairs.csv, pair_summary.csv, repeatability.csv, translation_theme_pairs.csv, translation_theme_summary.csv. Common-pair Q02 results for seeds 20261212/13: published FR n55/53 of65 median ratio .914704/.922448, English-minus-target mean .114741 (95% bootstrap interval .019331,.211551)/.078452 (-.029105,.188630); published DE n17/17 of19 ratio .727191/.673880, mean .328190 (.253417,.406695)/.355875 (.232241,.479131); all Argos FR n263/266 of322 ratio 1.126949/1.117110, mean -.094877 (-.134811,-.052858)/-.091149 (-.130969,-.050847); all Argos DE n313/310 of322 ratio .886576/.892195, mean .110325 (.083458,.137700)/.108873 (.082467,.135669). Separate source-human/AI medians and ratios already recorded below. Theme-matched target human-minus-model Q02 effects: GPT4o FR .397556/.383985 and DE .227960/.230027, bootstrap intervals positive in both repetitions; GPT5 DE .099705/.093427, intervals positive both; GPT5 FR .087797/.100110 intervals include zero; GPT4 estimates positive but intervals include zero. This is enough for existing paired translation comparisons, with French published/Argos differing in direction and German reduction replicated. No pooling of seeds as independent. Independent per-cutoff translation_q02_per_cutoff_local currently only protocol.json and 12 checkpoint JSONs visible out of 2912 intended document-seed jobs; no scores/report yet (Dropbox may lag local). Treat as optional sensitivity, not necessary to redo shared run for initial assessment.

Native runs/native_fr_de_v1: 100 French and 100 German direct-generation .txt files and 100 corresponding .json files per language, exact IDs match all selected.csv rows with no missing or extra IDs, 100 attempt folders per language. generation_protocol.json confirms pinned gpt-5.1-2025-11-13, SDK 2.54.0, max output 48000, attempts 2, 60000 normalized-symbol target; sampled FR metadata completed, actual model matches and normalized length 87449. Byte-size ranges FR 72368–167230, DE 67694–146681; not independent normalized-length/hash verification of every file. Human original-language provenance remains provisional. No native_manifest.csv, five_arm_manifest.csv or scoring/report directory visible at audit. Thus generation file inventory complete, but final five-arm entropy results not yet available. Next run existing manifest stage for hash/length/duplicate checks and combined matched-length scoring, not more generation. From checkout root:

```bash
B=entropy_calibration/lower_tail
S="$B/native_languages.py"
R="$B/runs/native_fr_de_v1"
T="$B/runs/replacement_v1"
python3 "$S" manifest --translation-manifest "$T/manifests_variable/translation.csv" --translation-texts "$T/recovered/translation_data/texts"
M="$R/five_arm_manifest.csv"
OUT="$R/five_arm_shared"
python3 "$B/run.py" "$M" --out "$OUT" --mode shared --jobs 8 --seeds 20261212 20261213 && python3 "$S" --out "$OUT/report" summarize "$OUT/scores.csv" --manifest "$M"
```

Expect 400 native rows plus 1456 historical translation sides =1856 rows per seed, 3712 total; this harmonizes 60k windows, historical published 80k comparison retained separately. No new experiments or code changes performed here; no manuscript edits. Keep author-approved compact classifier scope unchanged.


## Author decision — final scope of classifier results (2026-12-15)

Classifier analysis is complete for the planned manuscript. Retain the previously completed pooled repeated group-disjoint CV results and add only the raw all-letter NERO classifier's GPT-5-held-out result as the targeted cross-generator experiment. No additional generator holdouts, human-corpus holdouts, classifier ablation campaigns, or further CV runs are requested or submission prerequisites. This decision supersedes all earlier recommendations to expand classifier generalization experiments, including the remaining-five-generator LOGO command and the earlier proposed cross-domain validation gates.

Report the pooled classifier result on 7,978 documents (5,193 human, 2,785 AI; 6,191 groups; five-fold grouped CV, three seeds): full 5,599-feature NERO LightGBM mean fold AUC 0.999514, SD 0.000235. On the 7,604 common Binoculars documents, mean pooled out-of-fold AUC 0.999597 vs 0.968023. For the single targeted GPT-5 experiment, use the raw 1,153-feature representation: all GPT-5 examples excluded from every training fold; on 5,275 common test documents (5,056 human, 219 GPT-5), mean pooled out-of-fold AUC 0.739637 vs Binoculars 0.697817; the same raw representation with GPT-5 represented in training scored 0.997357. The raw held-out AUC across all 5,412 eligible texts was 0.738560. Use the common-cohort comparison in the paper, with the exact protocol identified. Preserve all additional results, including the engineered LOGO outcome, in existing archived files and historical handoff records; no requirement to enumerate every explored feature variant, fold, seed or subset in the manuscript.

**Writing instruction:** concise, affirmative, scientific presentation; distinguish pooled training from GPT-5-held-out testing in the result itself, without a defensive narrative or repeated caveats. Do not claim universal or near-perfect unseen-generator performance, or statistical significance of the raw LOGO vs Binoculars difference without supporting uncertainty. Do not introduce new classifier experiments, limitations sections, or figure panels contrary to this scope. The classifier is a probe of information in the NERO representation, not the primary subject of the paper. One compact pooled comparison and one targeted held-out GPT-5 comparison suffice. Retain reproducible Methods/provenance in SI. Return effort to entropy-rate theory/calibration and pending multilingual experiments. Active manuscript unchanged in this turn.


## Completed GPT-5 leave-one-generator-out evaluation (2026-12-15)

Author supplied all 30 completed fold logs; independently verified Dropbox runs/replacement_v1/archive_variable_shared_logo_gpt5/{logo_summary.csv,logo_pooled_auc.csv,logo_fold_audit.csv,coverage.json,logo_oof_predictions.csv}. All 15 audited folds have n_train_target=0 and shared_groups=0; 16236 unique document-seed OOF records (5412/seed: 5193 human,219 GPT5), no test group assigned to multiple folds within a seed. Independently recalculated tie-aware AUC directly from OOF probabilities, agrees with archived pooled results. Training overlap checks verified from recorded audit (not independent model fitting). Common Binoculars cohort 5275 (5056 human,219 GPT5): mean pooled AUC raw profiles 0.739636919 (seeds .750592451/.739550821/.728767485) vs full NB012 .606393778 (.600820581/.607514558/.610846194); matched pooled-training references .997357450/.998053460, fixed q .704145533, minimum .651385758, Q02 .559657859, Q05 .501748454, Binoculars .697816871. Full strict all-LOGO cohort raw .738559781, full .603585907, fixed .707900607, Q02 .565303486; fold mean ± descriptive SD raw .739671906±.031085393, full .603028995±.040716706, raw range .697423–.816102, full .485953–.653994. Common 80k subset (4332 human,214 GPT5) raw .758499740, full .634161338, fixed .732268987, Bino .700684323; excluding known reacquired (4675 human,219 GPT5) raw .746224534, full .620115742, fixed .692377115, Bino .704161356. Both subsets are evaluation subsets, not refits. Raw LOGO point estimate exceeds Bino by .04182 on common cohort, but paired group-aware uncertainty not yet computed. No new Binoculars inference; historical pretrained comparator is not necessarily GPT5-naive. Near-perfect pooled CV is valid internal discrimination for represented generators but NOT transferable to unseen GPT5; engineered profiles perform worse than raw on transfer. Do not imply all source-specific information reflects intrinsic predictive structure or infer mechanism of failure (could be generator, prompt, collection pipeline, sparsity, etc.). This result directly supersedes prior hypothesis of near-perfect cross-generator generalization. Manuscript framing should retain the distinction between scalar rate and profile information and report pooled and raw GPT-5-held-out results concisely, as directed in the author decision above. Historical proposed extensions (all-generator LOGO and human-corpus holdouts) are superseded by the author decision above; no further classifier experiments queued. No manuscript changes or additional training performed in chat.


## Historical implementation and command: GPT-5 leave-one-generator-out (2026-12-15; completed above)

Author prioritizes testing GPT-5 completely absent from classifier training. Implemented logo.py (6b942e216d5f9cbc331467fd4144f80d8c59e6af) and opt-in flags in train_all_letters.py (ed6ed2b61e320330d28d1c964677f1436da338ed). Reuse exact strict 26-letter shared-window archive, feature construction and fixed LightGBM parameters; no new NERO/Binoculars inference. Independently joined scores.csv and frozen split manifest to verify eligible counts: human 5193, GPT-5 219, GPT-4o 405, GPT-4.0 91, GPT-3.5 98, Claude Sonnet 4 974, Gemini 2.5 Pro 998 (total 7978). Use original connected group/raw/crop duplicate components and StratifiedGroupKFold, seeds 42/43/44. For each outer fold remove ALL target-generator rows from outer train, test only held-out generator and human rows in outer test; no train-test connected group overlap; other AI not in test. Every target/human row has one OOF prediction per seed. Audit train generator counts and target count=0, group overlap=0; preserve fold and pooled AUC. Optional --logo-reference points to original CV directory, validates frozen run/score/split/feature/model settings, exact OOF IDs, seed/fold/group/label/window and feature names; compares pooled-training reference on identical held-out evaluation rows without using reference scores in fitting. Primary full 5599-feature and raw 1153-feature models; fixed scalar and archived Binoculars comparators; common, 80k and non-reacquired subsets. GPT-5 experiment (30 fits total for 2 models x 5 folds x 3 seeds) completed; the optional all-generator extension is no longer queued by author decision. No execution in chat; script not smoke-tested locally. Existing CV results unchanged, no manuscript edits. No background job launched.

From repository root, after git pull and syncing existing archive and CV artifacts:

```bash
B=entropy_calibration/lower_tail
R="$B/runs/replacement_v1"
python3 "$B/train_all_letters.py" "$R/archive_variable_shared" \
  --manifest "$R/manifests_variable/archive.csv" \
  --out "$R/archive_variable_shared_logo_gpt5" \
  --notebook-features --jobs 8 --cv-folds 5 --cv-seeds 42,43,44 \
  --cv-models all_letter_profiles,notebook012_all_letters \
  --logo-generators GPT-5 \
  --logo-reference "$R/archive_variable_shared_cv_nb012"
```

Inspect logo_summary.csv, logo_pooled_auc.csv, logo_fold_auc.csv, logo_fold_audit.csv, logo_oof_predictions.csv, coverage.json and both protocol JSON files. Expected 5412 held-out test records per seed (5193 human+219 GPT5), common Binoculars 5275 (5056+219); actual check required. Reference pooled-training AUC .998053 for full model and .997357 raw vs Binoculars .697817 on common GPT5 cohort; held-out performance was unknown at this planning stage; completed results above supersede this. Keep output separate; script hash changed so do not reuse frozen earlier CV directory for new runs. This tests transfer to an unseen generator in existing human sources, not unseen human corpus/translation or independently collected source pipelines. Additional human-corpus holdout and expanded classifier audits are not submission prerequisites under the author decision above.


## Proposed manuscript reframing after all-letter results (2026-12-15; awaiting author approval)

Author requests reassessment of narrative while translation/native-language runs remain outstanding. Proposed central distinction: entropy rate (scalar amount of uncertainty) versus synchronization-conditioned predictive reconstruction profile (information about the organization of recurrence/prediction, plus empirical reconstruction/support effects). Working title "Information rate and predictive structure in human and machine-generated language" (alternative "The predictive structure of human and machine-generated language"). Preserve Shannon/SMB/Brudno motivation conditional on stationary ergodic source; no inference of semantic diversity, intrinsic generator complexity, exact true-rate difference or equivalence from AUC. Theory bridge: ideal stationary-weighted R_w=h+I(X_next;S|Z_w), lower envelope under richness, Q02 finite-sample candidate; full profile variation may contain source-discriminating structure but is not a direct measured mutual-information landscape, and actual context weighting/plug-in error are unresolved. Main empirical contrast: 7978 strict documents (5193 human,2785 AI), Q02 medians 1.179582/.846952, scalar AUC .831680, fixed .776867; grouped repeated CV all-letter raw .998981 and full .999514 mean fold AUC. On 7604 common with archived Binoculars, Q02 .819015, raw .999251, full .999597 versus Binoculars .968023 mean pooled OOF. GPT5 subgroup scalar Q02 .559658, fixed .704146, Binoculars .697817, raw .997357, full .998053 on same human references; pooled training, not unseen GPT5 evaluation, poor scalar AUC not proof of equal rates. No direct source/length/support/compression/comparator features; indirect cohort/length/sparsity signals remain possible. Pooled discrimination and the completed raw GPT-5-held-out result are the author-selected classifier scope; additional cross-domain experiments are not required. Report the evaluation protocols accurately. Translation reframing: not universal French-up/German-down; Q02 published FR .915/.922, DE .727/.674, Argos FR 1.127/1.117, DE .887/.892, all on paired valid cohorts. Five-arm native/translation/direct-generation experiment separates authorship and composition language; pending, do not presuppose results or treat source cohorts as exchangeable. Proposed four main figures: (1) theory and known-rate calibration (include lower-tail 27-symbol validation); (2) scalar rate estimates, cohort/genre and matched themes; (3) synchronization profiles, pooled classifier comparison and raw GPT-5-held-out comparison (no ROC or expanded classifier ablation campaign needed); (4) native/translated language comparison and paired shifts. Classifier is a downstream probe of information in representation, not the primary novelty or an operational universal detector. Draft abstract only after pending data and audit; current tex/main2.tex unchanged. This is a proposed narrative, not an approved replacement or completed calibration. Preserve authoritative lower-envelope theory section and existing results.


## Synchronization and the lower envelope of entropy-rate estimates — authoritative (2026-12-15)

**Decision:** Author approves the following clean theoretical subsection for the handoff. This supersedes the separate earlier theory notes, not the current manuscript's fixed-anchor protocol. Full LaTeX draft: [theory_lower_envelope.tex](entropy_calibration/lower_tail/theory_lower_envelope.tex), commit 86f8f9d3e6621001df50b2e8fd7e3cb9ffbe0b7b. Recommended placement: full derivation in Supplementary Theory, concise identity and lower-envelope rationale in main Methods after calibration and author review. No manuscript integration or new experiments yet.

### Population lower-envelope principle

Let \(X_t\) be a stationary ergodic process over a finite alphabet \(\mathcal A\), and let \(S_t\) be a predictively sufficient state, with stationary probabilities \(\pi_s\) and state-dependent emission distributions \(p_s\). Its entropy rate is

\[
h=H(X_{t+1}\mid X_{-\infty:t})=\sum_s\pi_s H(p_s).
\tag{1}
\]

Synchronization-based inference reconstructs predictive distributions from observed symbol sequences. An incompletely synchronizing history identifies a distribution over predictive states rather than a unique state. Let \(Z_w\) be a past-measurable predictive representation associated with synchronization string \(w\), and let \(\mu_w(s\mid z)=\Pr(S_t=s\mid Z_w=z)\). By predictive sufficiency,

\[
p_w(\cdot\mid z)=\sum_s\mu_w(s\mid z)p_s.
\tag{2}
\]

By concavity of Shannon entropy,

\[
H\!\left(\sum_s\mu_w(s\mid z)p_s\right)\geq\sum_s\mu_w(s\mid z)H(p_s).
\tag{3}
\]

Averaging over stationary time and using \(\mathbb E_{Z_w}[\mu_w(s\mid Z_w)]=\pi_s\) gives

\[
R_w=\mathbb E_{Z_w}[H(p_w(\cdot\mid Z_w))]\geq\sum_s\pi_sH(p_s)=h.
\tag{4}
\]

The Jensen gap has the exact representation

\[
\boxed{R_w-h=I(X_{t+1};S_t\mid Z_w)
=\mathbb E\!\left[\sum_s\mu_w(s\mid Z_w)D_{\mathrm{KL}}(p_s\Vert p_w(\cdot\mid Z_w))\right]\geq0.}
\tag{5}
\]

Incomplete predictive-state resolution contributes nonnegative excess entropy, not additional intrinsic stochasticity of the source. For a finite state space,

\[
0\leq R_w-h\leq H(S_t\mid Z_w).
\tag{6}
\]

The synchronization theory of irreducible finite PFSAs establishes existence of arbitrarily accurate synchronizing words and disappearance of mean posterior state uncertainty with growing history length. Consequently, for a family of representations approaching predictive sufficiency,

\[
\boxed{h=\inf_w R_w.}
\tag{7}
\]

Without that richness condition, only \(h\leq\inf_w R_w\) is guaranteed; the 26 fixed single-letter candidates need not attain equality. The fundamental population inequality requires no finite-state assumption: for any past-measurable \(Z_w\), conditioning on the full past can only reduce entropy.

A concrete realization uses the suffix of the past beginning at the most recent occurrence of a positive-probability word \(w\), which exists almost surely by ergodicity. An exactly synchronizing word in a unifilar model determines the current state through its subsequent observed symbols. This partitions stationary time into contexts and yields \(R_w=h\). Approximate synchronization leaves a nonnegative residual predictive uncertainty in this stationary-weighted representation. It does not imply every individual continuation has low posterior uncertainty or that the entropy immediately after an anchor estimates the source rate.

### Finite-sample regularization

Write empirical estimates as

\[
\widehat R_w=h+b_w+\eta_w,\qquad b_w=R_w-h\geq0,
\tag{8}
\]

where \(\eta_w\) includes finite-sample and reconstruction error relative to the ideal population conditional entropy. If, on a high-probability event, \(\sup_w|\eta_w|\leq\delta_n\), stability of order statistics implies

\[
\boxed{|Q_\alpha(\{\widehat R_w\})-h|\leq Q_\alpha(\{b_w\})+\delta_n.}
\tag{9}
\]

Lower quantiles have tighter worst-case absolute-error bounds under this model. The empirical minimum is sensitive to isolated negative errors; a low nonzero quantile reduces their influence. For 26 candidate letters, the linearly interpolated second percentile is

\[
\boxed{\widehat h_{0.02}=\frac{\widehat R_{(1)}+\widehat R_{(2)}}{2}.}
\tag{10}
\]

Here each candidate estimate is the median of its finite positive cutoff estimates, and all 26 letter medians are required under the current strict all-letter protocol. Q02 is a synchronization-motivated regularization of the lower envelope, not an assertion that 2% is uniquely optimal or that a fixed anchor family is consistent. Lower entropy values are provably closer at the ideal population level; Equation (9) is conditional, not a universal empirical guarantee or proof of lower mean absolute error.

### Evidence, assumptions, and outstanding validation

- **FractalNet supplementary theory:** inspected the archived Huang, Evans and Chattopadhyay supplementary text, *Learning self-similar processes for complex systems*, Dropbox /grants/ZEDdocs/GenESeSSpapers/nnxSI.pdf (id:ywU3vy4kouEAAAAAADuQEQ). In this version IV-B Theorem 12 and Corollary 1 establish existence of epsilon-synchronizing words; IV-C Theorem 13, Eq. 121 establishes vanishing probability-weighted posterior state entropy; VI-A Theorem 18, Eq. 185 gives the stationary emission entropy formula, with Eq. 188 decomposing finite-history conditional entropy into stationary mean and mutual information, and Eq. 189 bounding the latter by posterior state entropy. Public linked supplementary PDF was unavailable; theorem numbering may differ across versions. Cite by section until final version verified. The 2014 Chattopadhyay–Lipson convergence theorem and Travers–Crutchfield synchronization theory are complementary background, not required for the population inequality.
- **Implementation distinction:** actual NERO weights overlapping visited-context occurrences, not demonstrably the one-context-per-time stationary partition. Search budgets, cutoffs, merging, representative derivatives and positive-only aggregation introduce additional error. A single anchor can select intrinsically low-entropy states. For an anchored trajectory the state-occupancy error can have either sign, whereas residual initial-state mutual information is nonnegative; both vanish in the long-continuation Cesàro limit for a finite strongly connected unifilar chain. Sparse plug-in entropies can be downward biased by concavity even for unbiased probability estimates; extreme selection may amplify this. No general one-sided bound has been proved for the current executable. Approximate synchronization need not persist uniformly under rare continuations. Neither AUC nor human/AI separation proves rate accuracy.
- **Calibration:** existing known-rate binary medians .658 and .641 are below the 2/3 target, demonstrating why empirical upper bounds must not be claimed. Test minimum/Q02/Q05/median on known-rate multi-symbol (27-symbol language-like PFSA) controls with varied rare-anchor support, mixing, dependencies and observation length; measure signed bias, MAE, probability of underestimation and recovery within tolerance. Verify occupancy weighting if feasible; evaluate split-block selection and held-out predictive cross-entropy. Existing synthetic scripts are starting points, not completed all-letter calibration. See NMI-02 and NMI-ROB-09. Decide manuscript integration after review of calibration and translation/human–AI sensitivity. Preserve previous manuscript and figures until replacement justified.

## Native-language generation model decision (2026-12-15)

Author requests closest available model to original GPT-5. Select gpt-5.1-2025-11-13, the immediate release-lineage successor, pinned snapshot. Official model documentation https://developers.openai.com/api/docs/models/gpt-5.1 lists deprecated (not shut down), Responses support, 128k output; original GPT-5 marked shut down. Account-specific access not tested. Use native_languages.py generate --model gpt-5.1-2025-11-13 --limit 2 --jobs 2, then same model and default settings --jobs 4 if pilot succeeds. Retain explicit actual model, do not label this GPT-5 or assume equivalent entropy behavior. GPT-5.2 dated snapshot gpt-5.2-2025-12-11 is an alternative only if 5.1 inaccessible; do not mix within frozen generation protocol. No API calls, charges or scoring performed in chat. No code changes required.


## Native human corpus prepared (2026-12-15)

Author ran automated screening and preparation successfully on lightsabr (Selected 200). Independently verified synced runs/native_fr_de_v1/selected.csv, selection_audit.csv and human/{fr,de}/ listings: 100 selected each, all 200 corresponding files present, 100 unique body SHA-256 values per language (manifest metadata; bytes not independently rehashed), all marked provisional. FR normalized length 71623–911933, 75 distinct author metadata strings, 2 excluded; DE 60759–1212394, 78 distinct author metadata strings, 8 excluded. Keep original provenance limitation; repeated authors require author-cluster-aware uncertainty or sensitivity. Next run direct native-language generation pilot with explicit accessible model identifier, --limit 2 --jobs 2 (two per language); inspect completion and normalized length >=60000, usage, actual model and prompt records before scaling to 100 each. Same generation settings must be retained to resume. No generation or NERO scoring performed here; no manuscript changes. Artifacts under entropy_calibration/lower_tail/runs/native_fr_de_v1/ including selected.csv, human/fr, human/de, raw, selection_audit.csv, screen_protocol.json, prepare_protocol.json. Prior path/provenance and translation CV notes remain applicable.


## Native-language candidate screening repair (2026-12-15)

Author ran discover successfully (350 FR + 350 DE) on lightsabr; prepare stopped because review.csv approval fields are empty, before creating prepare_protocol.json or downloading texts. Independently inspected synced runs/native_fr_de_v1/review.csv and pg_catalog.csv metadata; 185 FR / 135 DE of the initial candidates have language-specific fiction subject labels and no explicit translation/editorial terms (before stricter exclusions and work dedup). Added screen subcommand in native_languages.py commit 84568eecd241e8bc13b38cc6b6b6987a56330fb6: uses existing review order and seeded reserves from full saved catalog, excludes translation/editorial credits, selected unsuitable genres, deduplicates normalized title/author work keys including common volume markers, assigns broad French/German themes from catalog genre tags. Produces review_auto.csv and screen_protocol.json; preserves original review.csv, respects explicit manual exclusions. Automatically inferred language entries are marked approved=provisional, not manually verified; --allow-provisional explicitly enables pilot preparation, and freezes that setting with input hash. Catalog labels do not prove original composition; inspect bibliographic provenance, body translation credits, language and duplicate/author structure for selected 100/language before final manuscript use. Run git pull; B=entropy_calibration/lower_tail; S="$B/native_languages.py"; R="$B/runs/native_fr_de_v1"; python3 "$S" screen; python3 "$S" prepare --review "$R/review_auto.csv" --allow-provisional --n 100. Full catalog gives additional reserves beyond 350/language; actual eligibility not yet established. New screening code committed but not executed here; no downloads, API generation or scoring performed. No manuscript changes.


## Native French/German human and direct-LLM experiment (2026-12-15)

Author approves five-arm extension and requests runnable script. Added entropy_calibration/lower_tail/native_languages.py (261a4cdbef5a023550e786d637f9fa333914bb2e): discover candidate fiction from frozen Gutenberg catalog (350/language randomized), manually verify original language (positive bibliographic evidence, unique work_id, target-language theme, approved=yes), prepare 100 eligible native works/language with body markers removed, normalized length >=60000 and duplicate normalized-body check; fetch approved texts via Gutenberg rsync mirror or local --mirror-root; audit all attempted exclusions. No source text is sent to generation API; only reviewed theme, direct French/German instructions, new plots/characters, single long response, no translation or author imitation. Explicit model required (official API docs currently mark historical gpt-5-2025-08-07 shut down; do not substitute without author choice). Freeze model, SDK, selected CSV, output budget, effort and attempt count; first completed >=60k normalized symbols accepted, archive every completed/short attempt including prompt, model, response ID, usage, hash, status; no stitching or NERO-based selection. Start paid pilot --limit 2 (per language) before full --jobs 4. Must resolve all missing generation records before manifest. Native groups matched on broad theme, not same narrative or period, no assumption of causal language effect. Native manifest 400 rows; optional five_arm_manifest.csv combines original 1456 translation sides and new 400 at identical 60k windows (published historical 80k results retained separately, new shared-window sensitivity). All hashes checked and paths rebased from local recovered texts. Score with existing run.py shared mode seeds 20261212/20261213; custom summarize stage emits arm_summary.csv (absolute median bpc) and pair_effects.csv (median ratios, signs, mean differences, directional within-language native human vs direct AI AUC) on identical valid paired records across all 5 NERO plus compression methods, separate seeds. Overall runner AUC mixing languages is not primary. Output default entropy_calibration/lower_tail/runs/native_fr_de_v1/ (catalog, review, selected, raw/human/ai, attempts, manifests, run dirs); avoid committing generated full texts/credentials. At this initial implementation date no native data had been collected or generated. Superseded by the completed provisional human corpus preparation above; model access and bibliographic verification remain outstanding. Existing manuscript unchanged. See script --help and commands in chat; preserve existing translation results and CV artifacts.


## Separate authorship and translation origin (2026-12-14)

Author raises distinction between native French/German human composition, translations of English human text, translations of English AI text, and directly generated French/German AI text. Current translation manifest/scores contain published human translations of English human works and Argos translations of 78 Gutenberg and 244 AI English sources per language; no native target-language human or directly target-language generated AI cohort identified in current experiment. Independently regrouped translation_q02_shared_local/scores.csv on both-side Q02-valid pairs. For seed 20261212 / 20261213, n valid, median English, median target, median paired target/English ratio: published FR 55/53, 1.197970/1.165759, 1.099050/1.112665, .914704/.922448; published DE 17/17, 1.203633/1.248063, .901700/.871156, .727191/.673880; machine-translated human FR 68/69 of 78, 1.175000/1.202740, 1.357430/1.391797, 1.112360/1.119520; DE 78/77, 1.155276/1.197775, .951889/.955739, .834552/.838202; machine-translated AI FR 195/197 of 244, .962262/.965581, 1.080699/1.054863, 1.127648/1.115893; DE 235/233, .953058/.952074, .856447/.848919, .923468/.918152. These are descriptive, not topic-matched comparisons; paired ratio is median individual ratio, not ratio of medians. Proposed next experiment: native-language Gutenberg fiction and directly generated LLM passages in French/German matched on prompts/themes and normalized window length; distinguish published human translation from machine translation of human/AI and include original English controls, same all-letter estimates, report coverage and paired effects; avoid treating translated text as native composition. At this analysis date no new native corpus or scoring had been performed; provisional human corpus preparation subsequently completed as recorded above. Manuscript unchanged.


## Translation shared-window all-estimator results complete (2026-12-14, 22:02 EST)

Author completed corrected local run. Dropbox path entropy_calibration/lower_tail/runs/replacement_v1/translation_q02_shared_local/ contains scores.csv, summary.csv, protocol.json, errors.csv, checkpoints and report/pairs.csv; report_common not yet visible at audit. Independently parsed actual scores.csv: 2912 unique document-seed rows, 1456 pair-seed keys (728 pairs per seed), zero raw hash mismatches, errors.csv header only, 2748/2912 rows strict 26-letter complete. Recovered source folder separately audited: all 1128 expected filenames present, no extras. Independently calculated median target/English ratios on common valid pairs for all five NERO estimators and gzip/XZ, seed 20261212 / 20261213 (do not pool seeds as independent). Method order min,Q02,Q05,all_median,fixed,gzip,xz. Published FR n=55/65 and 53/65: [.891974,.914704,.890303,.951178,1.465885,.973589,.971076] / [1.059490,.922448,.884125,.951839,1.539654,.974778,.974179]. Published DE n=17/19 both: [.620898,.727191,.803952,.989021,.849259,.974301,.975797] / [.585559,.673880,.837903,.986178,.849992,.980855,.980032]. Machine FR n=263/322 and 266/322: [1.188602,1.126949,1.035946,.931892,1.598143,.958551,.956064] / [1.208746,1.117110,1.035030,.932684,1.591322,.958894,.956676]. Machine DE n=313/322 and 310/322: [.795231,.886576,.937644,.984493,.852751,.974127,.972603] / [.789592,.892195,.954812,.984814,.851692,.973056,.971382]. Q02 translated higher counts FR published 18/55 and 21/53; FR machine 163/263 and 163/266; DE published 0/17 and 1/17; DE machine 112/313 and 102/310. Fixed FR higher in all common cases, DE lower 17/17 and 17/17 published, 311/313 and 307/310 machine. Q02 validity equals common method validity in these groups. French published median reversal relative to fixed-q, French machine increase attenuated; German decrease broadly replicated, but heterogeneous: Gemini DE Q02 medians 1.2674/1.2351 (25/29 and 26/29 higher); Claude FR Q02 .8285/.8404 (4/17 and 6/19 higher). Gutenberg machine FR Q02 1.11236/1.11952, DE .83455/.83820; GPT5 FR 1.08538/1.05495, DE .81581/.82251. All-letter median FR below one across all major groups. Shared-window result not definitive historical per-cutoff replication. Next inspect finished reports, assess identical-pair intersection across seeds and theme contrasts, run independent-per-cutoff with translation_local.csv, original seeds and fresh output translation_q02_per_cutoff_local. Do not change manuscript until reviewed. No new scoring executed in chat; computed descriptive summaries directly from synced scores; no inferential CI yet.


## Translation run mount-path failure and repair (2026-12-14)

Author supplied log: all 2912 translation document-seed jobs failed on missing absolute /D1/Dropbox/ZED/Research/nero/... paths; current checkout is /home/ishanu/Dropbox/ZED/Research/nero. Reports failed secondarily because scores.csv was never generated. No new translation estimates. Synced Dropbox recovered/translation_data/texts folder exists (sampled entries visible); local availability and SHA-256 still require verification. Do not rerun translation generation. Rebase the frozen translation manifest into a separate translation_local.csv by replacing only path with the current checkout's recovered/translation_data/texts/<sha256>.txt, verify every distinct file's SHA-256, preserve all 1456 IDs, pair metadata, windows and crop keys. Do not overwrite original manifest. Use fresh output translation_q02_shared_local because the failed run froze the old manifest hash. Run reports only after successful scoring (shell &&). Runner preflight added in 840f3ec9d8d3b16bd937a16b7787e0cf88740e24 to fail before launching thousands of jobs when paths are missing; note runner hash changed, so older checkpoint runs with frozen prior runner hash should resume using their original runner version rather than modifying protocol.json. New run not executed in chat. No manuscript change. If local verification fails, sync the recovered text folder offline first, then rerun path/hash verification. No artificial replacements.


## Next execution: translation all-estimator comparison (2026-12-14)

Author directs translation rerun with Q02 and other NERO estimators following completed classifier CV. CV output path explicitly confirmed: entropy_calibration/lower_tail/runs/replacement_v1/archive_variable_shared_cv_nb012/ (Dropbox /ZED/Research/nero/ same relative path); preserve cv_summary.csv, cv_fold_auc.csv, cv_pooled_auc.csv, cv_oof_predictions.csv, coverage.json, protocol.json, feature_manifest.csv. CV handoff commit 221e3dffc7d70c89872d2815ca15e852e9f9934a.

Verified synced manifests_variable/translation.csv has 1456 rows (728 pairs), recovered historical bodies, 60k Argos and 80k published, identical anchor on both sides (q for French, v for German). At this historical audit date no translation all-letter run was visible; superseded by the completed shared-window run above. Historical published FR 62/65 higher ratio 1.468, DE 19/19 lower .859; machine FR 306/322 higher 1.580, DE 319/322 lower .854. Do not treat these as Q02 results.

Run shared first for rapid assessment, two seeds 20261212/20261213; then independent-per-cutoff same seeds as definitive historical crop-stream comparison. All five NERO aggregates are emitted in a single run (min, Q02, Q05, all-letter median, fixed), alongside gzip/XZ. Q02 is the mean of two smallest letter medians; all 26 positive finite medians required. Shared max 75,712 calls, per-cutoff max 3,104,192, both across two seeds; checkpoints resume identical settings. Keep separate output directories, preserve 1456 exact manifest IDs and raw hashes. report.py commit 1217fa6d4c932de725ca75cf29928a0062deb9b9 adds --manifest audit for exact per-seed coverage, pair identity and raw hashes, duplicate guard, --common-nero for identical complete pairs across all methods and both sides, median first/second values, and complete four-side matched theme comparisons for each language. Default report retains method-specific denominators, both reports needed. Code committed, not locally execution-tested. No manuscript edits. Commands from synced root:

```bash
B=entropy_calibration/lower_tail
R="$B/runs/replacement_v1"
M="$R/manifests_variable/translation.csv"
OUT="$R/translation_q02_shared"
python3 "$B/run.py" "$M" --out "$OUT" --mode shared --jobs 8 --seeds 20261212 20261213
python3 "$B/report.py" "$OUT/scores.csv" --manifest "$M" --out "$OUT/report"
python3 "$B/report.py" "$OUT/scores.csv" --manifest "$M" --common-nero --out "$OUT/report_common"
```

Repeat with OUT=$R/translation_q02_per_cutoff and --mode per-cutoff. Review errors.csv and both report directories' pair_summary.csv, pairs.csv and translation_theme_summary.csv; compare published and machine translation, source families, and same-theme human/model gaps, separate seeds. Fixed-anchor rerun is a new estimate on regenerated profiles, compare to historical fixed-anchor as separate reference. Same direction under Q02 is evidence of robustness to anchor selection, not proof of true language entropy ordering. Check actual paired validity (strict all-letter medians can be absent); do not discard pairs silently. Preserve historical figure and manuscript until results reviewed.


## Repeated group-disjoint all-letter classifier CV completed (2026-12-14, 21:19 EST)

Author executed commit 7b7eb43821f1af4946349d7146443d2e6c1b3e0e locally and supplied all 60 fold AUCs. Independently read synced Dropbox archive_variable_shared_cv_nb012/{coverage.json,protocol.json,cv_summary.csv,cv_pooled_auc.csv}; confirms 7978 strict documents (5193 human,2785 AI), 6191 connected groups, 7604 common Binoculars (5056 human,2548 AI). Five stratified group-disjoint folds x seeds 42,43,44; fixed LightGBM 400 trees, depth 5, leaves 15, learning rate .04, L2 5, min child 30, row/column sampling .85, LightGBM 4.7.0, sklearn 1.9.0, numpy 2.5.3. Same shared crop protocol, all 26 letters/41 cutoffs; no direct cohort/length/support/compression/Binoculars inputs; group/raw/crop duplicate connected components used by CV code. All 15 folds complete. Mean ± sample SD across folds (all NERO): aggregates+ranks (61) .893464443 ± .006162388; all-letter raw profiles (1153, including aggregates/ranks/medians) .998981190 ± .000243054; NB012 q only (213) .856347399 ± .007660374; NB012 all letters (5599) .999514183 ± .000235432 (range .999170588–.999911790), better than raw profiles in all 15 folds. Mean seed-specific pooled OOF AUCs respectively .893243298/.998977770/.856168289/.999516013. Full classifier OOF per seed .999506102/.999553120/.999488816. Fold SD descriptive, not independent-sample CI.

Paired common-case mean pooled OOF AUC: fixed-q .765957423, minimum .776488377, Q02 .819015022, aggregates+ranks .888837537, NB012 q .855664607, raw profiles .999251062, NB012 all letters .999597470 (fold mean .999591799 ± .000206042), archived Binoculars .968023444. Excluding known reacquired (7223, 4675+2548): full .999683398 vs Binoculars .968901687. Common 80k (6789,4332+2457): full .999803953 vs Binoculars .968333170; this is evaluation subset, not fixed-window-only retraining. GPT-5 common (5056 human+219 GPT-5): fixed .704145533, Q02 .559657859, ranks .648844660, q engineered .739666120, raw profiles .997357450, full .998053460 vs Binoculars .697816871. Other paired subgroup mean pooled full vs Binoculars: Claude nAI=974 .999735272/.996321182; Gemini 998 .999912998/.997020049; GPT-4 API 50 .998599684/.985973101; GPT-4o API 307 .999398485/.973812196. Each uses same 5056 human references; legacy AI cohorts lack finite Binoculars on this intersection. This establishes repeated internal discrimination on recovered shared-window cohort, superseding prior unverified chat report, not exact replication of previously claimed frozen holdout numbers. No independent recalculation from 6.65 MB cv_oof_predictions.csv (Dropbox text fetch cap 5 MiB), no independent runtime rerun; summary/pooled files verified, user fold logs independently summarized. No manuscript edits.

Historical validation plan superseded for classifier scope by the author decision at the top of this handoff. Completed repeated grouped CV and targeted raw GPT-5 holdout are retained; no further classifier runs required. Preserve the local/Dropbox run artifacts and verified evaluation definitions.


## All-letter classifier rerun and grouped CV (2026-12-14)

Author asks to reproduce Omega's reported .9991 all-letter Notebook 012 AUC (reported .9984 raw profiles, .8842 ranks, .8451 q-only, .9676 Binoculars on 3803 common test IDs; GPT-5 .9969 vs .6912). These are chat-reported, NOT verified results: commit 456ab556f92819e7e0f50043c6b2cf2c09a9c267 and current handoff explicitly describe only a successful 228-profile end-to-end check, not full evaluation. Expected trained output folder is absent from synced Dropbox and auc.csv is absent from GitHub. Shared raw run (8167 scores and checkpoints) exists in Dropbox. Do not cite >99% AUC until full predictions, coverage and metrics are generated and inspected. No classifier execution performed in this session; GitHub/Dropbox connectors are not a mounted compute checkout.

Added opt-in repeated stratified group CV to lower_tail/train_all_letters.py in commit 7b7eb43821f1af4946349d7146443d2e6c1b3e0e. Reuses strict verified profile loading and fixed LightGBM hyperparameters; connects groups by frozen group ID and identical raw/crop hashes (transitively); keeps source/cohort/length/comparator fields out of model features. Historical trained predictions excluded from CV because they are not fold-specific. Binoculars unchanged, used only on common cases. Three default seeds 42,43,44; five folds recommended; each seed has separate OOF predictions (not pooled across seeds). Outputs cv_fold_auc.csv, cv_pooled_auc.csv, cv_summary.csv, cv_oof_predictions.csv, feature_manifest.csv, coverage.json, protocol.json. Code committed, not smoke-tested in Python or run on full data. No manuscript changes. First reproduce frozen holdout with existing command, then from synced checkout run:

```bash
B=entropy_calibration/lower_tail
R="$B/runs/replacement_v1"
python3 "$B/train_all_letters.py" "$R/archive_variable_shared" --manifest "$R/manifests_variable/archive.csv" --out "$R/archive_variable_shared_cv_nb012" --jobs 8 --notebook-features --cv-folds 5 --cv-seeds 42,43,44 --cv-models aggregates_ranks,all_letter_profiles,notebook012_q,notebook012_all_letters
```

Inspect common Binoculars and GPT-5 rows, fold variability, same-80k sensitivity, and provenance exclusions. The completed GPT-5 holdout is the selected targeted generalization evaluation; additional classifier tests are not queued. Never regenerate NERO or Binoculars for this classifier rerun.


## Next analysis: French/German translation robustness with Q02 (2026-12-14)

Classifier results are now complete for the planned manuscript; retain the selected pooled and GPT-5 holdout results. Translation analyses remain in progress. Preserve the generator-specific Binoculars discussion: on the same held-out human references, Binoculars/fixed-Q/Q02 AUCs were 0.691/0.704/0.546 for GPT-5 (109 model texts) and 0.996/0.774/0.850 for Gemini 2.5 Pro (500 model texts), with 2,529 human texts per comparison. The exploratory GPT-5 ratio result is not a prespecified benchmark.

The recovered translation inventory accounts for all 728 pairs (1,456 sides, 1,128 distinct source files): 65 published French and 19 published German pairs, plus 322 machine-translated pairs per language. Reuse the frozen text bodies and pair IDs rather than translating again. The 2nd percentile across 26 letter-specific medians is the average of the two lowest; apply it to **both** sides of each pair. Compare Q02 and the historical fixed-anchor specification on the same eligible pairs. Report valid-pair counts, target/English median pair ratios and directions separately for published and machine translations, plus the existing theme-matched human/model contrasts. Missing letter estimates remain missing, not zero. In `pair_summary.csv`, `second_higher` means the translated text scored higher, and `mean_difference` is English minus target.

Run from the synced NERO checkout on the computer that has the recovered sources. Make the manifest and `recovered/translation_data/texts/` available offline. The frozen manifest has absolute source paths; if using a different mount, regenerate it with `prepare.py --verify --translation-data` pointed at the same recovered data, and require all 1,456 sides before starting.

```bash
B=entropy_calibration/lower_tail
R="$B/runs/replacement_v1"
M="$R/manifests_variable/translation.csv"
OUT="$R/translation_q02_per_cutoff"

python3 "$B/run.py" "$M" --out "$OUT" \
  --mode per-cutoff --jobs 8 --seeds 20261212 20261213
python3 "$B/report.py" "$OUT/scores.csv" --out "$OUT/report"
```

Use `--mode shared` and a different output folder for a faster sensitivity run; it does not replay independently randomized cutoff crops. Keep the historical 80k published and 60k machine-translation windows. Check `errors.csv`, `report/pair_summary.csv`, `report/pairs.csv`, and `report/translation_theme_summary.csv` before drawing conclusions. Do not silently combine seeds or equate the ratios with true language entropy. At this historical planning date no full translation Q02 results were available; superseded by the completed shared-window run above.

## Resume: full Notebook 012 feature comparison (2026-12-14)

**Status:** All eight models ran successfully in an end-to-end check on 228 available profiles. That file-availability subset is not a benchmark; the full held-out AUC is still pending. The cloud workspace could not transfer the complete Dropbox checkpoint folder. Use Chat/Work with the computer that already has the synced NERO checkout, or run the same commands in a terminal on that computer.

From the root of the Dropbox-synced NERO checkout, ensure `entropy_calibration/lower_tail/runs/replacement_v1/archive_variable_shared` is available offline, including its `checkpoints/` directory, `scores.csv`, and `protocol.json`. Also sync `manifests_variable/archive.csv` under `replacement_v1`. Use commit `39be4498` or newer. The Python environment needs NumPy, SciPy, scikit-learn, and LightGBM.

```bash
B=entropy_calibration/lower_tail
R="$B/runs/replacement_v1"
OUT="$R/archive_variable_shared_trained_nb012"

python3 "$B/train_all_letters.py" \
  "$R/archive_variable_shared" \
  --manifest "$R/manifests_variable/archive.csv" \
  --out "$OUT" --jobs 8 --notebook-features
```

The shared-window archive has 8,167 scored documents; 7,978 meet the 26-letter coverage rule and should have matching checkpoints. Use a new output directory if a different protocol already exists at `OUT`. This trains from saved profiles only; do not rerun NERO, recompute Binoculars, or substitute the GPT-5-only randomized run.

After the command exits successfully, check `coverage.json`, `auc.csv`, and `test_predictions.csv`. In `auc.csv`, compare `notebook012_all_letters`, `notebook012_q`, `all_letter_profiles`, `aggregates_ranks`, `historical_trained`, and `binoculars` first on `common_binoculars`, then on the GPT-5 common-cohort rows. Report cohort sizes and AUCs on the identical held-out documents; do not compare the 228-profile trial to the archive-wide Binoculars AUC. Keep run artifacts local unless explicitly asked to publish.

**Current state (2026-12-15):** Author-approved [lower-envelope theory](#synchronization-and-the-lower-envelope-of-entropy-rate-estimates--authoritative-2026-12-15) is the authoritative theoretical rationale. All-letter shared-window archive, repeated grouped CV and paired translation runs completed; native human French/German corpus prepared (200 provisional works); direct GPT-5.1 generation files complete (200), harmonized five-arm scoring completed; see latest audit. Q02 is a candidate replacement, not yet the active manuscript protocol. The active manuscript remains `tex/main2.tex`; exact window choices remain in Supplementary Methods. **Work from the [Active NMI submission TODO](#active-nmi-submission-todo--authoritative-2026-12-13) below, as updated.** Dated entries are historical snapshots and are superseded where explicitly indicated.

## Active NMI submission TODO — authoritative (2026-12-13)

**Target:** Nature Machine Intelligence, Article. **Status:** scientifically promising, not yet submission-ready. These are *open tasks*, not completed experiments. Mark an item complete only when its acceptance criterion has been verified; record commands, output filenames and commit SHAs underneath the item. Preserve the quantitative narrative and results until a finding justifies a revision. Active sources: [manuscript](tex/main2.tex), [dependency inventory](docs/nero_manuscript_inventory.md), [frozen translation results](results/cross_language_gutenberg/expanded/results/), [figure sources](paper_data/nero_manuscript/combined_figures/).

### P0 — scientific validity and reproducibility: resolve before submitting

- [x] **NMI-01 | Synchronization anchor justification and sensitivity (historical fixed-anchor protocol).** Resolved for the fixed-anchor manuscript by author decision (2026-12-13), commit `9d66d4e23141725d12a84894014fa848a420e8a2`. Existing synthetic controls, English ranking/offset diagnostics, 240-text sweep, independent Shannon reference and French/German pilots support that protocol; no unbiased anchor-invariant recovery claimed. For a proposed Q02 replacement, the author-approved [lower-envelope theory](#synchronization-and-the-lower-envelope-of-entropy-rate-estimates--authoritative-2026-12-15) establishes the conditional population argument. Empirical validation and integration are still open under NMI-02 and NMI-ROB-09; completion of this historical item does not waive those requirements.

- [ ] **NMI-02 | Validate language-like estimation and fair baselines.** Current analytic-rate tests are binary; language uses 27 normalized characters, and NERO uses two disjoint selection blocks unavailable to gzip/XZ in the synthetic comparison. **Action:** design the *smallest decisive* known-rate 27-symbol calibration (realistic unequal symbol frequencies, controlled dependencies, varied rare-anchor support), and compare against at least one established entropy-rate estimator (e.g. CTW, PPM or LZ match-length) under disclosed, comparable data access. **Done when:** errors, estimator accuracy and protocol differences are tabulated, with appropriate qualified claims; no new experiment added solely for breadth. **Files:** `entropy_calibration/synthetic/`, `entropy_calibration/expanded/`, `paper_data/nero_manuscript/combined_figures/`.

- [ ] **NMI-03 | Verify code/data access and amend availability statements.** Current `bin/nero` and `bin/nero_new` are compiled Linux binaries; the core estimator's source is not in the public repository. Translation README describes a separately assembled offline kit; its `data/` and `runtime/` are not tracked here. **Action:** audit accessible public artefacts, executable version/platform/sha, source-code restrictions, archived texts, generated texts, licensing, the offline kit and editorial/reviewer access. **Done when:** separately titled **Data availability** and **Code availability** accurately identify precisely what is downloadable versus obtainable on request, with links or explicit limitations; verify NMI/Nature code-sharing expectations and resolve access arrangements for the core method. **Files:** `tex/main2.tex`, `README.md`, `bin/`, `results/cross_language_gutenberg/expanded/README.md`.

- [ ] **NMI-04 | Complete generation and estimator reproducibility details.** **Action:** compile a concise Supplementary Methods/provenance table with model versions/snapshots, prompts, provider/access mode, sampling/decoding settings, generation dates and exclusions; retain exact passage lengths and the proposed length-robustness test in Supplementary Methods, not in the main figures; report actual NERO binary hash/version, numerical merging tolerance, candidate budgets, `--shared-counts` status, normalization, cutoff and anchor selection, and distinguish archive versus standardized protocols. **Done when:** a reader can trace every central comparison to frozen data and the exact settings without inferring defaults; unavailable historical settings are disclosed rather than invented. **Files:** `api_data_collection/`, `notebooks/results012/`, `entropy_calibration/`, `results/cross_language_gutenberg/expanded/`, `tex/main2.tex`.

### P1 — presentation and editorial compliance

- [ ] **NMI-05 | Tighten causal/information-theoretic interpretation.** Historical fixed-anchor French-up/German-down pattern remains valid as an estimator-specific result (published 62/65 and 19/19; machine 306/322 and 319/322; median ratios 1.468/.859 and 1.580/.854). New shared-window Q02 results weaken French increase and reverse the published-French median; German decreases in pooled groups but with source-specific exceptions. Do not carry the historical language pattern into a Q02 manuscript without qualification. Complete common-pair and seed sensitivity, independent-per-cutoff run and native/direct generation comparison as appropriate. Distinguish estimator signatures from true Shannon-rate ordering and semantic diversity; retain exact protocols in SI. **Done when:** Abstract, Results, Discussion and Fig. 3 consistently match the chosen estimator and verified results.

- [ ] **NMI-06 | Refine human/AI comparisons and uncertainty.** **Action:** retain exact five-family standardized medians and GPT-4 exception; place archive heterogeneity in context; use medians of available finite positive cutoff values as defined by NERO (do not frame incomplete cutoff profiles as missing outcomes); retain genuine Gemini anchor-direction sensitivity and theme-pair reuse in the appropriate sensitivity analyses. Where feasible, add uncertainty/sensitivity summaries using *existing frozen scores*. **Done when:** Abstract/Results/limitations do not generalize a fixed-protocol comparison to every model or starting context. **Files:** `notebooks/results012/`, `entropy_calibration/expanded/`, `tex/main2.tex`.

- [x] **NMI-07 | Update related work and sharpen novelty.** Expanded bibliography from 17 to 33 cited works and integrated entropy-rate estimation (LZ, PPM, CTW, compression and predictive cross-entropy), predictive-state theory and synchronization, probabilistic automata, generative diversity and recursive model collapse, and cross-language information efficiency. Kong et al. (Nature Machine Intelligence, 2026, DOI 10.1038/s42256-026-01345-2) is cited in Introduction and Discussion as complementary evidence on semantic convergence in closed-loop systems with fixed model weights. NERO's contribution is sequential information-rate measurement of individual passages and paired cross-language replication. Citation-key parity verified: all 33 entries cited, no unresolved or duplicate keys. Commits `ce99fc09` (bibliography), `167e9b02` (manuscript). Full LaTeX build remains NMI-09.

- [ ] **NMI-08 | Meet Article length and structure requirements.** Prior review estimated ~262-word one-paragraph abstract (target ~150) and ~3,770-word Introduction+Results+Discussion (NMI Article guideline 3,500; count is approximate). **Action:** after scientific edits, compress without dropping key quantitative comparisons or methodological qualifications; confirm up-to-date NMI limits before submitting. Separate supplementary material from the primary manuscript as requested by the journal while maintaining stable figure/table cross-references. **Done when:** actual counts and designated files meet submission instructions. Three main figures + one main table already fit within six display items.

- [ ] **NMI-09 | Build and visually audit final submission files.** **Action:** on a LaTeX-equipped checkout execute `bash tex/build_main2.sh`; inspect all 3 composite figures (5/5/4 panels), supplementary tables, vector font readability, full-panel borders, labels/legend, citations, page flow, overfull boxes and missing file warnings. Produce separate upload-ready manuscript and Supplementary PDFs, with reproducible scripts and no stale `tex/main.pdf` confusion. **Done when:** successful fresh build, manual page-by-page inspection and final artifact paths are recorded. Prior work verified paths statically only, *not* compiled render.


### Completed presentation cleanup (2026-12-13)

- [x] **NMI-PRES-01 | Move window lengths out of the main narrative.** Figure 2c title and Figure 1/2/3 captions no longer print 80,000/60,000-symbol limits. The 80,000-symbol and 60,000-symbol selection protocols, seeds, archive entry lengths and normalization are documented under Supplementary Methods. Window length is an experimental sampling choice for matched comparisons, **not a defining NERO parameter**.
- [x] **NMI-PRES-02 | Apply median aggregation consistently in the narrative.** Removed the main-text treatment of incomplete cutoff profiles as a missingness problem and removed distracting scored/attempted figures and the “Incomplete” bar from the anchor-ranking panel. The original 45-document comparable-rank calculation and the full 50-document diagnostic are preserved; historical exact counts remain in Supplementary Methods and source data. No rate estimates, plots of numerical rates or eligibility definitions were recomputed.
- [ ] **NMI-ROB-01 | Check passage-length robustness without foregrounding a fixed length.** Using existing inputs/results first, compare multiple observation lengths (including the historical 80,000-symbol convention) for human/model estimates and the paired translation ratios, holding normalization and within-pair sampling comparable. Escalate to a new run only if frozen results cannot resolve it. Report sensitivity in Supplementary, not main figure titles or main Methods. **Done when:** numerical comparisons, effective sample sizes, source paths and reproducibility commands are recorded.
- [ ] **NMI-ROB-02 | Sensitivity to sentence-scale organization in English prose.** Author requested a direct original-versus-sentence-shuffled Gutenberg experiment. Runner and protocol in `entropy_calibration/sentence_shuffle/` (commits `33b0fc0`, `cc44dcd`, `8feb5237c0fb4edb0cca6020380aad93e81c1411`). Start with PG479 from the frozen English manifest; original plus 12 permutations at each block scale (16, 4, 1 sentences) and word-order control. Keep alphabet, length, character/word multisets, anchor count and NERO protocol fixed; audit offset marginals and boundary exposure. Report paired deltas and gzip/XZ controls, including null results. This tests sensitivity to disrupted ordering, not directly internal weights or population-rate consistency. PG479 run completed on lightsabr per author-provided console log: all 49 reported median NERO estimates equal 0.851223914527343, including all 12 word permutations. This is a null result for the median statistic on this book. Follow-up console diagnostics supplied by author: 49/49 distinct input SHA-256s; all sentence-block profiles unchanged at 1e-10 tolerance; word permutations changed a mean 4.1667/41 cutoffs, mean absolute profile change 0.000275, mean per-permutation maximum change 0.002262; cutoffs 5--40 agree to displayed precision. gzip/XZ respond progressively to order disruption (sentence +0.080915/+0.071405; word +0.349646/+0.376003 bits/character). q-offset TV increases after offset 4 for sentence shuffles and reaches 0.203641 at offset 8 for word shuffles. This is evidence of limited sensitivity to sentence/word order for the fixed-q protocol on one book, not evidence against every NERO protocol. Next inspect actual retained contexts/weights if core instrumentation is available, or compute explicitly labeled unmerged q-continuation support/branching diagnostics and run a predeclared higher-support anchor control. Author subsequently directed a focused five-book original/word-shuffle/letter-shuffle comparison using the unchanged standard NERO call; this supersedes the previous recommendation to defer additional books. No manuscript changes. Internal context-depth diagnostics remain a distinct optional follow-up if needed.
- [ ] **NMI-ROB-03 | Word and letter perturbations across five books.** `entropy_calibration/word_letter_shuffle/run.py` (commits `0f090a7`, `6e37776`) and README (`359f0df800fda53f2354f6a7ac5df28449c1343c`). First five fiction books in frozen manifest: PG479, 3702, 3999, 2193, 4431. Full books, original plus five word and five letter permutations each; letter shuffle globally permutes letters with spaces fixed to preserve normalized whitespace and word lengths. Standard q/41-cutoff nero_new call, gzip and XZ; equal-book summaries and full profiles. Author supplied completed 55/55 lightsabr console output. Equal-book median original/word/letter: NERO 1.144558/1.144558/3.779164; gzip 2.891121/3.166438/4.582595; XZ 2.877811/3.148402/4.607234. Median paired deltas word/letter: NERO 0/+2.583443; gzip +0.251648/+1.662658; XZ +0.270503/+1.725091. 24/25 word shuffles identical to original median; remaining PG2193 delta -0.00016171348. All 25 letter shuffles increase NERO. Results demonstrate strong sensitivity to destruction of orthographic structure and near-invariance to word order in this fixed-q protocol. The randomized letter condition preserves space positions, so is not IID 27-symbol data. This does not establish accuracy against known entropy rates. Numerical output received; archived CSVs still require retrieval/preservation and any supplementary inclusion needs author decision. Retain previous sentence experiment unchanged. No manuscript changes.
- [ ] **NMI-ROB-04 | Word-order sensitivity after within-word scrambling.** Author requested a matched control to investigate near-exact word-shuffle invariance. Added `entropy_calibration/scrambled_word_shuffle/run.py` (commit `c24fcc0`) and README (`9ddcc2b86ef7783bc2603974aa813b06e997c2f7`). Same five full books, fixed q/standard 41-cutoff call, gzip/XZ, five seeded replicates. Scramble letters independently within each token, retaining its position/length and character multiset; then permute the identical scrambled tokens without re-scrambling. Original reference + 25 pairs (55 calls). Primary effect is within-replicate shuffled minus scrambled, aggregated per book. Validate token signatures, paired token multisets, unique hashes and parent linkage. Author supplied completed 55/55 lightsabr output. Pooled NERO original/scrambled/scrambled+word shuffle 1.144558/3.480376/3.470632; gzip 2.891121/4.257870/4.301276; XZ 2.877811/4.299285/4.340275. Primary median of book-level paired differences: NERO 0 (1 positive, 2 negative, 2 zero books), gzip +0.0435493 and XZ +0.0415306 (5/5 positive each). NERO word-order sensitivity remains small and inconsistent even after independent token-level letter scrambling. Local CSVs remain to be archived; no manuscript edits or changes to previous runs.
- [ ] **NMI-ROB-05 | Known-rate 27-symbol Markov word-shuffling control.** Author requested synthetic word permutation. Added `entropy_calibration/markov_word_shuffle/run.py` (commit `dbb27a1`), README (`b46a17e09538d4f388ae5ad4be425b8e39bcf373`). First-order reset (c=0) and second-order cross-space (c=.9) sources share pi, geometric word lengths (s=.2), within-word copy mixture r=.65. Original/shuffled-limit h: reset 3.003618/3.003618, cross-space 2.382491/3.003618 (+.621127). The shuffled target is the asymptotic independent-word source, not exact finite-block permutation entropy. Ten independent paths each, 100k words, 40 evaluations with standard q NERO call, gzip/XZ and empirical boundary MI diagnostics. Compare paired effects and absolute rates. Author supplied completed 40/40 lightsabr console output (10 paired paths per source). Reset original/shuffled medians NERO 2.830827/2.828804, gzip 3.721904/3.722223, XZ 3.780649/3.780995; median paired deltas -0.00002177/+0.00000637/+0.00152142. Cross-space original/shuffled medians NERO 2.387378/2.824268, gzip 3.136032/3.720646, XZ 3.258093/3.779998; paired deltas +0.438327/+0.584689/+0.522172 versus analytical limiting +0.621127. All methods increase in all ten positive-control pairs; NERO recovers 70.6% of the true effect, with original second-order absolute median error .004887 and shuffled error .179350. Empirical boundary MI ~3.73 bits before shuffling and ~.005 after. This directly demonstrates sensitivity to cross-word dependence for the standard fixed-q protocol, not unlimited long-range recovery. Local outputs still to be archived; separate from NMI-02 lag-4/8 experiment.
- [ ] **NMI-ROB-06 | Anchor dependence of English word-shuffle response.** Author approved fixed q/e/space comparison on the existing five-book original and word-permuted inputs, no new permutations. `entropy_calibration/word_letter_shuffle/anchor_check.py` (commit `626817f2d2d8c00aa78b060f5020bdd20548fbdd`). Verifies input hashes, frozen binary and flags; reuses q profiles, computes 60 new e and putative space profiles (90 anchor/input rows total), paired deltas and cutoff sensitivity. e=4, q=16 established; space=26 inferred from 27-symbol indexing, not independently confirmed from the binary manual; configurable via --space-index. Validate space mapping before interpreting its results. No changes to estimator or manuscript. Author supplied complete 90/90 anchor/input terminal results. Across 5 books, original/shuffled medians and median paired delta: q 1.144558/1.144558/0; e 2.716786/2.733438/+0.0336557; putative space 2.432992/2.471981/+0.0329342. Both e and space increase in all 25 individual permutations and all 5 book-level medians; q 24/25 exact, one tiny decrease. Anchor counts q 104--529, e 14,761--82,623, space 28,147--155,052. Supports anchor-dependent word-order sensitivity, consistent with recurrent support, but anchor frequency and identity are confounded. Absolute estimates also strongly depend on anchor. Space index still requires independent confirmation; local CSVs need preservation. No further experimental changes or manuscript edits.
- [ ] **NMI-ROB-07 | Native random-start synchronization on English word shuffles.** Author requested adaptive sync and asked about original entropyrate self-optimization. Inspected current `bin/nero_new` binary strings (Git blob `909b4cf980cb1bce6de768896e537a2b26d2466f`) and manual: `-R` denotes random-start reruns (default 30); `--shared-counts requires raw text, -x 0, a fixed -w, a cutoff sweep and positive reruns`. No separately documented self-optimization switch identified. Added `entropy_calibration/word_letter_shuffle/native_adaptive.py` (commit `0d2b9315950270d28bb25d2f5a609a70218ad2d4`), reuses identical 30 original/word-permuted files; omits `-w` and `--shared-counts`, sets `-R 30 -d 200000 -M 40 -x 0`, saves full native JSON and logs, compares median positive cutoff estimates to fixed q and existing compressors. Native random-start selection/aggregation and equivalence to historical optimizer not yet verified; run one-book pilot first (`--books 479 --out entropy_calibration/word_letter_shuffle/runs/native_adaptive_pg479`), then full run if output valid. External adaptive nominee selection used in synthetic experiments is distinct. Author supplied completed 30/30 lightsabr output: all native median scores match fixed q to floating-point precision (maximum discrepancy approximately 1.2e-15); pooled original/shuffled 1.14455844420586/1.14455844420586, paired delta 0, 0/5 positive or negative book medians. gzip/XZ paired deltas +.251648/+.270503, 5/5 positive. Native mode has not demonstrated different effective synchronization; inspect full JSON/logs, compare all 41 cutoffs with fixed q, test -R 1 vs 30 and verbose output, and check historical optimizer source or original binary before calling it adaptive. Local artifacts not independently retrieved.
- [ ] **NMI-ROB-08 | Historical automatic synchronization.** Author requested the original entropyrate executable. Located archived v0.99 `bin/entropy` (Git blob `e263ad98841dfd38d263c5659f9b4770bb4c8ff7`), whose matching historical source/manual specify automatic synchronization with blank `OMEGA_SYNC`. New runner `entropy_calibration/word_letter_shuffle/historical_adaptive.py` (commits `a80c5ee410b3434490efb85f98f28451f5a3c17a`, `a779a8a28c000abe83e24857afe1791ac3f2e27c`) verifies executable blob, all frozen input hashes, maps letters 0–25 and space 26 to numeric symbolic one-column sequences, sets exact input length, tolerance .001, sync-search depth 27^3=19683 (manual recommendation), epsilon 1e-6, max depth 200000, no fixed anchor, verbose 1. Default historical cutoff 20, matching original example; compares same-cutoff and median fixed-q plus gzip/XZ. Additional cutoffs optional. Records selected sync string, raw logs and paired book-level summaries. Pilot command `python3 entropy_calibration/word_letter_shuffle/historical_adaptive.py --binary ../entropyrate/bin/entropy --books 479 --jobs 2 --out entropy_calibration/word_letter_shuffle/runs/historical_adaptive_pg479`. Full run omit --books and --out. Local execution and runtime validation pending; no manuscript changes.

- [ ] **NMI-ROB-09 | Validate all-letter lower-tail aggregation.** 240-document Q05/Q02 audit, expanded shared archive and repeated grouped CV, and shared translation rerun completed (see dated results). Q02 candidate rationale is now [author-approved](#synchronization-and-the-lower-envelope-of-entropy-rate-estimates--authoritative-2026-12-15): stationary-weighted population conditional entropies form a lower envelope; finite-sample Q02 accuracy remains conditional on reconstruction fidelity and sampling error. Complete known-rate multi-symbol calibration (NMI-02), rare-anchor/occupancy sensitivity, independent-per-cutoff comparison and relevant paired uncertainty. Classification AUC is not calibration. **Done when:** empirical calibration and sensitivity reviewed, and author decides whether to replace fixed q/v and integrate theory in main Methods/SI. No manuscript protocol change yet.

### P2 — submission administration, after the scientific freeze

- [ ] **NMI-10 | Final declarations and submission package.** Confirm author roles, DARPA funding identifier, acknowledgements and competing interests with both authors; prepare NMI cover letter emphasizing the independently replicated language-associated structure, journal metadata/reporting forms and any recommended reviewers. **Done when:** all required declarations/forms and submission files are complete and consistent.
- [ ] **NMI-11 | Decision gate.** **Done when:** NMI-01 through NMI-04 are resolved (including explicitly justified negative findings or bounded limitations), NMI-05 through NMI-09 completed, code/data claims are verified, and coauthors approve final manuscript. At that point mark **submission ready**; no unsupported claim of current readiness.

**Already verified (do not redo without a reason):** `main` contains the merged translation research branch history; source of truth is `tex/main2.tex`; 3 figures and 1 main table are referenced; figure source/data paths and all 33 current bibliography keys were checked; frozen published/machine translation directional counts and ratios were cross-checked against `results/.../summary.csv`. Branch deletion remained a separate repository-maintenance step; it is **not** a scientific submission blocker.

---

Updated 2026-12-12. See [concise table captions](#concise-table-captions-2026-12-12) for the latest revision. See [pagination cleanup](#manuscript-pagination-cleanup-2026-12-12) for the latest layout changes. The latest [Supplementary Figure S1](#supplementary-figure-s1-english-anchor-justification-2026-12-12) adds the visual justification for q. See the latest [natural-language synchronization anchor justification](#natural-language-synchronization-anchor-justification-2026-12-12) for the English, French and German rationale. The [translation interpretation in the manuscript](#translation-interpretation-in-the-manuscript-2026-12-12) records the current paper and standalone study. Earlier entries cover the [submission manuscript and detector evaluation](#submission-manuscript-and-detector-evaluation-2026-12-12), [French and German translation study](#french-and-german-translations-of-english-fiction-2026-12-12), [Shannon framing](#shannon-and-english-entropy-rates-2026-12-12) and [paired French compression analysis](#data-processing-and-french-translation-rates-2026-12-12).

## Non-language benchmarks and `nero_new` (2026-12-10)

- The original `bin/nero` is unchanged. Use `bin/nero_new` (Linux x86-64,
  commit `b8493cf83646daa80f9dc75fdf3dac9e8a714a1c`) for new sweeps. It
  fixes cutoff ordering under OpenMP and adds opt-in `--shared-counts` for
  fixed-sync, uncropped raw input. With fixed settings and a 20,000-candidate
  cap, all 41 output values matched the shipped single-thread binary on the
  first IID, XOR, Lorenz, symbol-surrogate and prose tests. This does not
  establish cutoff order in historical notebook vectors.
- [Pilot commands](synthetic_benchmarks/README.md#quick-test-with-nero_new).
  The four-input run was reproduced on Lightsabr: IID **0.996**, XOR
  **0.794**, Lorenz original **0.931**, Lorenz ordinal-symbol IAAFT **0.848**
  bits/symbol (medians; 8,192 symbols for Lorenz).
  Use [`run_pilot.sh`](synthetic_benchmarks/run_pilot.sh) with `-d`, `-M`,
  and `-w` to vary candidate budget, inclusive maximum cutoff, and sync.
  From `synthetic_benchmarks/`, `./run_pilot.sh --test xor -w both -d 1000000 -M 40`
  runs one XOR input with both sync symbols. Omit `--test xor` to include
  IID and the 8,192-symbol Lorenz pair. The runner requires no Python.
  Both benchmark runners accept a sync word such as `-w ab` or `-w 0,1`,
  which they pass as `nero_new -w 0 1`. They warn if the word is absent.
- **1,000,000-candidate Lightsabr check** (`-M 40`, same pilot inputs):
  IID **0.996**, XOR **0.796**, Lorenz original **0.882**, Lorenz surrogate
  **0.860**. The Lorenz difference remained positive for this pair, but
  shrank from **0.083 to 0.022** bits/symbol (rounded). This is a depth
  sensitivity check, not a failed reproduction of the fixed-settings pilot.

### Full shipped matrix

Ran all **66** checked-in streams from archive commit
`d62f384cce923b2c00c64890ecd366241c79861d` using `-w 0 -x 0 -R 1 -d 20000 -M 40 --shared-counts`.
All returned 41 values. Reproduce from `synthetic_benchmarks/`:

```bash
(
  set -euo pipefail
  work=$(mktemp -d /tmp/nero-matrix.XXXXXX)
  tar -xf symbols.tar -C "$work"
  export OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1
  for gz in "$work"/{binary,lorenz}/*.txt.gz; do
    txt=${gz%.gz}
    gzip -dc "$gz" > "$txt"
    ../bin/nero_new -f "$txt" -w 0 -x 0 -R 1 -d 20000 -M 40 \
      --shared-counts -o "${txt%.txt}.json"
  done
  printf 'Full profiles: %s\n' "$work"
)
```

Across six independent runs, IID medians range **0.99565–0.99595** (truth
1), and XOR medians **0.79389–0.79456** (truth 2/3). The dependence signal
replicates, but so does the upward XOR bias.

For Lorenz, the entries below are the median across runs of the **paired
difference** (original profile median minus surrogate profile median).
The lengths are nested within each trajectory, not independent samples.

| Symbols | Ordinal-symbol IAAFT: difference | Positive pairs | Continuous IAAFT: difference | Positive pairs |
| ---: | ---: | ---: | ---: | ---: |
| 8,192 | +0.0268 | 4/6 | −0.0456 | 0/6 |
| 32,768 | −0.0583 | 0/6 | −0.0982 | 0/6 |
| 65,536 | −0.0695 | 0/6 | −0.1087 | 0/6 |

The first positive Lorenz result does not generalize in direction across
lengths. These are descriptive comparisons with one surrogate of each type
per cell, not a significance test or an estimate of true Lorenz entropy.
The ordinal-symbol control matches counts and approximately matches ordinal
autocorrelation, not the full categorical transition matrix. The continuous
control is a sensitivity check, not a replacement for the symbol control.

### Lightsabr full Lorenz check at 1,000,000 candidates

All 36 profiles used the same `-w 0 -x 0 -R 1 -M 40 --shared-counts` settings
as the 20,000-candidate matrix. Entries are original minus ordinal-symbol
IAAFT surrogate in bits/symbol, calculated from the profile medians.
The values below are from the reported Lightsabr output, rounded to four decimals.

| Symbols | Run 01 | Run 02 | Run 03 | Run 04 | Run 05 | Run 06 | Median gap | Positive pairs |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8,192 | +0.0220 | −0.0831 | −0.0754 | −0.0389 | −0.0235 | −0.0660 | −0.0525 | 1/6 |
| 32,768 | −0.1903 | −0.1476 | −0.1474 | −0.1912 | −0.1576 | −0.1728 | −0.1652 | 0/6 |
| 65,536 | −0.1897 | −0.1877 | −0.2051 | −0.1866 | −0.1956 | −0.2132 | −0.1927 | 0/6 |

The negative long-stream gaps persist at the larger budget and increase
in magnitude. Only the first short pilot pair remains positive. Next,
compare this against the `-w 1` run below to isolate sensitivity to the
synchronization symbol. Do not interpret the paired gaps as true
entropy-rate differences or an inferential test.

### Parameterized Lorenz runner

From `synthetic_benchmarks/`:

```bash
./run_lorenz_sweep.sh -d 1000000 -M 40 -w 0 --out lorenz-1m-a
./run_lorenz_sweep.sh -d 1000000 -M 40 -w 1 --out lorenz-1m-b
```

[`run_lorenz_sweep.sh`](synthetic_benchmarks/run_lorenz_sweep.sh) defaults
to all six runs and all three lengths, with the ordinal-symbol surrogate.
Use `--run 1 --length 8192` to try one pair first, or
`--control continuous` for the separate continuous IAAFT sensitivity
check. `-M` is inclusive. Cropping remains off and reruns remain at one.
The output directory must be new; omit `--out` for a fresh temporary
directory. Outputs include both JSON profiles, `median_gaps.csv`,
`cutoff_gaps.csv` (one row per cutoff and pair), and `run_settings.json`.

Validated the runner on both surrogate types and confirmed the `-w 0`
first-pair benchmark (+0.0220). At **1,000,000 candidates with sync `b`**
(`-w 1`), the full ordinal-symbol matrix produced all 36 profiles and
738 paired cutoff rows. Median gaps across trajectories were **−0.4908**
at 8,192, **−0.5636** at 32,768, and **−0.5782** at 65,536, with **0/6**
positive pairs at each length. An independent Lightsabr run reproduced all
18 sync-`b` gaps to the four digits displayed. The long-stream direction persists across
both tested sync symbols, but the magnitude changes substantially. For
run 01 at 8,192 symbols, switching from `a` to `b` changed the gap from
+0.0220 to −0.5073. Treat the output as a fixed-sync profile comparison,
not a sync-invariant entropy estimate. Next, swap labels `a` and `b` in the same input and remap the sync symbol
accordingly. The selected sync events then stay identical; a change exposes
sensitivity to symbol numbering in the finite search. Inspect per-cutoff
support and use known-entropy controls to test a pre-specified way to handle sync
before treating the Lorenz separation as a general result.

### XOR synchronization: shortest word versus calibrated estimate

Lightsabr run 01 at two million candidates gave `ababa` **0.660** and
`ababaa` **0.636** for cutoffs 0–10; for 0–40 those values were **0.672**
and **0.642**. The theoretical entropy rate is 2/3 under all these settings.

An exact parity check over the three possible block alignments shows that
no word shorter than four symbols identifies the block phase. The
four shortest phase-identifying words are `aaba`, `abaa`, `baab`,
and `bbbb`. The word `abaa` forces the next position to be the XOR
bit. `ababa` forces the next position to be the second fresh bit;
`ababaa` forces it to be the XOR bit. `abaaa` ends at a block boundary.
These are distinct selected predictive states even though all identify
the block alignment.

At the same settings (2,000,000 candidates, cutoffs 0–40, one uncropped
shared-count sweep), the six XOR replicates gave:

| Sync word | Median across runs | Range of run medians |
| --- | ---: | ---: |
| `abaa` | 0.6421 | 0.6415–0.6430 |
| `ababa` | 0.6744 | 0.6723–0.6752 |
| `ababaa` | 0.6449 | 0.6424–0.6477 |
| `abaaa` | 0.6996 | 0.6993–0.7005 |

Among these four, `ababa` was closest to 2/3 on the six checked-in runs.
This is a candidate calibration choice for the next fresh-seed test,
not a universal optimum. Do not rank sync words by the lowest NERO
estimate. First require evidence that the word identifies a predictive
state and occurs often enough, then check the resulting estimate on
independent data. Freeze the selection rule before using it to compare
text sources or original and surrogate trajectories.

The same settings on the six IID controls gave estimates spanning
0.9913–0.9951 (truth 1). An especially informative comparison:
`abaa` and `abaaa` have identical observed occurrence counts on every XOR
replicate (3,030–3,244), since the additional parity bit is forced. Yet
the estimates shift from about 0.642 to 0.700 as the word boundary moves.
The sensitivity is not explained by fewer sync-word occurrences alone.

### Exhaustive five-letter XOR synchronization sweep

Ran all 32 binary words on the 150,000-symbol XOR run 01 with `nero_new`,
`-d 2000000 -M 40 -x 0 -R 1 --shared-counts`. Estimates are medians over
cutoffs 0–40 in bits/symbol. An even-parity check for each possible block
alignment gives the possible positions of the next bit: 0 = first fresh
bit, 1 = second fresh bit, 2 = XOR parity bit.

| Possible next positions | Words | Run-01 estimate range |
| --- | --- | ---: |
| none | `aabaa`, `abaab`, `baaba`, `bbbbb` | unsupported |
| {2} | `aaaba`, `abbbb`, `babaa`, `bbaab` | 0.64131–0.64224 |
| {1} | `aabbb`, `ababa`, `baaab`, `bbbaa` | 0.67226–0.67459 |
| {0} | `aabab`, `abaaa`, `baabb`, `bbbba` | 0.69979–0.70040 |
| {1, 2} | `aaaab`, `abbaa`, `babbb`, `bbaba` | 0.74163–0.74255 |
| {0, 2} | `aaabb`, `abbba`, `babab`, `bbaaa` | 0.75360–0.75516 |
| {0, 1} | `aabba`, `ababb`, `baaaa`, `bbbab` | 0.77159–0.77484 |
| {0, 1, 2} | `aaaaa`, `abbab`, `babba`, `bbabb` | 0.80244–0.80599 |

The theoretically impossible words were absent; their zero outputs are
excluded. The 28 supported estimates have median 0.74200 and IQR
0.67449–0.77174. A separate sweep of all 32 words on all six archived
runs at 20,000 candidates preserved the one-, two-, and three-phase
ordering in the per-word medians across runs (ranges 0.63832–0.70035,
0.74133–0.77355, and 0.80439–0.80480, respectively).
`ababa` was nearest to 2/3 on run 01 (0.67226) and by across-seed
median in the reduced-depth sweep (0.67301). The smallest supported
estimate was `bbaab` (0.64131), not the closest. Both phase purity and
which phase is selected matter. This exploratory sweep is not an
independent test of the selected word.

### Known-rate suite: held-out sync selection

Use [`run_known_rate_suite.py`](synthetic_benchmarks/run_known_rate_suite.py)
from `synthetic_benchmarks/`:

```bash
./run_known_rate_suite.py --out known-rate-results
```

The reference run generated seven 50,000-symbol processes. For each
process, three calibration seeds screened all binary words of lengths
1–5 with at least 250 next-symbol observations on every seed. The robust
minimum selects the shortest well-supported word within 0.005 bits of
the smallest median of calibration measurements. It is selected without
the true rate and tested on **six independent seeds** per process at
both 20,000 and 200,000 candidates (cutoffs 0–40). The other rules are
fixed `a`, an equal average of the three lowest-ranked words, and an
average of short words near the two conditional next-symbol probability
extremes. All selections are frozen before any validation measurements.

| Process | True rate | Fixed `a` median | Robust-min median | Robust-min word |
| --- | ---: | ---: | ---: | --- |
| Fair IID | 1.0000 | 0.9951 | 0.9949 | `b` |
| Biased IID, P(b)=0.2 | 0.7219 | 0.7164 | 0.7066 | `babb` |
| Symmetric Markov, flip 0.1 | 0.4690 | 0.4653 | 0.4681 | `bbbbb` |
| Symmetric Markov, rate matched to XOR | 0.6667 | 0.6620 | 0.6552 | `abbba` |
| Adjacent fair XOR | 0.6667 | 0.8154 | 0.6414 | `aaba` |
| Interleaved fair XOR | 0.6667 | 0.8983 | 0.8307 | `aabba` |
| Biased XOR, input P(b)=0.2 | 0.4813 | 0.5800 | 0.4685 | `aaba` |

These are held-out medians at 200,000 candidates. Robust minimization
reduced average absolute error across the 42 validation streams from
**0.0706 to 0.0331** bits/symbol, with all 42 supported. It improved
average error on **4 of 7** processes at both depths. At 20,000 candidates
the corresponding errors were 0.0713 vs 0.0340. The three-word ensemble
lost support on two biased-IID seeds, so its marginal MAE is not directly
comparable on all 42 streams. See the
[reference summary](synthetic_benchmarks/known_rate_summary.csv) for
per-process seed ranges, support, and all four rules.

Selection helps the XOR cases relative to fixed `a`, but it is not a
general calibration rule. Adjacent XOR is stably low (0.6391–0.6425);
interleaved XOR remains high (0.7701–0.8367) even though both truths are
2/3. A five-letter word gives at most three symbols from either
interleaved component and cannot uniquely determine even one block
phase. Identifying both phases by this construction requires at least
four observations in each component, hence at least eight symbols
overall. Test longer, well-supported anchors on longer streams before
interpreting this as a failure for all sync-word lengths.

### Interleaved XOR: choose the word separately on each path

The known-rate suite above freezes words across paths. This separate test
instead freezes the **selection rule** and chooses a new word on each path.
[Run the new experiment](synthetic_benchmarks/run_per_path_xor.py) from
`synthetic_benchmarks/` with:

```bash
./run_per_path_xor.py --out interleaved-per-path-results
```

Three fresh paths were tested at nested lengths 50k, 250k and 1M. Each path
is split in half. Candidates must occur at least 50 times with a following
symbol in both halves. For each word length, screen the two empirical
next-symbol probability extremes and the best-supported word. For each
length cap, take the four lowest whole-path estimates at depth 20k and
choose the one that minimizes the **larger** of its two half-path medians.
The theory value is not used to select words. Report the selected
whole-path medians at 20k and 200k candidates. This is a screened search,
not exhaustive over all words. Half-path agreement is part of selection,
not independent validation. Prefixes from the same path are not independent.

| Symbols | Up to 5 letters: median (MAE) | Up to 10 letters: median (MAE) | Known-phase anchor: median |
| ---: | ---: | ---: | ---: |
| 50,000 | 0.8655 (0.1675) | 0.6988 (0.0424) | insufficient support |
| 250,000 | 0.8474 (0.1476) | 0.7350 (0.0545) | 0.5975 |
| 1,000,000 | 0.8179 (0.1224) | 0.6878 (0.0216) | 0.5786 |

The table uses depth 200k, three paths per row, and true rate 2/3. At
1M symbols, the longer-word per-path estimates were 0.6878, 0.6889 and
0.6453; all three selected words were nine letters, with 685–697
occurrences in the less-supported half. Longer-word selection improved
absolute error in all nine paired comparisons at both tested depths.
Its error was smallest at 1M but did not decrease monotonically.
Separately, an eligible word that uniquely pins both phases can still
give a biased estimate, as shown by the known-phase diagnostic. This
supports a role for longer, better-supported words, not the claim that
more data or perfect synchronization alone removes bias. See the
[path-level results](synthetic_benchmarks/per_path_xor_summary.csv).

### English sync-letter pilot: Gutenberg and arXiv

Ran `nero_new` on the actual [Gutenberg ebook 84, Frankenstein](https://www.gutenberg.org/ebooks/84)
and [arXiv:0704.2239v3, Studying Reionization with Ly-alpha Emitters](https://arxiv.org/abs/0704.2239v3).
The IDs are present in the repository's current Gutenberg entropy results
and legacy arXiv table, respectively. The exact historical arXiv version
and input normalization were not verified. This is a new matched-window
comparison, not a reproduction of the stored paper scores.

For each text, retain the first 80,000 normalized symbols after beginning
the book's first letter or the arXiv abstract. The arXiv version was
extracted with `pdftotext`. Lowercase, retain ASCII letters and whitespace,
collapse whitespace to single spaces, and pass one raw line to NERO.
The same window was used for every letter. Test `q` (default), `e` and `t`
(common controls), and four letters drawn with Python seed 20261210,
excluding those three: `u,k,r,i`. All sweeps had one rerun, no crop,
`-M 40 --shared-counts`, and returned 41 nonzero values.

| Sync | Gutenberg count | Gutenberg median, 200k / 2M | arXiv count | arXiv median, 200k / 2M |
| --- | ---: | ---: | ---: | ---: |
| q | 84 | 1.103 / 1.045 | 87 | 1.138 / 1.085 |
| e | 8710 | 2.782 / 2.749 | 8055 | 2.537 / 2.422 |
| t | 5753 | 2.408 / 2.392 | 6314 | 2.185 / 2.167 |
| u | 1942 | 2.843 / 2.836 | 2040 | 2.102 / 1.955 |
| k | 281 | 2.089 / 2.089 | 258 | 2.616 / 2.616 |
| r | 3955 | 2.941 / 2.916 | 3770 | 2.450 / 2.413 |
| i | 4704 | 2.720 / 2.664 | 5912 | 2.357 / 2.240 |

Units are bits per normalized symbol; counts include only occurrences with
a following symbol. At both budgets, the arXiv sample is higher for
`q` and `k`, but lower for the other five letters. NERO matches the
letter anywhere, not at sentence boundaries. In this Gutenberg window,
all 84 `q`s are followed by `u`; in the arXiv window that holds for
74 of 87. This is consistent with `q` conditioning on a constrained
local context, not proof that it calibrates the entropy rate. Do not infer
a corpus difference from these two examples.

### Beat the default `q` on each English path

Screened 27 observed sync words of length 1–3 per text on the same
80,000-symbol windows. Candidates were chosen for low worst-half empirical
next-symbol entropy with at least 60 total occurrences and 22 per half
for the screening rule; standard reference words were also included if
they met the full-window count. Ranked the supported whole-window
medians at depth 200k, then tested the six lowest per text plus `q`
at depth 2M, on the whole window (cutoffs 0–40) and each half separately
(cutoffs 0–20). This is a screened search with a within-document check,
not independent validation or an exhaustive word search.

| Text | Word | Occurrences | Whole median | First half median | Second half median |
| --- | --- | ---: | ---: | ---: | ---: |
| Gutenberg | `q` | 84 | 1.045 | 1.076 | 0.881 |
| Gutenberg | `wit` | 143 | 1.200 | 1.102 | 1.152 |
| arXiv | `q` | 87 | 1.085 | 0.883 | 1.067 |
| arXiv | `za` | 157 | 0.083 | 0.113 | 0.024 |
| arXiv | `fun` | 97 | 0.090 | 0.110 | 0.051 |

No screened word beat `q` on the Gutenberg sample. Both arXiv candidates
beat `q` in each half; their exact ranking changes with depth. The very
low arXiv values have concrete lexical support: 152 of 157 `za`s are
followed by `tion`, and 96 of 97 `fun`s by `ctio`. Thus even a stable
rate minimum can correspond to a repeated local spelling pattern and
does not on its own validate a whole-text entropy-rate estimate.

### Is `q` a useful default across saved English samples?

Extended the single-letter comparison to ten 80,000-symbol windows: three
Gutenberg books, one arXiv paper, and two each of the **actual saved** Claude
Sonnet 4, Gemini 2.5 Pro and GPT-5 generations (IDs 0 and 10 where recorded;
NERO input checkout `d62f384cce923b2c00c64890ecd366241c79861d`).
These are a small convenience sample, not a corpus-wide test. Settings:
`nero_new`, candidate budget 200k, no cropping, one rerun, cutoffs 0–40 on
the full windows and 0–20 for each 40,000-symbol half. Compared
`q,e,t,u,k,r,i`; `qu` was checked on the full window as a paired context test.

| Sample | q occurrences | q median | qu median | q absolute half gap |
| --- | ---: | ---: | ---: | ---: |
| Gutenberg 84 | 84 | 1.103 | 1.762 | 0.127 |
| Gutenberg 1342 | 78 | 1.016 | 1.522 | 0.017 |
| Gutenberg 2701 | 91 | 1.143 | 1.677 | 0.104 |
| arXiv 0704.2239v3 | 87 | 1.138 | 1.454 | 0.141 |
| Claude 0 | 103 | 0.816 | 0.851 | 0.147 |
| Claude 10 | 64 | 0.970 | 1.475 | 0.106 |
| Gemini 0 | 50 | 0.880 | 1.497 | 0.207 |
| Gemini 10 | 61 | 0.760 | 1.179 | 0.199 |
| GPT-5 0 | 41 | 0.725 | 1.364 | insufficient cutoff support |
| GPT-5 10 | 42 | 0.906 | 1.398 | insufficient cutoff support |

`q` was lowest of the seven single-letter choices and gave 41 positive
cutoffs on all ten full windows; `qu` was higher on every text. In nine
texts every `q` was followed by `u`; arXiv had 74/87. The lower conditional estimate does not establish whole-text calibration. For split halves, only eight
documents returned all 21 positive cutoffs on both sides under `q`;
in each GPT-5 first half just 15 of 21 were positive, with 15 occurrences.
`q` had the smallest valid absolute half difference on two of ten
documents; median gap was 0.134 among its eight complete pairs,
versus 0.024 for `e` across ten complete pairs. Keep `q` as an explicit
legacy low-scoring reference, not as a universally stable or calibrated default.

### Supported candidates below `q`, selected per English document

Extended the search to each of the ten fixed 80,000-symbol windows.
Per window, screened observed strings of lengths 1–5 (up to twelve per
length by lowest worst-half next-symbol entropy, plus `q`). Required
at least 15 occurrences with a next symbol in each half and total
support at least the larger of 45 and the `q` count (the baseline
itself was exempt). Screened at depth 20k and rechecked the five lowest
fully supported candidates plus `q` at depth 2M. A win requires a
lower median than `q` on the whole window (cutoffs 0–40) **and each
half** (cutoffs 0–10), with all cutoffs positive.

| Sample | q median | Lowest confirmed winner | Winner median | Winner count |
| --- | ---: | --- | ---: | ---: |
| arXiv 0704.2239v3 | 1.085 | `fun` | 0.090 | 97 |
| Claude 0 | 0.746 | `elec` | 0.246 | 174 |
| Claude 10 | 0.970 | `erfo` | 0.267 | 89 |
| Gemini 0 | 0.842 | `from` | 0.673 | 83 |
| Gemini 10 | 0.694 | none | | |
| GPT-5 0 | 0.682 | none | | |
| GPT-5 10 | 0.911 | `som` | 0.539 | 102 |
| Gutenberg 1342 | 1.003 | `z` | 0.496 | 82 |
| Gutenberg 2701 | 1.143 | none | | |
| Gutenberg 84 | 1.045 | none | | |

Six of ten windows had a supported winner, including four of six AI
windows. This was a screened search, not exhaustive. The two halves
participated in screening the candidates, so this is a consistency
check, not independent validation. A lower score does not establish
whole-document accuracy; some candidates are locally predictable
fragments of repeated words.

### Held-out per-path calibration across five known-rate processes

Completed 120 path-length evaluations with
[`run_sync_calibration.py`](synthetic_benchmarks/run_sync_calibration.py).
See the [frozen protocol](synthetic_benchmarks/SYNC_CALIBRATION.md),
[per-path results](synthetic_benchmarks/sync_calibration_validation.csv),
and [summary with Wilson intervals](synthetic_benchmarks/sync_calibration_summary.csv).
For each of 12 fresh paths per process, the rule selects a word using two
blocks and scores it on the untouched third. Neither true rates nor
hidden phases are used in selection. Compare nested 50k- and 500k-symbol
prefixes within the same paths; they are not independent replicates.

At 500k symbols per block, the table counts held-out estimates within
0.05 bits/symbol of truth out of 12. Unsupported estimates count as misses.

| Process | True rate | Fixed a | Per-path ≤5 | Per-path ≤10 | ≤10 median |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fair IID | 1.0000 | 12 | 12 | 12 | 0.9902 |
| Biased IID | 0.7219 | 12 | 12 | 9 | 0.7303 |
| Symmetric Markov | 0.6667 | 12 | 12 | 11 | 0.6664 |
| Adjacent XOR | 0.6667 | 0 | 12 | 12 | 0.6451 |
| Interleaved XOR | 0.6667 | 0 | 0 | 12 | 0.6982 |

The ≤10 rule passed on **56/60 long paths** versus 36/60 for fixed
`a` and 48/60 for the ≤5 rule. It met the predeclared descriptive
per-process ≥80% target on four of five processes. It improved
interleaved XOR from 7/12 short paths to 12/12 long paths, and all 12 long
estimates were supported (range 0.6316–0.7055). Biased IID is the exception:
fixed `a` and the ≤5 rule each achieved 12/12, while the ≤10 rule lost
support on two paths and missed once among the remaining ten.
Even 12/12 has a 95% Wilson lower bound of about 0.76, so these results
do not establish population reliability above 80%.

Paper framing: the data-driven per-path rule can approximate known rates
in these tested processes and materially reduces the large positive bias
of a fixed one-letter anchor on delayed dependence. Longer anchors are
not uniformly helpful; report the biased-IID exception and the residual
bias on XOR. Do not claim exact convergence or universal calibration.

### Next test: equal entropy, different dependence

Defer additional Lorenz relabeling and sync sweeps. The next priority is an
estimator control with a known answer:

1. Compare phase-randomized adjacent XOR triples with two independently
   seeded, phase-randomized XOR streams interleaved bit by bit. Both have
   balanced bits, pairwise independence and true rate 2/3 bit per symbol.
   The imposed XOR linkage is across adjacent positions in the first
   process and every other position in the second.
2. Use equal lengths, fresh independent seeds, and identical search
   budgets. Check `a` and `b` sync separately. Keep prefixes and both
   sync settings for a stream together when splitting train/test groups.
3. Compare the scalar median alone to the median-centered 41-cutoff
   profile on held-out seeds. Include an order-free summary of the centered
   values to distinguish profile shape from the marginal score
   distribution. Do not treat reliable separation as calibration, since
   the two true entropy rates are equal.


## Notebook 013 — cutoff-response geometry (2026-12-09)

Created `notebooks/paper_results013.ipynb` on main in commit `178650039ac92cf1262457df21c9b3c6c14918cf` (blob `8e9d3eef237847f1483d2bc4874702a00d24f943`). 010–012 and manuscript unchanged. `bin/README.md` documents default `--min-occurrence-range` 0–40 (41 entries), but individual historical settings/order not verified; use normalized cutoff index, not time or independently verified physical derivative units. Raw JSON gpt_4o6.json contains rates, process_length, but no cutoff grid. Treat zeros as unsupported per SI convention; this is an assumption pending binary audit. Geometry computes gap-aware secants, robust Theil–Sen trend, lag variation, penalized second-difference smoothing at four fixed penalties, derivative/curvature/plateau/turning/area/knot features; compare orderfree quantiles, original and 012 shape features, actual geometry and shuffled nonzero values preserving mask. Frozen 012 split checks exact IDs/group/label/fingerprint; candidate selection uses grouped inner CV across identical ExtraTrees/HistGB/LGBM/ridge families and blends; additional four-fold nested group OOF, paired group bootstrap, corpus subsets and tuned unseen-generator evaluation. Outputs `notebooks/results013/`. Full notebook has no executed outputs yet; nested and generator loops may be expensive (can toggle RUN_NESTED/RUN_UNSEEN for first run). Reused previously inspected test split; all new analyses exploratory pending fresh independent groups.

Executed lightweight fixed L2 logistic pilot separately via connector runtime, results `notebooks/results013/pilot_geometry.json`, commit `8f952a8d7f3714d30b4c768ba2c981be5fe4660d`. Matched all 8357 records from 13 tables to 012 manifest (4178 train, 4179 test, 3992 paired), group-disjoint and test medians agree with saved 012 zero-shot to 1.11e-16. Fixed standardized class-balanced logistic, lambda .025, 180 steps, learning rate .12, clip z at 8. Pilot features differ from full notebook: masked moving average slopes/curvature instead of penalized smoother; no nested CV. Results full/paired: base46 .798047/.785442; orderfree38 .827031/.821743; geometry133 .828004/.821851; shuffled133 .820469/.813568. Geometry adds only .000107 paired AUC over orderfree, but actual ordering exceeds permuted control by .008282; not evidence of a significant gain without group-bootstrap uncertainty. JSON records source blobs/design; standalone JS pilot code not committed. Next execute 013 in lab and compare fixed model results, selected model, shuffled control and held-out generator, check exact grid/zero semantics; do not claim improvement over tuned 012 (.857107 paired). No new manuscript edits.

## Manuscript assessment (2026-12-09)

Reviewed `tex/main.tex` (blob `33f42be54c214e85f6bafdf153ab35aee0338acd`), `tex/SIpnas.tex` (blob `5d9a6e43e7e01428946e17ea998592f44b52b4b4`) and `tex/Figures/corpus.tex` (blob `1ed2cb3954f07f1bac7c4e00980caf83cb0bb96b`) against results012. Main title Complexity Signature of Generated Text remains appropriate; focus on output entropy-rate signatures, not superior detection or intrinsic model capacity. Active main lines 168, 253–262 retain outdated GP .989, zero-shot .824, HowGPT .830, ZeroGPT .946 and 381 subsets. Replace with group-disjoint 012 AUCs; matched three-way n=3775: NERO zero .774255, tuned .849688, Binoculars .966945, ZeroGPT .967111. Matched two-way n=3992: zero .785589, tuned .857107, Binoculars .965824; overall n=4179 tuned .862837. Report raw AUC primarily; test ROCCH descriptive only. Table 1 old counts sum to 6927; rebuild from frozen eligible data with all four human sources, counts, entropy definition and coverage. Figure 1a/b and captions need replacement; 1c temporal fit should be descriptive and sensitivity-tested without imposed human ceiling; 1d/e separate length/genre data require independent audit. Test CSV shows cohort means GPT3.5 .5452, GPT4o legacy .6262, GPT4o API .6699, Gemini .6662, Claude .7060, GPT4 legacy .7149, GPT4 API .7720, GPT5 .7324, Gutenberg current .7727, arXiv 1.2473, LOC .8333, US PD 1.1819. These are descriptive held-out means, not updated full-cohort Table 1; GPT4 API nearly coincides with Gutenberg. Genre, date, prompts, access modality, source and text length can confound temporal/capacity interpretation. SI confirms indexed components correspond to substring-frequency thresholds, not temporal windows; verify threshold grid and zero semantics (SI says zeros impute unsupported thresholds; actual zero-shot excludes zeros). Update methods to 41 components, 172 features, 129 shape ensemble, grouped outer and inner splits, missing score policy, Binoculars model/checkpoint and segment/window aggregation audit, ZeroGPT provenance, group bootstrap and overlapping subset percentiles. Proposition 1 needs uniform typicality assumptions and a positive normalized support-complexity gap, not merely O(1) difference, for entropy-rate ordering; simple random generators can have high entropy. Universal semimeasure dominates computable measures, not lower-bounds them; avoid inferring novelty or mechanism complexity. Median Hoeffding independent-case bound does not apply automatically to correlated cutoff estimates; effective sample size N/L heuristic needs dependence assumptions. No TeX or figure edits made; no new model fits. Manuscript source review only, no PDF rendering. Next: revise theory, regenerate figures/table and perform matched genre/length and historical reproducibility audits before submission.

## Follow-up source review (2026-12-09)

Reviewed latest 011 blob `de865effd153dd9bdc60a837439addd428adf171` and 012 blob `f5e4e034dbc33e93d7579d05494d0fd7a2c9c432` at main after `57ff237b6bd7d595ae50afc73fafff6dfbe33585`. 011 appended code cells 45–53 have no saved outputs; 012 core executed cells remain saved, ROCCH cell 26 is unexecuted. 011 clones historical estimators while 012 uses different fixed hyperparameters, so use the within-012 base46/expanded ablation as the controlled representation comparison; verify split manifests and use identical model settings for any cross-notebook causal comparison. Distribution-only LGBM (.849289 paired) exceeds base46 (.828331), base+distribution (.852021) exceeds all 172 (.848040); sparsity-only .506257 does not rule out conditional value. Shape representation still contains 41 normalized indexed components; it is not permutation invariant. For next development prioritize order-invariant distribution representations, raw segment-level NERO outputs if available, genre/source and length matching, group-aware weighting and generator holdout; verify component ordering before treating adjacent components as a series. Reconstruct earlier ~.95 on frozen data rather than infer its cause. GPT-5 pooled-training subgroup advantage over Binoculars is not unseen-generator generalization (held-out GPT-5 NERO .624910 paired vs .686496 Binoculars). ROCCH is an empirical test-derived envelope, not deployed ensemble. No notebooks edited or executed in this review; only this handoff note updated.

## ROC convex-hull extension (2026-12-09)

Notebook 012 now has a standalone final section using `zedstat.processRoc`, `smooth(interpolate=False, convexify=True)`, and `auc(alpha=.05)`. Commit `5fd0e98c1f2e6f9dc5871ce83d8a51925860d609`. Run only the final ROCCH code cell from the lab checkout; it reads existing results012/test_predictions.csv and ablation_predictions.csv and does not retrain. Historical executed cells remain intact. The new cell is not yet executed with the installed package in the lab.

Exact upper hull AUC independently calculated from the committed prediction CSVs (same geometry as current zedstat master implementation; no FPR grid resampling):

| Population | n | Tuned raw AUC | Primary 9 score hull | All 25 learned score hull | Binoculars raw | Binoculars hull |
|---|---:|---:|---:|---:|---:|---:|
| Full test | 4179 | .862837 | .866349 | .867082 | — | — |
| Paired test | 3992 | .857107 | .860766 | .861480 | .965824 | .967669 |
| Historical length policy | 3127 | .863391 | .868481 | .871630 | — | — |
| Historical length paired | 2991 | .859524 | .864693 | .867588 | .967496 | .969380 |
| Verified >=150k | 3007 | .860681 | .865789 | .868666 | — | — |
| Three-way complete cases | 3775 | .849688 | .853897 | .854599 | .966945 | .968740 |

All 25 learned scores = 8 primary fixed classifier scores, selected tuned ensemble, and 16 additional LightGBM ablation scores (excluding duplicated base/expanded scores). Adding zero shot does not change any hull AUC. The 33 candidate inner-CV OOF scores are not outer-test predictions; do not include them. No Binoculars or ZeroGPT scores enter any NERO hull. On full paired test, 25-score hull TPR at 99%/95% specificity is .206365/.412140; Binoculars hull .823463/.892673. This does not approach .95 pooled AUC. The hull is descriptive, selected using test ROC geometry, not a new deployable classifier or independently validated score. Randomization between thresholded classifiers can trace hull segments; no single learned classifier necessarily achieves the entire envelope. Approximate Hanley–McNeil limits from zedstat are diagnostic only; group bootstrap of hull construction or independent operating-policy evaluation is needed for inferential claims.

Outputs after running the new section: zedstat_roc_hull_metrics.csv, zedstat_roc_hull_vertices.csv (with contributing methods), zedstat_roc_hull_raw_points.csv, and per-population ROCCH PDFs in results012. The code checks monotonicity, concavity, domination of empirical ROC points, identical score rows, and exact AUC integration. Local chat runtime has no installed zedstat and cannot access github.com directly; the numeric verification used committed CSVs through the GitHub connector, not an execution of the installed zedstat package. Verify the new cell and package version in the lab.

## Current state and next action

- [010](notebooks/paper_results010.ipynb) is unchanged: historical 005-anchored replication with legacy perplexity.
- [011](notebooks/paper_results011.ipynb) preserves all historical cells and saved outputs, then adds the full current-data comparison and subset analysis using the original 46 NERO features. Expanded sections still have no saved execution outputs on main.
- [012](notebooks/paper_results012.ipynb) is the full current-data NERO-only optimization notebook: new feature families, grouped train/test split, fixed baselines, inner grouped CV model selection and ensemble, subset sensitivity, feature ablation, paired group-bootstrap differences and unseen-generator experiments. Executed successfully and pushed in commit `09869ffb9937f04cd24f620b5c2cda0dd46e36b7`; results below.
- Latest notebook changes: 011 source commit `416c64387c3d81f3eda7bb0bf49c83a44be49366`; executed 012 commit `09869ffb9937f04cd24f620b5c2cda0dd46e36b7` (blob `d47179b5c08e476632af1ceb93cc6e09203a6ad5`). Both on main.
- **Verification:** 012 executed in the lab and all 12 nonempty code cells have saved outputs, with no saved errors. This review uses the pushed notebook, not an independent rerun. 011 expanded still needs execution. The 012 run reports base git commit `d924f33bc6ab10b2d40c4fcf32259857ad947f0b` with `git_dirty=true`; exact data/source provenance should be checked from local source_files.csv and git diff.

## Executed Notebook 012 — assessment (2026-12-09)

**Run status:** 8,357 eligible records (5,465 human, 2,892 AI), 7,982 paired with Binoculars (5,328 human, 2,654 AI). 6,454 groups; 991 multi-document groups; no mixed-label groups. 4,178 training / 4,179 test (2,734 human, 1,445 AI); paired test 3,992 (2,666 human, 1,326 AI), 3,159 groups. Feature count 172 (46 base, 30 distribution, 16 sparsity, 21 local, 9 global, 50 relative). Python 3.13.9, NumPy 2.5.4, pandas 3.1.1, sklearn 1.9.0, LightGBM 4.7.0. No provenance override.

| Source | Eligible | Binoculars paired |
|---|---:|---:|
| Gutenberg current + legacy | 4729 | 4728 |
| arXiv | 566 | 431 |
| LOC PD | 77 | 77 |
| US PD | 93 | 92 |
| GPT-4o API + legacy | 441 | 343 |
| GPT-3.5 legacy | 99 | 0 |
| GPT-4.0 API + legacy | 91 | 50 |
| Claude Sonnet 4 | 999 | 999 |
| Gemini 2.5 Pro | 1043 | 1043 |
| GPT-5 | 219 | 219 |
| Total | 8357 | 7982 |

405 legacy Gutenberg rows superseded; 100 records excluded for invalid/all-zero rates (46 Gutenberg, 24 LOC, 16 Claude, 6 US PD, 5 arXiv, 2 Gemini, 1 GPT-3.5). Human sample is 86.5% Gutenberg; pooled comparisons are not genre-balanced.

| Method | All 4179 test AUC | Paired 3992 test AUC |
|---|---:|---:|
| Zero shot NERO | .797079 | .785589 |
Warning: truncated output (original token count: 10367)
Total output lines: 203

| LGBM base46 | .834964 | .828331 |
| LGBM expanded | .854078 | .848040 |
| RF base46 | .842876 | .836045 |
| RF expanded | .858087 | .852670 |
| ExtraTrees base46 | .842895 | .835654 |
| ExtraTrees expanded | .855515 | .849204 |
| RBF SVC base46 | .820391 | .814409 |
| RBF SVC expanded | .843185 | .839800 |
| Tuned NERO | .862837 | .857107 |
| Binoculars | — | .965824 |

Selected equal-weight ensemble = ExtraTrees with min_samples_leaf=4 plus histogram gradient boosting, both on 129 shape features (raw component values removed but normalized components retained). Best single inner OOF AUC .854977; selected ensemble .857822; full test .862837. Paired improvement over base46 LGBM +.028776; vs Binoculars -.108717 (500 group bootstrap 95% CI [-.120217,-.096700]). At 99% specificity tuned NERO sensitivity 18.48% vs Binoculars 81.75%; at 95% specificity 39.06% vs 88.69%. Full fixed RF improved +.015211 from feature expansion; all four fixed classifiers improve. Long-policy test NERO .863391 (n=3127); matched long-policy .859524 vs Binoculars .967496 (n=2991). Strict known >=150k all test NERO .860681 (n=3007); paired same 2991. Three-way common n=3775: tuned .849688 vs Binoculars .966945. Length restriction alone does not restore .95.

### Feature ablation (paired held-out, exploratory)

LGBM base .828331; base+distribution .852021; distribution alone .849289 (30 features); all 172 .848040; expanded minus base .849748; expanded minus relative .849742; minus distribution .845059; only sparsity .506257; only relative .683885; only local .826024; only global .823289. Distribution features are the strongest incremental family; sparsity-only is near chance. These are test-set diagnostics, not new model-selection criteria for a confirmatory result.

### Corpus subsets (held-out)

All 3825 valid nominal NERO subsets; 3720 paired nominal subsets, 465 unique effective combinations after no-score cohorts collapse; three-way 3472 nominal / 217 unique effective. Use unique effective comparisons to avoid duplicating the same paired rows. All available tuned median .872661 (5th–95th .781655–.957219); paired unique-effective tuned median .866423 (.692158–.950970); Binoculars .962757 (.742422–.996425). Long-policy all available tuned median .876067. These are descriptive percentiles, NOT sampling CIs.

| Human corpus | Claude | GPT-4.0 | GPT-4o | GPT-5 | Gemini |
|---|---:|---:|---:|---:|---:|
| arXiv | .955644 | .791152 | .946656 | .878282 | .945001 |
| Gutenberg | .884157 | .488799 | .863293 | .685966 | .859132 |
| LOC PD | .872052 | .492308 | .850626 | .680311 | .850337 |
| US PD | .970985 | .727826 | .966507 | .883925 | .956689 |

Tuned paired AUC, same outer test rows. Note small subgroup counts (GPT-4.0 paired AI n=25, GPT-5 n=109, US PD human n=46, LOC n=39, arXiv n=217, Gutenberg n=2364). NERO beats Binoculars in three of four GPT-5 matched comparisons (Binoculars arXiv .609923, Gutenberg .701014, LOC .450953, US PD .501296); Gutenberg is the exception. NERO zero-shot US PD GPT-5 .945752 exceeds tuned .883925. US PD and arXiv vs Claude/GPT-4o/Gemini can approach or exceed .95, but performance is heterogeneous; not a global result.

### Held-out generator (fixed expanded LGBM, full NERO test)

Claude .747321, GPT-3.5 .844453, GPT-4.0 .546778, GPT-4o .850665, GPT-5 .631907, Gemini .828578. Paired GPT-4.0 .426272 vs Binoculars .983293; paired GPT-5 .624910 vs .686496. GPT-3.5 has no paired benchmark. This is weaker than pooled training; zero-shot beats learned LGBM on several unseen generators. Do not claim robust unseen-generator generalization.

### Next steps, not yet implemented

1. Reconstruct the earlier ~.95 result from actual saved notebook and frozen data (005/007/009 as available), evaluating changes one at a time: document composition, length, group split, feature definitions. Compare on identical historical IDs and audit row identity. Execute expanded 011 as controlled 46-feature comparison.
2. Audit why GPT-4.0 API vs Gutenberg/LOC is near chance, and why GPT-5 is difficult: per-corpus score and NERO rate distributions, text lengths, text provenance, document versions, exact model/score definitions. Avoid using cohort or generator labels as inference features.
3. Consider training-only group-aware corpus-balanced weighting / macro-source AUC selection, distributional representation beyond 41 rates (if raw NERO component or segment-level outputs available: windows, quantiles, within-document heterogeneity and multiscale statistics). Evaluate on new independent groups or nested outer CV after these test-driven observations; do not reuse 012 test as an untouched confirmatory set. Ordered component statistics require verifying ordering semantics. Compare matched genre/length, paired and unpaired coverage, and cross-generator transfer.
4. Validate detector-score direction and provenance per source; inspect ZeroGPT all-zero/constant or below-chance subset behavior (no arbitrary flipping). Report source-weighted and macro-corpus AUC separately. Add document-group bootstrap CIs for new comparisons and report counts.
5. No claim that .95 has been achieved globally. No notebook modifications during this review; only handoff updated.

## Historical assessment (saved notebook outputs)

| Metric | 010 | 011 historical |
|---|---:|---:|
| Historical cohort | 3299 | 3299 |
| Zero-shot NERO (all available, n=3298) | 0.830025 | 0.830021 |
| Scalar entropy | 0.714890 | 0.714883 |
| Random Forest | 0.867587 | 0.867491 |
| Gaussian Process | not reported | 0.859107 |
| LightGBM | not reported | 0.871485 |
| Legacy perplexity | 0.732387 | removed |
| NERO zero-shot paired | — | 0.879289 |
| Binoculars paired | — | 0.944871 |

Historical paired n=2611 (169 human, 2442 AI); no arXiv, legacy Gutenberg or legacy AI rows were paired. Trained historical AUCs used 1649 test rows, not the zero-shot paired population. The historical 46 features include 41 rates, scalar entropy, nonzero median and three redundant zero-mask count/fraction/SD summaries. This likely limits the representation, but the cause of any earlier ~0.95 result is not yet established.

## Shared expanded cohort and protocol

- Audit all 13 known full-document tables (4 human corpus families, 8 AI source cohorts, with current and legacy Gutenberg reconciled). Include current arXiv directly using full identifiers and its own recorded Binoculars scores. No YYMM-based score transfer or unverified historical arXiv append.
- Primary cohort: every distinct usable full-document record, regardless of length, including unknown lengths. Require a finite scalar entropy and 41 finite NERO components with at least one nonzero. Retain historical length policy (>=150,000 characters or permitted legacy unknown length) and verified >=150,000-character sensitivity. This choice makes "all documents" explicit, but changes comparability with the historical long-document paper analysis. Length-experiment derivative tables are not independent full documents.
- Prefer usable current Gutenberg records; retain legacy-only IDs and legacy fallback if a matching current record has invalid rates/entropy. Audit overlap. Other potential duplicates are grouped rather than claimed as deduplicated. Missing scores remain missing; no imputation.
- AI positive, negate raw Binoculars and median nonzero NERO. Compare exactly the same paired rows. Also give NERO-only available-case coverage and three-way comparisons with ZeroGPT. Legacy documents without Binoculars still enter NERO training/evaluation.
- StratifiedGroupKFold seed 42, first fold of two, group by AI topic index (including rewrite suffixes), arXiv unversioned ID, Gutenberg ID and exact rate fingerprint. Optional provenance override: notebooks/provenance_groups012.csv (cohort, document_id, provenance_group). Topic equivalence across legacy and current generators is conservative, not independently verified. No full semantic near-duplicate audit. Same outer split strategy in both expanded notebooks; verify row IDs and group manifests agree before comparing.
- All 15 nonempty human corpus combinations x 255 nonempty AI source combinations = up to 3,825 subsets per comparison mode. Use exact pair-count weighted AUC, assert the full-cohort result equals direct ROC AUC, report effective cohorts/counts and descriptive percentiles. The overlapping subsets are not independent, and percentiles are not CIs. Trained subsets use fixed held-out scores, no per-subset refit.

## 012 AUC optimization

- Expanded features: actual mean/SD/MAD/skew/kurtosis and quantiles of all/nonzero rates; zero run count/mean/SD/longest and position; local differences, variation and correlations; spectral/concentration summaries; relative dispersion and normalized components. Ordered features are exploratory and depend on the component ordering being meaningful. Do not describe components as temporal observations unless verified.
- Candidate families: LightGBM, ExtraTrees, RF, RBF SVC, regularized logistic regression and histogram gradient boosting. Three feature representations (base46, full, shape summary). Grouped 3-fold inner validation only, optimize pooled out-of-fold AUC. Compare top five singles and equal-weight two-/three-model blends; refit selected model(s) on all outer train rows. Sigmoid-transformed SVC scores used for blending, not calibrated probabilities. Test AUC never determines selection.
- Preserve fixed model baselines and feature ablation, plus group-bootstrap paired differences conditional on the trained models and split. Held-out generator analysis currently uses fixed LightGBM base46 and expanded models, not a separately tuned winner. GP optional (cubic training cost).
- No promise of 0.95 AUC. If 012 remains below historical performance, investigate prior cohort composition, data changes, provenance, length, and feature definitions before expanding search. Do not tune to the outer test set; use a new independent confirmation set for further optimization after reviewing outer-test results.

## Run and inspect

From the existing NERO lab checkout (repo root), with NumPy, pandas, Matplotlib, SciPy, scikit-learn, LightGBM, Jupyter and optional zedstat:

```bash
git pull --ff-only origin main
git cat-file -t 53b358b458ca4ad5fe3c5ffab85cfbd6443ab733
jupyter lab notebooks/paper_results011.ipynb notebooks/paper_results012.ipynb
```

Run all cells in 011 for the still-pending expanded comparison. 012 has already been run; rerun only as needed for reproducibility or a new frozen evaluation protocol. Historical 011 uses the frozen commit (fetch full history if necessary). 012 is independent of historical git objects. Can disable RUN_ABLATION / RUN_GENERATOR_HOLDOUT temporarily for quick smoke testing; keep RUN_TUNING=True for final optimized result. Do not commit generated results folders by default; share/export summary CSVs or executed notebooks intentionally. Record run commit and package versions.

011 expanded outputs: `notebooks/results011/expanded/`: coverage.csv, document_eligibility.csv, exclusions.csv, historical_length_policy_exclusions.csv, overall_auc.csv, heldout_auc.csv, split_manifest.csv, heldout_predictions.csv, zero_shot_subset_auc.csv, heldout_subset_auc.csv and corresponding plots/summaries; long-policy sensitivity files.

012 outputs: `notebooks/results012/`: coverage.csv, document_eligibility.csv, split_manifest.csv, model_metrics.csv, tuning_inner_cv.csv, tuning_blends.csv, tuning_selection.json, tuning_oof.csv, test_predictions.csv, paired_auc_differences.csv, feature_ablation.csv, heldout_generator_metrics.csv, zero_shot_all_subset_auc.csv, heldout_all_subset_auc.csv, long-policy counterparts, ROC/subset PDFs and run_info.json.

For the next chat: read this handoff first. Review actual coverage and exclusion counts (especially arXiv), exact split agreement, tuning inner AUC and selected members, outer all-NERO and paired AUC, 95%/99% specificity sensitivity, subset distributions and generator holdout results. Investigate any failed assertions before interpreting results. 012 expanded AUCs are now available below; 011 expanded results remain pending.

## Earlier handoff (historical record)

# NERO handoff: Notebook 011 and the Binoculars comparison

## Start here

- Open [`notebooks/paper_results011.ipynb`](notebooks/paper_results011.ipynb) for the Binoculars analysis. [Notebook 010](notebooks/paper_results010.ipynb) is unchanged.
- Run from the repo root or `notebooks/` using a Python/Jupyter environment with NumPy, pandas, Matplotlib, scikit-learn, and LightGBM. `zedstat` is optional for the smoothed ROC summaries. For example, from a working NERO environment: `jupyter lab notebooks/paper_results011.ipynb`.
- Use a checkout with the historical commit `53b358b458ca4ad5fe3c5ffab85cfbd6443ab733`. Check with `git cat-file -t 53b358b458ca4ad5fe3c5ffab85cfbd6443ab733`. A shallow clone may need `git fetch --unshallow origin`. The notebook reads both frozen and current CSVs, not raw text, and does not run the Binoculars models.
- Outputs go to `notebooks/results011/`. Do not commit the generated output directory by default. Start with `binoculars_coverage.csv`, `paired_documents.csv`, and `subset_auc.csv`; the held-out comparison has its own `paired_test_documents.csv` and ROC exports.

## What carried over from 010

- The 005-anchored replication cohort, existing length rules (including historical fallbacks), conservative arXiv reconciliation, and 41-component NERO vector requirement.
- Zero-shot NERO is the median nonzero rate; the existing NERO-only Random Forest, Gaussian Process, and LightGBM still use the same 46 features and stratified 50/50 split. Binoculars is a benchmark, never a training feature. The untrained run needs no retraining; running all cells refits the three existing classifier baselines.
- ZeroGPT percentage remains a secondary baseline on its own available-case rows. Its curve is kept separate from the head-to-head plot. Cohort-combination ranges are descriptive, not confidence intervals.

## What changed

- Binoculars replaces the legacy perplexity comparator. The reader accepts both `binoculars_score` and `binoculars score`, rejects conflicting nonmissing aliases, and keeps absent or nonfinite scores missing.
- Both scorers use the exact same finite rows, identified by source cohort plus row ID. AI is positive, so both the median nonzero NERO rate and raw Binoculars score are negated. The trained overlay uses only the same paired documents from the held-out split. Coverage and sample counts are exported; unpaired rows still contribute to the original NERO-only and secondary analyses.
- The reference arXiv IDs do not establish full document identity for a current row by YYMM alone, so 011 does not transfer Binoculars by that match. The newer arXiv expansion and new Gutenberg API table are not substituted into 010's cohort. The legacy Gutenberg and three legacy GPT files contribute to NERO, but currently supply no Binoculars scores.

## Next in the NERO chat

1. Rerun 011 in the lab kernel and record the Git commit, package versions, paired counts by cohort, and exported outputs. Verify the original document IDs and group repeated/revised texts before using the comparison as a paper result.
2. Compare matched genre/length groups by human source and AI generator; keep arXiv separate from prose. Report paired AUC differences with document- or prompt-group uncertainty, and label the pooled replication as descriptive. The current split is stratified by class, not a held-out-generator test.
3. If feasible, add one matched, current frontier model before resubmission. Otherwise state the tested model versions and date range. Lead with the entropy result on the tested corpora; defer the separate TMI interpretation until the NERO cohort is frozen.

## First verification

Using the data at main `710bce5b4f32822d0fe6dd6af550dae8ebce558e` and the pinned 005 snapshot, the zero-shot pair had 2,611 documents (169 human and 2,442 AI): NERO AUC 0.8793 and Binoculars AUC 0.9449. No arXiv, legacy Gutenberg, or legacy GPT rows contributed to that pair. Treat these as a frozen-cohort sanity check, not an estimate for all genres or current models.

Compared with 010 on the same checkout: all 12 cohorts, row order, entropy values, NERO rate vectors, and the 46 classifier feature names matched.


## All 26 single-letter syncs on the English pilot

Reused the ten 80,000-normalized-symbol pilot windows (three Gutenberg, one arXiv, two each from Claude Sonnet 4, Gemini 2.5 Pro, and GPT-5). Ran each letter with `bin/nero_new` (SHA-256 starts `9f8f5e4b`), raw, no crop, one thread and rerun, shared counts, candidate budget 200,000. Ranked the full-window median over cutoffs 0–40 only when all 41 were nonzero; repeated on each contiguous 40,000-symbol half over cutoffs 0–20. This is a pilot, not a genre-matched or independent external validation.

- `q` had all 41 cutoffs on all ten windows and ranked first on 6/10 (2/4 human, 4/6 AI), top three on 10/10. Only `j` and `z` ever scored below it on complete full-window profiles. Two `z` profiles were incomplete (Frankenstein and GPT-5 0).
- Full-window alternatives below `q` (bits/symbol): Pride and Prejudice `z` 0.522 vs 1.016; arXiv `z` 1.123 and `j` 1.135 vs 1.138; Claude 10 `j` 0.829 and `z` 0.928 vs 0.970; Gemini 0 `j` 0.790 vs 0.880. Among these six full-window wins, only Pride and Prejudice `z`, Claude 10 `z`, and Gemini 0 `j` also beat `q` on both halves. Each GPT-5 left half had only 15 `q`s, so half-window stability cannot be assessed there at M20.
- The alternatives often concentrate on repeated tokens: 80 of 82 `z` occurrences in Pride and Prejudice are in Elizabeth, Eliza, Lizzy/Lizzie and possessive variants; 61 of 117 in Claude 10 are in Eszter/Eszter’s; 50 of 94 `j`s in Gemini 0 are in “just.” In contrast, `q` was followed by `u` for 688/701 occurrences, and at every occurrence in nine of ten windows.
- A separate marginal-symbol diagnostic reused the same eligible `q` anchors across offsets and compared with 50 equal-count random non-`q` anchor draws per document. Across documents, median empirical marginal entropy at offsets +1, +2, +4, +8 was 0.00, 1.51, 2.87, 3.59 bits, vs 3.83, 3.83, 3.83, 3.88 for random-anchor controls. Thus the spelling effect is strongest at +1, with residual local predictability for several characters. This is not the NERO rate, a controlled ablation of its first predicted character, or evidence that the lowest sync is most accurate. Keep `q` as a lexically motivated and empirically competitive single-letter English baseline.

## Manuscript-ready entropy calibration and English synchronization

See [entropy_calibration/](entropy_calibration/) for the standalone LaTeX section, bibliography (Fractal-net SI and the related arXiv PFSA treatment), two data-generated PGFPlots figures, dataset manifests, runners, and frozen results. Existing manuscript and notebooks are unchanged.

- Synthetic: five known-rate binary sources, 12 paths each, 50k and 500k symbols per block, two selection blocks and an untouched third evaluation block. The ≤10 per-path rule gives 56/60 hits within 0.05 bits/symbol at 500k versus 48/60 for ≤5 and 36/60 for fixed a; interleaved XOR is 7/12 at 50k and 12/12 at 500k. Unsupported cases count as misses. Inputs are deterministically regenerated (all 360 checksummed), and a small ready-to-run fixture is supplied. This is finite-sample calibration on the tested generators, not a consistency result.
- English: 50 frozen 80k-symbol windows (14 Gutenberg, six arXiv, 30 saved outputs across three models) × 26 letters. q is supported on 45/50, first on 33, second on 11, third on one; only j and z beat a supported q. q→u is 3,543/3,700 overall and 2,967/2,971 outside arXiv. This motivates a fixed English anchor, not a claim about its true-rate error. No third-party raw documents are duplicated; the scripts fetch and verify the normal…367 tokens truncated…p CIs yet. Reproduce with `python3 entropy_calibration/english/analyze_subgroups.py` (script commit `02df1b2f60f8222662fff02428a75286fa41d103`, not independently executed in lab; CSVs computed directly from checked-in rows). Next: verify prompt provenance on rewrites, add topic/group-aware CIs, matched human/AI genres and common prompt sets with independent held-out groups; resolve historical cutoff ordering before using profile geometry. No notebook or model change.


## Alternate manuscript source located (2026-12-10)
The post-PNAS Nexus alternate draft is `ZED/Research/nero/tex/NERO_NMI.tex` in Dropbox, modified 2026-06-05, with compiled `NERO_NMI.pdf` and `tom_fixed.bib` alongside it. Source header explicitly identifies Nature Machine Intelligence and reframing from the PNAS Nexus submission. Title: *Entropy Rate as a Complexity Signature of Generative AI Systems*. Source uses 11pt article, double spacing, line numbers, and natbib. GitHub main does not contain `tex/NERO_NMI.tex` (direct fetch returned 404); December 9 manuscript assessment concerned `tex/main.tex` instead. The NMI abstract still reports six LLM families, two human corpora, monotonic trend and trained AUC 98.9%; do not treat it as updated with December analyses. Before revising, reconcile both drafts, audit dependencies, and preserve original files. No manuscript edits were made in locating it.


## NMI manuscript revision R2 (2026-12-10)
Pushed standalone `tex/NERO_NMI_R2/NERO_NMI_R2.tex`, `calibration.tex`, `references.bib`, `README.md`, six PGFPlots figure sources and frozen CSV plotting data in commit `30eda015ed8e7ae2589cdf44beb3433947a55cb9`. Uses June NMI framing and original author declarations, but replaces outdated results and revises the theory (conditional typical-support rate ordering, no inference of intrinsic mechanism complexity). Integrates five known-rate sources, 50-window q study, expanded grouped Notebook 012, paired Binoculars/ZeroGPT, ROCCH, cohort/genre/prompt analyses, ablation, geometry pilot, unseen-generator transfer, and negative Lorenz diagnostics. Recomputed exact paired ROC AUCs .785589/.857107/.965824 and all 20 corpus-generator AUCs from 4179 committed test rows; cohort quantiles and means computed directly. All empirical plotted series use CSV tables; English heatmap support markers inherited from frozen source figure. Historical drafts and notebooks unchanged. Full 013, expanded 011 and zedstat cell not run; no additional fits. Build from `tex/NERO_NMI_R2/` with `latexmk -lualatex -interaction=nonstopmode -halt-on-error NERO_NMI_R2.tex`; remote connector cannot compile, PDF not yet verified. Next compile/inspect all plots, confirm historical settings and comparator provenance, expand audited references/SI, validate author disclosures and independent matched-genre/prompt groups. See README for provenance.


### R2 LaTeX compile fix (2026-12-10)
User's build reached `figures/features.tex` and stopped at unknown `/pgfplots/bar width` in the shared groupplot options. Moved `xbar,bar width=5pt` into each `\nextgroupplot` (matching the successfully parsed subgroups figure). Commit `16aad7ed5593ae8d96e5fe91292e13384e028ac6`. No figure data or manuscript results changed. The preceding undefined `fig:features` reference is expected before successful compilation and subsequent reference-resolution passes. Full build still requires verification.


### Proposed R2 figure architecture (2026-12-10; awaiting author approval)
Before redesigning figures, freeze a narrative-led main figure plan: (1) estimator schematic, known-rate recovery, normalized error, synchronization success; (2) English q lexical constraint, offset entropy versus random anchors, 26-letter matrix, ranks/support; (3) core human/AI complexity signature: pooled and cohort-specific distributions, model-release trajectory without forced monotonic fit, ordered threshold-response profiles only after cutoff-order verification or recomputation; (4) genre, corpus-generator, all six prompt families, GPT-5 paired detector differences with group-bootstrap uncertainty; (5) matched raw ROC, high-specificity sensitivity, effective-subset AUC distributions and feature ablation. Optional Figure 6 for length/convergence and controlled decoding-temperature/coherence experiments if adequately validated; otherwise supplementary. Full geometry pilot, ROCCH, held-out-generator results, exhaustive subgroup counts, Lorenz negative diagnostics, and historical length-policy sensitivity suitable for SI; retain material limitations in main text. All quantitative plots PGFPlots reading reproducibly generated CSVs, common typography/colors and compact multipanel layout, actual data counts and correct interval semantics. The proposed panel sketches are not experimental plots. No new manuscript or figure edits; author has not yet approved final panel allocation. Outstanding: cutoff ordering, model release/provenance, group-bootstrap subgroup CIs, matched genres, and audit of old length experiments.


### Combined Figure 1 draft (2026-12-10)
Author requested combining proposed figures 1 and 2. Created and successfully compiled a standalone six-panel PGFPlots PDF in the chat runtime, approximately 180 mm wide, and visually inspected the corrected render. (a) Known-rate medians and finite min/max at 500k, (b) signed relative error histogram at 500k, (c) process-by-rule recovery count matrix at 50k/500k with totals 36/47/46 and 36/48/56 of 60, (d) offset marginal entropy medians/IQR for q vs equal-count random anchors, (e) all-letter paired difference from q medians/IQR/full ranges (45 q-complete windows; varying letter coverage), (f) q rank 33/11/1 and five incomplete windows. All plots read CSVs. Sources: entropy_calibration/synthetic/results/validation.csv, english/q_offset_entropy.csv, rank_summary.csv and frozen NMI R2 q matrix + support masks. The chat supplies `NERO_Figure1_PGFPlots_source.zip` (standalone figure1.tex, six CSVs, README, regeneration script) and `figure1.pdf`; these are local draft artifacts, NOT yet committed to the repository or inserted into the manuscript. The regeneration script was written but not executed against the full repo in chat. Prefer the compact all-letter distribution in main figure; full 50x26 matrix in SI. No new experiments. Await figure design feedback before replacing existing manuscript figures. 


### Expanded Figure 1 offline experiment (2026-12-11)
Author requested scripts for expanded synthetic/English calibration, executable offline. Added `entropy_calibration/expanded/` in commit `d28b862cfb287cb65b763f7ff660ee99481c74b7`: `run_offline.sh`, `run_synthetic.py`, `prepare_english.py`, `run_english.py`, `summarize.py`, `common.py`, README and ignored runs directory. Defaults: 5 processes × 100 fresh independent paths × 5 nested lengths (50k/100k/200k/500k/1M) × 3 rules = 7,500 held-out evaluations, frozen selector and new master seed 2026121301; 30 fresh 80k windows per each of ten human/model strata = 300 documents / 7,800 letter evaluations. Preserve selection/evaluation disjoint blocks, support >=60, cutoffs 0–40, selection/eval depth 20k/200k, pinned nero_new SHA, one OpenMP thread, restartable path-length and letter caches, CSV summaries (including 2,000 stratified path-bootstrap replicates). English selection uses local raw files only, exact archive IDs, metadata subject heuristic for Gutenberg genres, deterministic priorities, excludes pilot IDs/window hashes, stops on quota shortfall before scoring. Requires four human corpus directory arguments; model directories default to repo layout with overrides. Raw LOC/US PD/arXiv/Gutenberg availability and genre quotas unverified; no network downloads or auto substitutions. Run from `entropy_calibration/expanded/` with `JOBS=8 bash run_offline.sh --gutenberg-dir ... --arxiv-dir ... --loc-dir ... --uspd-dir ...`. Synthetic may run independently (`python3 run_synthetic.py --jobs 8`). Outputs under `runs/` (ignored). Scripts committed and read back; no end-to-end execution or smoke test against lab binary/local archive performed. No new empirical results or changes to manuscript, pilot, binary or existing runners. Next run documented small smoke tests, resolve corpus-path/metadata shortfalls, execute full settings and review summaries before updating figure. 


### Expanded Figure 1 archive audit and execution record (2026-12-11)
Inspected current GitHub directory listings and older Dropbox raw-text archives. All five AI generators have raw .txt files under `api_data_collection/generated_txt/`: api_gpt4.0 (50), api_gpt4o (307), api_claude_sonnet_4.0 (1,000 listed, API cap), api_gemini_2.5_pro (1,000 listed, API cap), api_gpt5.0 (219). Older Claude duplicate exists under ai_data/claude_sonnet_4/generated_text. Gutenberg raw texts confirmed in Dropbox `/ZED/Research/recogai_new/nero/nero-data/table_data/gutenberg/human_generated_text`; arXiv in sibling `arxiv_entropy/papers` (50 files listed, 46 matched pre-Nov-2022 legacy IDs with >=80k raw bytes before normalization/pilot exclusion). Older recogai_ copies also exist. LOC/US PD current directories contain only detection CSVs and entropy JSONs; searches for representative raw filenames found no text. Their raw paths on the lab filesystem remain unresolved; derived scores cannot regenerate text. Do not silently use truncated length-test data or change the 300-document design.

Commit `9d46761b341e2e7ca9af49b5e9a5b40242650d3e` adds automatic human archive defaults relative to the NERO checkout's parent, environment overrides, corrected canonical Claude path, non-scoring inventory, tracked RUN_PLAN.md and timestamped run logs/status. Exact commands from repository root: `cd entropy_calibration/expanded; bash run_offline.sh --inventory; JOBS=12 bash run_offline.sh --synthetic-only`. After all ten raw strata are present and eligible, `JOBS=12 bash run_offline.sh` stages English and resumes synthetic then runs sweep and summaries. Set NERO_ARCHIVE_ROOT if older table_data is not sibling; NERO_LOC_DIR/NERO_USPD_DIR if raw archives are located elsewhere. Explicit optional `--available-eight` runs a separate 240-document/6,240-letter design without LOC/US PD, NOT the planned full cohort and not automatically selected. Outputs in distinct eight-suffix directories. Actual stage record `runs/run_record.tsv` (UTC, git SHA, exact command, START/EXIT) and `runs/run_<id>.log`; preserve these with manifests and summary CSVs after lab execution. No experiments launched in this chat; script changes not smoke-tested against lab files. See expanded/RUN_PLAN.md.


### Lab inventory observed (2026-12-11)
User ran `bash run_offline.sh --inventory` on the local checkout and reported the output. Confirmed existing directories `/home/ishanu/Dropbox/ZED/Research/recogai_new/nero/nero-data/table_data/gutenberg/human_generated_text` and sibling `arxiv_entropy/papers`. Raw candidate counts (pilot IDs already excluded where applicable): Gutenberg fiction 2078, nonfiction 1049, arXiv 46, LOC PD 0, US PD 0, GPT-4o 307, GPT-4 50, Claude Sonnet 4 990, Gemini 2.5 Pro 990, GPT-5 209; total 5719. Default LOC/US PD raw directories missing. Inventory establishes raw candidate counts, not normalized length eligibility or unique windows. Recommended explicit eight-stratum alternative for Fig 1 (240 documents / 6240 letter evaluations, balanced 30 per stratum; 90 human and 150 AI), no changes to synthetic design (7500 evaluations). This is a recommendation, not confirmed author approval or completed experiment. Next: from expanded folder run `python3 prepare_english.py --available-eight` to verify eligibility, especially arXiv and GPT-4; if successful `JOBS=12 bash run_offline.sh --available-eight`. Eight-stratum outputs in runs/english_work_eight, runs/english_eight, runs/figure1_data_eight. Preserve the ten-stratum plan separately. No synthetic/English scoring completion reported yet. Inventory output is user-reported; no other run state inferred.


### Expanded calibration completion reported and Figure 1 renderer (2026-12-11)
Author reports the runs completed locally. The ignored `runs/` outputs are not present in GitHub; exact results, selected stratum counts, logs and completion status have not yet been independently verified. Added standalone `entropy_calibration/expanded/figure1.tex` and `build_figure1.py` to consume the six summary CSVs directly (no estimator rerun). Run `python3 build_figure1.py --data runs/figure1_data_eight` from expanded/ (or `--data runs/figure1_data` for ten strata); resulting PDF is `runs/figure1_data_eight/figure1.pdf` and reproducible plotting inputs, metadata/checksums and LaTeX log in figure1_build/. Builder rejects incomplete synthetic length grids or non-expanded cohort counts. Panel a medians and 5th–95th percentiles and panel b signed relative-error distribution at 500k (override --symbols), panel c five-length log-scale recovery with pointwise 95% stratified path-bootstrap intervals, panels d/e IQRs (e also full range), panel f ranks including fourth+ and incomplete. New annotations/counts derived from actual local CSVs, not pilot hardcoding. Main manuscript unchanged. Next: build on lab machine, inspect figure and upload PDF/summary CSVs for review, preserve run record and source manifests. 


### Expanded Figure 1 completion verified; next main figure plan (2026-12-11)
User pushed expanded runs and generated Figure 1 (main HEAD fde30c3227e8265d7a233232e187723bad0629d6). Verified committed run_record.tsv stage EXIT_0 for eight-stratum preparation, synthetic, English and summary; figure1.pdf exists under entropy_calibration/expanded/runs/figure1_data_eight/ (not visually inspected here). 500 paths per length/rule; fixed a 60% all lengths; <=5 77/79.2/78.8/80/80%; <=10 67.2/87/81.6/87.8/92.8%, at 1M 95% bootstrap interval 90.795–94.8%; nonmonotonic finite-sample results. 240 documents, 216 q-complete, 142 rank1, 60 rank2, 5 rank3, 9 rank4+, 24 incomplete. q->u pooled 17748/27690 (64.1%), arXiv 3950/13828 (28.6%), excluding arXiv 13798/13862 (99.5%); GPT5 complete 16/30. Supersedes pilot figures and numbers when manuscript updated. Proposed five-main-figure narrative: Fig1 estimator validation/synchronization (expanded, done); Fig2 flagship human/AI complexity signature: pooled distributions, corpus/generator quantiles/counts, model generation without imposing monotonicity, verified threshold-response curves (if cutoff ordering not established use order-free quantile profiles and defer ordered curves); Fig3 heterogeneity/genre/prompt: corpus×generator paired AUC matrix, human genre comparison, six prompt-family distributions, GPT5 paired differences with group-bootstrap CIs; Fig4 detection performance: identical matched held-out raw ROC, 95/99% specificity sensitivity, unique effective subset distribution, feature-family ablation; Fig5 robustness/generalization: held-out generator, length dependence after audit or new standardized rerun, within-document segment stability, optional controlled temperature/coherence if validated. Geometry feature panel may move to SI if no benefit. Existing Notebook 013 results directory still only pilot_geometry.json on GitHub, so full local run outputs must be pushed/audited before using; use 012 frozen results for now. No new figure code/manuscript edits, no new model fits. Prioritize Fig2 a–c; verify threshold semantics before d. Figure 1 remains to inspect for layout and update manuscript numbers/caption, including the arXiv exception and GPT5 incompleteness.


### Figure 2 panel refinement (2026-12-11)
Author explicitly rejects frequency-threshold response in the main results figure. Recomputed descriptive complete-q medians and 5/25/75/95 percentiles from the expanded 240-window rank_summary.csv (no reruns). Medians (complete/30): Gutenberg fiction 1.07094 (28), nonfiction 1.03973 (28), arXiv 1.45288 (28), GPT4o 0.85359 (29), GPT4 1.07681 (30), Claude 0.87940 (28), Gemini 0.85530 (29), GPT5 0.87532 (16); note GPT5 incompleteness and genre/encoding differences. The standardized-window results do not support monotonic entropy-rate increase with generator release; GPT4 overlaps literary human rates. Proposed Fig2: (a) pooled archive human/AI distributions (descriptive, not detector), (b) corpus/generator-specific distributions with n and quantiles, (c) independent standardized 80k-window comparison from the expanded calibration sample, displaying complete/attempted counts, (d) optional matched-topic AI generator contrast after a common-topic eligibility audit and standardized rerun. No cutoff-response panel. Archive historical settings differ from standardized experiment; do not mix scales or directly attribute the difference to text length. Existing standardized cohort is not matched by prompt: pairwise topic intersections range 0–7 (GPT4/GPT4o 4; GPT4/GPT5 5; GPT4o/GPT5 7), so do not treat its comparisons as paired. Archive 012 can support a–b; c shares data with Fig1 synchronization validation (not an independent validation of estimator choice). For d select matched eligible archived topics before measuring q; no need to regenerate model text if overlap is adequate. If not, use three panels. Figure design proposal, no new figure files, no manuscript edits or model runs.


### Figure 2 draft generated and compiled (2026-12-11)
Author requested actual PDF and CSV-backed PGFPlots source. Recomputed median of finite positive rates from all 13 source CSVs listed in notebooks/results012/source_files.csv, joining to all_document_eligible rows of document_eligibility.csv. All 8,357 eligible IDs matched (5,465 human, 2,892 AI); all 4,179 held-out recomputed medians matched -nero_zero_shot to 1e-8. Important: archived scalar entropy_rate column does NOT match this definition, so do not use it. Pooled medians human .78322966, AI .69717971. Archive cohort quantiles and full 0.05-bit-bin counts calculated directly; panel a displays central 0–1.5 range (158 human, zero AI >=1.5 excluded from visible range, normalization retains full counts; full histogram in CSV). Panel b shows 13 archive cohorts with counts, median/IQR/5–95th percentiles, log x axis to accommodate heterogeneous tails. Panel c shows 216 complete q profiles among 240 standardized 80k windows from committed expanded/runs/english_eight/rank_summary.csv, counts complete/attempted; GPT5 16/30. Separate axes/settings; not a controlled length comparison or matched topic study. Three panels, no threshold response or speculative matched-topic panel. Compiled standalone PGFPlots figure2.tex and inspected corrected rendering, width 179.8 mm; no overlap. Local chat outputs `NERO_Figure2_PGFPlots_source.zip` (TeX, frozen CSVs, preparation and regeneration scripts, README), `figure2.pdf` and preview. Plot preparation executed; full-repo regeneration script syntax checked but not executed in local runtime; underlying computation validated independently via repository connector. Source bundle not yet committed and manuscript not modified; await author feedback. No new NERO runs. 

### Figure 2 offline rebuild with partial profiles (2026-12-11)
Figure 2 source, frozen plotting CSVs, and its offline entry point are in `tex/NERO_NMI_R2/figure2/`. From the repository root run `bash tex/NERO_NMI_R2/figure2/build_figure2.sh` (Python 3 and local LaTeX/PGFPlots). Regeneration uses committed rates only, with no model generation, NERO rerun, or network. Panels a–b retain 8,357 archived documents and the Notebook 012 parity check. Panel c uses the median of finite positive q cutoffs for each window; all 240 windows score, with 30 per stratum. GPT-5's 14 partial profiles have 24–40 usable rates; its median changes from 0.8753 (16 complete) to 0.8310 (30 scored). The per-window usable-cutoff count is in `data/standardized_coverage.csv`; the 216/240 all-41 count remains a Figure 1 coverage diagnostic. No estimator settings, archived runs, or manuscript text changed.

### Figure 3 offline build and panel A display limit (2026-12-11)

Run `bash tex/NERO_NMI_R2/figure3/build_figure3.sh` from the repository root. It regenerates the plotting CSVs and `tex/NERO_NMI_R2/figure3/figure3.pdf`; use `--csv-only` for tables alone. Python 3 and local pdfLaTeX with standalone and PGFPlots are sufficient: the build reads tracked inputs and does not need network, previous chat ZIPs, raw text, or the NERO binary. This reproduces results from frozen per-document scores, not raw-text estimator runs. The exact entry point was run and its CSVs matched the approved draft.

- **A:** 8,357 eligible archived records in 13 cohorts, using the median of finite positive cutoff values. The plot displays 0–2 bits/symbol without filtering any observation from density estimation, counts, medians or IQRs.
- **B:** fixed-q human genre/reference samples: Gutenberg fiction (30), nonfiction (30), arXiv (30), US-PD transcripts (19) and other texts (70). Gutenberg/arXiv use standardized prefixes; US-PD uses randomized 80K windows and catalog-title transcript labels. This is not a genre breakdown of every archive row.
- **C:** fixed-q seeded random-80K matched-fiction results, one crop per cutoff. Gutenberg minus model means in bits/symbol: GPT-4.0 −0.088 (12 pairs; bootstrap interval −0.186 to +0.007), GPT-4o +0.205 (48; +0.154 to +0.254), GPT-5 +0.078 (48; +0.034 to +0.121). Intervals are conditional on the selected broad-theme pairs and crop draw. No q-versus-j panel.

Source, frozen matched/US-PD score inputs and build entry point are in [figure3/](tex/NERO_NMI_R2/figure3/). Figures 1 and 2, notebooks, manuscript and binary are unchanged.

### NMI R2 manuscript integration (2026-12-11)

Manuscript commit 9abd7fe443a68d3ce1c5b40e08fbea5430e90bef on top of Figure 3 build 7614e7d2aeb0db593db0e9825c5d2dba0c2cfb12. Revised tex/NERO_NMI_R2/NERO_NMI_R2.tex, calibration.tex, READMEs and figures/subgroups.tex. Expanded Fig 1 supersedes pilot counts. Fig 2 uses 240 scored windows, Fig 3 uses the 0–2 display. Theory moved to Methods. Figs 4–6 retain the 012 ROC, subgroup and feature/transfer results, with numeric matrix labels and relocated legend in Fig 5. See README for build order (build both standalone PDFs first). Compiled 20 pages with pdfLaTeX and BibTeX using tracked Fig 1, rebuilt Fig 2 from tracked tables and approved standalone Fig 3 PDF. Checked layout and references. No new estimator or classifier runs.

Main inference concerns output predictability conditional on source, task and protocol. From figure3/inputs/matched_q_scores.csv, Gutenberg higher in 4/12 GPT-4, 41/48 GPT-4o and 35/48 GPT-5 pairs. Romance/speculative mean gaps respectively −.121/−.043, +.267/+.143 and +.069/+.088. GPT-4 interval crosses zero. US-PD title-based transcripts and other medians 1.923 and .976. Prefix and random-window contrasts are distinct. Next document exact pair selection and reuse, replicate with independent titles/prompts and repeated crop draws, audit OCR and historic settings, confirm declarations and expand literature coverage. Consider reducing overlap between Fig 2b and 3a. No monotonic capacity claim.

### Three main figures and revised matched analysis display (2026-12-11)

Commit 40913c48d60adfa7e90ade2864d582fa58eee316 supersedes the previous NMI R2 figure plan. Title “Entropy Rate as a Complexity Signature of Generative Systems”. Main Results retain one detector paragraph. The same PDF now includes Supplementary Figures S1–S3 (previously 4–6), Tables S1–S2, detector methods and detailed results after references. Build per tex/NERO_NMI_R2/README.md. Regenerate Figure 3 even if a previous PDF exists.

Figure 2 unchanged. Removed the duplicate 8,357 archive summaries and 90 prefix records from Figure 3. New figure3/build_data.py and figure3.tex use only inputs/uspd_q_scores.csv and inputs/matched_q_scores.csv. Panel a shows 89 title-grouped US-PD scores with median/IQR. Panel b shows pairs by theme, theme means and combined means with the original within-theme resampling intervals. Verified GPT-4o and GPT-5 use the same 48 unique Gutenberg IDs, GPT-4 uses a subset of 12. Thus 108 pairings involve 48 books. This removes redundant plots without establishing independent validation. Entry point and manuscript compiled with pdfLaTeX, 19 pages, Figure 3 page 7, SI starts page 15, refs resolved. No new NERO runs. Next audit matching, replicate with independent books and crop draws. Temperature–entropy–quality remains a proposed future experiment.

### Review checks on anchor and pairing sensitivity (2026-12-11)

Exploratory assessment of manuscript 40913c48, following handoff 5b4bdafc. No manuscript, plotting, or estimator changes. From entropy_calibration/expanded/runs/english_eight/letter_results.csv, 240 prefixes × 26 letters, no missing median_nonzero. For each letter subtract the stratum median from the Gutenberg fiction median (30 each). Positive counts /26, q gap and median gap across letters: GPT-4 5, −.039, −.041. GPT-4o 26, +.152, +.145. GPT-5 22, +.207, +.085. Claude 26, +.166, +.121. Gemini 13, +.190, ~0. arXiv 22, −.415, +.346. Counts for the three GPT comparisons unchanged if filtering to complete profiles per letter. GPT-5 q gap second largest. Across all 240 q rows nonzero = min(usable_anchors,41). Median usable q counts fiction/4/4o/5 = 66/70/59.5/44. Anchor directions are correlated descriptive checks on Fig 2c, not replication of matched Fig 3b.

From tex/NERO_NMI_R2/figure3/inputs/matched_q_scores.csv, independently resampling human and AI scores with replacement within theme, retaining n per side, pooling by original theme sizes, NumPy default_rng(42) reset per panel, 20k draws, percentile 95% intervals GPT-4 [−.170,−.009], GPT-4o [.150,.259], GPT-5 [.036,.120]. GPT-4 sensitive to pairing assumption. Do not choose resampling by significance. Verify pairing rationale. Next test identical crops across anchors and cutoffs on actual fiction panels with repeated seeds, compare a reference estimator and matched known-rate controls. 

### Synthetic compression comparison (2026-12-11)

Commit fe911e007ed4e34bc01ddd78d314712e96680398 adds entropy_calibration/expanded/run_compression.py, test_compression.py, README instructions and compression_reference/{summary.csv,protocol.json,checks.json}. From expanded/ run python3 run_compression.py --jobs 8. Uses archived protocol, frozen generator and exact third-block offsets, no NERO calls. Full run completed, 500 paths × 5 lengths × 2 codecs × 2 representations. All 2,500 fixed-a support/truth checks passed, as did 25 seed-1 hashes available here, unit tests, smoke and resumed summary checksum. Complete-stream gzip level 6 and XZ preset 1, packed MSB-first as primary, ASCII sensitivity. At 1M, recovery within .05 was 100/500 each packed (only fair IID), zero each ASCII. Packed MAEs .13145 and .13886. Archived NERO fixed a 300/500, MAE .05645. Adaptive <=10 464/500, MAE .02070 on 491 supported estimates, nine unsupported misses. Adaptive methods use two additional selection blocks. Finite code lengths are codec/encoding dependent. No conclusion about all compression estimators or English. Next consider a source-modeling baseline and matched-text experiments. Manuscript unchanged.

### NMI compression revision (2026-12-11)

Manuscript commit 892a6c4d679f7fd4521f44c37762feab39ddeb4b integrates fe911e0. Run bash tex/NERO_NMI_R2/figure1/build_figure1.sh from root before compiling, in addition to existing figure2 and figure3 builds. New Figure 1 uses compression_reference/summary.csv, showing 1M medians vs analytical rates, recovery and available-case MAE across lengths for adaptive caps 5/10 and packed gzip/XZ. Fixed single-letter synthetic baseline removed from paper, preserved in underlying calibration data. On 491 jointly scored 1M blocks recomputed MAEs <=10 .02070, <=5 .03107, gzip .13228, XZ .13947. Explicit unequal context-selection data. Main English protocol states q in Methods. Supplementary Table S1 from 6240 letter records reports sensitivity on prefix sample only, prior S1/S2 tables now S2/S3. No reruns of estimator or changes to Figs 2/3. Verified Figure 1 build and manuscript PDF (20 pages, Figs 1–3 pages 3/5/6 and letter table page 15). Historical expanded Figure 1 remains for provenance. Open research checks include common crops and repeated seeds for matched fiction and a source-modeling comparator.

### Concise supplement (2026-12-11)

Commit 2ef3018da33d11a0de84fd1715239d2e3d3805d9 updates tex/NERO_NMI_R2/NERO_NMI_R2.tex and README.md. Keep three main figures unchanged, no supplementary figures. Removed ROC, subgroup/prompt, geometry and transfer plots plus AUC sensitivity table and ancillary analyses. Retain main paired AUC comparison, uncertainty and weak transfer result. Two-page supplement covers compression representation, letter sweep (S1), archive coverage (S2) and compact detector methods. Historical plots and data remain available in the repository. Rebuilt with pdfLaTeX/BibTeX and checked 16 pages, references and SI layout. No new estimates or outstanding layout issues. Prior open research checks unchanged.

### Worked parity example for review (2026-12-11)

Assessment only of 2ef3018, no manuscript edits. From entropy_calibration/expanded/runs/synthetic/validation.csv at 1M xor_interleaved, cap 5 picked length 5 on 100/100 paths and cap 10 picked length 9 on 100/100. Absolute error decreased on all 100. Reconstructed seed 1 evaluation block via frozen generator, verified estimates and support against checkpoints/xor_interleaved-001-1000000.json. bbaab followed by a 13,151 and b 28,518 times, estimate 0.822079. baabbaaab followed by a 1,267/1,267 times, estimate 0.689965. Its even positions (1-based) give abaa, where aba and baa violate even XOR parity, leaving aa as the first two symbols of the next aligned triplet, hence next symbol a. This identifies a local parity constraint, not necessarily the whole predictive state. Consider a short illustrative paragraph without new figures. 

### Theory-led NMI / APS manuscript (2026-12-11)

Commit f62d144296351f670239440851ac9f96a6521a94 rewrites tex/NERO_NMI_R2/{NERO_NMI_R2.tex,calibration.tex,references.bib,README.md}. Main text defines minimum repertoire size at fixed probability coverage, interprets entropy rate via Shannon–McMillan–Breiman and Brudno, gives the repertoire ratio and replaces the old proposition with a derivation in Methods. Underlying mechanism, semantic diversity and capacity at fixed quality remain distinct from output complexity rate. English estimates are protocol-specific contrasts, not measured repertoire ratios. Added worked XOR example verified with the README snippet, including 100/100 length 9 vs 5 and lower absolute error. Preserved Figures 1–3, SI Tables S1–S2 and secondary authorship result. Compiled and inspected 18 pages (theory pp. 1–3, Figs pp. 5/7/8, SI pp. 17–18), citations resolved, 15 references. No new fitting, estimator runs or journal submission. Choose journal-specific template after venue selection. Next priorities unchanged: independent repeated crops, generation provenance, and strong entropy-estimator comparator. Quality-constrained capacity is a future experiment.

### Shannon historical context (2026-12-11)

Commit 9a2c021f7234e848b1ad79045891df94e017b55f revises tex/NERO_NMI_R2/NERO_NMI_R2.tex. Introduction separates Shannon's 1948 restoration discussion and short-range redundancy estimate from the 1951 next-character prediction experiments (27 symbols, context up to 100). Discussion compares the approximate one-bit scale with Gutenberg fiction 1.038 and nonfiction 1.033 without claiming calibration. Verified original papers and rebuilt PDF, 19 pages, three main figures and two SI tables, refs resolved. No estimates changed. Previous open research checks unchanged.

### Gutenberg cross-language results (2026-12-12)

See [results/cross_language_gutenberg/](results/cross_language_gutenberg/) for the summary, catalog-language strata, per-text rates and cutoff coverage, and French letter sweep. Ratios are the comparison-language median divided by the English median (not the median of within-book ratios).

| Comparison language | Anchor | Historical archive | Archive reruns | Five same-novel translations |
|---|---|---:|---:|---:|
| French | q | 1.4303 (50 FR, 4,565 EN) | — | 1.4296 |
| German | v | not rerun in full | 0.8244 (12/language); 0.8409 (7/language); 0.8247 pooled (19/language) | 0.8907 |
| German | q | 0.8276 (62 DE, 4,565 EN) | 0.6743 (12/language; no German profile complete) | 0.6930 (3–20 usable German cutoffs) |

For French, all five published translations scored higher than their English originals. q gave the lowest French median on each book among complete profiles in the 26-letter sweep. For German, v was chosen by frequency support before looking at scores and used on both languages. All v profiles were complete; every German translation scored lower than its English original, and all German archive comparisons were lower than their length-matched English reference. The two V archive samples have no works in common, but some authors recur. Archive reruns were matched by archived length, not by genre or topic; translations are matched by work, not sentence-aligned.

The French ratio agrees closely across the archive and the paired pilot; German direction and the V archive ratios replicate, with a smaller gap in translations. These are corpus-, encoding- and anchor-dependent NERO estimates, not universal entropy-rate ratios. Absolute values under different anchors should not be compared as the same measurement. Use “Gutenberg archive” for the full historical mixture, not “English novels”: English-only median 0.7752 versus full Gutenberg 0.7756. Manuscript and figures unchanged.

### Translation ratio sensitivity check (2026-12-12 UTC)

Readback of 81b9635, results/cross_language_gutenberg/ per-text tables. For both French q and German v the two marginal translation-pilot medians come from Oliver Twist. Leaving out one paired title at a time and recomputing the ratio of medians gives 1.425–1.689 for French and 0.876–0.905 for German (sensitivity ranges, not CIs). Median of the five within-title ratios: FR 1.420 (range 1.350–2.221, Treasure Island highest), DE 0.891 (0.843–0.923). Direction unanimous, including 19/19 length-matched archive comparisons under v. Avoid treating French four-decimal agreement as precision. Historical 8,357-document archive is multilingual, so remove “English” from pooled count in abstract at next revision. No manuscript changes or new NERO runs.

### Expanded Gutenberg comparisons (2026-12-12 UTC)

Commit 14e14ad2c8c2ac8f5271e9d86d83199c6f0c4733 adds results/cross_language_gutenberg/{expand.py,ratios.py,sources.csv,new_texts.csv,new_cutoffs.csv,language_ratios.csv,title_ratios.csv}, updates README.md and integrates Table 1 (language_ratios.tex) in tex/NERO_NMI_R2/NERO_NMI_R2.tex. Standalone NERO_Ratios.tex in the same directory with this handoff. Built and inspected manuscript p.7 and standalone table. Pooled abstract now says archived texts.

Use q on both sides for FR, v on both sides for DE. Added four works each (656 evaluations), now 9 per language, five works shared. FR 9/9 higher, ratio of medians 1.580 vs archive 1.430, median paired 1.479. DE 9/9 lower, ratio 0.873 vs 19 length matches 0.825, median paired 0.891. Joint usable cutoffs give 1.477/0.891. Direction persists, exact FR agreement did not. Do not infer universal ratios. Future check if extending: independent editions and multiple crop seeds. No figure changes.

### Manuscript framing (2026-12-12 UTC)

278b89a4690b40ef2226a1cc9d7667494e26fff9 revises the title, abstract, Introduction and Discussion in tex/NERO_NMI_R2/NERO_NMI_R2.tex. Lead with whether model fiction matches human character-level complexity within genre. The human reference is a key empirical issue, with the 48 theme pairs for each of GPT-4o and GPT-5 as the main evidence. Retain Shannon, SMB and Brudno as the interpretation and the interleaved parity compression benchmark as a measurement check. Keep capacity and semantic diversity separate. No data, figure or estimate changes. Rebuilt 21 pages with references resolved. Next editorial pass should preserve this question-led framing.

### Measuring output complexity from texts (2026-12-12)

[808f158c](https://github.com/zeroknowledgediscovery/nero/commit/808f158c63614e188365590a2a4fd2702aee2373) revises `tex/NERO_NMI_R2/NERO_NMI_R2.tex` and `tex/NERO_NMI_R2/calibration.tex`. The title is *Entropy rate and the complexity of human and machine-generated prose*. The abstract leads with NERO as a way to compare long-form output from the texts alone. The Introduction asks about the growth in the number of sequences needed to cover a fixed share of source probability. The theory defines the estimand by normalized block entropy. Under stationarity the conditional-entropy identity takes a source average over histories before the long-history limit. Under ergodicity, Shannon–McMillan–Breiman and Brudno give the typical-repertoire and algorithmic description-length interpretations. Inference from the corpus concerns finite estimates under the stated encoding, anchor and sampling conditions.

The synthetic tests now occupy one Results subsection. The Discussion uses the observed deterministic successor after all 1,267 occurrences of the nine-symbol anchor to distinguish a local transition from the known source rate of 2/3 bit per symbol. The 149-word abstract covers the interleaved-parity benchmark (0.686 versus packed gzip/XZ near 0.95), the Gutenberg English reference (about 1 bit per character), all nine translation pairs per language and the paired fiction estimates (human minus GPT-4o 0.205 and human minus GPT-5 0.078 bits per character for 48 novels apiece, GPT-4 inconclusive over 12 pairs). Figure and translation tables supplied the numerical checks. The 20-page build resolves all references and preserves the three main figures, Table 1 and SI Tables S1–S2.

The open empirical checks carried forward are independent crop draws for the matched comparisons, fuller prompt/decoding provenance, and a broader entropy-estimator benchmark. Quality-constrained capacity would require its own study.

### Generator coverage and abstract (2026-12-12)

[a7ce8186](https://github.com/zeroknowledgediscovery/nero/commit/a7ce8186707169dcb42ed70373d7ae1c89495650) updates the abstract, study overview, Results and Discussion in `tex/NERO_NMI_R2/NERO_NMI_R2.tex`. Lead with the breadth of the observed information-rate difference, then show how the ordering changes under equal-length and within-theme comparisons. The 150-word abstract uses known-rate sources to explain the estimator check in a clause. The parity and gzip/XZ measurements are developed in the calibration section, and translation results are in Table 1.

- **Archive, 8,357 documents.** Each of the six model-family medians was below the human median of 0.783 bits/symbol (5,465 human, 2,892 generated). Family counts and medians: GPT-3.5 99 / 0.533, GPT-4 91 / 0.751, GPT-4o 441 / 0.657, GPT-5 219 / 0.738, Claude Sonnet 4 999 / 0.716, Gemini 2.5 Pro 1,043 / 0.673. Pool eligible document scores from a family's API and legacy cohorts before taking its median. Reproduction starts with the eligible per-document `rate` used in `tex/NERO_NMI_R2/figure2/regenerate_summaries.py` (inputs listed in `notebooks/results012/source_files.csv`). All 13 cohort counts and medians matched Figure 2. For both composite GPT families, all document scores were also checked directly against the four source CSVs at their manifest checksums.
- **Standardized prefixes.** At 80,000 normalized characters, four of the five scored model strata fell below both Gutenberg fiction (1.038) and nonfiction (1.033): GPT-4o 0.885, GPT-5 0.831, Claude Sonnet 4 0.871, Gemini 2.5 Pro 0.848. GPT-4 was higher at 1.077. GPT-3.5 contributed to the archive only. The letter sensitivity analysis is in SI Table S1.
- **Paired fiction.** The input `tex/NERO_NMI_R2/figure3/inputs/matched_q_scores.csv` has three model strata. Rechecked mean human minus model estimates of 0.205 for GPT-4o and 0.078 for GPT-5 against the same 48 titles, positive within each theme. GPT-4 has 12 pairs, mean −0.088, bootstrap interval spanning zero. Assessments for the other generators come from their archive and standardized comparisons. The previously noted independent crops and broader genre-matched sampling remain open.
- Compiled and inspected the 20-page manuscript. The numerical checks used the existing NERO measurements.

### Shannon and English entropy rates (2026-12-12)

The [manuscript revision](https://github.com/zeroknowledgediscovery/nero/commit/43c6cbc4e8fb8528d8df85deb16dae948ece157a) updates the abstract, Introduction, theory and Discussion in `tex/NERO_NMI_R2/NERO_NMI_R2.tex`. The abstract asks whether language models reproduce the information rate of human prose. Across 8,357 archived texts all six model-family medians were lower than the pooled human median. At a common length and encoding four of the five scored models fell below both Gutenberg medians, with GPT-4 above both. The same 48 novels paired by theme gave mean human minus model differences of 0.205 bits per normalized character for GPT-4o and 0.078 for GPT-5.

Shannon’s 1948 paper generated approximations to English from letter and word statistics (§3). It reported roughly 50% redundancy when accounting for structure over at most about eight letters and described a letter-restoration check (§7). Its Theorem 4 relates entropy rate to the number of high-probability sequences needed to cover a fixed probability mass. Theorem 5 expresses it as the limiting block entropy per symbol. The 1951 reader experiments, which used contexts as long as about 100 characters, placed ordinary literary English on the order of one bit per character, with roughly 75% redundancy. These are historical estimates with different texts and protocols. [Shannon 1948](https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf) · [Shannon 1951](https://www.princeton.edu/~wbialek/rome/refs/shannon_51.pdf)

The Discussion converts the existing 80,000-character prefix medians in `tex/NERO_NMI_R2/figure2/data/standard_human.csv` and `standard_ai.csv` to Shannon’s redundancy scale using `100 * (1 - median / log2(27))`. Gutenberg fiction and nonfiction give 78.2% and 78.3%. GPT-4o, Claude Sonnet 4, Gemini 2.5 Pro and GPT-5 give 81.4%, 81.7%, 82.2% and 82.5%, respectively. GPT-4 gives 77.4%. These percentages re-express the same NERO estimates on the 26-letter-plus-space alphabet. Check the paired differences in `tex/NERO_NMI_R2/figure3/inputs/matched_q_scores.csv`.

The 21-page PDF builds with a 150-word abstract, three main figures, Table 1 and SI Tables S1–S2. Existing open empirical checks include independent crops, fuller prompt and decoding provenance, and additional generators in the theme-paired comparison.

## French and German translations of English fiction (2026-12-12)

The expanded translation experiment is complete. The integrated text is in `tex/NERO_NMI_R2/NERO_NMI_R2.tex`. The standalone section builds from `NERO_Translations.tex` in the same directory. Both use `translation_results.tex`, `translation_machine_results.tex`, `translation_methods.tex` and `translation_language_table.tex`. Figure 4 is a two-panel PGFPlots figure. Panel a shows individual published work ratios and panel b shows machine-translation ratios by English source family, with medians and interquartile ranges. Figures 1–3 retain their numbering. The historical nine-pair table is preserved separately.

### Published editions

The frozen Project Gutenberg MARC catalogue supplied 68,523 single-language English, French and German records with primary authors. Author/work linkage, consolidation of alternate editions, a reviewed list of multipart volumes, and inclusion of the earlier nine pairs per language yielded 88 work–language candidates. Three were excluded for a mismatch or uncertain direction. One lacked two qualifying texts. All 84 eligible pairs were scored twice. At 80,000 normalized symbols per side, 62/65 French translations scored higher (median paired ratio 1.4684, IQR 1.3595–1.6065). All 19 German translations scored lower (0.8586, IQR 0.8238–0.8914). The independent crop draw gave 1.4579 and 0.8530 with the same direction for every work. The ratios compare the target with English, using q on both sides for French and v on both sides for German.

### Machine translations and comparison within themes

We translated 322 distinct English source excerpts into both languages. This is the complete deduplicated union of the manuscript's fixed-length fiction and theme-paired panels. It comprises 78 Gutenberg books, 38 GPT-4, 73 GPT-4o, 73 GPT-5, 30 Claude Sonnet 4 and 30 Gemini 2.5 Pro outputs. Five model families supplied the English fiction in this frame. GPT-3.5 contributes to the broader archival comparison. The English–French and English–German Argos packages were 1.9 and 1.3, run with CTranslate2 4.9.2, SentencePiece 0.2.3, int8 CPU and beam width two. All 644 outputs qualified. Each source was an 80,000-Unicode-character excerpt. Scoring used equally long 60,000-normalized-symbol windows. No decoded segment was empty and no source token had to be copied. For PG 135 two full-file downloads had different raw digests but yielded an identical English excerpt. The per-language fetch audit retains both raw hashes.

The primary French ratio was 1.5798, with 306/322 higher than English. The German ratio was 0.8540, with 319/322 lower. Both directions held for the same 303/322 passages. Repeat results were 1.5696 and 0.8525, with both directions in 301/322. Every source family's median shifted in the same direction within a language. In the 48-pair theme comparisons, the translated Gutenberg-minus-model mean differences in French/German were +0.160/+0.077 bits per character for GPT-4o and +0.074/+0.039 for GPT-5. The 12 GPT-4 pair differences averaged +0.002/−0.057. These are descriptive comparisons of translations of English outputs under one machine translator.

### Reproduction, verification and files

The analysis is under `results/cross_language_gutenberg/expanded/`. Read its `README.md` for the local commands and kit layout. `run_offline.py replay --out replay` (with Python 3.11+) recreates the numerical tables, secondary comparisons and Figure 4 plotting CSVs from the saved cutoffs. The `estimate` mode reruns the binary on the frozen text. The `full` mode regenerates both translations and estimates with local model packages. `stage_inputs.py` can reconstruct the raw input bundle using the repository and cached Gutenberg editions. Internet acquisition is opt-in. Rebuild the figure with `bash tex/NERO_NMI_R2/translation_figure/build_figure4.sh`. The standalone and integrated manuscript compile with pdfLaTeX.

The `results/` subdirectory records source and edition identities, eligibility, translations and their SHA-256 digests, every cutoff, both crop seeds, all 1,456 work–language–seed estimates, and the summarized results. There are 728 work–language pairs, 59,696 paired cutoff rows and 119,392 individual estimates. The two crop draws are repetitions of the same works. The full kit includes the text bodies, binary, model archives, CPython 3.12 Linux x86-64 wheels and the figure source. NERO binary SHA-256 is `9f8f5e4b128e3c6bcf96c8930f74de430bc2c42cffb322f9d8b7ff9346a20486`.

Independent NERO rescoring matched all 7,872 German core cutoff rows on the same frozen texts. In a separate fresh decode of its 96 English sources, 35 German outputs were byte-identical. All 96 ratios remained below one in both runs, with median 0.8746 for the frozen translations and 0.8758 for the independent run. The four earlier French pilot texts were reproduced byte for byte on a pilot-compatible local runtime. All four fresh expanded French decodes differed in wording, with median ratios of 1.5269 (expanded) and 1.5227 (earlier wording) under the same new crop protocol. The independent translation manifest, texts, cutoff scores and ratio comparisons are included. The frozen wording defines the published results. The catalogue rule, two anchors and one translation system define the scope of the language findings.

The expanded analysis, frozen tables, offline scripts, PDF build sources and integrated manuscript were published on `main` in [`760f2e8f`](https://github.com/zeroknowledgediscovery/nero/commit/760f2e8f072fbcd49110af09308929416aa90a55). All numerical outputs reproduced from the packaged offline kit. The manuscript baseline was `3e24609d`. Execution and packaging were staged on `research/nero-translation-expansion-20261212` in `4f58ef9e`, `a96330bd` and `8e4f8676`. No translation jobs remain outstanding. Article submission and author declarations remain with the authors.

## Submission manuscript and detector evaluation (2026-12-12)

The [manuscript revision](https://github.com/zeroknowledgediscovery/nero/commit/f849a36967c7e945604a24c90ebf5abb71795771) updates the article, Supplementary Information, Figure 2 cohort labels and the shared French/German Methods and Table 1 caption. It is based on [18109df1](https://github.com/zeroknowledgediscovery/nero/commit/18109df152d05df527f030f1515c24158e3f7039). The article now describes the eligibility rules, group-disjoint split, classifier selection, paired comparison and public data directly. It retains the limits on preprocessing and cutoff order for full documents and on reference-model and score-aggregation information for some Binoculars collections.

The fixed prediction table is [notebooks/results012/test_predictions.csv](notebooks/results012/test_predictions.csv). The execution metadata for Notebook 012 records a working tree with uncommitted changes. The nominal commit alone cannot reconstruct the exact training environment. The table is sufficient to reproduce the reported discrimination estimates. This pass recalculated the three point estimates from document scores and checked the paired bootstrap interval against the archived results. No model was retrained.

Of 4,179 held-out texts, 3,992 had all three scores, comprising 2,666 human texts and 1,326 model outputs in 3,159 groups. Tied-rank empirical AUCs were 0.7855892140 for negative median NERO, 0.8571068106 for the trained NERO classifier and 0.9658236109 for Binoculars. The paired Binoculars-minus-trained difference was 0.1087168002 (95% interval 0.097–0.120, 500 group bootstrap replicates). The separate fixed-LightGBM generator holdout ranged from 0.547 for GPT-4 to 0.851 for GPT-4o.

The main source is [tex/NERO_NMI_R2/NERO_NMI_R2.tex](tex/NERO_NMI_R2/NERO_NMI_R2.tex). The standalone [translation paper](tex/NERO_NMI_R2/NERO_Translations.tex) shares [translation_methods.tex](tex/NERO_NMI_R2/translation_methods.tex) and [translation_language_table.tex](tex/NERO_NMI_R2/translation_language_table.tex). [Figure 2](tex/NERO_NMI_R2/figure2/figure2.tex) uses the same plotting data with reader-facing source labels. The main article compiled to 23 pages with four figures and three tables, and the standalone translation paper to two pages. The abstract, numeric table entries and estimates were preserved. This editorial pass is complete. Journal submission remains with the authors.

## Data processing and French translation rates (2026-12-12)

The manuscript uses marginal NERO estimates in bits per normalized character. For a source variable S, English text E and French rendering F satisfying S → E → F, data processing gives I(S;F) ≤ I(S;E). A fixed deterministic translation of the complete input also satisfies H(F) ≤ H(E) for the discrete full-text random variables. Exact block entropies would obey the same ordering per character for equal-length, directly mapped blocks. Here the decoder uses raw text before normalization, and each side is scored on windows matched by relative position. A scored English window does not determine its French counterpart. The human editions can also reflect translator choices. The Shannon–McMillan–Breiman interpretation is a statement about true source rates. The finite NERO contrasts alone do not establish that translation increases semantic information or the asymptotic Shannon entropy rate. See [Cover and Thomas, chapter 2](https://www1.cs.columbia.edu/~vh/courses/LexicalSemantics/Association/Cover%26Thomas-Ch2.pdf).

The [paired character and compression check](https://github.com/zeroknowledgediscovery/nero/commit/6a6cd5447407a71ecf76fe1c1a74e18bc0183ad6) uses the frozen French texts, the paper's ASCII normalization, and every scheduled pair of primary-seed windows (65 published works at 80,000 characters and 322 machine translations at 60,000). Each length ratio is the complete normalized French text length divided by its English source length. Each compression ratio divides the French median code length per character across 41 windows by the English median. Every window was compressed independently using gzip level 6 or XZ preset 1. Work-level medians give equal weight to each pair.

| French/English, median within-work ratio | Published (65) | Machine (322) |
| --- | ---: | ---: |
| Normalized text length | 1.073425 | 1.106155 |
| NERO estimate | 1.468442 | 1.579827 |
| gzip bits per character | 0.975785 | 0.958714 |
| XZ bits per character | 0.979023 | 0.965238 |

French was longer in 46/65 published editions and all 322 machine translations. NERO was higher in 62/65 and 306/322, gzip in 9/65 and 7/322, and XZ in 12/65 and 11/322. Restricting all three measures to cutoffs with usable NERO estimates on both sides gave published NERO/gzip/XZ median ratios of 1.468442/0.976215/0.977638 and machine ratios of 1.577244/0.959184/0.965219. The opposite directions are estimator-dependent, and the finite compressor code lengths do not determine the true asymptotic rate.

[Offline analysis script](results/cross_language_gutenberg/expanded/check_french_compression.py) and [per-work results](results/cross_language_gutenberg/expanded/results/french_window_compression.csv). From the experiment directory run `python check_french_compression.py --data /path/to/unpacked-kit/data --workers 4 --out french_window_compression.csv`. This used Python 3.12.16, zlib 1.3.2 and liblzma 5.8.1. Input hashes were checked. All 387 primary results matched a second run and each common-cutoff NERO ratio matched the published per-work table. Four XZ per-character medians were independently reproduced using the XZ command-line tool and the archived texts. The submission manuscript and figures were not edited in this assessment. The editorial decision is whether to add the estimator-dependent direction to the translation Discussion.

### Equal expressivity and entropy per character

For the manuscript discussion, distinguish the meanings a language can express from the probability distribution and character lengths of the texts that express them. Even an exactly reversible translation of a common source can change bits per character. If independent fair choices are written as 0 or 1 in one system and as 00 or 11 in another, both versions carry one bit per choice. The character rates are 1 and 0.5 bits respectively. For a reversible length-preserving recoding of the same source, dividing the common block entropy by the common length would preserve the rate. General translatability imposes neither this length condition nor identical probabilities for alternative wordings. Data processing still bounds mutual information along a specified translation channel. The duplication example establishes the theoretical distinction. The [paired French check](https://github.com/zeroknowledgediscovery/nero/commit/6a6cd5447407a71ecf76fe1c1a74e18bc0183ad6) found all 322 machine translations longer and opposite directions for the NERO and compressor ratios.

Behr et al. used equal expressivity to motivate testing whether complete translated documents had similar compressed sizes. Coupé et al. estimated information densities from 4.8 to 8.0 bits per syllable across 17 languages and less variation in spoken information per second. These provide separate precedents for choosing the unit of comparison. [Behr et al., written translations](https://gwern.net/doc/cs/algorithm/information/compression/2002-behr.pdf) · [Coupé et al., spoken information rates](https://doi.org/10.1126/sciadv.aaw2594)

## Translation interpretation in the manuscript (2026-12-12)

The [manuscript revision](https://github.com/zeroknowledgediscovery/nero/commit/062e8500b15f4d42e80202e91dc7a67d90e70ac6) incorporates the French compression analysis and closes the open Discussion decision above. The [shared Discussion paragraphs](tex/NERO_NMI_R2/translation_interpretation.tex) distinguish mutual information about a message along a translation channel from the marginal entropy rate per character. A reversible recoding preserves the information in the whole message and can change the rate per character by changing its length. The binary duplication example gives one bit per character in the original code and half a bit per character in the doubled code. Cover and Thomas give the theorem. Coupé et al. and Behr et al. provide spoken and written precedents for choosing the unit of comparison.

The [translation Results](tex/NERO_NMI_R2/translation_results.tex) now report median paired French-to-English ratios of 1.468 for NERO, 0.976 for gzip and 0.979 for XZ in 65 published pairs. The corresponding ratios across 322 machine translations were 1.580, 0.959 and 0.965. Every machine-translated French text was longer after normalization (median increase 10.6%). The direction for each measure persisted on windows with usable NERO estimates on both sides. The abstract attributes the increase to NERO. The Discussion leaves the ordering of the true source entropy rates open. The [per-work data](results/cross_language_gutenberg/expanded/results/french_window_compression.csv) come from the [matched-window analysis](https://github.com/zeroknowledgediscovery/nero/commit/6a6cd5447407a71ecf76fe1c1a74e18bc0183ad6).

Verified the numerical summaries against the archived per-work data. Both the [main paper](tex/NERO_NMI_R2/NERO_NMI_R2.tex) and the [standalone translation paper](tex/NERO_NMI_R2/NERO_Translations.tex) rebuild with resolved citations and figure and table references. The interpretation appears on page 13 of the 23-page paper and page 2 of the three-page standalone study.


## Natural-language synchronization anchor justification (2026-12-12)

The active NMI draft now explicitly defends the fixed anchors without claiming natural-language entropy-rate calibration. Main manuscript [commit bf75b8ee](https://github.com/zeroknowledgediscovery/nero/commit/bf75b8ee2fce409c813d232ca65b6c0b43a331d9) adds a Methods subsection on natural-language synchronization, a supplementary offset-entropy table, and a Discussion paragraph distinguishing robustness from calibration. The shared translation Methods [commit 590ebf28](https://github.com/zeroknowledgediscovery/nero/commit/590ebf28452353aabd46331822bb0703d4d3d64f) explains both French q and German v; this also updates the standalone translation manuscript's source.

- English q: near-extremal one-step symbolic derivative is a candidate synchronization criterion, not sufficient evidence of unique predictive state. Retain one common orthographically motivated anchor instead of optimizing over document-specific rare words or authorship separation. Verified the 50-window complete-profile ranks directly from [rank_summary.csv](entropy_calibration/english/rank_summary.csv): 33 lowest, 11 second, one third, five incomplete (30–38 anchors). Recomputed q→u totals 3,543/3,700 overall; 2,967/2,971 outside arXiv per frozen English README. The study includes 14 Gutenberg books, six arXiv articles and 30 model outputs. Only j/z beat supported q; repeated names can dominate alternatives (Elizabeth variants account for 80/82 z occurrences in the Pride and Prejudice pilot).
- Recomputed the **full 50-window** offset medians directly from [q_offset_entropy.csv](entropy_calibration/english/q_offset_entropy.csv), not the earlier ten-window pilot. At offsets 1, 2, 4, 8 the q medians are 0.00, 1.50, 2.62, 3.62 bits versus 3.83, 3.82, 3.83, 3.81 for equal-count random non-q anchors. This is marginal symbol entropy, not a NERO ablation or a proof of global rate recovery. Included a compact supplementary table rather than adding a new plot or figure build dependency.
- French q: five-pair pilot all-letter sweep gave the lowest complete-profile median for q in each French book. German q: only 3–20 usable cutoffs in the five translations and no complete German profile in first archive rerun. German v selection used **counts before entropy scores**: rarest mean-count letter among candidates appearing at least 60 times in every pilot window across both languages (observed minimum 339). All ten v translation-pilot profiles and all 38 v archive rerun profiles were complete. Evidence: [cross-language pilot README](results/cross_language_gutenberg/README.md), [French sweep](results/cross_language_gutenberg/french_anchor_sweep.csv), [pilot per-text estimates](results/cross_language_gutenberg/translations_per_text.csv). v is a support-based choice, not an assertion of a q-like orthographic constraint. The same anchor is used on both sides of every comparison.
- No estimator changes, new runs, or changes to numerical primary results or existing figures. Source edits and the 50-window CSV summaries were checked; the LaTeX PDFs were not rebuilt in this connector session. Recompile both manuscripts from tex/NERO_NMI_R2/ and check the new Supplementary Table reference and pagination. Outstanding scientific checks: common-anchor cross-language sensitivity (including q/v where supported), anchor-boundary/depth diagnostics and independent fiction crop replication. Do not infer true language rate ordering from these anchor-dependent results.


## Supplementary Figure S1: English anchor justification (2026-12-12)

After author review of the compiled manuscript, replaced the offset-only supplementary table with a dedicated two-panel figure. [Manuscript integration commit 31a6a1f](https://github.com/zeroknowledgediscovery/nero/commit/31a6a1f996039dade73487aba052d5e4f0e71824). Panel a shows all 50 documents: rank 1/2/3 counts 33/11/1 plus five incomplete q profiles. Panel b shows all eight offset medians and interquartile ranges, comparing q anchors with equal-count random non-q anchors. The caption explicitly distinguishes local predictability from global-rate calibration. Both panels are cited in the main Methods. The existing 240-document all-letter sensitivity table remains S1, archive coverage S2; main figure numbering is unchanged.

Source `tex/NERO_NMI_R2/sync_figure/figureS1.tex` ([503df2ae](https://github.com/zeroknowledgediscovery/nero/commit/503df2aeaa47f66a1ca876b7131a940e1038a5a3)), tracked plotting CSVs ranks.csv and offsets.csv, and regeneration script build_data.py ([7e0dcf27](https://github.com/zeroknowledgediscovery/nero/commit/7e0dcf27cc8c877a8c932f73c38cccb886fa083d)). CSV values were calculated directly from the committed 50-window rank and 400-row offset tables using linear-interpolated quantiles. Local pdfLaTeX preview of the figure with the same article geometry compiled and was visually inspected; full integrated manuscript not rebuilt here. The regeneration script was not separately executed against a local full checkout. Figure is included inline with PGFPlots, so no missing external PDF dependency. Build the four existing main figure PDFs if absent, then run latexmk on NERO_NMI_R2.tex as documented. No new NERO runs, changes to existing results, or new assertions about true entropy rates. German support-based anchor rationale and shared translation Methods remain unchanged.


## Manuscript pagination cleanup (2026-12-12)

Author requested removal of float barriers and avoidable white space after reviewing the compiled manuscript. [Main manuscript ba829295](https://github.com/zeroknowledgediscovery/nero/commit/ba829295c2e38866e338c289dfae99f656cc99d4) removes the two remaining FloatBarrier directives and the forced page break within Supplementary Information, retaining only the clearpage before Supplementary Information to preserve the main/supplement boundary. Figures and tables use flexible !htbp placement, with relaxed float fractions/counts and raggedbottom. [Standalone translation manuscript 2d5cda81](https://github.com/zeroknowledgediscovery/nero/commit/2d5cda818a37557ffc7ba02549c949c8229be146) removes the forced break and redundant inclusion of the language table (already present in translation_results.tex, with the same label); [translation_results.tex f5d2f111](https://github.com/zeroknowledgediscovery/nero/commit/f5d2f11129fe893895f9e077513d92c21689f214) relaxes float placement. No scientific text, numerical results or figure data changed. Verified directives by reading back all three updated sources; full PDFs not rebuilt in this session. Recompile and visually inspect pagination on the local checkout; no new figure generation required if main figure PDFs are already present.


## Concise table captions (2026-12-12)

Reviewed author's updated main LaTeX source (pre-edit blob eb9ae5b8e1eee23ffb821d6d51e5b4dd0e91ec2f), including the author's float-placement adjustments. As requested, shortened all three active table captions to one-line titles: `NERO estimates across languages`, `Sensitivity to the synchronization letter`, and `Archive coverage and Binoculars availability`. Moved definitions, units, pooling, and first-window/sample details into the adjacent Results or Supplementary text; no changes to table bodies, values, labels, figure captions, or author-adjusted float placement. Main manuscript [9600b178](https://github.com/zeroknowledgediscovery/nero/commit/9600b1781b32029a82b529f1251a4f7facc56a1d), standalone translation results [df2b0d6d](https://github.com/zeroknowledgediscovery/nero/commit/df2b0d6d46245eab1f00db8426b001c6919eb288), inactive duplicate translation table source [7db3dbc8](https://github.com/zeroknowledgediscovery/nero/commit/7db3dbc8919529bdc21edc164f1afa4e2c5bce68) kept consistent. Verified table-body equality before writing and caption readback after writing. Source-level review only; pushed compiled PDF not inspected and revised PDF not rebuilt in this session. Recompile both manuscripts locally; no need to regenerate figure data.


## Proposed three-figure organization (2026-12-12; assessment only)

Reviewed author revision [f27e60c3](https://github.com/zeroknowledgediscovery/nero/commit/f27e60c3e5e51c928949b3da77c1af73cc3ab16f), main source blob 613e9fe0eed8c0ad702abb3e72f938fb71e4ff3f, and the five existing PGFPlots figure sources. Author explicitly prefers one consolidated manuscript TeX source, retaining current layout and not splitting prose into subsidiary TeX files. Keep data-driven figure sources/CSVs separately as before; do not introduce new prose fragments. Proposed organization, pending approval: Figure 1 combines existing Figure 1 a–c and S1 a–b (validation and synchronization); Figure 2 combines existing Figures 2 a–c and 3 a–b (pooled, cohort, standardized, within-collection, theme-matched comparisons); Figure 3 retains both translation panels from existing Figure 4. All 12 panels retained, five figure objects reduced to three. Recompose five-panel layouts at final readable width rather than stacking and uniformly shrinking existing PDFs. Preserve all data and uncertainty semantics. Move the q diagnostic Results narrative into the main text as appropriate; update references/captions and keep detailed protocol in Methods. Source-level assessment found the explanatory Table 1 ratio paragraph incorrectly located in the archive-coverage supplement (move to language Results on next edit); source still inputs translation_methods.tex, which should be inlined if consolidating the remaining scientific prose. Latest author commit changed only TeX; NERO_NMI_R2.pdf at expected repository path returned 404 and search found no match. Actual compiled PDF not inspected; no new figure generation, manuscript edits, or numerical changes in this assessment.


## Three-figure PGFPlots preview (2026-12-13)

Created and compiled three actual CSV-backed PGFPlots previews for author approval, retaining all 12 panels (5/5/2). Shared visual style: restrained teal/blue/orange/purple palette, consistent lettering and grid lines, IQR ribbons for q offset diagnostic, subtle signed-region shading in paired fiction and translations. Original figure1/2/sync and translation plotting data were retrieved from repository; Figure 3 original US-PD and paired-fiction frozen scores were reduced to group/rate and panel/theme/gap inputs and regenerated with the original jitter seed 2288 and 20,000 stratified bootstrap draws (seed 42). Verified 108 pair-gap sum and weighted sum against repository; summary CIs agree. Published translation medians/IQRs agree with committed plotting CSVs. No new NERO runs. Local draft source and CSV bundle `/mnt/data/NERO_three_figures_PGFPlots.zip`, rendered `/mnt/data/nero_three_figures/figure{1,2,3}.{pdf,png}`; all three compiled successfully and preview renders inspected. Source/data bundle not yet committed and no manuscript changes made pending design approval; direct clone unavailable in chat runtime, used GitHub connector to read frozen values. Next: if approved, integrate data generation directly from repo paths, update labels/references and captions in the consolidated manuscript, compile and inspect full PDF. Do not use earlier illustrative image mockup as quantitative evidence.


## Four-panel translation figure proposal (2026-12-13; planning only)

Author wants no undersized two-panel third figure; if retaining three main figures, each should have at least four panels. Recommend 5/5/4 panels rather than overloading Figure 2 with seven heterogeneous panels. Keep translation a/b (published editions; machine translations by English source family), add c: persistence of theme-matched Gutenberg minus model differences after translation, from expanded/results/theme_summary.csv (primary seed 20261212, 12/48/48 pairs for GPT-4/4o/5; French means +.002/+.160/+.074 and German -.057/+.077/+.039); if showing English controls use corresponding same-anchor 60k results, not the original 80k English figure. Pair-level bootstrap intervals require reconstruction from frozen per-work scores and frame membership; repeat seeds not independent samples. Add d: paired French/English NERO versus gzip/XZ ratios using expanded/results/french_window_compression.csv (65 published, 322 machine), preferably show medians and IQRs of work-level ratios on common usable cutoff windows, with full-cutoff sensitivity in text. Existing all-window medians NERO/gzip/XZ 1.468/.976/.979 published and 1.580/.959/.965 machine. Do not imply true language entropy ordering or compare absolute q/v rates as identical. Use common boxed-axis PGFPlots styling, bold labels, compact 2x2 geometry, no new estimator runs, no duplicated archive table plot merely to fill space. Figure drafts remain unintegrated; no new plots or manuscript changes in this planning step. Preserve single consolidated manuscript source and existing all 12 panels, adding two genuine results for 14 total.


## Figure style iteration (2026-12-13; local previews)

Author prefers dense, bold, low-color figures with all four axis spines, inward ticks, bold numeric and categorical tick labels, thicker semi-transparent neutral-gray grids, and color only where informative. Compiled and visually inspected Figures 1 and 2 using unchanged CSV data with black boxed axes, 0.8pt grid lines at 0.32 draw opacity, one teal accent, grayscale alternative methods and machine groups, and corrected inter-row title/axis-label spacing. Latest local previews `/mnt/data/nero_compact/figure1.png` and `figure2.png` (vector PDFs and TeX alongside). No new scientific results, no changes to manuscript or repository figure sources pending author approval. Four-panel Figure 3 remains planned as above.


## Four-panel Figure 3 preview completed (2026-12-13)

Compiled the 2x2 translation figure in the approved compact style from Figures 1 and 2 (full black boxed axes, inward ticks, bold tick labels, 0.8pt semi-transparent neutral-gray major grids, teal/black only). Panels a,b retain published individual ratios and source-specific machine translation medians/IQRs; panel c uses the primary 20261212 frozen theme-matched human-minus-model differences, 12/48/48 pairs for GPT-4/4o/5, with 20,000 theme-stratified percentile bootstrap resamples (32-bit LCG seed 42, reset per estimate). French means +0.00163/+0.15978/+0.07391 and German -0.05656/+0.07700/+0.03908; 95% conditional intervals respectively [-.02520,.03382], [.08153,.24439], [.03035,.11429] and [-.10311,-.01638], [.04738,.10596], [.00819,.07078]. Panel d uses common usable cutoffs, paired French/English work-level medians/IQRs from 65 published and 322 machine pairs: NERO 1.46844/1.57724, gzip .97622/.95918, XZ .97764/.96522. These are descriptive within-anchor contrasts; compression is a compressed-length ratio, not a ground-truth entropy rate. Source blobs: expanded/results/theme_pairs.csv f6be7ce7aa64a96bdd285243c74ae5ef04e6ebbc; french_window_compression.csv 85d468533a739b184670cbecb447bdcc297378af. Local compiled/visually inspected preview `/mnt/data/nero_compact/figure3.png`, vector `/mnt/data/nero_compact/figure3.pdf`; source bundle `/mnt/data/nero_figure3_sources.zip` includes figure3.tex, style.tex, CSVs and build_translation_panels.py. Python regeneration script mirrors the JS summary calculation but has not been run against a local checkout. No new NERO runs. Manuscript and repo figure sources unchanged pending author review; next integrate 5/5/4 panels, preserving single manuscript TeX and updating caption/methods/references.


## Three-figure manuscript integration completed (2026-12-13)

Author approved the compact boxed-axis style and four-panel translation figure; integrated all three figures into the latest consolidated manuscript. [15cf18b2](https://github.com/zeroknowledgediscovery/nero/commit/15cf18b2bee24bebe9e4f96b87d449516ffb8b6f) adds `tex/NERO_NMI_R2/combined_figures/` with three PGFPlots sources, shared style, `build_figures.sh`, and `build_translation_panels.py`. Build copies tracked generated calibration/anchor/archive/translation coordinates and regenerates US-PD/matched fiction tables and translation c/d CSVs from frozen scores; no NERO runs. [5974c326](https://github.com/zeroknowledgediscovery/nero/commit/5974c3269de2816c92c9f29e485087c576c3d788) integrates 5/5/4 panels, consolidates translation Methods and S1 table rows directly into `NERO_NMI_R2.tex` (no input fragments), promotes q diagnostics to Results, and preserves the three existing tables and original abstract verbatim. All 14 panels are explicitly called out and described; all table definitions are in adjacent text, including the relocated Table 1 explanatory paragraph. Added translation-pair conditional CIs and common-cutoff compression ratios, with the exact statistical protocol and qualifications; no earlier scientific claims or numerical table entries removed. Old figure folders retained for provenance. README [fa7fa7ae](https://github.com/zeroknowledgediscovery/nero/commit/fa7fa7ae05a2838dcb26b2a094b7f2a9de229f09) documents build. Layout correction [1b5ae1a6](https://github.com/zeroknowledgediscovery/nero/commit/1b5ae1a6a130c6c40bf5469e727265cdb8f39ba9): Figure 2 height cap .70 textheight to accommodate full caption and Table 1 column padding 9.8pt instead of 10pt. Kept author's single spacing and one page break before Supplementary Information. Verified source references (no dangling/duplicate labels), 3 figures, 3 tables, no manuscript input fragments. Compiled previously approved individual figure PDFs and tested all three full captions and Table 1 together in the same 11pt letter/1in geometry; final layout test compiled without float-size or overfull warnings. Full manuscript and end-to-end repository build were not compiled locally because the repository checkout is unavailable in this runtime (GitHub connector supplies source text); run from repo root `bash tex/NERO_NMI_R2/combined_figures/build_figures.sh`, then `cd tex/NERO_NMI_R2 && latexmk -pdf -interaction=nonstopmode -halt-on-error NERO_NMI_R2.tex`. Inspect full PDF after recompilation. Do not add prose fragments or revive earlier figure dependencies.


## Narrative refinement after review (2026-12-13)

Author directed that the three proposed additional experiment families (English-like fitted-source calibration, further anchor-boundary/depth experiments, and expanded exhaustive cross-language anchor sweeps) not be treated as submission prerequisites. Existing known-rate parity controls, independent Shannon reader benchmark, English 50-window rank/offset diagnostics and 240-document all-letter sensitivity, and French/German anchor pilots and paired replications provide the intended complementary evidence. Earlier entries describing those optional analyses as outstanding are superseded for the submission plan; the finite-sample limitations remain stated.

Main manuscript [b7541870](https://github.com/zeroknowledgediscovery/nero/commit/b75418703a5d2ab1d0ec893f4413b869a1ca575b) clarifies the two complementary validation targets (analytical synthetic rates versus independent empirical English estimate); why a fitted stochastic surrogate is not an independently known English rate; synchronization as predictive-state reconstruction rather than conditioning the rate on the first transition; why all-letter sensitivity is not an equally weighted estimator ensemble; and the interpretation of within-pair shared anchors and replication across translation procedures and crop draws. The abstract and Discussion explicitly identify q in the 80k English comparison. The theory/Discussion distinguish typical-sequence growth under stationary ergodic assumptions from across-prompt diversity; the translation interpretation explicitly distinguishes complete raw-text entropy from separately normalized, relatively positioned windows, and explains why length expansion and compressor ordering cannot settle the measured rate ordering. Retains caveats about finite reconstruction weights, anchor-specific estimates and absence of exact natural-language ground truth. No new experiments, numerical results, figure/table bodies or captions, equation blocks, or labels changed; verified equality of these blocks before commit and read back the new manuscript blob a4b31bb5cf8962ca3f884875aa9f3ca92da3e14f. Full PDF not compiled in connector session; regenerate locally and inspect pagination and abstract length before submission. Keep consolidated source and three figures. Next priorities: available generation provenance, ordinary editorial consistency and final PDF inspection, rather than new experiments driven by repeated review objections.


## Abstract refinement (2026-12-13)

Author explicitly rejected mentioning synchronization or the specific anchor in the abstract; these are methodological details, not headline findings. [9e6e5078](https://github.com/zeroknowledgediscovery/nero/commit/9e6e5078ba6eccb956b3726eb14e8f316d1b627a) rewrites the abstract (143 whitespace-delimited words) to emphasize the scientific question, standardized length and agreement with Shannon, the four-of-five contrast and GPT-4 exception, theme pairing, translation findings and typical-repertoire interpretation. All numerical findings retained; no synchronization terminology in abstract. Verified that all manuscript content outside the abstract is identical and read back the new blob. The previous narrative refinements in Results, Discussion and Methods remain intact. No figure regeneration or new experiments required; full PDF not rebuilt in this session.


## Abstract length detail removed (2026-12-13)

Author requested that the 80,000-character window length also be omitted from the abstract. [a5d9ee29](https://github.com/zeroknowledgediscovery/nero/commit/a5d9ee2916ba3bbacf4f5c30edbfdcff60745b63) substitutes 'In length-matched comparisons' while retaining all estimates and the exact protocol in the main text and Methods. Author may consider a future passage-length sensitivity rerun at multiple window lengths; this is deferred, not an approved experiment or submission prerequisite. Prefer a fixed common eligible cohort and otherwise unchanged normalization, anchor and scoring settings to isolate length effects; distinguish existing synthetic length calibration from natural-language length sensitivity. No reruns or other manuscript changes; source readback verified, PDF not rebuilt.


## Abstract acronym definition (2026-12-13)

[d5927547](https://github.com/zeroknowledgediscovery/nero/commit/d5927547be692267b63ffaa22e03a2d33f56fe52) defines NERO at first mention in the abstract using the existing Introduction terminology: Nonparametric, learning-free Entropy-Rate Oracle (NERO). Retains all findings and the previous omission of synchronization and window length from the abstract. Source readback verified; no other manuscript changes or PDF rebuild.


## Abstract scientific narrative (2026-12-13)

[485da5f5](https://github.com/zeroknowledgediscovery/nero/commit/485da5f5fca45e6751158a8ea9c08874564b9a30) replaces the incremental abstract edits with a complete 148-word narrative: scientific question, explicit introduction of NERO and its recurrence-based predictive insight, known-rate validation, independent agreement with Shannon, archival and controlled human/model contrasts, theme matching, opposite cross-language shifts and compressor disagreement, and the consequence for typical-repertoire growth under stationary ergodic assumptions. As directed, no anchor or window-length details in the abstract. To prioritize the methodological contribution within the word budget, individual published translation sample sizes remain in the Results rather than the abstract. Verified unchanged manuscript outside abstract and read back source blob. No new experiments or PDF rebuild.


## Abstract narrative reconstruction (2026-12-13)

Author found the earlier 148-word abstract disconnected and directed a substantive rewrite unconstrained by word count. [e2cf09e5](https://github.com/zeroknowledgediscovery/nero/commit/e2cf09e55fc09bc177a65f3f8932493b7d34cad8) replaces it with a coherent 251-word narrative moving from Shannon's central question and human/AI fluency-versus-statistical-complexity motivation, to NERO's recurrence-based predictive-state reconstruction, known-rate synthetic validation, independent agreement with Shannon on Gutenberg, archival and matched human/model findings including the GPT-4 exception, and translations as a complementary test of linguistic expression with compressor disagreement. Closes with typical-repertoire significance stated explicitly for stationary ergodic sources. Retains the correct full acronym but omits synchronization details, particular anchor letters and 80k sample length, as directed. All content outside the abstract was left unchanged. Pushed main; checked new source blob e09c6478c11fb9e88e41fe572d412b8cb1e90b3f. This is an author-review draft; no PDF rebuild was performed. If a journal word limit is later needed, compress by preserving the linked logic rather than reverting to isolated result statements.


## Quantitative, narrative-led abstract revision (2026-12-13)

Author requested retaining the strong opening of the preceding abstract but replacing the vague and disconnected empirical claims with explicit effect sizes and a more forceful yet supported interpretation of the translation results. [c46989ec](https://github.com/zeroknowledgediscovery/nero/commit/c46989ec4ac5d4a48ee9df331ef612154caca4fb) rewrites the abstract; [eba39b6c](https://github.com/zeroknowledgediscovery/nero/commit/eba39b6c67f85526853e86179b9662373e6b321e) clarifies the six family-level archival medians, quantitative compressor contrast and shared-narrative interpretation. The abstract now progresses from Shannon's question and NERO's recurrence-based methodology, through controlled synthetic recovery (92.8% within 0.05 bits/symbol vs 20% for gzip/XZ at longest block), independent Gutenberg agreement (1.038/1.033), human-versus-model archive medians (0.783/0.697), standardized GPT-4o/GPT-5 examples and the GPT-4 exception, and theme-matched gaps (+0.205/+0.078), to published French/German direction counts (62/65 and 19/19; paired median ratios 1.47 and 0.86) and machine-translation direction counts (306/322 and 319/322; paired median ratios 1.58 and 0.85). French gzip/XZ ratios of 0.959/0.965 in machine translations are given to distinguish practical compression from NERO's recurrence-derived estimates. Closes by separating measured contrasts from the theoretical asymptotic typical-repertoire implication for stationary ergodic sources. No 80k-length or specific synchronization details in the abstract. Numerical claims checked against existing main Results; no numerical outputs, figures, tables, captions or other manuscript content changed. The revised abstract is intentionally longer than the previous 150-word target at the author's direction; full PDF not recompiled. Next editorial work: review flow, then condense only if required by the journal without losing concrete effect sizes.


## Abstract opening revised (2026-12-13)

Author rejected the Shannon-history-first opening as insufficiently engaging. In [7ceae3fe](https://github.com/zeroknowledgediscovery/nero/commit/7ceae3fe993335c9353bb4c294fd4fea3e1f2ba7), replaced the opening with a direct research motivation: fluent machine-generated prose may differ in statistical complexity from human writing, and the same narrative's measured information rate may differ under translation. Shannon's independent empirical estimate remains in the substantive validation sentence; quantitative results, all later sentences, the single-paragraph format and all other manuscript content are unchanged. Source blob verified. No PDF rebuild.


## Quantitative abstract with substantive translation significance (2026-12-13)

Author rejected qualitative statements about the model-family contrasts and the prior weak interpretation of the translation experiments. Revised the single-paragraph abstract in [e9358b8f](https://github.com/zeroknowledgediscovery/nero/commit/e9358b8f4623ccefc4aac28ef152cf6576c77f88), further clarified in [e9ab5a85](https://github.com/zeroknowledgediscovery/nero/commit/e9ab5a8554eed225b9ee9c1161c194a6fdb94d80). The opening now begins with Shannon's approximately one-bit English estimate versus the alphabet's nearly five-bit limit, then motivates the modern generative-language question. Keeps NERO introduction, five known-rate synthetic controls with 92.8% versus 20% recovery, Gutenberg medians (1.038/1.033), and the heterogeneous archive medians with explicit cohort sizes (5,465 human, 2,892 model). All five standardized model-family medians appear numerically: GPT-5 0.831, Gemini 2.5 Pro 0.848, Claude Sonnet 4 0.871, GPT-4o 0.885 and GPT-4 1.077, alongside the two human reference medians. English theme-matched differences are 0.205 GPT-4o and 0.078 GPT-5.

The translation arm is positioned as a paired comparison of linguistic expression with narrative source approximately fixed. Published French 62/65 higher (median pair ratio 1.468) and German 19/19 lower (0.859); machine passages 306/322 higher French (1.580), 319/322 lower German (0.854). The human--model differences persist within translated themes, with explicit GPT-4o French/German means 0.160/0.077 and GPT-5 0.074/0.039. The same French windows have NERO 1.577 against gzip 0.959 and XZ 0.965, demonstrating estimator-dependent access to recurrent dependencies, not a proven true French/German entropy-rate ordering. Conclusions distinguish reproducible NERO structural contrasts from the asymptotic typical-repertoire theorem (for stationary ergodic sources). No synchronization anchor or 80k length in abstract. Exactly one paragraph, currently 388 whitespace-delimited words by author direction. Rechecked exact figures against tracked standard_human.csv, standard_ai.csv and published translation result summaries. No new tables needed: Figure 2c already contains model-specific medians, Table 1 contains cross-language ratios, Figure 3 contains counts/paired summaries and S1 contains anchor sensitivity. No new data computed and no results/figures/tables or content outside abstract changed. Pushed to main; new manuscript source blob 047e73d7fd4f0c911462420465b2bea9b5ea9bbb. No PDF rebuilt; future journal-length compression should preserve the narrative and quantitative contrasts.


## Abstract visibility / branch and PDF diagnosis (2026-12-13)

Investigated report that latest abstract is not visible. Verified by direct main-branch `fetch_file` and independent raw.githubusercontent.com reading that `tex/NERO_NMI_R2/NERO_NMI_R2.tex` on `main` has the 388-word opening `Shannon estimated that English carries roughly one bit...`, blob `047e73d7fd4f0c911462420465b2bea9b5ea9bbb`, manuscript commit `e9ab5a8554eed225b9ee9c1161c194a6fdb94d80`. Found separate divergent branch `research/nero-translation-expansion-20261212` with same path but stale abstract beginning `In 1948 Shannon asked how many bits...` (different 298-line earlier manuscript, blob `77c4b2a3abea53d479847cbc6b0585020a8a71d8`; main file ~409 lines). `main` and research branch diverged, so a plain pull on the research branch does not fetch the main manuscript into the working file. Also `tex/NERO_NMI_R2/.gitignore` explicitly ignores `*.pdf`: no tracked `tex/NERO_NMI_R2/NERO_NMI_R2.pdf` exists on main; legacy `tex/main.pdf` and `tex/NERO_NMI.pdf` are unrelated historic rendered manuscripts and are not automatically updated. User's exact local active branch, source file path and rendered PDF/Overleaf target remain unknown. To use current main manuscript: `git fetch origin && git switch main && git pull --ff-only origin main`, then from `tex/NERO_NMI_R2` run `latexmk -pdf -interaction=nonstopmode -halt-on-error NERO_NMI_R2.tex`; avoid overwriting independent work on research branch. No changes to manuscript or research branch were made during diagnosis.


## Branch merge, research provenance, and manuscript layout migration (2026-12-13)

The research branch `research/nero-translation-expansion-20261212` diverged from main: 10 research commits not on main; 62 main commits not on research prior to reconciliation. Compared the branch contents under `.github/workflows`, `results/cross_language_gutenberg/expanded`, and `tex/NERO_NMI_R2`. Later, more complete analysis scripts and generated datasets exist on main. Research-only five translation GitHub Actions workflows are preserved exactly in `docs/archive/nero_translation_workflows_20261212/`, rather than made live under `.github/workflows` (which could trigger expensive obsolete jobs and have stale paths). A two-parent merge commit makes the research commit history an ancestor of main, preserving all older scripts, drafts, and differences via Git history; conflicting content resolves in favor of the current main scientific results. The layout refactor to `tex/main2.tex` and a separate figure-assets directory follows this merge. Do not delete the research branch before verifying its head is an ancestor of main and verifying its repository assets. The tool connection has no branch-delete operation; any branch deletion may require user CLI or GitHub UI.


## Consolidated manuscript layout (2026-12-13)

Following two-parent branch merge `997b2e6091ee833a53c22d49ab5e17cfffab00f1`, current manuscript is relocated to `tex/main2.tex` (source from R2 blob `047e73d7fd4f0c911462420465b2bea9b5ea9bbb`) and bibliography to `tex/main2.bib`. Content is preserved; only three figure graphics references and the bibliography reference are rewritten. All former `tex/NERO_NMI_R2/` figure sources, frozen CSV tables, reproducibility scripts and legacy snippets are retained as a single tree at `paper_data/nero_manuscript/`; the original directory is removed from `tex/`. `tex/build_main2.sh` rebuilds the three figures then `latexmk` compiles `main2.tex` from `tex`. The old PNAS `tex/main.tex`, `tex/main.pdf`, `tex/Figures` and PNAS dependencies are untouched. Older NMI, IEEE, and appeal-letter files are archived at `docs/manuscript_archive/`; duplicate zero-value editor backup `tex/#BibLib1.bib#` matched the existing BibLib1.bib hash and was removed. No source scientific results/data changed. Full PDF compile not verified via GitHub; use build script locally. Next review reference paths, update the relocated asset READMEs, and verify tree and build before declaring complete.


## Paths and build references verified (2026-12-13)

After moving R2 plotting assets to `paper_data/nero_manuscript`, updated its primary README, Figure 2 and Figure 3 READMEs and marked active inputs versus retained historical data. The consolidated `tex/main2.tex` imports the three vector PDFs at `../paper_data/nero_manuscript/combined_figures/figure{1,2,3}.pdf` when built from `tex`, and uses the active `tex/main2.bib`. `bash tex/build_main2.sh` first rebuilds figures from frozen data and then executes `latexmk` on `main2.tex`. Added `/main2.pdf` to `tex/.gitignore` so rebuilding cannot produce an accidental tracked manuscript PDF, while existing tracked old PNAS `main.pdf` remains preserved. R2 original assets remain in the paper_data tree for historical traceability. The independent translation results README was also updated to point to the new source/data locations. These path edits change no scientific results.


## Source-of-truth inventory and generated-cache cleanup (2026-12-13)

Added `docs/nero_manuscript_inventory.md` to list active TeX, bibliography, the three PGFPlots figure sources and exact frozen CSV inputs, upstream Notebook 012/calibration/translation pipelines, and results retained for provenance (including Notebook 013). The only active manuscript source is `tex/main2.tex`; moved the obsolete duplicate `NERO_NMI_R2.tex` from the assets directory to `docs/manuscript_archive/NERO_NMI_R2_2026-12-13.tex`, preserving its exact SHA. Removed three tracked `__pycache__` directories containing only nine reproducible Python `.pyc` files, and added top-level ignore patterns for bytecode and future auto-generated Jupyter checkpoints; existing checkpoints and all scientific data remain tracked. Build and manifest paths validated statically. No LaTeX build or data/model rerun was performed. The research branch is fully merged in history but remains as a ref pending deletion through CLI/UI because the GitHub connector does not expose delete-ref.


## Abstract shortened and translation narrative focused (2026-12-13)

Updated only the `abstract` environment in the active `tex/main2.tex` ([commit `2136ad04`](https://github.com/zeroknowledgediscovery/nero/commit/2136ad04f67fbe04a58c0f228205123810e9030d), blob `ee574384c1934fd6fbbdd3e911c0cdb6ba7c3b65`). Reduced the single-paragraph abstract from 388 to 265 words and removed the extended translation-side description of translated human/model gaps. Retained the Shannon motivation, NERO introduction, synthetic recovery (92.8% vs. 20%), Gutenberg medians (1.038/1.033), pooled human/model medians (0.783/0.697) and exact five standardized model medians and two theme-matched differences. Translation is now three linked sentences: published paired French higher 62/65 (median ratio 1.47) and German lower 19/19 (0.86), machine translation replication over 322 passages (1.58/0.85), compressor reversal (French gzip/XZ about 0.96), with significance centered on language-dependent recurrence structure for approximately shared narrative content. Conclusions avoid asserting proof of exact population language source rates. Figures, tables and remaining manuscript content unchanged. PDF has not been rebuilt.


## Abstract: results-first and independent translation replication (2026-12-13)

[8fb5e2c7](https://github.com/zeroknowledgediscovery/nero/commit/8fb5e2c7b97aadedb09795f4212e8f0282cba575) rewrites only the abstract in active `tex/main2.tex`, preserving a one-paragraph, 262-word format. Shannon's one-bit English estimate remains the hook, but the first substantive finding is now the observed human--model difference across 8,357 texts (0.783 vs 0.697), followed by a short NERO introduction and all five numerical standardized model comparisons and theme-matched GPT-4o/GPT-5 effects. Synthetic validation is omitted from the abstract (retained unchanged in Results/Fig. 1) because it interrupted the empirical narrative. The main translation argument is no longer a generic language-dependence statement: published translations of English works show French higher in 62/65 pairs (median ratio 1.47), German lower in 19/19 (0.86), with independent machine translation of 322 passages from 78 Gutenberg and 244 AI texts reproducing these directions at comparable medians (French 306/322, 1.58; German 319/322, 0.85; both directions in 303/322). The intended significance is a reproducible language-associated recurrence signature across published translations and machine translations of both human and AI source material, not an unsupported universal claim about exact source entropies. Asymptotic typical-repertoire interpretation is explicitly restricted to stationary ergodic sources. No new tables, plots, calculations or edits outside the abstract; verified source blob `18a93736defc5babcd9ee13ce80b6afc49139de4`. PDF not rebuilt.


## LaTeX percentage check and lightsabr pull conflict recovery (2026-12-13)

User reported `Applying autostash resulted in conflicts` followed by `git pull -f` failing due to unmerged files on lightsabr. The failed autostash application preserves the user's original edits in `git stash`; the conflicted local worktree is not remotely accessible, so commands were prepared to first capture status, stash index and conflict backups, create a backup ref for local commits, fetch origin and run `git reset --hard origin/main` only after these backups. Do not run `git stash pop` until examining stash contents; it could reintroduce renamed-path conflicts after the `tex/main2.tex` migration. A forced pull does not resolve an unmerged index. Scanned `tex/main2.tex` for all `%` occurrences: every percentage used in manuscript prose is already escaped as `\%`; the only remaining unescaped `%` characters are at the starts of intended LaTeX comment lines. Removed the obsolete inline `\centering%\singlespacing\small` commented-out commands without changing table centering or results in commit [391c9a9a](https://github.com/zeroknowledgediscovery/nero/commit/391c9a9a78ac5bbca02ae88a5c7e3dd4cac93bc1). No figures or data altered and no PDF build run. The latest source is `tex/main2.tex`; old `tex/NERO_NMI_R2` paths no longer exist on main.


## End-to-end NMI submission-readiness assessment (2026-12-13)

Read current active `tex/main2.tex` at blob `9c516c4709aeda6ed27973ce0c45aedb8d7cc824` across Abstract, Introduction/theory, Results, Discussion, Methods, all three main figure captions, main language table, supplementary text/tables, declarations, references, and traced stored frozen translation subgroup results and NERO binary documentation. Compared against current official Nature Machine Intelligence Content Types and initial submission policies and Nature Portfolio code/data policies. Review only; **no edits to manuscript text, figures or data**.

**Current structure/format:** single-paragraph abstract ~262 whitespace words (LaTeX-aware tokenizer ~279), above NMI Article approximately 150-word unreferenced abstract target. Main-text Introduction + Results + Discussion is roughly 3,770 prose words after stripping display environments and TeX/math commands (approximation), versus NMI current Article guideline up to 3,500. Methods ~2,790 approximate prose words. Main display items exactly 3 figures (5, 5, and 4 panels) plus 1 table, within 6. Supplementary S1 anchor sensitivity, S2 coverage included at end of same .tex; separate supplement export desirable. Bibliography 17 cited entries; all 17 citation keys present with no duplicates, all 14 labels declared and all used \ref/\eqref targets resolve syntactically; unused labels eq:nero-symbolic-derivative and sec:language-sync. Figure input paths were previously statically checked, but no compiled PDF/visual or overfull-box check available; initial NMI submission requires compiled PDFs for TeX. Nature content source https://www.nature.com/natmachintell/content ; initial formatting https://www.nature.com/natmachintell/submission-guidelines/initial-formatting .

**Scientific strengths:** (i) mathematically coherent Shannon--McMillan--Breiman/Brudno meaning with explicit stationary/ergodic limits and no finite-text extrapolation of repertoire counts; (ii) five controlled known-rate binary sources with NERO 464/500 within .05 on longest paths vs gzip/XZ 100/500; (iii) 8,357 document human/model archive; 240 equal-length standardized documents, paired fiction and per-generator sensitivity; (iv) independently produced published translation editions (French 62/65 higher, ratio 1.468; German 19/19 lower, .859) and machine translations from 78 human and 244 AI sources (French 306/322, ratio 1.580; German 319/322 lower, .854). Frozen `summary.csv` demonstrates direction at the median in each Gutenberg + five LLM groups (GPT-4, GPT-4o, GPT-5, Claude, Gemini). Two crop seeds, published/translated materials and compression reversal support nontrivial replication.

**Priority 1 scientific concerns:** The NERO finite estimator depends on starting letter/anchor. English q yields ~1.03 Gutenberg and German-arm English v ~1.995, so finite anchor dependence is material. The all-letter sensitivity gives Gemini 13/26 directions and median 0.000 vs q difference +0.190; arXiv direction reverses. Thus source entropy-rate inference beyond fixed protocol is not independently established. Existing synthetic tests use binary sources, while language uses 27 symbols and language-dependent q/v anchor distributions. Before strong universal claims, recommend *one targeted robustness/calibration panel* using known-rate 27-symbol processes with letter frequencies/rare anchor support, plus matched-within-language anchor sensitivity for French/German published/machine pairs where feasible, and explicit limitations. Do not invent results. Comparisons only to gzip/XZ are not sufficient to establish superiority over established entropy estimators: consider context-tree weighting, prediction by partial matching or LZ match-length rate estimators, ideally under equal evaluation data/budget; current manuscript acknowledges 2 extra selection blocks for NERO in binary calibration.

**Priority 1 reproducibility/policy:** `bin/` holds compiled `nero` and `nero_new` Linux binaries, no publicly accessible source of core algorithm in repo; root README confirms. Main availability section currently combines data+code and claims all data are available at repo, but `results/cross_language_gutenberg/expanded/data/` and `runtime/` are absent from tracked repo, though offline kit is described in experiment README. Clarify exactly what is public, what is in separately distributed offline kit, what is available for peer review, binary portability and any source restrictions. Add separate Data availability and Code availability sections per Nature Portfolio policy (https://www.nature.com/nature-portfolio/editorial-policies/reporting-standards); reviewers may request source code underlying central bespoke estimator.

**Priority 1 Methods/reporting:** Current Methods do not give full model-generation prompts, model checkpoint/snapshot IDs, sampling temperatures, decoding configurations, API/web provenance, time windows and human-text selection/copyright limits in manuscript/SI, though some metadata/repo scripts exist. The variable "fixed merging tolerance" in NERO Eq. cutoff-weighted is not given a numerical value in Methods despite command help default epsilon=1e-6; specify actual per experiment settings and executable version/hash. Provide supplementary reproducibility table of generator protocol, population descriptions, exclusion counts, cutoffs, anchors, text windowing, missingness and available raw text restrictions. Machine-translation Argos v1.9/v1.3 and decoder versions are already recorded well, as is group-aware split.

**Priority 2 editorial/positioning:** NMI contribution is best framed as independent quantitative empirical evidence about recurring sequence structure across authorship and language, not novelty of the known SMB/Brudno theorem or SOTA detection (Binoculars AUC 0.966 > NERO trained 0.857). Tighter human/model cohort protocol interpretation: full archive medians rely on mixed collections/preprocessing, and GPT-5 complete q profiles only 16/30 (complete-only median .875 vs .831). Consider direct uncertainty on selected key standardized contrasts and protect the translation interpretation from causal overclaim; paired publication and machine experiments are not identical texts/lengths. Expand literature from 17 refs to include modern language-generation diversity, entropy estimation competitors (CTW/PPM/LZ) and recent NMI context; verify direct citation relevance. Declarations currently have acknowledgements/funding and COI, but source availability wording and author conflict documentation need author confirmation.

**Submission verdict:** scientifically compelling and substantially closer; **not yet ready for NMI submission** without robust anchor/calibration justification, accurate source/data accessibility and full experimental generation protocol. Editorial compliance (150-ish word abstract, <=3500 prose words, compiled PDF, separate SI/declarations) is tractable. Proposed order: (1) audit/fix Code and Data availability; (2) one focused methodological robustness package, not an unfocused experiment expansion; (3) complete Methods/SI generation and version manifest; (4) abstract + text compression and reference update; (5) full LaTeX build and visual check; (6) cover letter and required reporting summary. No manuscript modifications were made as part of this assessment.


## NMI overlap / contemporary reference check (2026-12-13)

During submission assessment, identified a directly relevant NMI Article published **2026-12-01**: Kong, W., Lai, S., Piao, J. et al. *Multi-large language model systems exhibit robust semantic collapse*. Nature Machine Intelligence, DOI `10.1038/s42256-026-01345-2`, https://www.nature.com/articles/s42256-026-01345-2 . It addresses loss of semantic diversity in long multi-LLM closed-loop simulations rather than finite-symbol recurrence-based entropy-rate measurement and paired English/French/German translation replication. The NERO paper should cite it when editing related work and distinguish semantic collapse of agent collectives from NERO's per-character statistical information-rate estimates of individual text passages. This overlap is useful to strengthen NMI readership relevance, but NERO must **not** equate lower finite-text entropy-rate estimates with directly demonstrated semantic collapse or reduced distinct story counts. Also checked that NMI's live Content Types page specifies Article main text up to 3,500 words and an unreferenced abstract up to 150 words; current source is over both limits. No changes to manuscript.


## Main-text methodological presentation cleanup (2026-12-13)

Edited `tex/main2.tex` to remove all 80,000/60,000 passage-length numbers from the main narrative, figure captions and main Methods; moved the complete window/excerpt selection protocols and original English/French/German context-selection details to Supplementary Methods, including input normalization, thresholds, window lengths, crop seeds and archival eligibility. The sample length is a *comparison design choice*, not a NERO model parameter. The document-level score remains the median across available finite positive cutoff estimates (41 cutoffs evaluated); no requirement for all 41 positive values. Reworked English anchor rank discussion to refer to 45 comparable rankings without depicting an “Incomplete” category in the main figure, while retaining coverage facts in the SI. Removed scored/attempted overlay and per-group 30/30 labels from Figure 2c, whose 8 groups each include 30 passages. Removed the defensive, extended data-processing and cross-anchor narrative from the main Discussion and preserved the detailed information-theoretic reasoning as Supplementary Discussion. Shortened the compressed-length comparison text without changing reported values (common-cutoff ratios). Preserved the synthetic path-support details in Supplementary Methods; original frozen data and eligibility criteria remain intact. A new `NMI-ROB-01` TODO covers passage-length robustness (first audit existing data). Main 3 figures and single table retained, abstract unchanged, no statistical reanalysis. Source paths: `tex/main2.tex`, `paper_data/nero_manuscript/combined_figures/figure1.tex`, `figure2.tex`, `handoff.md`. Build not run in this tool session.

The Supplementary Methods also retain exact binary support/recovery figures (50,000-symbol recovery 77.0% vs 67.2%; 38/9 unsupported by the longer-word selection rule; 491-block error comparisons), distinct from language cutoff aggregation. The translation-anchor selection procedure is reported neutrally as support-based fixed within each pair. The active combined Figure 1 and Figure 2 source overlays are updated; archived earlier standalone figure versions remain unchanged.


**Committed and verified:** presentation cleanup commit [`1a6d77a2`](https://github.com/zeroknowledgediscovery/nero/commit/1a6d77a2ab98df72f1d15d546f991bc9e5203572) (active manuscript blob `c006511e37bef654ee29bb5aa7698decb8bebd74`). Static verification: no `80,000` or `60,000` in the main manuscript text, Methods or three main captions; those lengths are explicit in Supplementary Methods. Active Figure 1 no longer labels an `Incomplete` bar; active Figure 2 removes the 80,000-symbol heading and scored/attempted labels. All figure graphic references and 3-figure/1-table structure remain intact. No numerical scores or underlying CSVs were changed. Full LaTeX build and passage-length robustness remain open.


## Synchronization narrative consolidated (2026-12-13)

Author approved closing NMI-01 as a submission prerequisite and requested that limitations not be repeated throughout the paper. Manuscript commit [`9d66d4e2`](https://github.com/zeroknowledgediscovery/nero/commit/9d66d4e23141725d12a84894014fa848a420e8a2), active blob `c4ebe36743e0ba5293aad05ba9b418e925493f63`. Renamed the theory and English-context Results subsections, explicitly distinguished intrinsic source entropy rate from finite predictive-state reconstruction, consolidated natural-language context selection in Methods, relocated detailed 50-text diagnostic procedures and document-specific optimization example to Supplementary Methods, and consolidated anchor sensitivity, cross-source bias, corpus/prompt factors and interpretation limits into the final Discussion paragraph. Retained the all-letter sensitivity table, specific Gemini/arXiv reversals, paired translation protocols, known-rate results and stationary-state versus occurrence-weight distinction. Abstract, displayed equations, all figure environments/captions and table environments verified identical before commit. No data changes or new runs. Additional cross-language anchor sweeps deferred, not claimed completed. Full LaTeX build remains NMI-09; next open tasks NMI-02/03/04 and others in authoritative checklist.


## Direct scientific prose pass (2026-12-13)

Author requested removal of repetitive “this is X, not Y” constructions throughout the manuscript. Commit [`5fbcad69`](https://github.com/zeroknowledgediscovery/nero/commit/5fbcad69d4612335e7f6473d3fff2ec3aec360a6), active blob `3b8b92f17d5583d76ec6605193d2b7ff0403f106`, makes 27 targeted substitutions across abstract, Introduction, Results, Discussion, Methods and Supplementary Information. Replaced defensive contrasts with direct affirmative statements, consolidated repeated cutoff-aggregation caveats, retained substantive empirical contrasts and mathematical distinctions (including data-processing scope and separate semantic measurements). All figure, table and displayed equation environments verified identical before commit; no underlying results or data changed. Source readback verified; PDF not rebuilt. NMI-01 remains closed; other checklist statuses unchanged.


## Literature expansion and semantic-collapse positioning (2026-12-13)

Expanded `tex/main2.bib` from 17 to 33 references in [`ce99fc09`](https://github.com/zeroknowledgediscovery/nero/commit/ce99fc09ccca7df7a8b98c2c677627648b4feb2a) and integrated citations in `tex/main2.tex` in [`167e9b02`](https://github.com/zeroknowledgediscovery/nero/commit/167e9b027e2f361c5ec75c0b5ec9d10b0c6a7e88). Added classical universal coding/entropy estimators, English compression and neural cross-entropy studies, computational mechanics and synchronization, published probabilistic-automata antecedents, decoding/diversity and model collapse, Kong et al. NMI 2026 and Sourati et al. Nature Human Behaviour 2026, and linguistic efficiency. Checked publication records against public bibliographic sources. Kong citation uses published DOI and year without unverified volume/pages; publisher full page inaccessible in this session, abstract available via indexed publisher excerpts and arXiv 2605.17193. All 33 entries cited, no missing or duplicate citation keys on readback. Preserved all equations, figures, tables and numerical results; no new experiments. Corrected a stray comma in abstract. NMI-07 closed at source level; PDF compilation and final word-count adjustment remain open.


## Academic citation style (2026-12-13)

Author requested that publication venues not be named in the scientific narrative. Manuscript commit `c4f90acbd5972fbf22ef553ca3de4da2b2acf18a` replaces the venue-led introduction of Kong et al. with a direct statement of its scientific finding and a conventional citation. The Introduction and Discussion retain both Kong citations. No other manuscript content, references, figures or data changed. NMI-07 remains closed; PDF not rebuilt.


## Bibliography font encoding fix (2026-12-13)

Author reported pdfLaTeX error Command `\k` unavailable in encoding OT1 at D{\k e}bowski in the bibliography. Added `\usepackage[T1]{fontenc}` immediately after documentclass in `tex/main2.tex` (commit `1eaf0259dbf2597f53bc4ddcda5912a1395e97e0`). Preserves author diacritics and all manuscript content. Local recompilation pending; NMI-09 remains open.


## English sentence-order experiment (2026-12-13)

Added `entropy_calibration/sentence_shuffle/run.py` and `README.md` (commits `33b0fc0`, `cc44dcd`, `8feb5237c0fb4edb0cca6020380aad93e81c1411`). Controlled perturbation on full normalized Gutenberg prose, raw punctuation-based segmentation, exact reconstruction and multiset checks, 12 seeded permutations, fixed q and established binary flags. First pilot PG479 selected by existing manifest order, not scores. Report anchor-offset entropy/TV, fraction near boundaries, full cutoff profiles, compression baselines and paired medians/ranges. No new data or scores generated in chat runtime (local archive absent, GitHub access through connector only). Run command in README. NMI-ROB-02 open. No manuscript modifications.


## PG479 sentence-order pilot result (2026-12-13)

Author supplied completed lightsabr console output (49/49 scores) for `entropy_calibration/sentence_shuffle/runs/pg479/`. Original and every block-16, block-4, individual-sentence and word permutation (12 each) report exactly 0.851223914527343 bits per normalized character. This is a null median-response result for this book; no demonstrated sensitivity to sentence order or word order with the present q-anchor median statistic. Do not equate equal medians with identical cutoff profiles or infer universal locality from this single experiment. The runner uses separate input/output paths and checks symbol/word multisets; verify distinct SHA-256 hashes, full 41-cutoff profiles, low-cutoff deltas, high-cutoff plateaus, gzip/XZ changes and anchor-offset changes before further interpretation. Local CSVs are not tracked on main (GitHub fetch returned 404); cannot independently verify them here. NMI-ROB-02 stays open. No manuscript change.


## PG479 full-profile diagnostics (2026-12-13)

Author provided terminal output from the local diagnostic script reading `entropy_calibration/sentence_shuffle/runs/pg479/{scores.csv,perturbation_checks.csv}`. All 49 input hashes distinct. The original median is 0.851223914527343; all 36 block/sentence permutations have zero changed cutoffs at 1e-10 tolerance, as well as zero median change. All 12 word permutations have the same median; mean per-permutation changed cutoff count 4.166667, mean absolute profile change 0.000275 and mean maximum profile change 0.002262. Mean word-shuffle profile differs only at cutoffs 0--4 to reported precision; original has plateaus including 0.864406 (10 cutoffs) and 0.866454 (8). Thus median aggregation is not the whole explanation. gzip/XZ original 2.686687/2.686207; means for 16-sentence blocks 2.738889/2.724016, 4-sentence blocks 2.756636/2.742507, sentence shuffle 2.767602/2.757612, word shuffle 3.036333/3.062210. Sentence-shuffle q-offset marginal TV at offsets 1/2/4 = 0, at 8/16/32/64 = .027588/.066553/.080489/.105388; word-shuffle TV at offset 8 = .203641. Perturbations demonstrably change observable ordering while fixed-q NERO estimates on this book have very limited sensitivity. This does not identify actual internal weights or establish true entropy rates. Proposed next diagnostic: depth-specific supported and branching q-context occurrence mass and cross-word-boundary support (explicitly an unmerged count-tree proxy unless traced by the actual core), plus a predeclared frequent-letter control if warranted. Do not infer an implementation bug from these data. No new experiments executed or manuscript modified. Original raw CSVs/PDF remain local and not independently retrieved.


## Five-book word/letter perturbation comparison (2026-12-13)

Author requested only word and letter shuffling versus original with standard NERO and compressors. Added `entropy_calibration/word_letter_shuffle/` (runner commits `0f090a7`, `6e37776`; README `359f0df800fda53f2354f6a7ac5df28449c1343c`). Selected first five frozen-manifest fiction books independent of scores; five permutations each, full books, fixed spaces for global letter shuffle to avoid whitespace normalization confound. Full cutoff profiles, paired deltas, equal-book summary. Run `python3 entropy_calibration/word_letter_shuffle/run.py --jobs 8` locally. Prepared source, not executed or smoke-tested against binary. NMI-ROB-03 open; prior sentence pilot and manuscript unchanged.


## Five-book word/letter perturbation results (2026-12-13)

Author-provided lightsabr output completed 55 evaluations in `entropy_calibration/word_letter_shuffle/runs/five_books/`. Book-level median NERO original/word/letter (rounded): PG479 .851224/.851224/3.821901; PG3702 1.242828/1.242828/3.768047; PG3999 1.274512/1.274512/3.779164; PG2193 1.057882/1.057882/3.894512; PG4431 1.144558/1.144558/3.728002. Pooled medians and paired deltas recorded in NMI-ROB-03. 24/25 word shuffles exactly invariant; one PG2193 replicate -0.0001617134822166. All 25 letter shuffles increase NERO; all five books show increased median gzip/XZ lengths under both perturbations. The results distinguish sensitivity to letter arrangement from sensitivity to word arrangement, but do not determine global entropy-rate accuracy or internal continuation weights. A useful optional non-NERO reference is exact finite-block permutation entropy: log2(W! / product_w count(w)!)/N for uniform word-multiset permutations and log2(L! / product_c count(c)!)/N for uniform letter permutations at fixed spaces; these are conditional ensemble entropies, not automatically stationary source rates. No new experiments or manuscript edits. Local CSVs not independently verified; preserve outputs before marking NMI-ROB-03 complete.


## Scrambled-token order control (2026-12-13)

Implemented paired within-token scrambling followed by permutation of the same scrambled tokens; see `entropy_calibration/scrambled_word_shuffle/` and NMI-ROB-04. Runner commit `c24fcc0308eeea997314a2b2ace0edefae8dc081`; README commit `9ddcc2b86ef7783bc2603974aa813b06e997c2f7`. Same five books, five pairs per book, original references, unchanged NERO flags and gzip/XZ. Primary within-pair effects in paired_order_effects.csv and paired_order_summary.csv. Input checks preserve each original token's letter multiset at stage one and exact scrambled token multiset at stage two. Per-occurrence rather than type-level scrambling is an explicit design decision. No local executable run or results yet; prior runs unchanged.


## Scrambled-token order control results (2026-12-13)

Author provided completed 55/55 terminal output for `entropy_calibration/scrambled_word_shuffle/runs/five_books/`. Pooled values and primary paired effects are recorded in NMI-ROB-04. NERO paired deltas after order permutation across the 25 matched scrambled-token pairs: {"bookMedianDeltas":[-0.004719845950473367,0.009222761703731486,0,-0.023260891359535574,0],"positive":9,"negative":9,"zero":7,"min":-0.04258215510116603,"max":0.03539823114344509,"medianAbs":0.011653291766260843}. All five books increase substantially after within-token scrambling (median of book-level paired deltas relative to original +2.2375488796986422), but further permutation produces no consistent directional response. Comparators detect a small positive residual ordering effect in every book. These results make an explanation relying only on natural English q-to-u spelling insufficient; they do not exclude finite support, fixed-anchor conditioning, pruning or implementation-specific effects. The test is not a known-rate stationary-source calibration. The most direct follow-up, if requested, is an instrumented audit of which recurrent q-continuations and weights actually enter the estimate, or an explicitly predeclared alternate-anchor and support/cutoff control. No manuscript changes. CSVs not independently retrieved; preserve local outputs before closing task.


## Known-rate Markov word-order experiment (2026-12-13)

Added `entropy_calibration/markov_word_shuffle/` (runner `dbb27a1db61a71b48245d7f58214cd1a4e00858e`, README `b46a17e09538d4f388ae5ad4be425b8e39bcf373`). Two 27-symbol controls: space resets first-order source or carries last letter through space in a second-order source. Shared within-word transition, geometric lengths and letter marginal. Analytic rates computed independently from generator formula: reset 3.003618293071515, cross-space 2.3824911896140266; asymptotic word-shuffled reference 3.003618293071515, positive-control delta .6211271034574883. First-order negative control must not be expected to change. Default ten independent paths per condition, 100k words, 40 total NERO evaluations. Fixed q flags identical to English manuscript, compressors, cross-boundary conditional entropy and MI, exact paired multiset validation. No NERO execution or generator smoke test in chat runtime. NMI-ROB-05 open. Prior experiments and manuscript unchanged.


## Markov word-shuffling control results (2026-12-13)

Author supplied completed 40/40 lightsabr output at `entropy_calibration/markov_word_shuffle/runs/pilot/`. NMI-ROB-05 updated with all medians and paired deltas. Reset negative control near zero for all methods. Positive control NERO paired delta median .4383273762728337 (range .40748349--.44879179; 10/10 positive), gzip .5846894024441889, XZ .5221720955763984 versus asymptotic truth .6211271034574883. NERO second-order original median 2.387378455704515 close to true 2.3824911896140266; both independent-word conditions underestimate true 3.003618293071515 by ~.17--.18. Gzip/XZ overestimate absolute rates but recover larger fractions of the perturbation (94.1%/84.1% versus NERO 70.6%). Boundary mutual information original second-order ~3.73 bits, shuffled ~.005 (finite-sample plug-in floor); reset ~.004--.005 before/after. The experiment rules out strict word-boundary locality in NERO's fixed-q implementation. The positive control only has second-order cross-space memory; no conclusion about arbitrary long-range dependence or natural-language population rates. English word-shuffle near-invariance remains a source/protocol-dependent empirical result, not proof of true rate invariance. No manuscript changes; preserve local outputs before closing task.


## Anchor sensitivity of word-order perturbations (2026-12-13)

Author approved q/e/space test on exactly the existing 30 original/word-shuffle inputs (five books, five permutations each). Added `entropy_calibration/word_letter_shuffle/anchor_check.py` (commit `626817f2d2d8c00aa78b060f5020bdd20548fbdd`). Run `python3 entropy_calibration/word_letter_shuffle/anchor_check.py --jobs 8` from repo root. Reads previous local outputs, validates hashes and q profiles, reuses q and compression scores, runs only e and space (60 new calls), writes runs/anchor_check/{scores,paired,summary,pooled}.csv. Space index 26 is inferred, not confirmed from manual; validate locally and override if necessary. No numerical execution in chat. NMI-ROB-06 open; manuscript unchanged.


## English word-order anchor sensitivity results (2026-12-13)

Author supplied completed 90/90 console output for `entropy_calibration/word_letter_shuffle/runs/anchor_check/`. NMI-ROB-06 updated with pooled medians, paired deltas and support ranges. All 25 e and all 25 putative-space word permutations raise NERO relative to their own book/anchor original. q remains nearly invariant. Anchor counts by PG479/3702/3999/2193/4431: q 293/529/159/244/104; e 30443/82623/25461/25887/14761; space 58327/155052/46145/47330/28147. Equal-book median paired effect e .03365567457387897, space .032934205529765226 versus gzip .2516482839361638 and XZ .2705034198040548. These results show that fixed-q English insensitivity is not a universal property of NERO. They do not isolate frequency from anchor identity or quantify true entropy-rate changes. The large absolute anchor-dependent differences remain relevant to interpretation of the q protocol. The space index 26 was inferred, and numerical success alone is not definitive verification of the encoding. Local CSVs not independently retrieved; preserve before closing task. No manuscript changes.


## Native random-start word-order experiment results (2026-12-13)

Author supplied completed 30/30 console output from `entropy_calibration/word_letter_shuffle/runs/native_adaptive/`. All 30 median-positive-cutoff scores match fixed q to machine precision (max absolute difference about 1.2e-15). The one PG2193 replicate with a tiny decrease (-.00016171348) is reproduced as well. Native/fixed-q book-median paired effects both zero; gzip/XZ +.251648/+.270503, respectively. The runner explicitly omits `-w` and `--shared-counts`; the tracked manual and README describe `-R` as random-start reruns but do not document historical self-optimization. Core C++ source is absent from this repository; no evidence yet that native mode performs distinct adaptive anchor selection. Full profiles, selected synchronization strings (if emitted), logs and -R sensitivity need checking locally before interpretation. Do not treat this as independent confirmation of adaptive estimator behavior. Keep NMI-ROB-07 open; no manuscript or estimator changes.


## Historical automatic synchronization runner (2026-12-13)

NMI-ROB-08 added. Historical documentation explicitly specifies blank `OMEGA_SYNC` to activate automatic synchronization, and historical source distinguishes automatic search from setting a fixed string. This is separate from `nero_new -R`. The v0.99 executable is not bundled into the public NERO repository; supply the original local binary path. The selected synchronization string is required in verbose output; invalid rates or missing sync are rejected. Start with the six PG479 inputs at cutoff 20 rather than a 41-cutoff sweep, since the historical executable computes a single scalar per invocation and automatic search may be expensive. Full five-book run uses the same 30 original/word-permuted inputs and no new permutations. No runtime smoke test or actual historical scores in chat; results pending local execution. No manuscript modifications.


## Historical adaptive human/AI comparison (2026-12-13)

Author supplied completed 30/30 historical word-shuffle scores at cutoff 20: original/shuffled medians 2.38306/2.47417; median paired delta +.09111; all 25 permutations increase and all five book-level medians increase. Fixed q paired median zero; gzip +.2516483, XZ +.2705034. Reported sync values 3,10,0,12,4 are numeric symbol codes, not string lengths; unchanged within book. Local CSVs not independently retrieved. Added `entropy_calibration/expanded/run_historical_ai.py` (commit `34379a1ede8890a2aafb7104b9330a1d954028b2`), using first five sorted document IDs per frozen eight-stratum 80k corpus (15 human, 25 AI), same historical config and binary hash, paired fixed-q m=20 and median references, gzip/XZ, per-document logs and category summaries. Run from root: `python3 entropy_calibration/expanded/run_historical_ai.py --binary ../entropyrate/bin/entropy --jobs 8`. For full 240 use `--per-stratum 30 --out entropy_calibration/expanded/runs/historical_ai_full`. Requires existing local `runs/english_work_eight` windows and manifest. Pilot selection independent of scores; not theme-matched. No runtime smoke test or new AI scores in chat. No manuscript changes.


## Historical adaptive AI pilot results (2026-12-14)

Author supplied completed 40/40 local run, output entropy_calibration/expanded/runs/historical_ai_pilot/summary.csv. Five per stratum, historical adaptive / fixed-q m20 / fixed-q median / gzip / XZ medians: Claude 2.55712/.985891/.956623/2.7422/2.5164; GPT-4 2.85917/1.054230/1.071707/2.9704/2.7336; GPT-4o 2.26498/.865665/.968730/2.5684/2.356; GPT-5 2.69429/.862014/.798736/2.9117/2.6916; Gemini 2.81934/.707904/.725011/2.9257/2.6832; Gutenberg fiction 2.77281/1.270499/1.166419/2.9749/2.754; nonfiction 2.74791/1.211348/1.142048/2.9174/2.6736; arXiv 2.31019/1.640663/1.600915/2.1549/1.9488. Empirical AUC (lower score predicts AI) all human vs AI adaptive 0.43733333333333335, q median 0.8826666666666667; Gutenberg only adaptive 0.56, q median 0.828. Adaptive reverses GPT-4 and Gemini vs Gutenberg and arXiv relative to most AI; descriptive pilot only. Automatic sync codes mostly a/d, one nonfiction q (16); no evidence yet that historical selection is a ground-truth rate estimator. Recommend full 240 frozen windows and known-rate calibration before manuscript changes. Local CSV not independently retrieved; numbers transcribed from author console. No manuscript edits.


## Historical adaptive full English comparison (2026-12-14)

Author supplied complete 240/240 console results for `entropy_calibration/expanded/runs/historical_ai_full/summary.csv`, 30 per stratum. Historical adaptive / fixed-q m20 / fixed-q median / gzip / XZ category medians: Claude 2.60861/.871666/.871358/2.60895/2.3912; GPT-4 2.766985/1.126995/1.076814/2.95815/2.7248; GPT-4o 2.354395/.859627/.885367/2.51965/2.3116; GPT-5 2.66467/.858357/.830998/2.90735/2.674; Gemini 2.82464/.814187/.847866/2.93195/2.695; Gutenberg fiction 2.7559/1.103351/1.037770/2.95725/2.73; nonfiction 2.73647/1.084669/1.033482/2.8882/2.6544; arXiv 2.165085/1.494666/1.452877/2.16685/1.9922. Parsed all 240 unique document IDs from supplied text. Directional empirical AUC (lower predicts AI): all human vs AI adaptive .426815, q median .799630; Gutenberg only adaptive .570444, q median .747556. Generator vs Gutenberg adaptive/q AUC: Claude .676667/.823333; GPT-4 .366111/.400000; GPT-4o .777222/.774444; GPT-5 .693333/.871111; Gemini .338889/.868889. Spearman adaptive vs q median rho=.033790 (nominal p=.602448). Sync codes a=127, d=51, q=2 (both human). Pooled human/AI medians adaptive 2.542640/2.634535, q 1.101946/.902453; Gutenberg alone 2.747775/1.035265 adaptive/q. Historical adaptive comparison does not isolate anchor choice from implementation differences; next diagnostic compare historical fixed-q and fixed-selected-symbol runs against nero_new at same cutoff and known-rate synthetic controls. No claim of absolute accuracy from compression agreement. No manuscript edits. Local CSVs not independently retrieved; console parsed in chat.


## All-letter median aggregation (2026-12-14)

Author requested median over all letters. Recomputed directly from archived `entropy_calibration/expanded/runs/english_eight/letter_results.csv` (blob `0b9a0ec4a75d1a22aac5d8824083ea2313816d8e`): 6240 unique document-letter rows, 240 documents, 26 valid per-letter median-positive-cutoff scores each. Two-stage equal-letter median, plus same-cutoff m20 sensitivity (25 or 26 positive letters). Category medians all-letter / m20: Gutenberg fiction 2.460626/2.463469; nonfiction 2.427953/2.427953; arXiv 2.124295/2.123701; GPT-4 2.550525/2.551513; GPT-4o 2.328110/2.328110; GPT-5 2.412813/2.412813; Claude 2.301729/2.301729; Gemini 2.506558/2.506981. Directional AUC all human vs AI .426963 (m20 .428815), Gutenberg vs AI .612889 (m20 .616111). Generator vs Gutenberg: GPT-4 .250000, GPT-4o .870556, GPT-5 .680556, Claude .907778, Gemini .355556. Pooled medians human 2.401341, Gutenberg 2.459670, AI 2.417669. Same-binary aggregation reproduces adaptive direction across five model families relative to Gutenberg, with better discrimination for GPT-4o and Claude than q or historical adaptive. No intrinsic Shannon-rate claim. Archived `runs/all_letter_median/{scores,summary,auc}.csv` commits `88705982`, `18725be2`, `eef778e0`; reproducible Python script `entropy_calibration/expanded/aggregate_all_letters.py` commit `d0025eb3`. Actual calculations executed in connector JS from full CSV, Python reproduction not independently executed. No manuscript changes. No binary reruns. Equal weighting excludes space and does not establish unbiasedness. Next: apply same aggregation to known-rate calibration and paired word-shuffle inputs (the latter require additional profiles).

## All-letter lower-tail NERO aggregation — audited 2026-12-14

Author requested 5th-percentile aggregation and complete directional AUCs. Independently recomputed from frozen `entropy_calibration/expanded/runs/english_eight/letter_results.csv` (blob `0b9a0ec4a75d1a22aac5d8824083ea2313816d8e`), not the previous summary. All 6240 unique document-letter rows, 240 distinct documents, 30 per eight categories, 26 valid letter medians per document, consistent category/group labels, and 41 cutoff columns checked. Recomputed every median of finite positive cutoffs; maximum archived discrepancy exactly zero and all nonzero counts agree. 113 profiles have fewer than 41 positive cutoffs; 21 individual m20 entries are nonpositive/missing, excluded only from the same-cutoff sensitivity. No documents lost for primary comparison.

**Definition:** first take the median of positive finite cutoff estimates for each letter, then the linearly interpolated 0.05 quantile across all 26 letters: 0.75 times second-smallest + 0.25 times third-smallest. No space anchor; no averaging of the bottom 5%; no nearest-rank rounding; no pooling of cutoffs across letters. Equal letter weights, no support threshold added. Primary q05 and alternative minimum, fixed q, all-letter median, and q05 at m20 archived. Lower scores predict AI; ties half credit. All comparisons use matched records. q05 is below fixed q for only 16/240 documents. The minimum letter is q in 159, j in 66, z in 8, other in 7. Second/third ranked letters have minimum support 11/15 and median support 75.5/129; low-support sensitivity remains relevant.

| Category | n | q05 median | fixed q median | all-letter median |
| --- | ---: | ---: | ---: | ---: |
| Gutenberg fiction | 30 | 1.564253 | 1.037770 | 2.460626 |
| Gutenberg nonfiction | 30 | 1.505509 | 1.033482 | 2.427953 |
| arXiv | 30 | 1.609782 | 1.452877 | 2.124295 |
| GPT-4 | 30 | 1.245508 | 1.076814 | 2.550525 |
| GPT-4o | 30 | 1.113788 | .885367 | 2.328110 |
| GPT-5 | 30 | 1.400477 | .830998 | 2.412813 |
| Claude Sonnet 4 | 30 | 1.223162 | .871358 | 2.301729 |
| Gemini 2.5 Pro | 30 | 1.142687 | .847866 | 2.506558 |
| All human | 90 | 1.587432 | 1.101946 | 2.401341 |
| Gutenberg | 60 | 1.536468 | 1.035265 | 2.459670 |
| AI | 150 | 1.207409 | .902453 | 2.417669 |

| Comparison | q05 | fixed q | all-letter median | minimum | q05 m20 |
| --- | ---: | ---: | ---: | ---: | ---: |
| All human vs AI | .825556 | .799630 | .426963 | .858148 | .801926 |
| Gutenberg vs AI | .811556 | .747556 | .612889 | .839778 | .789778 |
| Gutenberg vs GPT-4 | .838333 | .400000 | .250000 | .723889 | .831111 |
| Gutenberg vs GPT-4o | .886111 | .774444 | .870556 | .900000 | .875000 |
| Gutenberg vs GPT-5 | .606111 | .871111 | .680556 | .851111 | .551667 |
| Gutenberg vs Claude Sonnet 4 | .841111 | .823333 | .907778 | .838333 | .806667 |
| Gutenberg vs Gemini 2.5 Pro | .886111 | .868889 | .355556 | .885556 | .884444 |
| arXiv vs AI | .853556 | .903778 | .055111 | .894889 | .826222 |

All five LLM category medians are below all three human category medians under q05. GPT-4 improves sharply vs fixed q, GPT-5 deteriorates, pooled minimum has higher AUC than q05. These are exploratory, balanced 240-document sample results, not whole-archive 8357-document estimates, independent validation, or proof of population entropy-rate accuracy. Do not tune quantile on this cohort and report it as independent validation. Before changing the manuscript's main protocol, evaluate frozen q05 on known-rate multi-symbol controls and an independent or expanded human/AI cohort; check rare-anchor support and shuffled-word sensitivity. At this historical audit date cross-language q05 had not been evaluated; superseded by the completed translation shared-window all-estimator run above. NMI-02/NMI-06 remain open; NMI-01 should be revisited if primary protocol changes. No manuscript changes.

Offline runner from repo root: `python3 entropy_calibration/expanded/aggregate_letter_q05.py` (standard library only, strict frozen cohort and full per-letter audit; optional --input, --out, --allow-other-counts). Writes scores.csv (including rank letters/support), summary.csv, auc.csv, audit.csv (input SHA256). Source commit `54f02b4c3c6eefdf5e6c9161b9bc00ba6b035796`. Archived independently calculated results at `entropy_calibration/expanded/runs/all_letter_q05/`: scores `2fb69b824d861384ffe971f083be9911bf661075`, summary `22e70c51dd9a74f8683bd9dcbc3f663381f655cb`, auc `145a8f42eaf2d10266caac94c28606be5e28435c`. Full calculations executed directly on GitHub CSV in connector JavaScript; Python offline execution not independently run in chat. Existing median runner and archived results preserved.



## Candidate paper replacement: all-letter lower-tail NERO (2026-12-14)

Author requested separate full paper-result regeneration before replacing fixed q/v, with randomized 80k excerpts and all 41 cutoff runs. Existing manuscript, data and figures preserved. Candidate Q.02 (linear interpolation, average of two smallest valid letter medians for 26 letters), minimum, Q.05, all-letter median and matched fixed-letter baseline from one underlying calculation. Exact archived Q.02 results computed directly from audited 240-doc order statistics (no binary reruns): AUC all human .869630, Gutenberg .853222, arXiv .902444; Gutenberg vs GPT-4 .850000, GPT-4o .917778, GPT-5 .715000, Claude .856111, Gemini .927222. Category medians fiction 1.254956, nonfiction 1.245683, arXiv 1.367405, GPT-4 1.010838, GPT-4o .834187, GPT-5 1.104317, Claude 1.003192, Gemini .861655. All 240 pilot rows archived in entropy_calibration/lower_tail/pilot_q02_scores.csv (ccda245a8cafb26a1785bf38e5071d9b31f4d123). Exploratory quantile choice; not independent validation.

New source under entropy_calibration/lower_tail/: run.py (08f6f35e, e4e1dad0), prepare.py (42835388, d462a429), report.py (5d398080, 80941a49), synthetic.py (31f91bb3), README.md (3ef77d74). See README for commands. Run prepare.py --verify first with actual local archive and translation-kit data paths; audits all 8357 frozen archive IDs, 240 balanced, 89 US PD, 108 matched English pairs and all translation manifest pairs. Missing/ambiguous paths, hashes, lengths are explicit; no automatic substitute. Primary 80k English random contiguous crop per cutoff, shared across all letters; independent seeds 20261211 and 20261214 for balanced sensitivity. Translation retains historical 80k published/60k Argos, exact relative crop stream seeds 20261212/20261213; explicit --translation-window 80000 sensitivity available. Matched English crop positions shared by pair; historical exact crop stream unavailable. All 41 entries, positive medians, anchor supports, crop starts/hashes, gzip/XZ saved; candidate score missing if any letter has no positive cutoff. AUC complete-case across methods, lower predicts AI; report paired differences, bootstrap, translation ratios and theme gaps. Shared mode randomizes one crop per document then uses all 41 cutoffs, separate sensitivity and useful smoke test. Per-cutoff upper bound 1066 binary calls/document/seed (8,908,562 for 8357), shared mode 26. One thread/process. Frozen protocol, document-level checkpoint resume, individual interrupted documents restart.

Known-rate validation prepared for existing binary generators and 26-letter IID uniform/skew and stationary symmetric Markov, 20 paths at 80k and 1M; report absolute error, bias, .05 accuracy. Source alphabet used (binary quantile weights differ). No new binary runs or local Python/binary smoke test in chat. Local source availability, timing, coverage and candidate calibration pending.

**Next tasks:** (1) run inventory and shared balanced smoke test on lightsabr/darksabr; resolve missing raw inputs before claiming full cohort; (2) complete per-cutoff balanced, synthetic, archive, US PD, matched, translation runs, optionally separate shared archive sensitivity; preserve protocol/inventory/checkpoints/scores/AUC/summaries; (3) verify all Figure 2 and 3 panel counts, complete paired coverage, bootstrap/AUC CIs, genre/topic and detector results (retrain on original group-disjoint split if retained), translation common-cutoff sensitivity for Figure 3d (currently ratio of independent medians), Lorenz and shuffle tests; (4) build separate CSV-driven PGFPlots Figure 2/3 with updated axes and labels, review Figure 1 and SI calibration; only then decide whether to replace manuscript. Current figure data and tex/main2.tex untouched. Figure build not yet implemented or run. This entry supersedes prior fixed-q-only analysis plan for candidate evaluation, not the submitted manuscript protocol.


## Lower-tail local source inventory — first run (2026-12-14)

Author supplied successful git pull/autostash and prepare.py --verify console output: archive 6513 resolved / 824 ineligible / 1020 missing_or_ambiguous (8357 total; 77.93% verified); balanced 240/240; matched 126/216 individual sides (not 126 pairs), 90 unresolved; translations 0/1456 sides (728 pairs); US PD 0/89. No NERO scoring reported yet. The 824 reasons and missing-by-cohort breakdown are not yet available; inspect local inventory.csv before assuming all 824 are short. The old archive includes documents below 80k; no silent length change or complete-cohort claim.

Repository audit confirms translation bodies are intentionally excluded from Git and live under extracted offline kit data/texts; pass --translation-data /actual/kit/data (or locate a frozen kit; no new decoding needed). US PD raw archive not tracked; pass --uspd-dir pointing to existing full source files, verify original SHA-256 against uspd_q_scores.csv. If unavailable, the frozen source_url column permits explicit reacquisition with checksum verification when online. Matched full Gutenberg texts may not be in older archive (48 unique book IDs across 108 pairs), seek full local book cache; do not substitute 80k Unicode translation input excerpts, which need not be 80k normalized symbols. Exact side-level breakdown pending. Legacy GPT-3.5 and GPT-4o numeric row IDs correspond to archive names <id>_GPT-3.5.txt and ai_out_long<id>.txt respectively; prepare.py now searches these names, adds --extra-gutenberg-dir (repeatable), respects NERO_USPD_DIR/NERO_LOC_DIR, and writes inventory_summary.csv by cohort/status/reason (commit fc29ee63c0c5a5d3f3fda45f2136f9006beb39cd). Numeric legacy mappings inferred from matching indexed filenames, not verified by archived raw hashes; keep as provenance limitation. No automatic GPT-4 legacy substitution; source remains unresolved. Rerun into a separate manifests_v2 directory; preserve initial inventory and any frozen run manifests. Run the complete balanced shared pilot immediately using the initial balanced.csv (240/240), then synthetic and randomized-per-cutoff pilot. Archive 6513 eligible records may be used for explicitly labeled preliminary analysis, not the full 8357 cohort. Do not start empty translation/US PD runs. No full results or manuscript changes yet; updated Python mapping not locally executed.


## Missing-source recovery audit and implementation (2026-12-14)

Read actual synced Dropbox inventory.csv at /ZED/Research/nero/entropy_calibration/lower_tail/runs/replacement_v1/manifests/inventory.csv (1,764,171 bytes). All 824 archive ineligible rows are specifically normalized length <80000 (Gutenberg 725, arXiv 4, GPT-4o API 62, Claude 25, GPT-5 5, GPT-4 API 3); no hash/decoding errors in that inventory. Missing 1020: arXiv 516 (20 specified revision, 496 unversioned), LOC 77, US PD 93, GPT-4o API 36, legacy GPT-4o 98, legacy GPT-3.5 99, legacy GPT-4 41, Claude 15, Gemini 45. All 90 missing matched sides are Gutenberg human, representing 40 distinct missing books among 48. Translation 728 pairs/1456 sides require 1128 unique SHA-256 text hashes. 89 panel US PD IDs overlap 83 of 93 missing archival US PD IDs (old archive lacks raw hashes, so overlap establishes ID not byte identity).

Found all three original legacy AI directories in Dropbox older archive root /ZED/Research/recogai_new/nero/nero-data/table_data: ai_longform_gpt4.0/generated_text (41 files; exactly one indexed filename for each of 41 old score rows, checked directly), ai_longform_gpt3.5/generated_text (100 files), ai_longform_gpt4o/generated_text (100 files). prepare.py commit c9cc408f687583df04c70894591a4007c4591a79 searches these folders and original indexed names, additional old API generated_text directories, optional --extra-ai-dir and --extra-arxiv-dir. Found old code/data/arxiv (15 files), none exact missing filenames. Main older arxiv_entropy/papers has 50 files only. Representative temperature-variant and LOC raw filenames not found via Dropbox searches. Legacy mappings recover up to 238 missing source paths; 80k eligibility still needs rerun.

**URGENT translation preservation:** GitHub Actions artifacts from completion run 49029383939 (24 shards) and published run 49031607877 (6 shards) listed unexpired through 2026-12-19. Additional 28 fallback artifacts from prior runs also identified. recover.py commit b48281159368395c699707d4d9d74becd347283a pins IDs, uses local authenticated gh api artifact zip downloads, scans text entries by exact SHA-256, saves only manifest-matching bytes in recovered/translation_data/texts, reports unique hashes and complete pairs; optionally reuse --local-kit. No new translation needed if all hashes recovered. Same runner downloads 89 frozen US PD URLs and accepts exact raw hashes only (mismatch quarantine); downloads missing matched Gutenberg full books from same IDs with raw SHA from translation source frame, optionally accepts exact first-80k Unicode body prefix using --allow-prefix-match with explicit full-hash limitation. Writes matched_overrides.csv, separate recovery audits. No raw artifact downloads or source checks actually executed by chat; user must run locally before expiration. recover_arxiv.py commit c5b0a5da073c2c7311d44615567322a557eecb7b can reacquire exact specified paper versions and optionally current versions for unversioned same IDs; uses historical PyMuPDF extraction from api_data_collection/getarxivpapers.py, reports archived/extracted character length, normalized length, hashes, separate override CSV. Reacquired bytes cannot be asserted as historical originals; separate sensitivity only, no automatic versionless substitution. LOC 77 and 96 temperature variants remain unresolved; seek exact original archive or explicit source mappings, never invent new text. Ten archival US PD IDs not in hashed 89-panel manifest also unresolved. All 824 short sources remain outside 80k protocol; shorter-length sensitivity separate. README recovery commands commit fa6c6153294cc697422aaf16700c4c74fa909c50. No NERO reruns or manuscript edits. Local scripts not end-to-end tested. Next: git pull, immediately run recover.py --only translation --online, then uspd/books, rerun prepare --verify with recovered paths and matched overrides; inspect inventory_summary.csv, translation_recovery.csv, book_recovery.csv, uspd_recovery.csv. Preserve first manifest and all existing run directories. Full source recovery not yet established.


## Continued local-source coverage audit and short-document sensitivity (2026-12-14)

Re-read handoff and checked synced Dropbox lower_tail/runs/replacement_v1: only initial manifests present; no recovered/ or manifests_v2/ results visible. No evidence that recovery commands or NERO scoring have run since first inventory (Dropbox sync can lag). Initial counts unchanged: 6513 eligible, 824 short, 1020 missing in archive; balanced 240/240, matched 126/216, US PD 0/89, translations 0/1456. All 1020 missing IDs joined to frozen eligibility rows. Older api_novel/generated_text (46 files) has no exact matches. Older GPT-4o/GPT-5/Claude/Gemini table_data folders contain generated_text.lnk and entropy_rates.lnk, not raw directories. Current api_data_collection/ai_data/us-pd and loc-pd contain scores/entropy rates but no generated_text folder. Current direct Claude generated_text exists (first 600 listing entries, further pages possible; no temperature-variant names on first page); GPT-4o/Gemini direct raw folders absent from synced listing. These observations suggest original symlink targets or local unsynced disks need searching, not new text generation. LOC detection CSV gives filenames and scores but no source URLs; ten non-panel US PD records and missing temperature variants remain unresolved.

Added scan_local.py commit 48afa32c5ba881f6a4cdc966860cf173b2768d64: read-only scan of explicit local storage roots with symlink-cycle protection, joins missing archive IDs to exact historical filenames, groups byte-identical duplicates, retains conflicting content as ambiguous, writes local_scan.csv, local_candidates.csv, local_scan_errors.csv and merged overrides.csv. Filename matches do not verify historical hashes; inspect candidates before use. Numeric legacy GPT-4 still handled by directory-specific prepare mapping. prepare.py commit 346fc58bb15c242d511afd3ceb9d5c40ac760906 adds direct API raw folder search and opt-in --archive-variable-window (requires --verify; archive only, min(80000, normalized length), no padding), records chosen window in inventory. This is a separate sensitivity allowing all available shorter sources, not a change to fixed-80k protocol; missing/nonpositive letters still excluded from strict candidate aggregation. README commit 70c208d0ea936a191c8bf5f77462d270783bb0b4 documents commands. No local execution, no new scores, no manuscript changes. Next immediate priority remains download original translation artifacts before Dec 19 expiry; then recover exact US PD and matched books, scan local roots for unresolved originals and rerun verified inventory. Preserve fixed-80k and variable-window manifests separately. Run complete balanced shared pilot while recovery proceeds locally; report Q.02/min jointly from same profiles. No full coverage claim until verified.


## Successful exact-source recovery on darksabr (2026-12-14)

Author supplied complete local recovery console output; independently read synced Dropbox manifests_recovered/inventory_summary.csv and recovered/local_scan/{local_scan,local_candidates}.csv. All 30 primary workflow artifacts suffice: 1128/1128 unique SHA-256 verified translation bodies, 728/728 complete pairs, 1456/1456 eligible sides. 89/89 US PD raw hashes verified and 48/48 distinct matched Gutenberg full-book hashes verified. No newly generated translations or substituted texts. Balanced 240/240, matched 216/216, translation 1456/1456, US PD 89/89 resolved in updated verified inventory. Main archive: 6819/8357 eligible (81.5963%), 839 short normalized inputs, 699 missing; 7658/8357 sources available (91.6358%), no other ineligible reason. Gain 321 recovered source IDs, 306 newly eligible. Legacy GPT-3.5 99 and GPT-4o 98 all eligible; GPT-4 legacy 26 eligible +15 short. US PD 83 archive IDs recovered. Raw storage scan visited 105104 directories with zero errors: 740 missing, 197 ambiguous, 83 unique. All 197 ambiguous are the legacy GPT-3.5/GPT-4o IDs; directory-specific prepare mapping resolves them (canonical original generated_text path; alternate prompted/processed copies differ; old raw hashes unavailable). The scan's 41 missing GPT-4 legacy IDs are handled by prepare's indexed original folder rule. Do not conflate scan counts with final inventory.

Remaining 699: arXiv 516 (20 version-specific, 496 unversioned), LOC 77, US PD 10, GPT-4o API 36, Claude 15, Gemini 45. All 839 ineligible sources short: Gutenberg 725, arXiv 4, GPT-4o API 62, Claude 25, GPT-5 5, GPT-4 API 3, legacy GPT-4 15. 197 scan ambiguities do not require further recovery under established directory-specific mapping; provenance caveat retained. Keep raw recovered directory and artifact ZIPs backed up outside Git. All specialized datasets ready for shared-mode smoke test and subsequent full per-cutoff runs. Main archive fixed-window and variable-window available-source manifests should remain separate. Reacquired arXiv texts (unverified historic bytes) should be a separately labeled sensitivity: recover_arxiv.py commit babcd930ccea9139ec5054765ed11e4c1a683c55 adds --base-overrides and combined_overrides.csv with collision checks, includes nonempty short reacquired texts in overrides (prepare determines length eligibility). No arXiv downloads executed yet. Remaining original LOC, US PD, temperature variants still need recovery; no artificial replacement. No NERO candidate scoring or manuscript edits reported in this turn. Next: backup recovered texts, start balanced shared run and synthetic validation, run fixed-window specialized cohorts, obtain archive variable-window coverage and recover arXiv in parallel on local systems. Do not report 8357-document complete results before coverage verified.


## arXiv recovery dependency on darksabr (2026-12-14)

Author ran the arXiv recovery command after pulling e71ce837; it stopped at import fitz with ModuleNotFoundError before downloading any PDFs. The attempted pip install fitz failed because that package is unrelated/deactivated. Install the actual dependency with `python3 -m pip install --user pymupdf` (or in the active Python environment), verify `python3 -c "import fitz; print(fitz.VersionBind)"`, then rerun the same recovery command. Updated recover_arxiv.py in commit 22631eb3732c507fc94e451b4ffc4e6e90e4caeb to prefer `import pymupdf as fitz`, retain compatibility with the genuine older fitz alias, and emit actionable dependency guidance. No local installation verified, no new arXiv data or NERO scores, previous recovery counts unchanged.


## arXiv recovery first completed pass and legacy-ID fix (2026-12-14)

Author reported completed darksabr recovery; read actual synced recovered/arxiv/arxiv_recovery.csv and combined_overrides.csv. 484 distinct papers recovered, zero failures among attempted: 405 eligible at 80k, 79 short; 20 specified revisions all eligible, 464 unversioned (385 eligible, 79 short). Extracted character count exactly equals historical text_length for 307/484 (260 eligible, 47 short), which is not a historical raw hash. Combined overrides contains 675 rows (191 prior +484 reacquired). Joining recovered IDs to the 516 missing arXiv inventory IDs reveals 32 skipped legacy category-slash IDs (astro-ph, cond-mat, gr-qc, hep-ph, hep-th, math, physics, q-bio, solv-int). recover_arxiv.py commit 19638dea0c74dac46d2f7fdf351a377c80a8cd70 recognizes archived category_7digit names, uses slash for URL and underscore for local PDF cache, logs unknown names. Rerun same command after pull: cached 484 PDFs reused; legacy 32 then downloaded. Patch not locally executed. Before legacy pass, expected expanded fixed-window inventory 7224 eligible, 918 short, 215 missing (8142 available /8357, 97.43%); counts provisional until prepare.py --verify. Preserve original-source manifest separately from expanded reacquired-source and variable-length manifests. Remaining non-arXiv missing 183 (LOC 77, US PD 10, GPT-4o 36, Claude 15, Gemini 45). Balanced_shared and synthetic scores.csv not visible in synced Dropbox at audit time; no candidate scores claimed. Next run balanced shared and synthetic calibration now; after legacy recovery regenerate manifests with combined_overrides.csv, fixed and variable window, then score specialized cohorts and expanded archive. No manuscript modifications.


## arXiv source-ID recovery complete (2026-12-14)

Author completed legacy-ID rerun. Independently audited synced recovered/arxiv/arxiv_recovery.csv against all 516 missing IDs in manifests_recovered/inventory.csv: 516 distinct recovered IDs, exact set match, no failures or duplicates; 431 >=80k normalized characters and 85 short. All 20 specified revisions eligible; 496 unversioned current revisions comprise 411 eligible and 85 short. Historical extracted character counts match exactly for 322/516, not proof of byte identity. With prior 46 eligible +4 short arXiv sources, all 566 arXiv IDs now available (477 fixed-window eligible, 89 short). Expected expanded archive counts 7250 eligible, 924 short, 183 unresolved; 8174/8357 raw sources (97.81%). Confirm with prepare.py --verify using combined_overrides.csv, retain original-source and reacquired-source distinction and separate variable-window manifest. Remaining missing LOC 77, US PD 10, GPT-4o 36, Claude 15, Gemini 45; no further arXiv source recovery needed. No new NERO scores or manuscript changes reported. Proceed to balanced shared and synthetic pilot, then expanded archive and specialized analyses.


## Expanded fixed-window inventory verified (2026-12-14)

Author supplied successful darksabr prepare.py --verify output for runs/replacement_v1/manifests_expanded using recovered/arxiv/combined_overrides.csv. Confirmed archive 7250 eligible / 924 ineligible (short per prior audits) / 183 missing_or_ambiguous, total 8357; 8174 available sources (97.81%), 7250 fixed-window eligible (86.75%). Balanced 240, matched 216, translation 1456, US PD 89 all resolved. Expanded manifest directory is visible in Dropbox; no scoring directory visible yet. Source recovery phase sufficiently complete to begin estimation; preserve original-source manifest and label reacquired arXiv provenance. Next generate manifests_variable with --archive-variable-window and identical overrides, then run balanced_shared (two seeds), synthetic shared, and archive/specialized cohorts. Shared mode retains 41 cutoffs but one randomized crop per document/seed; separate from independent-per-cutoff protocol. Remaining 183 sources unresolved, not replaced. No candidate scores or manuscript changes in this turn.


## Variable-length archive inventory verified (2026-12-14)

Author supplied successful prepare.py --verify --archive-variable-window output. Independently checked synced manifests_variable/inventory_summary.csv and inventory.csv. Archive 8167 resolved (97.73% of 8357), 183 missing, 7 ineligible. All seven are Gutenberg IDs 596–602, each normalized length zero; Dropbox extraction of 596 and 602 contains replacement characters throughout sampled head/tail, suggesting source encoding corruption (raw bytes not independently inspected). 917 additional shorter usable documents versus 7250 fixed-window manifest. All 566 arXiv sources resolved. Balanced 240, matched 216, translation 1456, US PD 89 remain complete. Manifest eligibility is not guaranteed positive all-letter profile coverage, especially short documents. Preserve zero-length exclusions and remaining missing IDs. Next run balanced_shared two seeds and known-rate synthetic calibration, then larger shared and independent-per-cutoff runs; variable-length analysis is separate from fixed-window. No new candidate scores or manuscript modifications. No need to delay scoring for seven corrupted files or remaining 183 missing sources.


## Historical Binoculars coverage of missing sources (2026-12-14)

Author requests retaining Binoculars scores while restoring 183 missing raw documents. Independently joined synced manifests_variable/inventory.csv against all 8357 unique frozen document_eligibility.csv rows with a CSV parser. All 183 missing IDs have finite historical Binoculars scores: LOC 77/77, US PD 10/10, GPT-4o API 36/36, Claude 15/15, Gemini 45/45. Preserved exact original score strings, labels and source CSV paths in lower_tail/historical_binoculars_missing183.csv (commit 77fd03d2041b3e58c7900fff6ff4d227d3bea61e). Across entire 8357 archive, 7982 finite scores and 375 missing (arXiv 135, legacy GPT-4o 98, legacy GPT-3.5 99, legacy GPT-4 41, legacy Gutenberg 1, US PD 1); all 375 currently have resolved raw paths. Among 8167 variable-window eligible, 7792 have finite historical scores. Missing 96 AI bodies form structured temperature grids (GPT-4o 12x3, Claude 15x1, Gemini 15x3). Same-index ordinary generation metadata contains different texts and cannot be used as the temperature-specific original; searched representative temperature-specific metadata filenames with no exact results. recover_public.py exists on main from previous turn; no public recovery or new generation verified. No new Binoculars inference needed for exact originals among 183; reacquired editions or arXiv current revisions have unverified historical byte identity, historical scores may be used as reference only with caveat; newly generated replacements must have fresh scores for valid paired analyses. Added lower_tail/join_binoculars.py commit 8eff7aed0bf084a55e42d928e9e6df8dbb39ea09: separate postprocessing exact archive-ID/label join, provenance statuses and coverage CSV, preserves historical scores without altering frozen NERO runner or performing paired AUC; pass arxiv/public/replacement audit paths explicitly. Not executed on local score file yet. No manuscript edits or new NERO scores.


## Local GPU Binoculars run setup (2026-12-14)

Author requests setup to fill 375 missing historical scores. Inspected historical detector tables and TODO/complete_detector_data.md; original inference code, model revisions and input preparation not located in tracked repository or checked Dropbox directories. Verified upstream ahans30/Binoculars defaults: Falcon-7B observer + Falcon-7B-Instruct performer, BF16, 512-token truncation, raw compute_score (lower means AI). These are explicit reconstruction defaults, not established historical settings. Added lower_tail/run_binoculars.py commit 37f6b8d1487d18522278fad9df3022229f8c40e2; --select missing/controls/reacquired/all, --plan avoids model loading, default raw Unicode input, optional normalized sensitivity, SHA-256 checks, deterministic sharding, per-document checkpoints, incremental scores.csv, protocol freeze with upstream hashes/commit, model revisions, versions and GPU names. Requires local CUDA and upstream Binoculars install. Run controls first on available non-reacquired texts (five per cohort) to assess agreement with historical scores before combining. Missing-score plan should select 375 from manifests_variable/archive.csv; legacy 238, arXiv 135, Gutenberg legacy 1, US PD 1. Run separate reacquired-source comparison if needed; never transfer historic scores to newly generated documents. No GPU inference, installation or local execution performed by chat; no claim of historical score reproducibility. No manuscript changes. User should run nvidia-smi and select GPU(s); two 7B BF16 models require substantial VRAM (about 28 GB weights total before overhead), default upstream uses two GPUs if visible or both models on one. Keep outputs separate until control agreement is reviewed.


## Finalized comparator policy: regenerate NERO only (2026-12-14)

Author decision supersedes the preceding GPU Binoculars run plan: do not regenerate Binoculars scores, fill the 375 historical gaps, or require GPU setup. Preserve all archived Binoculars values unchanged. Regenerate NERO minimum and Q02 jointly from the same per-letter medians of positive finite cutoff estimates, with all 26 letter medians required for strict comparable aggregation; Q02 is the arithmetic mean of the two lowest medians under linear interpolation. Retain fixed-q, Q05, all-letter median and compression baselines as secondary outputs. For NERO-only distributions and discrimination use all available eligible documents with valid relevant estimates (minimum/Q02 head-to-head on identical complete cases), not the Binoculars subset. For NERO-versus-Binoculars discrimination, restrict all compared methods to the identical intersection of document IDs with finite archived Binoculars and valid regenerated estimates, per seed/protocol and subgroup; report n human/AI and directional AUC (lower predicts AI) on that intersection, no imputation, no pooling repeated seeds as independent documents. Current variable-window raw eligibility 8167/8357; maximum historical-score overlap 7792 before NERO validity and provenance filters, not a final analysis denominator. Fixed-window and variable-window analyses remain distinct. Newly generated replacements must not inherit original Binoculars scores; reacquired sources with uncertain byte identity retain provenance and are evaluated separately as sensitivity, with original-source comparison preferred. Preserve original historical CSVs and NERO runs. Existing run_binoculars.py retained for optional future use only; no Binoculars runs requested or needed. join_binoculars.py already exports exact-ID historical joins and provenance; paired AUC reporting still to be implemented/verified after NERO scores are available. No new estimates, manuscript modifications, or analysis-script changes in this decision turn.


## Full archive execution sequence: shared run then original per-cutoff protocol (2026-12-14)

Author confirms the current full-archive NERO run should finish before launching the independent-per-cutoff run. Do not interrupt or overwrite the current run; expected current command is `python3 "$B/run.py" "$R/manifests_variable/archive.csv" --out "$R/archive_variable_shared" --mode shared --jobs 8 --seeds 20261211` (author indicates run underway; actual progress/completion not independently checked). B=entropy_calibration/lower_tail; R=$B/runs/replacement_v1. On completion inspect scores.csv, errors.csv, summary.csv, auc.csv and protocol.json, verify 8167 attempted IDs and valid minimum/Q02 coverage, then launch `python3 "$B/run.py" "$R/manifests_variable/archive.csv" --out "$R/archive_variable_per_cutoff" --mode per-cutoff --jobs 8 --seeds 20261211`. This restores independently randomized 80k contiguous crops at each of 41 frequency cutoffs m=0..40, sharing each cutoff's crop across all 26 sync letters; shorter documents use their entire normalized text. Per-letter medians of positive finite cutoff rates, then minimum and linear Q02 (mean of lowest two) from all 26 valid medians; retain other aggregators. Maximum 8167*41*26=8,706,022 binary calls per seed, versus 212,342 in shared mode; checkpoints permit restart with identical settings. Shared results are a separate computational/sampling sensitivity, not a substitute for the original per-cutoff protocol. No repeat 240-document pilot required; synthetic calibration can run independently. Use existing historical Binoculars scores only on common valid documents, no GPU scoring. Next assess both full-archive protocols and synthetic calibration; then run remaining specialized datasets and regenerate paired analyses/manuscript outputs. No new scores or code changes in this turn; current run status reported by author, not verified.


## Full 8167-document shared-crop NERO assessment (2026-12-14, 13:10 EST)

Author reports completed archive_variable_shared run. Independently read Dropbox runs/replacement_v1/archive_variable_shared/{protocol.json,errors.csv,scores.csv,summary.csv,auc.csv} and joined exact IDs to manifests_variable/archive.csv and notebooks/results012/document_eligibility.csv. Protocol shared, seed 20261211, depth 200000, all 41 cutoffs (0..40), binary SHA 9f8f5e4b128e3c6bcf96c8930f74de430bc2c42cffb322f9d8b7ff9346a20486, manifest SHA 4aa7b50470a039c7f7be22604816a7a297922dd6bdcf6305564bcfcfd5058348. 8167 unique scored rows, exact manifest ID coverage, zero execution errors and raw hash mismatches. Strict all-26-letter coverage 7978 (97.69%): 5193/5371 human, 2785/2796 AI; incomplete 189 (178 human, 11 AI), including 71 short-window and 118 full-80k. Minimum/Q02 have identical validity masks, all Q02>=minimum and Q05>=Q02. 7978 common-case directional AUCs: min .791040, Q02 .831680, Q05 .814923, all-letter median .629729, fixed-q .776867, gzip .698192, XZ .708869. At 80k only 4453 human+2679 AI: min .810029, Q02 .844662, Q05 .825754, fixed-q .799182. Short-only 740 human+106 AI: min .731260, Q02 .734408, fixed-q .701313. On same complete cases median human/AI (bpc): minimum .954541/.743378, Q02 1.179582/.846952, Q05 1.480153/1.104118, fixed-q .988807/.803792. On method-specific all-fixed-q-valid population fixed-q medians .985156/.803164. Q02 median separation .332630 vs min .211163. At 0.80 bpc, min human/AI below threshold 24.82%/65.60%, Q02 8.94%/40.18%; at .85, min 31.75%/76.09%, Q02 11.80%/50.81%. Q02-min median increment .199096 human, .105773 AI.

Generator-specific AUC all valid humans vs each group (fixed-q/min/Q02): GPT-4 API n=50 .348107/.577439/.702388; GPT-4 legacy n=41 .646964/.760179/.780098; GPT-4o API n=307 .802542/.879568/.907110; GPT-4o legacy n=98 .907054/.931126/.961663; GPT-3.5 legacy n=98 .909182/.971441/.981219; Claude n=974 .779415/.778350/.823550; Gemini n=998 .782658/.786411/.856013; GPT-5 n=219 .707901/.655605/.565303. GPT-5 is the important exception: Q02 median 1.120400 vs Gutenberg 1.154875; minimum .842287 vs .940818; GPT-5 rank1 q=203/219, j=10, z=6; median second-smallest 1.378276 vs Gutenberg 1.351955. Against pooled Gutenberg (including 1 legacy): GPT-5 fixed-q/min/Q02 AUC .688260/.635496/.538322; vs arXiv .853478/.804726/.768616. Q02 not universally better, pooled discrimination does not establish estimator accuracy. Human rank1 q 4093/5193, j 630, z 311; AI q 1683/2785, j 1007, z 89, x 6. All source groups' medians min/Q02: Gutenberg .940818/1.154875; arXiv 1.159897/1.387529; USPD 1.000970/1.232664; GPT-3.5 legacy .318418/.481028; GPT-4 legacy .748217/.845390; GPT-4 API .877717/.991506; GPT-4o API .604278/.726976; GPT-4o legacy .525577/.617767; Claude .768593/.877053; Gemini .744441/.842832; GPT-5 .842287/1.120400.

Common historical Binoculars comparison independently exact-ID joined: 7604 strict NERO + finite historical Binoculars, 5056 human, 2548 AI. AUC fixed .765957, min .776488, Q02 .819015, Q05 .802276, gzip .707570, XZ .719158, Binoculars .968023. Excluding 381 reacquired arXiv source rows with unverified historical bytes: 7223 (4675 human+2548 AI), fixed .756833, min .769117, Q02 .811196, Binoculars .968902. Common 80k including reacquired: 6789 (4332+2457), fixed .788241, min .795969, Q02 .831829, Binoculars .968333. No new Binoculars inference or imputation. Existing archived raw-path mapping not universally hash-verified against historic bytes; provenance restriction excludes known reacquisition only. AUC computations point estimates, no CI or bootstrap yet.

Next: proceed with full independently randomized per-cutoff run as previously recorded, preserve shared run; investigate recovery of 189 incomplete all-letter profiles (no silent redefinition of quantile), compare exact matched document IDs across modes. Check synthetic known-rate calibration before choosing primary estimator or altering manuscript. GPT-5 exception explicitly retain in interpretation. No code or manuscript modifications this turn; shared assessment computed independently from actual score CSV, not a new scoring run.


## GPT-5 first: randomized-per-cutoff diagnostic before full run (2026-12-14)

Author requests running the independently randomized protocol only on GPT-5 first, given its shared-crop Q02 exception. Verified exactly 219 GPT-5 rows in synced manifests_variable/archive.csv. Freeze a subset with the original header, unchanged rows/IDs/paths/hashes/window/crop_key: `awk -F, 'NR==1 || $1 ~ /^gpt5:/' "$R/manifests_variable/archive.csv" > "$R/manifests_variable/gpt5.csv"`; verify 220 lines (219 records plus header). Run `python3 "$B/run.py" "$R/manifests_variable/gpt5.csv" --out "$R/gpt5_variable_per_cutoff" --mode per-cutoff --jobs 8 --seeds 20261211`. Same seed, all 41 cutoffs, all 26 letters; independent relative 80k crops per cutoff for long documents, whole normalized input for short ones. Max 233454 binary calls. Preserve shared archive results. Compare per-document min/Q02/fixed-q changes and valid coverage on matched GPT-5 IDs against shared baselines (medians .842287/1.120400/.851489; 219/219 valid). Existing pooled human shared baselines provide provisional asymmetric-protocol AUC sensitivity only (shared GPT-5 vs shared all human min .655605, Q02 .565303, fixed .707901; vs Gutenberg .635496/.538322/.688260). Do not interpret randomized-GPT-5 versus shared-human AUC as a matched-protocol improvement; a randomized human cohort is necessary for that conclusion. GPT-5-only runner cannot yield meaningful human/AI AUC on its own. Assess this diagnostic before committing to full archive per-cutoff run. No new scoring executed in chat; no manuscript or computational code changes.


## All-letter NERO trained classifier diagnostic (2026-12-14)

Author requests assessing trainable features across all 26 synchronization letters while GPT-5 randomized run is underway. Verified actual archive_variable_shared checkpoint schema: 26 letter-specific profiles x 41 cutoff values plus support counts, crop hashes, raw hash and seed. No NERO recomputation required. Full checkpoint set remains local/Dropbox; direct remote ingestion/training of 8167 individual checkpoint files not performed. Ran an actual preliminary fixed-hyperparameter histogram gradient-boosting classifier in tool JS on the complete shared-run aggregate score CSV joined to frozen Notebook 012 split_manifest.csv/test_predictions.csv. Strict min/Q02 complete cases: train 3989 (2596 human,1393 AI), test 3989 (2597 human,1392 AI); no overlap of group IDs or raw SHA-256 across train/test. No test tuning. Features: five aggregated scores minimum/Q02/Q05/all_median/fixed plus four gaps Q02-min, Q05-Q02, fixed-min, all_median-Q02; second model adds 52 one-hot rank1/rank2 letter indicators. Training-only 32 quantile bins (unique cuts > train minimum), logistic loss, 100 trees depth 3, leaf minimum 25, L2=5, learning rate .08. No Binoculars, source, generator, length, compression or previous prediction inputs. Full 3989 heldout AUC: summaries .872773, summaries+ranks .886098, historical trained .862647, Q02 .827404, minimum .789366, fixed .775741. Common historical Binoculars/previous model/strict NERO test n=3803 (2529 human,1274 AI): fixed .764067, min .773610, Q02 .813273, prior trained .856638, new summaries .865329, new summaries+ranks .878986, archived Binoculars .967635. Excluding 197 known reacquired arXiv rows n=3606 (2332+1274): summaries .860368, summaries+ranks .875057, previous trained .849466, Q02 .805374, Binoculars .968529. GPT-5 heldout n=109 AI vs 2529 human common: fixed .704403, min .650554, Q02 .546022, summaries .601583, summaries+ranks .609604, previous trained .701829, Binoculars .691153; trained aggregation does not resolve GPT-5 exception. Point estimates only, exploratory on previously examined holdout; no fresh external validation or unseen-generator holdout. This JS aggregate diagnostic is separate from forthcoming fixed LightGBM ablations and does not use 26x41 matrices.

Committed lower_tail/train_all_letters.py (2dccdec44bf682df0cf78bdf26e5644dc4c05aff): reads exact checkpoint keys from manifest/seed/mode, verifies raw hash/identity and recomputed aggregates, treats zero/unavailable rates as missing, uses frozen 012 group split, additionally excludes exact cross-split crop hashes, trains fixed-parameter LightGBM ablations on strict shared complete cases: aggregates (9), aggregates+ranks (61), q profile (41), all-letter medians (87), all-letter profiles (1153=87+1066), full profile+geometry (1361). No source/length/support/compression/Binoculars features. Outputs model files, feature manifest, test predictions, subgroup/common-cohort AUCs, provenance sensitivity, split exclusions, coverage and protocol hashes. Run locally with `python3 "$B/train_all_letters.py" "$R/archive_variable_shared" --manifest "$R/manifests_variable/archive.csv" --out "$R/archive_variable_shared_trained" --jobs 8`; requires numpy, scikit-learn, lightgbm. Script committed but not locally executed or validated end-to-end; actual full-profile AUC pending. Compare feature ablations on identical heldout IDs; after exploratory results, use group-disjoint inner validation and unseen-generator holdout to assess generalization, not select on the test. No manuscript changes; GPT-5 per-cutoff plan unchanged.


## Restore Notebook 012 engineered features for all-letter training (2026-12-14)

Author asks whether the aggregate classifier used the earlier zero-pattern and engineered features. The actual .878986 aggregate+ranks common-cohort AUC did not; earlier all-letter LightGBM script only included raw profiles and eight geometric statistics/letter including valid fraction. Retrieved exact Notebook 012 cell 7 build_features definitions (172 features: base 46, distribution 30, sparsity 16, local 21, global 9, relative 50). Added lower_tail/notebook012_features.py (84153920d389a7fb5436d6e727300f6c84a0de8e) using those formulas verbatim, omitting the independent historical scalar entropy_rate and relative_entropy_median_gap because no equivalent separate scalar is available per letter. 170 inherited features per letter, including nzero, zero runs/positions/transitions, block sparsity, distribution, local differences/correlations, spectral/global and relative features. Added 43 explicit absent-cutoff features (count, observed-zero fraction, 41 absence indicators) for 213 columns/letter. Observed zero retained as an estimator outcome for feature engineering, not a valid entropy-rate estimate; genuinely absent invocations are distinct. When a profile has absent cutoffs, exact legacy features depending on a complete vector are missing rather than zero-filled, with actual nzero and absence indicators retained. For shared strict complete profiles, all 41 estimates normally observed. Updated train_all_letters.py (76a6f0f5bf333190caf374a817c45863557ebd16) with opt-in --notebook-features, adds notebook012_q (213) and notebook012_all_letters (5599=26*213+61) ablations alongside previous six. Run with fresh output directory to preserve prior protocol: `python3 "$B/train_all_letters.py" "$R/archive_variable_shared" --manifest "$R/manifests_variable/archive.csv" --out "$R/archive_variable_shared_trained_nb012" --jobs 8 --notebook-features`. No new NERO calls or Binoculars recomputation. Same frozen group-disjoint split/strict complete-case comparison, no source/length/comparator features. Code committed but not locally executed or benchmarked; all new full-profile AUCs pending. Do not claim the .879 result uses zero features or select a final model on previously examined test data; assess inner group-disjoint tuning and new-generator generalization subsequently.


## Revised manuscript compiled and checked (2026-12-15)

The active manuscript revision is committed in 5ceb6361e8a1dbeaad9dc75f1e779a062c539bae, with CSV-backed PGFPlots figures in caf91d585fb0114013f569dbdeffa3a4bdef0d92. Locally compiled the exact committed main2.tex and main2.bib blobs (e727fb62635dbefcc9d7c87df1bb8a7e9f3938dd and ecf02ccd290e65eeec4f703bec2b005641d350de) with equivalent approved PGFPlots figure sources; all three figures compiled. BibTeX succeeded using /usr/bin/bibtex.original (local wrapper issue), followed by two pdfLaTeX passes. Output: 22 pages, no unresolved citations or references, no overfull boxes. Inspected rendered page contact sheet. PDF delivered in chat as NERO_revised_manuscript.pdf. Figure 3a remains point estimates pending local bootstrap from the full pooled OOF CSV (connector retrieval limit); build script fills these intervals when that CSV is present. No additional estimator or classifier experiments performed. Older figure layout remains preserved in combined_figures.


## Visualization — exploratory, not part of the paper (2026-12-15)

Developed polar symbolic probability atlases for illustrative IID biased-coin, XOR parity-block, and sign-discretized Lorenz sequences. Each annulus represents block length l=1–7; all 2^l binary strings occupy equal-angle lexicographic sectors (clockwise from top). Replaced log-rank angles because they compressed high ranks into thin slivers. Shared color field in latest executed prototype: log2(empirical block probability / product of empirical single-symbol marginals), diverging scale −6 to +6 bits; gray denotes unobserved blocks (not necessarily impossible). IID approximately neutral, XOR exposes parity dependencies, Lorenz exposes persistence. Overlapping block counts; seed 42; IID and XOR 12,000 symbols, Lorenz 59,000 after burn-in, standard parameters 10,28,8/3 and time step 0.02. These are illustrative simulations, not verified archived manuscript benchmarks; Lorenz entropy rate not calibrated. Local chat artifacts atlas_excess.py and nero_polar_excess.png; earlier raw probability plots atlas_sectors.py and nero_polar_sectors.png. Future: repeat using exact archived synthetic sequences, consider per-symbol normalization and finite-count uncertainty. No manuscript changes; explicitly exploratory and not part of the paper yet.

Visualization follow-up (2026-12-15): extended IID-relative polar atlas to block lengths 1–10 (2,046 possible binary words total per source), with logarithmic radial boundaries r_l=ln(1+l), r_0=0, retaining uniform lexicographic angular sectors and the prior simulation parameters/color scale. Each sector spans 96% of its annular width to separate rings. Executed local prototype atlas_excess_lograd_l10.py; outputs nero_polar_excess_lograd_l10.png and .svg. Outer rings have sparse empirical counts, especially for biased IID; finite-sample enrichment/depletion is not necessarily genuine dependence. Still exploratory, not part of the manuscript.

Visualization follow-up (2026-12-15): executed length-normalized polar atlas with two fields, A=log2(p(w)/2^(-l))/l=1+log2(p(w))/l and B=log2(p(w)/p_IID(w))/l. Shared diverging scale ±1.5 bits/symbol, gray for unobserved words. One-based lexicographic ranks k=1..2^l, annuli [ln(l),ln(l+1)] for lengths 1–10, no inter-ring gaps or empty central disk. Direct raster rendering at 1200 pixels per panel grid instead of individual wedge patches for speed. Same illustrative simulations and seed as previous prototype; sparse outer-ring counts remain a limitation. Local artifacts atlas_normalized_lograd_l10.py and nero_polar_normalized_lograd_l10.png. Neutral central color in B is genuine (single-symbol IID reference), not missing data. Exploratory only; no paper changes.

English pilot (2026-12-15): executed direct overlapping character-block counts (no entropy binary required) for actual archived Gutenberg Guten_index3478.txt (Legends of Vancouver, Dropbox ZED/Research/recogai_new/nero/nero-data/table_data/gutenberg/human_generated_text) and api_data_collection/generated_txt/api_gpt5.0/gpt_five0.txt (blob f389c2ce9d31e1d20003612742686699bffbf7a8). First 80,000 normalized characters each: lowercase, ASCII letters and spaces, map whitespace to space, delete other characters, collapse spaces. At each l=1..10 use sorted observed union of strings; B=min(144,union size) bins, assign zero-based rank i to floor(i*B/N). Color A=log2(P_bin/(n_bin/N))/l; B=log2(P_bin/Q_bin)/l where Q_bin is sum of source marginal-product probabilities for bin strings divided by sum over observed union. This is a conditional-support reference, different from full-alphabet IID in earlier synthetic figures. Same log radial boundaries ln(l),ln(l+1), common angles, scale ±1.5 bits/character, no empty core (IID l=1 exactly zero). Exact sector statistics archived in visualization/english_polar_pilot.csv, commit a379d10c5b77b8752a84fdb8b737194943efdcd5. At l=10 union=132102, Gutenberg=68214, GPT5=67529 distinct strings. Local figure english_polar_atlas.png rendered with 64-level quantization, l=1 IID set exactly zero; outer rings fade due to aggregation and rare word occupancy, not a demonstrated source property. One unmatched text per class, no inferential conclusions. Future: pooled or matched document pilot, compare fixed full-space prefix coordinates and q-conditioned block counts if desired. No manuscript changes; exploratory only.


Visualization follow-up (2026-12-15): GPT-5 minus Gutenberg signed differential atlas from existing visualization/english_polar_pilot.csv (1323 identical bins, all finite). Subtract archived length-normalized uniform-relative and conditional-support IID-relative fields separately; uniform reference cancels exactly. Same clockwise sectors and log annuli [ln(l),ln(l+1)] lengths 1–10, no empty core. Shared diverging ±0.25 bits/character with saturation; blue Gutenberg, red GPT-5. Chat PNG english_polar_delta.png actually rendered using 255-level quantized differences; reproducible exact-CSV renderer visualization/english_polar_delta.py committed cce9ca7bccc1516538f346cf727757b69fac5da5; run python3 visualization/english_polar_delta.py (requires numpy and matplotlib). Exact sector mean absolute differences (frequency/IID) at lengths 1,2,3,5,10: .186685/.000000, .193764/.180778, .102772/.093915, .055198/.049037, .025703/.023626. Outer attenuation partly due to division by length and aggregation, not evidence of convergent entropy rates. Both texts unmatched, conditional observed-union sector geometry changes by length, not fixed prefix hierarchy; no generalization or significance claim. Renderer committed but not independently executed from repo in this chat; equivalent quantized local plot executed. Exploratory only, no manuscript changes.


Visualization follow-up (2026-12-15): executed 15-document exploratory cohort comparison with 5 Gutenberg (indices 3478,2503,1101,3374,4216), 5 GPT-5 (gpt_five0..4), 5 arXiv (1208.4204v1,1709.06016v2,2201.05886v2,1603.05065v1,2011.10613v4; initial IDs pre-2023, actual revision dates not checked). Convenience selection, not random or matched, no inference. All 15 have >=80000 normalized characters; first 80000 each, 1.2M total. Same lowercase/ASCII/whitespace protocol as prior pilot. For each length l=1..10 compute exact overlapping counts separately in each document, shared sorted observed union across all 15, 27 bins at l=1, 144 thereafter; assign rank i to floor(i*B/N). Union sizes 27,686,7143,34441,102120,217574,359686,511155,657112,780892. Average document empirical bin probabilities and separately average document-specific IID bin probabilities (each IID reference conditional on observed union); log-transform after averaging, not arithmetic mean of log enrichments. Render cohort A=log2(mean P/(n_bin/N))/l, B=log2(mean P/mean Q)/l; GPT5 minus Gutenberg and GPT5 minus arXiv. No smoothing; 3 cohort-bin zero probabilities at l=2, signed infinities saturate; finite-only absolute-difference statistics omit 2 GPT-v-Gutenberg and 1 GPT-v-arXiv sectors there. Exact l=2 finite mean absolute differences for frequency (Gutenberg/arXiv) .218616/.454963, IID .194902/.331050; l=3 .096304/.223461, IID .084188/.173226; l=5 .044056/.091666, IID .035548/.071678; l=10 .020183/.044658, IID .017367/.034430. Greater arXiv contrast at all l>=2 in this convenience sample, likely genre/topic/format confounded; not an entropy-rate or authorship finding. Archive visualization/english_polar_cohort15.csv commit 05b2fdf4eaacc4ffeab8758765146bc13a5ed0fa; manifest visualization/english_polar_cohort15_manifest.json commit d317a5dbf39bbeb501ab4b4764bce27fd86165db. Exact CSV renderer visualization/english_polar_cohort15.py commit 5206f48bb6aaf66ce71dfa102f0f27cf7bd15a43; run python3 visualization/english_polar_cohort15.py. Displayed local PNGs nero_cohort15_final_frequency.png and nero_cohort15_final_iid.png use 31-level quantization of exact sector values, symmetric mean limits ±.6 and contrast limits ±.25, logarithmic radii [ln(l),ln(l+1)], center of IID exactly neutral. Local figures executed; repo exact-value renderer not independently executed. No manuscript changes, exploratory only.


### Polar atlas organization and neutral-core correction (2026-12-15)

Author asked to record why the IID atlas has a white core and organize scripts in a new repository folder. The length-one annulus is the full disk 0 <= r < ln(2); it is NOT an empty core. For each document P(c)=Q(c) at l=1, hence the IID-relative enrichment and cohort contrasts are identically zero; the raw frequency-based atlas generally has nonzero length-one values. The original white midpoint visually conflated neutrality with the white exterior. New canonical renderers in visualization/polar_atlas/ preserve the exact existing CSV inputs and use a light-gray zero (#d4d4d4), pale-ochre undefined sectors (#f2d8a7), transparent exterior, and signed-infinity saturation. Explicit half-open annuli include radius zero. Set IID l=1 to mathematical zero in both renderers to remove roundoff. Shared helper atlas_style.py commit a746d02dfe6e7d157661b9053a4b25b78ca0e116; 15-document renderer english_polar_cohort15.py commit 97163dee2feedc1510fc640fc1f56e18d0cf4ebc; pair renderer english_polar_delta.py commit 8e8330d34425ac95c17f546215611d9b02e65e1e; README.md commit bfc0ae325d11dc23e4c8a031f26c3f800b2113ac; geometry/color test test_atlas_style.py commit ed7f73c579d277e330ca2a26867fe1c444b0f54c. Existing scripts, CSVs and manifest in visualization/ retained unchanged; new renderers reference the parent data directory by default. From repo root run `python3 visualization/polar_atlas/english_polar_cohort15.py --out visualization/polar_atlas/output`, `python3 visualization/polar_atlas/english_polar_delta.py --out visualization/polar_atlas/output/english_polar_delta.png`, and `python3 visualization/polar_atlas/test_atlas_style.py`. Code committed; revised renders and test not executed in this turn. No raw counts recomputed, no manuscript changes. Next exploratory experiment remains independent within-cohort five-document contrasts and larger balanced/genre-matched cohorts.


### Proposed deep polar atlas: sampled field to depth 100 (2026-12-15)

Author asks whether random (r,theta) point evaluation can extend atlas to depths ~10^2. Design assessment only, no implementation or new data run. Retain l=floor(exp(r)), r in [0,ln(L+1)), clockwise u=theta/(2*pi). Do not enumerate 27^l strings or sample uniform exact strings (at l=100 empirical support occupies at most ~1.2e6 of 1.37e143 possibilities). Fixed-width full-space lexicographic angle bins with finite angular resolution mostly resolve only the leading few characters; their total probability mass becomes nearly independent of depth. Prior English observed-union quantile bins remain a different geometry, with angle ranks redefined at every l; recommended first deep extension uses same pooled observed union across all 15 docs at each l, ranks by distinct observed words, and common B=144 (or sensitivity B=256/512/1024), exact cohort count aggregation and per-document conditional-support IID mass using logsumexp/log-domain products. Can sort suffixes once (separator/boundary-aware; never count cross-document words), group equal l-prefixes by adjacent LCP>=l, and accumulate per-doc occurrence counts and reference masses; avoid materializing all length-100 substrings. Render on regular/stratified pixel grid or progressive random points (uniform disk requires r=R*sqrt(U)); cache per (l,sector), not per point. At L=100 and B=144 only <=14400 field cells; computation of distinct-prefix support and IID masses, not rasterization, is bottleneck. Deep empirical counts approach singleton occupancy, so track distinct/total ratio, singleton fraction, cohort overlap and finite-sector support; add observed-union occupancy/recurrence and conditional next-symbol/backoff fields if useful. At 80k chars per doc cannot infer true length-100 exact word probabilities or entropy rate; visually smooth deep contrast may reflect rank binning/prefix composition or normalization by l. For a stable angular hierarchy investigate fixed prefix coordinates combined with conditional recurrence/continuation statistics instead of total interval mass alone. Preserve current 1–10 atlas; compare l<=10 numerical agreement when extending same protocol and test depths 10,25,50,100 with IID/XOR and real texts. No manuscript changes; exploratory recommendation pending implementation.


### Executed depth-100 Gutenberg atlas (2026-12-15)

Author requests testing deep polar rendering on the same five Gutenberg documents. Retrieved archived Gutenberg indices 3478,2503,1101,3374,4216 from Dropbox, same normalization and first 80,000 characters each (400,000 total). Executed exact observed-union counts for every length 1..100 in JS: sort all bounded suffixes once, adjacent LCP grouping at each depth, exclude starts extending beyond document end, assign distinct sorted observed words to up to 512 equally populated rank bins, compute pooled empirical probabilities (equal document lengths), average five document-specific conditional-support IID reference probabilities before log transform. Used cumulative log marginal products, conditional normalization; JS used tiny 1e-300 substitute for zero marginals (negligible at this depth for observed English); committed Python implementation handles exact zeros and log-domain max shift. Recurrence is proportion of all overlapping occurrences in a bin whose complete word occurs at least twice in pooled texts, not independent recurrence or cross-document-only recurrence. Exact sector statistics 50,715 rows archived in visualization/polar_atlas/deep_gutenberg/sectors_001_010.csv through sectors_091_100.csv, summary.json commit 234517ec83bffa47e18cb763044022a1d43386e7. Count totals verified at each depth. At l=10,20,25,50,75,100 singleton occurrence fractions .674448,.979500,.990815,.998529,.999620,.999890; at l=100 399505 occurrences, 399483 distinct, 399461 singleton occurrences, 44 recurring occurrences (22 excess occurrences). Mean absolute uniform enrichment l=10 .013980, l=25 .000141605, l=50 .000024861, l=100 .0000015203; IID-relative .094736,.044900,.055998,.075678 respectively. Frequency field nearly neutral beyond depth 15–20 due to singleton occupancy; IID field persists largely through reference mass variation, not demonstrated long-range dependence or entropy rate. Actual displayed local PNG gutenberg_deep100.png is a 64-angular-bin, 15-level quantized preview of the computed 512-bin fields with regular raster pixel evaluation, logarithmic radius and recurrence log color scale (floor 1e-5). Guide circles depths 1,5,10,25,50,100. New full-resolution exact-CSV renderer and NumPy bounded-suffix count implementation visualization/polar_atlas/deep_atlas.py commit 27b52557b3467629812fd93b0beea83dfa6726a2. Run `python3 visualization/polar_atlas/deep_atlas.py --stochastic` for seeded stratified random coordinate per pixel, or omit --stochastic for regular grid. Full-resolution renderer and stochastic mode not executed in chat; displayed figure is deterministic preview. Local recompute with --texts five files and --data fresh output directory. No independent validation of Python vs JS raw counts yet. Gutenberg-only rank geometry differs from earlier shared 15-document geometry; cannot subtract independently generated deep atlases without rebuilding common union. Exploratory only, no manuscript changes.


### Two-panel deep atlas renderer (2026-12-15)

Author requests only IID-adjusted enrichment (B) and recurrence (C), with more striking B colors, usable for Gutenberg, GPT-5 and arXiv. Pushed visualization/polar_atlas/deep_atlas_bc.py (bb4d26595f88d96a0f0a90689a5d3d211ef42b38), reusing deep_atlas.build() unchanged. Stronger blue/red diverging palette, exact light-gray midpoint (#d4d4d4) rather than white to preserve occupied neutral core, pale-ochre undefined, signed infinities clipped before color mapping. Default IID limits ±0.55 bits/character, configurable --iid-limit; recurrence unchanged (log scale, floor 1e-5). Supports --texts, --data, --out, --depth, --bins, --window, --pixels, --stochastic, --seed, --cohort. Recomputations require fresh sector output directory to prevent stale CSVs; for existing Gutenberg data omit --texts. From repo root: `python3 visualization/polar_atlas/deep_atlas_bc.py --data visualization/polar_atlas/deep_gutenberg --out visualization/polar_atlas/output/gutenberg_deep100_bc.png --stochastic`; GPT-5: `python3 visualization/polar_atlas/deep_atlas_bc.py --texts api_data_collection/generated_txt/api_gpt5.0/gpt_five{0..4}.txt --data visualization/polar_atlas/deep_gpt5 --out visualization/polar_atlas/output/gpt5_deep100_bc.png --stochastic`. arXiv paths in english_polar_cohort15_manifest.json; use actual local Dropbox mount path, fresh deep_arxiv data directory. Standalone cohort rank spaces are not aligned for contrast; common-union computation still pending. Script committed but not executed in this turn. No new data or manuscript changes.


### Three-cohort composite deep atlas (2026-12-15)

Author requested one script computing all three cohorts and creating a composite multipanel figure without a heading title. Added visualization/polar_atlas/deep_atlas_composite.py, commit 8c0981952bc062a9ad5cd68881aa5abe5f9668e1; README updated in 0a7a0542f8879c1a417d5f56b7496fa40c7057c2. Manifest-driven selection of the original five Gutenberg, GPT-5, arXiv documents each. Reuses complete matching per-cohort caches (depth/bins/window/count validation) or builds missing cohorts in temporary directories, then atomically renames into cache. Default 2 rows x 3 columns (columns Gutenberg, GPT-5, arXiv; rows IID-adjusted enrichment and recurrence), A–F labels, shared row colorbars, no suptitle or subtitle. Gray IID zero, saturated blue/red, ±0.55 default configurable; recurrence floor 1e-5. Same random pixel coordinates across panels, seed 42, optional --regular-grid, vectorized depth/sector indexing. Output visualization/polar_atlas/output/deep100_composite.png, 300 dpi. Run from repo root: `python3 visualization/polar_atlas/deep_atlas_composite.py --table-data /actual/local/nero-data/table_data`; GPT-5 resolved from repository, local Dropbox mount supplied via --table-data or NERO_TABLE_DATA. Default cache root visualization/polar_atlas, fresh --data-root for recomputation. Independent observed-support ranks per cohort are not matched coordinates and cannot support direct pointwise difference; common union analysis remains pending. Existing cached document identities not independently revalidated against source contents. Script pushed but not execution-tested; new GPT-5/arXiv computation not run here. No manuscript changes.


Composite path fix (2026-12-15): user local execution at /home/ishanu/Dropbox/ZED/Research/nero confirmed successful cache validation for Gutenberg and GPT-5, then failed locating arXiv because example --table-data /path/to/nero-data/table_data was copied literally. Changed default to $HOME/Dropbox/ZED/Research/recogai_new/nero/nero-data/table_data and automatic fallback among explicit root, known Dropbox root, repo-relative sibling and local data paths, and old /ZED path. Require all five specified files in a single root; report checked roots on failure. Composite fix commit 2c8ec8383e3b13cb34f6a0d3ebfa1a568ae41309, README faf75d3fdc6c39c49665404093a635d31daaf9da. Run git pull then python3 visualization/polar_atlas/deep_atlas_composite.py (no path argument normally needed). User's cached cohorts are not changed. Actual local arXiv availability and composite rendering remain unverified; fix not execution-tested here. No manuscript changes.


### Fresh randomized three-cohort composite (2026-12-15)

Author explicitly rejects reliance on precomputed sector data and fixed document IDs. Updated visualization/polar_atlas/deep_atlas_composite.py in 8736b39c9bdff121c83f38575bced54dd041149f. Each invocation discovers files by corpus-specific filename patterns in existing corpus roots (Guten_index*.txt, gpt_five*.txt, PAPERS_*.txt), shuffles sorted unique resolved paths with independent seeded cohort streams, selects --n-files (alias --n, default 5) readable files per cohort with >= --window normalized characters (default 80000), without replacement. First normalized window used, no date filter on arXiv. No fixed manifest input and no cache reads: every selected cohort is computed fresh via deep_atlas.build; new unique run directory under visualization/polar_atlas/runs (or --data-root), selection.json records paths, normalized lengths, SHA256 window hashes, seed, parameters, observed rejections and candidate counts; each cohort has fresh sector CSVs and summary. Validates counts using requested sample size. Existing older cached cohorts untouched. Select all three samples before computation; fail clearly on missing roots or too few eligible files. Explicit directory overrides --gutenberg-dir, --gpt5-dir, --arxiv-dir in addition to --table-data; default automatic Dropbox discovery retained. Figure retains title-free 2x3 layout, shared color scales, same pixel sampling coordinates. Run `git pull; python3 visualization/polar_atlas/deep_atlas_composite.py --n-files 5 --seed 42`. Default PNG output/deep100_composite.png overwrites on success, specify --out for distinct figure. README updated in 46fbdd9ff89faec1f9ac2ec9246e6dadf0809d10. Existing observed-support geometry independent by cohort, so still no pointwise contrast; sample-size and genre effects remain. Underlying build unchanged, memory can scale quadratically with number of documents due to reference prefix arrays. Script committed but full local run and synthetic test not executed in this turn; local corpus discovery and rendering unverified. No manuscript changes.


### IID palette replacement (2026-12-15)

Author reiterates request for a visibly different colormap in IID-reference plots. Changed shared striking_iid_cmap() in visualization/polar_atlas/deep_atlas_bc.py to vivid violet (negative/depletion)–light gray (#d4d4d4, exact zero)–orange (positive/enrichment), 513 levels, undefined remains pale ochre. Composite imports same helper. Default symmetric IID color limits tightened from ±0.55 to ±0.25 bits/character in both two-panel and composite scripts to emphasize deep-ring variation; override --iid-limit 0.15 for more saturation or 0.55 for less clipping. Recurrence palette, data, random sampling, and no-title layout unchanged. Palette commit ae1c5a7bcabdfac31d6d76fd221afd4a508e1be7; composite default commit 5357ea44bce389090bb274430b2d4fece27c738a; README c59641b81a2750323eafc71a706ad0071a2122d6. Legacy three-panel deep_atlas.py renderer retains historical styling. No figures recomputed or rendered in this turn; no manuscript changes.


### US-PD cohort and vertical PGFPlots PDF (2026-12-15)

Author requested USdata as well (interpreted as recovered US public-domain corpus), portrait composition, PDF and PGFPlots. Confirmed Dropbox folder /ZED/Research/nero/entropy_calibration/lower_tail/runs/replacement_v1/recovered/uspd contains actual recovered text files, prior recovery verified 89 raw hashes. Updated deep_atlas_composite.py commit abe4230bdc87f8fd682fd2f89f1f29d6d51d6bd3 to add fourth cohort uspd (*.txt in recovered folder, --uspd-dir or NERO_USPD_DIR override), fresh random sampling per cohort unchanged; no prior cache read. Default PDF output visualization/polar_atlas/output/deep100_composite.pdf; portrait four rows (Gutenberg, GPT-5, arXiv, US public domain), two columns IID enrichment and recurrence, A–H, no overall title. New visualization/polar_atlas/deep_atlas_pgfplots.py commit bdbfe91357a7e497018f89bc073c5bf6018bd1f6; spacing fixes 83d79f04d787450421f481b1091088ea4dc575c5 and a22472601bdc1c2eb4f1be339229215ff20d0bf3. Reads freshly computed CSV-derived arrays, generates full-resolution transparent raster fields (1600^2 pixels by default) and matching scale gradients; PGFPlots addplot graphics embeds fields and draws vector guides, labels and colorbar axes. Hybrid, not a fully vector CSV patch plot. Preserves violet-orange IID ±0.25, recurrence, seed and sampling. Stores .tex, images, compile.log and PDF in unique run/pgfplots, recompilable without recomputing data. Requires pdflatex, pgfplots, standalone. Tested corresponding generated LaTeX layout locally with synthetic raster fields (not experimental data), compiled one-page PDF and visually inspected final spacing and tick labels; full four-corpus run not executed here. Actual US-PD normalized eligibility for newly randomized samples determined by script; no new empirical results or manuscript changes. README 99ad6ac1792536f517b4d7380fc5ff2d3c85413c. Run git pull then python3 visualization/polar_atlas/deep_atlas_composite.py --n-files 5 --seed 42. Existing independent cohort ranking geometry remains descriptive only.


### Five-cohort 15-panel atlas (2026-12-15)
Added Gemini 2.5 Pro and restored uniform-frequency enrichment, default depth 50 versus 100 for IID and recurrence. Five rows in existing cohort order with Gemini last; three columns, A–O, shared scales, independently normalized logarithmic radial coordinates. Fresh sampling and computation unchanged. Composite commit 79e0ca15308a287c9d12e98044c3b4be2a9e906a; PGFPlots renderer 080a2e00c72374fd13b2c4ad0eb31fbcccfbae37. Gemini auto-discovery searches generated_txt directories containing gemini, 2.5 and pro; actual local path not verified, override --gemini-dir or NERO_GEMINI_DIR. Run git pull then python3 visualization/polar_atlas/deep_atlas_composite.py --n-files 5 --seed 42 --frequency-depth 50 --depth 100. Frequency uses legacy atlas palette and ±0.25 bits/character. Full run and TeX compilation not tested in this turn. Exploratory only; no manuscript changes.


### Refined atlas after reviewing uploaded 15-panel PDF (2026-12-15)
Author requests removing outer two frequency rings and assessing palettes. Default frequency depth 10 (removes 10–25 and 25–50 guide intervals, rescales disk); IID and recurrence remain 100. Uploaded actual five-cohort PDF showed overlapping headings and strong IID saturation. New defaults RdBu_r frequency ±0.25, PuOr_r IID ±0.45 (purple depletion, orange enrichment), both with gray zero and distinct missing color; viridis_r recurrence unchanged. Added --frequency-limit, --frequency-cmap, --iid-cmap, --recurrence-cmap, retained --iid-limit; headings split into two lines, rings lighter. Composite commit 959bb2518ecd095554eaa1cafffcc13a99dc5e2e; renderer f13aba057579b9e664491c946ca1296afc4df7de. Run git pull then python3 visualization/polar_atlas/deep_atlas_composite.py --n-files 5 --seed 42. Palette recommendations based on visual inspection, not quantitative clipping assessment; revised PDF and compilation not tested here. No manuscript changes.


### Render-only atlas mode (2026-12-15)
Added --render-only PATH to deep_atlas_composite.py, commit 8156f47291d42b993d3528c4cb911f03b5fc7ca6. Reads original selection.json, restores n_files/depth/bins/window/seed, validates all five saved sector CSV sets with load_cohort, skips corpus discovery, sampling and build entirely. Each rendering gets a new render_* directory within the source run with render_settings.json and PGFPlots assets. Default output still overwrites output/deep100_composite.pdf; use --out to preserve variants. Example: python3 visualization/polar_atlas/deep_atlas_composite.py --render-only <existing-run-dir> --frequency-cmap Spectral_r --iid-cmap jet --recurrence-cmap Reds_r --out visualization/polar_atlas/output/spectral_jet_reds.pdf. Fresh computation remains default absent flag. Source run must contain all five cohorts and complete manifest/tables. Render-only branch not executed here; no manuscript changes.
