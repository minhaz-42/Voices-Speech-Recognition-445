# Mahir Ahmed (M3)

Analysis plan, statistics, results table, hypothesis tests, error analysis

| | |
|---|---|
| **Models** | k-NN · wav2vec 2.0 3 epochs · HuBERT Base 15 epochs + noise |
| **GitHub** | – |
| **Branch** | `dev_mahir` |
| **Working page** | [docs/team/M3_mahir.md](../docs/team/M3_mahir.md) (task cards, weekly faculty update, handoff log) |
| **In numbers** | 9 tasks done, 0 in progress · 0 commits · 3 runs with results · 0 files created |

## Tasks

From the task board [docs/STATUS.md](../docs/STATUS.md): ✅ done and merged · 🟡 in progress · ⬜ to do.

| ID | Task | Status | Done by · date |
|---|---|---|---|
| T10 | `docs/ANALYSIS_PLAN.md`: the full analysis, consistent with the *Frozen analysis decisions* in PROJECT_PLAN.md (it no longer gates any run) | ✅ | Tanvir (for M3) · 2026-12-14 |
| T33 | `support/stats.py`: bootstrap CI, McNemar, Wilcoxon, Mann–Whitney + hand-computed tests | ✅ | Tanvir (for M3) · 2026-12-14 |
| T37 | Literature notes: MFCC, classical classifiers, speaker-independent evaluation | ✅ | Tanvir (for M3) · 2026-12-14 |
| T13 | **k-NN** with the shared runner → `results/M3_mahir/knn/fsc/` | ✅ | Tanvir (for M3) · 2026-12-14 |
| T17 | **wav2vec 2.0, 3 epochs** (no noise) → `results/M3_mahir/w2v2_3ep/fsc/` | ✅ | Tanvir (for M3) · 2026-12-14 |
| T45 | **HuBERT Base, 15 epochs + white noise** (same script, `--model facebook/hubert-base-ls960`) → `results/M3_mahir/hubert_15ep_noise/fsc/` | ✅ | Tanvir (for M3) · 2026-12-14 |
| T20 | `support/results_table.py`: every run in `results/` → `results/all_results.csv` + table image; seen vs unseen speakers, per speaker, bootstrap CIs; tested on synthetic and your own runs | ✅ | Tanvir (for M3) · 2026-12-14 |
| T34 | `support/error_analysis.py`: most-confused phrase pairs, accuracy per phrase category and speaker, for any run; write-up for your own runs → `results/errors/` | ✅ | Tanvir (for M3) · 2026-12-14 |
| T40 | `support/hypotheses.py`: H1–H5 exactly as frozen, from whatever runs exist → `results/hypotheses.csv`; tested on synthetic results (M1 runs it on all results in T24) | ✅ | Tanvir (for M3) · 2026-12-14 |

## Results

Each run in detail (model, how it was trained, every split, accuracy per speaker, confusion matrices): [results/M3_mahir/RUNS.md](../results/M3_mahir/RUNS.md)

Unseen speakers: speaker-independent 5-fold cross-validation (the headline). Random split: 80 / 20, the test speakers were also heard in training.

| Run | Dataset | Accuracy, unseen speakers | Macro F1, unseen | Accuracy, random split | Macro F1, random | Source |
|---|---|---:|---:|---:|---:|---|
| k-NN | TenVoices-FSC | 7.5% | 0.067 | 16.0% | 0.160 | [summary.json](../results/M3_mahir/knn/fsc/summary.json) |
| k-NN | TenVoices-L2 | 8.2% | 0.072 | 1.0% | 0.013 | [summary.json](../results/M3_mahir/knn/l2arctic/summary.json) |
| wav2vec 2.0, 3 epochs | TenVoices-FSC | 7.9% | 0.044 | 2.0% | 0.001 | [summary.json](../results/M3_mahir/w2v2_3ep/fsc/summary.json) |
| wav2vec 2.0, 3 epochs | TenVoices-L2 | 4.4% | 0.020 | 3.0% | 0.006 | [summary.json](../results/M3_mahir/w2v2_3ep/l2arctic/summary.json) |
| HuBERT Base, 15 epochs + noise | TenVoices-FSC | 54.7% | 0.524 | 54.5% | 0.477 | [summary.json](../results/M3_mahir/hubert_15ep_noise/fsc/summary.json) |
| HuBERT Base, 15 epochs + noise | TenVoices-L2 | 27.0% | 0.221 | 30.0% | 0.230 | [summary.json](../results/M3_mahir/hubert_15ep_noise/l2arctic/summary.json) |

## Files

*No files created by Mahir yet.*

## Commits

*Mahir's git user name is not known yet, so no commits are listed.*

---

Written by `python -m support.contributions` from the repository; do not edit by hand. Overview of the team: [README.md](README.md)
