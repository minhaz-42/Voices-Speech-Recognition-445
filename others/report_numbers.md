# Numbers in the report

Written by `python -m support.report`; do not edit by hand. Every number and table of `others/final_report.pdf` with the file it comes from.

| Placeholder | Value | Source |
|---|---|---|
| `course:code` | CSE445 | `configs/config.yaml` |
| `course:section` | 7 | `configs/config.yaml` |
| `course:group` | 6 | `configs/config.yaml` |
| `member:m1:id` | 2231047642 | `configs/config.yaml` |
| `member:m2:id` | 2321937642 | `configs/config.yaml` |
| `member:m4:id` | 2231927042 | `configs/config.yaml` |
| `member:m3:id` | 2232069642 | `configs/config.yaml` |
| `table:results:fsc` | (table) | `results/all_results.csv` |
| `table:results:l2arctic` | (table) | `results/all_results.csv` |
| `fsc:knn:unseen:accuracy` | 7.5% | `results/M3_mahir/knn/fsc/summary.json` |
| `fsc:svm:unseen:accuracy` | 22.3% | `results/M4_shafil/svm/fsc/summary.json` |
| `fsc:knn:random:accuracy` | 16.0% | `results/M3_mahir/knn/fsc/summary.json` |
| `fsc:random_forest:random:accuracy` | 31.0% | `results/M1_tanvir/random_forest/fsc/summary.json` |
| `fsc:w2v2_untrained:unseen:accuracy` | 2.8% | `results/M4_shafil/w2v2_untrained/fsc/summary.json` |
| `l2arctic:w2v2_untrained:unseen:accuracy` | 3.0% | `results/M4_shafil/w2v2_untrained/l2arctic/summary.json` |
| `fsc:w2v2_probe:unseen:accuracy` | 60.5% | `results/M4_shafil/w2v2_probe/fsc/summary.json` |
| `l2arctic:w2v2_probe:unseen:accuracy` | 62.0% | `results/M4_shafil/w2v2_probe/l2arctic/summary.json` |
| `fsc:whisper_small:unseen:accuracy` | 98.7% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `l2arctic:whisper_small:unseen:accuracy` | 99.6% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |
| `fsc:wer:whisper_small` | 3.9% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `l2arctic:wer:whisper_small` | 10.0% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |
| `fsc:cer:whisper_small` | 1.2% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `l2arctic:cer:whisper_small` | 6.1% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |
| `fsc:wer_median` | 3.9% | `results/M1_tanvir/whisper_small/fsc/wer_per_speaker.csv` |
| `fsc:wer_min` | 2.0% | `results/M1_tanvir/whisper_small/fsc/wer_per_speaker.csv` |
| `fsc:wer_max` | 5.9% | `results/M1_tanvir/whisper_small/fsc/wer_per_speaker.csv` |
| `l2arctic:wer_median` | 8.1% | `results/M1_tanvir/whisper_small/l2arctic/wer_per_speaker.csv` |
| `l2arctic:wer_min` | 3.8% | `results/M1_tanvir/whisper_small/l2arctic/wer_per_speaker.csv` |
| `l2arctic:wer_max` | 24.8% | `results/M1_tanvir/whisper_small/l2arctic/wer_per_speaker.csv` |
| `h5:p` | 0.003 | `results/hypotheses.csv` |
| `l2arctic:wer_l1:hindi` | 4.0% | `results/M1_tanvir/whisper_small/l2arctic/wer_per_l1.csv` |
| `l2arctic:wer_l1:korean` | 4.4% | `results/M1_tanvir/whisper_small/l2arctic/wer_per_l1.csv` |
| `l2arctic:wer_l1:spanish` | 11.2% | `results/M1_tanvir/whisper_small/l2arctic/wer_per_l1.csv` |
| `l2arctic:wer_l1:mandarin` | 13.7% | `results/M1_tanvir/whisper_small/l2arctic/wer_per_l1.csv` |
| `l2arctic:wer_l1:vietnamese` | 16.8% | `results/M1_tanvir/whisper_small/l2arctic/wer_per_l1.csv` |
| `table:hypotheses` | (table) | `results/hypotheses.csv` |
| `errors:fsc:w2v2_15ep_noise:n` | 115 | `results/errors/w2v2_15ep_noise_fsc.csv` |
| `errors:fsc:w2v2_15ep_noise:same_category` | 33.0% | `results/errors/w2v2_15ep_noise_fsc.csv` |
| `errors:fsc:w2v2_15ep_noise:speaker_min` | 70.0% | `results/errors/w2v2_15ep_noise_fsc.csv` |
| `errors:fsc:w2v2_15ep_noise:speaker_max` | 96.0% | `results/errors/w2v2_15ep_noise_fsc.csv` |
| `errors:fsc:knn:n` | 925 | `results/errors/knn_fsc.csv` |
| `errors:fsc:whisper_small:n` | 13 | `results/errors/whisper_small_fsc.csv` |
| `table:pairs:fsc:w2v2_15ep_noise` | (table) | `results/errors/w2v2_15ep_noise_fsc.csv` |
| `demo:whisper_small` | 3/3 | `results/demo_check/shafil_voice_fsc.csv` |
| `demo:svm` | 0/3 | `results/demo_check/shafil_voice_fsc.csv` |
| `demo:w2v2_probe` | 0/3 | `results/demo_check/shafil_voice_fsc.csv` |
| `fsc:ms:w2v2_15ep_noise:mps` | 38.2 | `results/M1_tanvir/benchmark_fsc.csv` |
| `fsc:ms:w2v2_15ep_noise:cpu` | 74.9 | `results/M1_tanvir/benchmark_fsc.csv` |
| `fsc:size_mb:w2v2_15ep_noise` | 378 | `results/M1_tanvir/benchmark_fsc.csv` |
| `fsc:ms:random_forest:cpu` | 13.7 | `results/M1_tanvir/benchmark_fsc.csv` |
