# TenVoices: Analysis Plan

How every model is evaluated and how each hypothesis is judged (task T10). Back to the [project plan](PROJECT_PLAN.md) or the [task board](STATUS.md).

## 1. Purpose and freeze rule

- This plan says exactly what is measured, on which clips, with which test, and what counts as *pass* or *fail* for each hypothesis, so that anyone can decide a hypothesis from the numbers without judgement.
- **The decisions were fixed before the results existed.** Every choice a hypothesis test depends on is a row of the *Frozen analysis decisions* table in [PROJECT_PLAN.md](PROJECT_PLAN.md), written by M1 on 2026-10-17, before any model was trained. This document was written on 2026-12-14, after the runs on TenVoices-FSC had been made. It explains and details those decisions; it does not add, remove or change any of them. Each frozen decision is repeated unchanged in section 7 with its reason.
- The plan is frozen when M1 merges it. A later change needs M1's approval, a note in `docs/STATUS.md` and a dated row in *Deviations* (section 10).
- The code follows this plan, not the other way round: `support/stats.py` (tests), `support/results_table.py` (table), `support/hypotheses.py` (verdicts), `support/error_analysis.py` (errors).

## 2. Data

Two datasets, always analysed separately (sources, licences and selection rules: [DATASETS.md](DATASETS.md); datasheet: [data/README.md](../data/README.md)).

| | TenVoices-FSC (main) | TenVoices-L2 (accents) |
|---|---|---|
| Source | Fluent Speech Commands | L2-ARCTIC |
| Speakers | 10 (5 female, 5 male) | 10 non-native speakers: 1 female + 1 male for each of Hindi, Mandarin, Spanish, Korean, Vietnamese |
| Classes | 50 spoken commands | 50 read sentences |
| Takes per speaker and class | 2 | 1 |
| Clips | 1,000 | 500 |
| Quality check | 997 pass every automatic check; 3 flagged for slight clipping and kept | 500 pass |

- The clips were selected by script (`support/select_subsets.py`, seed 42) before any model was trained and do not change.
- Both designs are balanced: every speaker says every class the same number of times, so chance level is 2% and accuracy is not distorted by class or speaker size.
- **No clip is ever used for both training and testing within a split.**

## 3. Splits

Made once per dataset by `support/make_splits.py` and saved in `data/splits/<dataset>/`; every model uses the same files.

- **Random split (seen speakers).** Stratified 80/20 by phrase, seed 42; 10% of the training part is held out for validation. The test speakers were also heard in training. TenVoices-FSC: 720 training, 80 validation, 200 test clips. TenVoices-L2: 360 / 40 / 100.
- **Speaker-independent cross-validation (unseen speakers, the headline).** 5 folds. Each fold has 2 test speakers (one female, one male), 1 validation speaker and 7 training speakers, and every speaker is a test speaker exactly once. TenVoices-FSC: 700 / 100 / 200 clips per fold. TenVoices-L2: 350 / 50 / 100.
  - On TenVoices-L2 the two test speakers of a fold share a first language, so every fold holds out one language the model never heard in training: fold 1 Hindi, 2 Mandarin, 3 Spanish, 4 Korean, 5 Vietnamese.
- **Whisper is zero-shot.** It uses no training data and is scored on exactly the same test clips of every split, so its results sit in the same tables.

## 4. Runs

One run = one model setting, on both datasets, on the random split and all 5 folds. Each member's runs are kept in their folder; `support.evaluate.list_runs()` finds them all.

| Run | Model | Folder (`<dataset>` = `fsc` or `l2arctic`) | Used in |
|---|---|---|---|
| `knn` | MFCC + k-nearest neighbours | `results/M3_mahir/knn/<dataset>/` | H1, H2 |
| `svm` | MFCC + SVM (RBF kernel) | `results/M4_shafil/svm/<dataset>/` | H1, H2 |
| `random_forest` | MFCC + Random Forest | `results/M1_tanvir/random_forest/<dataset>/` | H1, H2 |
| `xgboost` | MFCC + XGBoost | `results/M2_rabbi/xgboost/<dataset>/` | H1, H2 |
| `w2v2_untrained` | wav2vec 2.0 with an untrained head (chance level) | `results/M4_shafil/w2v2_untrained/<dataset>/` | baseline |
| `w2v2_3ep` | wav2vec 2.0 fine-tuned 3 epochs, no noise | `results/M3_mahir/w2v2_3ep/<dataset>/` | H4 |
| `w2v2_8ep_noise` | wav2vec 2.0 fine-tuned 8 epochs + white noise | `results/M2_rabbi/w2v2_8ep_noise/<dataset>/` | H4 |
| `w2v2_15ep_noise` | wav2vec 2.0 fine-tuned 15 epochs + white noise (**our approach**) | `results/M1_tanvir/w2v2_15ep_noise/<dataset>/` | H1–H4 |
| `w2v2_15ep` | wav2vec 2.0 fine-tuned 15 epochs, no noise (ablation) | `results/M1_tanvir/w2v2_15ep/<dataset>/` | H3 |
| `whisper_small` | Whisper small, zero-shot, transcript matched to the nearest phrase | `results/M1_tanvir/whisper_small/<dataset>/` | H5 |

Exploratory runs (no hypothesis depends on them; same script, splits and settings): `wavlm_15ep_noise` (`results/M2_rabbi/`), `hubert_15ep_noise` (`results/M3_mahir/`) and the linear probe `w2v2_probe` (`results/M4_shafil/`).

Noise tests of `w2v2_15ep_noise` and `w2v2_15ep` are in `results/M1_tanvir/noise/` (`support/noise_test.py`).

## 5. Metrics

Computed for every run by the same code (`support/metrics.py`, `support/evaluate.py`).

- **Accuracy** (primary): share of test clips whose phrase is recognised.
- **Macro F1** and **weighted F1**; per-class precision, recall and F1; the **confusion matrix**.
- **Per-speaker accuracy**; on TenVoices-L2 also **per first language**.
- **Word and character error rate (WER, CER)** of the Whisper transcripts, after Whisper's English text normaliser is applied to transcript and reference alike: per clip, per speaker, per dataset and, on TenVoices-L2, per first language. A speaker's WER is the corpus WER over that speaker's clips (total word edits ÷ total reference words).
- **Combining the 5 folds.** The headline numbers **pool the test predictions of all 5 folds**: every clip is tested exactly once, so the pooled set is the whole dataset (1,000 or 500 predictions) and each one comes from a model that never heard that speaker. The mean ± standard deviation over the 5 folds is reported alongside, to show how much the result depends on which speakers are held out.
- **Drop from seen to unseen speakers** = random-split accuracy − pooled-fold accuracy.

## 6. Hypotheses

H1–H4 are decided on each dataset separately; H5 compares the two datasets. α = 0.05. The verdicts are computed by `python -m support.hypotheses` → `results/hypotheses.csv`; a hypothesis whose runs are not all finished is reported as *not yet computable*.

| | Comparison | Test | Pass criterion |
|---|---|---|---|
| **H1** Fine-tuned wav2vec 2.0 beats the best traditional model on unseen speakers | `w2v2_15ep_noise` vs the MFCC model (`knn`, `svm`, `random_forest`, `xgboost`) with the highest pooled-fold accuracy on that dataset; pooled-fold predictions | Exact two-sided McNemar test on the clips, `stats.mcnemar_test` | Accuracy of `w2v2_15ep_noise` is **at least 20 points higher** *and* **p < 0.05**. Both are needed. |
| **H2** Traditional models depend more on knowing the speaker | The same two runs; drop = random-split accuracy − pooled-fold accuracy, for each | None: the two drops are compared directly; the four accuracies are reported with 95% bootstrap intervals (`stats.bootstrap_accuracy_ci`) | The drop of the best MFCC model is **larger** than the drop of `w2v2_15ep_noise`. Equal drops fail. |
| **H3** White-noise augmentation improves robustness | `w2v2_15ep_noise` vs `w2v2_15ep` on the pooled-fold test clips: clean, and with white noise at 10 dB and 5 dB SNR. Every model hears identical noise for a given clip (`support/noise_test.py`) | None: accuracies are compared directly (McNemar p-values at each level are reported as exploratory) | `w2v2_15ep_noise` is **more accurate at 10 dB and at 5 dB**, *and* is **at most 2 points less accurate on clean audio**. All three are needed. |
| **H4** Longer fine-tuning has diminishing returns | Pooled-fold accuracy of `w2v2_3ep`, `w2v2_8ep_noise`, `w2v2_15ep_noise` | None: the two gains are compared directly | (accuracy at 15 epochs − at 8 epochs) is **smaller** than (accuracy at 8 epochs − at 3 epochs). Equal gains fail. |
| **H5** A general-purpose speech-to-text model struggles more with non-native speech | Whisper's per-speaker WER (pooled folds): the 10 speakers of TenVoices-L2 vs the 10 of TenVoices-FSC | One-sided exact Mann–Whitney U test, alternative *L2 > FSC*, `stats.mannwhitney_speakers(..., alternative="greater")` | **p < 0.05** |

Notes that belong to the hypotheses:

- **H1, H2: "best traditional model".** It is chosen per dataset by pooled-fold accuracy, and only when all four MFCC models are finished, so the choice cannot change afterwards. A tie goes to the first of `knn`, `svm`, `random_forest`, `xgboost`.
- **H4: limitation.** The 3-epoch run has no noise augmentation while the 8- and 15-epoch runs have it, so the 3 → 8 step changes two things at once. This is named as a limitation in the report.
- **H5: the texts differ, not only the speakers.** TenVoices-L2 has long read sentences and TenVoices-FSC short commands, so a higher WER on L2 cannot be attributed to accent alone. Two things handle this: (1) the analysis also reports Whisper's WER **per first language within TenVoices-L2**, where all ten speakers read identical sentences, so differences there are due to the speakers; (2) the discussion states the text difference as a limitation of H5. The verdict itself is still decided only by the test above.

## 7. Statistical tests

All in `support/stats.py`, each checked against hand-computed values in `tests/test_stats.py`.

| Test | Used for | Why this one |
|---|---|---|
| **Percentile bootstrap, 95%**: 10,000 resamples of the test clips, seed 42 | An interval for every accuracy | No assumption about the distribution of accuracy; the fixed seed makes every interval reproducible |
| **Exact McNemar, two-sided** | Two models on the same clips (H1; exploratory model comparisons) | Both models are scored on identical clips, so the comparison is paired; only the clips on which exactly one model is right carry information. The exact binomial form is valid even when few clips differ |
| **Wilcoxon signed-rank, two-sided**, over the 10 per-speaker accuracies | Whether a difference is consistent across speakers | Speakers, not clips, are the independent units. With 10 speakers the test has little power, so it is **exploratory** |
| **Mann–Whitney U, exact, one-sided** | H5: per-speaker WER of two different groups of speakers | The speakers of the two datasets are different people, so nothing can be paired; a rank test needs no normality with 10 + 10 values. One-sided because H5 states a direction |

The frozen decisions, unchanged, and the reason for each:

| Decision | Frozen as | Reason |
|---|---|---|
| Headline numbers for the folds | Predictions of all 5 folds pooled (every clip tested once); mean ± standard deviation over folds reported alongside | One number per model over the whole dataset, and clip-level paired tests on all clips; the fold spread stays visible |
| "Fine-tuned wav2vec 2.0" in H1, H2 | `w2v2_15ep_noise` | It is the approach the project proposes; naming it in advance prevents picking the best run afterwards |
| "Best traditional model" in H1, H2 | The MFCC model with the highest pooled-fold accuracy on that dataset | The strongest baseline is the fair one to beat |
| H1 test | Exact two-sided McNemar on the pooled-fold predictions, α = 0.05, plus the ≥ 20-point accuracy difference | A difference must be both large enough to matter and unlikely to be chance |
| H2 measure | Accuracy drop = random-split accuracy − pooled-fold accuracy; compared directly (with 95% bootstrap intervals reported) | The two splits test different clips with differently trained models, so no paired test applies; the intervals show the uncertainty |
| H3 comparison | `w2v2_15ep_noise` vs `w2v2_15ep` on the pooled-fold test clips at 10 dB and 5 dB (identical noise per clip, `support/noise_test.py`) and clean | The two runs differ only in the augmentation, so the difference isolates its effect; identical noise removes luck in the noise itself |
| H4 runs | `w2v2_3ep`, `w2v2_8ep_noise`, `w2v2_15ep_noise`, pooled-fold accuracy (the 3-epoch run has no noise; named as a limitation) | The three planned training lengths |
| H5 test | One-sided Mann–Whitney U, alternative: per-speaker WER on TenVoices-L2 > TenVoices-FSC, exact, α = 0.05; per-speaker WER = corpus WER over that speaker's clips | Unpaired speakers, small groups, a stated direction |
| Multiple comparisons | One primary test per hypothesis and dataset at α = 0.05, no correction; all other p-values (per-speaker Wilcoxon, exploratory model comparisons) are labelled exploratory | Each hypothesis has exactly one pre-declared test, so there is nothing to choose among afterwards; everything else is descriptive and marked as such |
| Bootstrap | 10,000 resamples of clips, percentile 95% interval, seed 42 | Enough resamples for stable interval ends; reproducible |

A caution that applies to every clip-level interval and test: clips of one speaker are related, and there are only 10 speakers per dataset. Clip-level intervals therefore describe these speakers well, and say less about new speakers; the per-fold spread and the per-speaker results are always shown next to them.

## 8. Model selection and leakage rules

- **Hyper-parameters and the best epoch are chosen on validation data only**, never on the test clips. Traditional models: every combination of the grid in `configs/config.yaml` is scored on the validation part and the best is tested once. wav2vec 2.0 family: the epoch with the best validation accuracy is kept.
- **No speaker is in more than one of training, validation and test within a fold** (unit-tested in `tests/test_make_splits.py`).
- **Noise-augmented copies are made from training clips only**; validation and test clips are never augmented during training.
- **Noise tests** add noise to the test clips only, after the model was trained and selected.
- **Feature scaling** is fitted on the training part of each split only.
- Settings are the same for every split and both datasets; nothing is tuned per fold by hand.

## 9. Reporting

- **Every hypothesis is reported whether it holds or not**, with its numbers, test and verdict from `results/hypotheses.csv`.
- **Every number in the report, README, poster and slides comes from a file in `results/`.**

| Shows | Table or figure | Made by |
|---|---|---|
| Every model, both protocols, both datasets, with intervals | `results/all_results.csv`, `images/all_results_table.png` | `python -m support.results_table` |
| H1, H2: seen vs unseen speakers | `seen_vs_unseen.png` in each member folder; `results/per_speaker_<dataset>.csv` | `python -m support.figures`, `support.results_table` |
| H3: accuracy vs noise level | `results/M1_tanvir/figures/noise_robustness_<dataset>.png` | `python -m support.figures --folder M1_tanvir` |
| H4: training length | Fine-tuning curves and the three accuracies in the results table | `support.figures`, `support.results_table` |
| H5: Whisper's errors per speaker and first language | `results/M1_tanvir/figures/whisper_errors.png`, `wer_per_speaker.csv`, `wer_per_l1.csv` | `support.whisper_asr`, `support.figures` |
| Where the errors are | `results/errors/<run>_<dataset>.csv` and `.md`; confusion matrices in each member folder | `python -m support.error_analysis`, `support.evaluate` |
| Verdicts | `results/hypotheses.csv` | `python -m support.hypotheses` |

## 10. Deviations

Changes to this plan after it was merged. None so far.

| Date | Change | Reason | Approved by |
|---|---|---|---|
| | | | |
