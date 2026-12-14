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
| `fsc:svm:unseen:accuracy` | 22.3% | `results/M4_shafil/svm/fsc/summary.json` |
| `fsc:w2v2_15ep_noise:unseen:accuracy` | 88.5% | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `fsc:whisper_small:unseen:accuracy` | 98.7% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `l2arctic:random_forest:unseen:accuracy` | 17.0% | `results/M1_tanvir/random_forest/l2arctic/summary.json` |
| `l2arctic:w2v2_15ep_noise:unseen:accuracy` | 30.8% | `results/M1_tanvir/w2v2_15ep_noise/l2arctic/summary.json` |
| `l2arctic:whisper_small:unseen:accuracy` | 99.6% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |
| `fsc:noise:w2v2_15ep:5` | 30.7% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `fsc:noise:w2v2_15ep_noise:5` | 74.5% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:clean_loss` | 4.3 | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:wer:whisper_small` | 3.9% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `l2arctic:wer:whisper_small` | 10.0% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |
| `table:results:fsc` | (table) | `results/all_results.csv` |
| `table:results:l2arctic` | (table) | `results/all_results.csv` |
| `fsc:knn:unseen:accuracy` | 7.5% | `results/M3_mahir/knn/fsc/summary.json` |
| `fsc:knn:random:accuracy` | 16.0% | `results/M3_mahir/knn/fsc/summary.json` |
| `fsc:random_forest:random:accuracy` | 31.0% | `results/M1_tanvir/random_forest/fsc/summary.json` |
| `l2arctic:knn:unseen:accuracy` | 8.2% | `results/M3_mahir/knn/l2arctic/summary.json` |
| `l2arctic:knn:random:accuracy` | 1.0% | `results/M3_mahir/knn/l2arctic/summary.json` |
| `l2arctic:svm:random:accuracy` | 11.0% | `results/M4_shafil/svm/l2arctic/summary.json` |
| `fsc:w2v2_untrained:unseen:accuracy` | 2.8% | `results/M4_shafil/w2v2_untrained/fsc/summary.json` |
| `l2arctic:w2v2_untrained:unseen:accuracy` | 3.0% | `results/M4_shafil/w2v2_untrained/l2arctic/summary.json` |
| `fsc:w2v2_probe:unseen:accuracy` | 60.5% | `results/M4_shafil/w2v2_probe/fsc/summary.json` |
| `l2arctic:w2v2_probe:unseen:accuracy` | 62.0% | `results/M4_shafil/w2v2_probe/l2arctic/summary.json` |
| `fsc:w2v2_15ep_noise:unseen:ci` | 86.4–90.4% | `results/all_results.csv` |
| `fsc:w2v2_15ep_noise:random:accuracy` | 100.0% | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `l2arctic:w2v2_15ep_noise:unseen:ci` | 26.8–35.0% | `results/all_results.csv` |
| `l2arctic:w2v2_15ep:unseen:accuracy` | 80.0% | `results/M1_tanvir/w2v2_15ep/l2arctic/summary.json` |
| `l2arctic:w2v2_15ep:unseen:ci` | 76.4–83.4% | `results/all_results.csv` |
| `l2arctic:w2v2_15ep_noise:final_loss` | 3.01 | `results/M1_tanvir/w2v2_15ep_noise/l2arctic/summary.json` |
| `l2arctic:w2v2_15ep:final_loss` | 2.65 | `results/M1_tanvir/w2v2_15ep/l2arctic/summary.json` |
| `fsc:w2v2_15ep_noise:final_loss` | 1.89 | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `h1:fsc:best` | SVM | `results/hypotheses.csv` |
| `h1:fsc:effect` | +66.2 | `results/hypotheses.csv` |
| `h1:fsc:p` | < 0.001 | `results/hypotheses.csv` |
| `h1:l2arctic:best` | Random Forest | `results/hypotheses.csv` |
| `h1:l2arctic:effect` | +13.8 | `results/hypotheses.csv` |
| `h1:l2arctic:p` | < 0.001 | `results/hypotheses.csv` |
| `fsc:svm:drop` | +8.2 | `results/all_results.csv` |
| `fsc:w2v2_15ep_noise:drop` | +11.5 | `results/all_results.csv` |
| `l2arctic:random_forest:drop` | −8.0 | `results/all_results.csv` |
| `l2arctic:w2v2_15ep_noise:drop` | +21.2 | `results/all_results.csv` |
| `fsc:svm:random:accuracy` | 30.5% | `results/M4_shafil/svm/fsc/summary.json` |
| `fsc:whisper_small:drop` | +0.3 | `results/all_results.csv` |
| `l2arctic:whisper_small:drop` | +0.4 | `results/all_results.csv` |
| `fsc:w2v2_3ep:unseen:accuracy` | 7.9% | `results/M3_mahir/w2v2_3ep/fsc/summary.json` |
| `fsc:w2v2_8ep_noise:unseen:accuracy` | 21.0% | `results/M2_rabbi/w2v2_8ep_noise/fsc/summary.json` |
| `fsc:w2v2_8ep_noise:stuck_folds` | 2 of 5 | `results/M2_rabbi/w2v2_8ep_noise/fsc/summary.json` |
| `fsc:w2v2_15ep_noise:late_folds` | 5 of 5 | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `l2arctic:w2v2_3ep:unseen:accuracy` | 4.4% | `results/M3_mahir/w2v2_3ep/l2arctic/summary.json` |
| `l2arctic:w2v2_8ep_noise:unseen:accuracy` | 13.4% | `results/M2_rabbi/w2v2_8ep_noise/l2arctic/summary.json` |
| `fsc:wavlm_15ep_noise:unseen:accuracy` | 33.6% | `results/M2_rabbi/wavlm_15ep_noise/fsc/summary.json` |
| `fsc:hubert_15ep_noise:unseen:accuracy` | TBD | not measured yet |
| `fsc:noise:w2v2_15ep_noise:10` | 82.1% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:w2v2_15ep:10` | 65.5% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `fsc:noise:w2v2_15ep_noise:clean` | 88.5% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:w2v2_15ep:clean` | 92.8% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `l2arctic:noise:w2v2_15ep_noise:10` | 27.8% | `results/M1_tanvir/noise/w2v2_15ep_noise_l2arctic.csv` |
| `l2arctic:noise:w2v2_15ep_noise:5` | 20.8% | `results/M1_tanvir/noise/w2v2_15ep_noise_l2arctic.csv` |
| `l2arctic:noise:w2v2_15ep:10` | 6.2% | `results/M1_tanvir/noise/w2v2_15ep_l2arctic.csv` |
| `l2arctic:noise:w2v2_15ep:5` | 2.6% | `results/M1_tanvir/noise/w2v2_15ep_l2arctic.csv` |
| `l2arctic:noise:clean_loss` | 49.2 | `results/M1_tanvir/noise/w2v2_15ep_noise_l2arctic.csv` |
| `l2arctic:noise:w2v2_15ep_noise:clean` | 30.8% | `results/M1_tanvir/noise/w2v2_15ep_noise_l2arctic.csv` |
| `l2arctic:noise:w2v2_15ep:clean` | 80.0% | `results/M1_tanvir/noise/w2v2_15ep_l2arctic.csv` |
| `fsc:noise:random_forest:20` | 4.9% | `results/M1_tanvir/noise/random_forest_fsc.csv` |
| `l2arctic:noise:random_forest:20` | 2.8% | `results/M1_tanvir/noise/random_forest_l2arctic.csv` |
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
| `fsc:wavlm_15ep_noise:fold_std` | 28.0 | `results/all_results.csv` |
| `fsc:w2v2_15ep:random:accuracy` | 85.5% | `results/M1_tanvir/w2v2_15ep/fsc/summary.json` |
| `fsc:w2v2_15ep:unseen:accuracy` | 92.8% | `results/M1_tanvir/w2v2_15ep/fsc/summary.json` |
| `demo:whisper_small` | 3/3 | `results/demo_check/shafil_voice_fsc.csv` |
| `demo:svm` | 0/3 | `results/demo_check/shafil_voice_fsc.csv` |
| `demo:w2v2_probe` | 0/3 | `results/demo_check/shafil_voice_fsc.csv` |
| `voices:english:n` | 6 | `results/demo_voices/system_voices.csv` |
| `voices:english:whisper_small` | 6/6 | `results/demo_voices/system_voices.csv` |
| `voices:english:w2v2_15ep` | 6/6 | `results/demo_voices/system_voices.csv` |
| `voices:english:random_forest` | 0/6 | `results/demo_voices/system_voices.csv` |
| `voices:any:n` | 8 | `results/demo_voices/system_voices.csv` |
| `voices:any:whisper_small` | 6/8 | `results/demo_voices/system_voices.csv` |
| `voices:any:w2v2_15ep` | 1/8 | `results/demo_voices/system_voices.csv` |
| `voices:any:random_forest` | 0/8 | `results/demo_voices/system_voices.csv` |
| `fsc:ms:w2v2_15ep_noise:mps` | 38.2 | `results/M1_tanvir/benchmark_fsc.csv` |
| `fsc:ms:w2v2_15ep_noise:cpu` | 74.9 | `results/M1_tanvir/benchmark_fsc.csv` |
| `fsc:size_mb:w2v2_15ep_noise` | 378 | `results/M1_tanvir/benchmark_fsc.csv` |
| `fsc:ms:random_forest:cpu` | 13.7 | `results/M1_tanvir/benchmark_fsc.csv` |
