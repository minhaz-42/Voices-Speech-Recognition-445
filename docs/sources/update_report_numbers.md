# Numbers in the report

Written by `python -m support.report --update`; do not edit by hand. Every number and table of `others/update_report.pdf` with the file it comes from.

| Placeholder | Value | Source |
|---|---|---|
| `course:title` | Speaker-Independent Spoken Phrase Recognition | `configs/config.yaml` |
| `course:subtitle` | A Comparative Study of MFCC Classifiers, Fine-Tuned wav2vec 2.0 and Zero-Shot Whisper | `configs/config.yaml` |
| `update:date` | 26 October 2026 | `support/report.py` |
| `course:code` | CSE445 | `configs/config.yaml` |
| `course:section` | 7 | `configs/config.yaml` |
| `course:group` | 6 | `configs/config.yaml` |
| `member:m1:id` | 2231047642 | `configs/config.yaml` |
| `member:m2:id` | 2321937642 | `configs/config.yaml` |
| `member:m4:id` | 2231927042 | `configs/config.yaml` |
| `member:m3:id` | 2232069642 | `configs/config.yaml` |
| `fsc:svm:unseen:accuracy` | 22.3% | `results/M4_shafil/svm/fsc/summary.json` |
| `fsc:w2v2_15ep_noise:unseen:accuracy` | 88.5% | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `fsc:whisper_small:unseen:accuracy` | 98.7% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `table:update:fsc` | (table) | `results/all_results.csv` |
| `fsc:random_forest:random:accuracy` | 31.0% | `results/M1_tanvir/random_forest/fsc/summary.json` |
| `fsc:svm:drop` | +8.2 | `results/all_results.csv` |
| `fsc:random_forest:drop` | +10.1 | `results/all_results.csv` |
| `fsc:xgboost:drop` | +5.1 | `results/all_results.csv` |
| `fsc:w2v2_probe:unseen:accuracy` | 60.5% | `results/M4_shafil/w2v2_probe/fsc/summary.json` |
| `fsc:w2v2_untrained:unseen:accuracy` | 2.8% | `results/M4_shafil/w2v2_untrained/fsc/summary.json` |
| `fsc:w2v2_8ep_noise:unseen:accuracy` | 21.0% | `results/M2_rabbi/w2v2_8ep_noise/fsc/summary.json` |
| `fsc:wavlm_15ep_noise:unseen:accuracy` | 33.6% | `results/M2_rabbi/wavlm_15ep_noise/fsc/summary.json` |
| `fsc:wer:whisper_small` | 3.9% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `fsc:noise:w2v2_15ep_noise:10` | 82.1% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:w2v2_15ep_noise:5` | 74.5% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:w2v2_15ep:10` | 65.5% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `fsc:noise:w2v2_15ep:5` | 30.7% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `fsc:noise:clean_loss` | 4.3 | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `table:noise:fsc` | (table) | `results/*/noise/` |
| `l2arctic:whisper_small:unseen:accuracy` | 99.6% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |
| `l2arctic:wer:whisper_small` | 10.0% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |
| `l2arctic:random_forest:unseen:accuracy` | 17.0% | `results/M1_tanvir/random_forest/l2arctic/summary.json` |
| `fsc:ms:w2v2_15ep_noise:mps` | 38.2 | `results/M1_tanvir/benchmark_fsc.csv` |
| `fsc:ms:w2v2_15ep_noise:cpu` | 74.9 | `results/M1_tanvir/benchmark_fsc.csv` |
