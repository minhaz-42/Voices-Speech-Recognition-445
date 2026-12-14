# others/

Final deliverables that are not code. The course manual asks for these five files in this folder:

| File | What |
|---|---|
| `final_report.pdf` | The 8-page final report (T25): `python -m support.report` |
| `final_presentation.pptx` | The final presentation (T27, T28): `python -m support.slides_pptx` |
| `demo_video.mp4` | The one-minute demo video of Earshot (T27); committed here because the course asks for it (58 s, 0.8 MB) |
| `update_report.pdf` | The two-page project update report (12th class) |
| `update_presentation.pptx` | The project update presentation (12th class) |

Sources and generated files:

- `poster.html`: the poster source (**T39**, **T27**, M4); its rendered image is `images/poster.png`, shown at the top of the README,
- the report (**T25**, M1),
- the slides and the 1-minute demo video (**T27**, M4).

### Results poster and slides (T27)

Numbers are never typed by hand. The templates `poster_results.template.html` and `slides.template.html` contain placeholders such as `{{fsc:svm:unseen:accuracy}}`; one command fills them from `results/` and renders them:

```bash
python -m support.visualization --results results --out images   # the results figures the slides use
python -m support.presentation                                    # poster_results.html -> images/poster_results.png,
                                                                  # slides.html -> slides.pdf, and the checklist below
```

Edit the templates, never `poster_results.html` or `slides.html`. A run that is not merged yet shows `TBD`; rerun both commands after every merge (T28). The 1-minute demo video `demo_video.mp4` (58 s, with sound) is recorded from the running demo website, Earshot, by the scripts in `demo_video/`; `demo_video_script.md` explains how it is made.

Larger media (high-resolution exports) are attached to the GitHub Release instead of being committed.

<!-- numbers checklist: written by python -m support.presentation -->

### Numbers checklist (generated, do not edit by hand)

**poster_results.html → images/poster_results.png**

| Placeholder | Value | Source |
|---|---|---|
| `fsc:svm:unseen:accuracy` | 22.3% | `results/M4_shafil/svm/fsc/summary.json` |
| `demo:svm` | 0/3 | `results/demo_check/shafil_voice_fsc.csv` |
| `demo:w2v2_probe` | 0/3 | `results/demo_check/shafil_voice_fsc.csv` |
| `demo:whisper_small` | 3/3 | `results/demo_check/shafil_voice_fsc.csv` |
| `fsc:w2v2_untrained:unseen:accuracy` | 2.8% | `results/M4_shafil/w2v2_untrained/fsc/summary.json` |
| `fsc:xgboost:unseen:accuracy` | 16.9% | `results/M2_rabbi/xgboost/fsc/summary.json` |
| `fsc:knn:unseen:accuracy` | 7.5% | `results/M3_mahir/knn/fsc/summary.json` |
| `fsc:random_forest:unseen:accuracy` | 20.9% | `results/M1_tanvir/random_forest/fsc/summary.json` |
| `fsc:w2v2_3ep:unseen:accuracy` | 7.9% | `results/M3_mahir/w2v2_3ep/fsc/summary.json` |
| `fsc:w2v2_8ep_noise:unseen:accuracy` | 21.0% | `results/M2_rabbi/w2v2_8ep_noise/fsc/summary.json` |
| `fsc:wavlm_15ep_noise:unseen:accuracy` | 33.6% | `results/M2_rabbi/wavlm_15ep_noise/fsc/summary.json` |
| `fsc:hubert_15ep_noise:unseen:accuracy` | TBD | not merged yet |
| `fsc:w2v2_probe:unseen:accuracy` | 60.5% | `results/M4_shafil/w2v2_probe/fsc/summary.json` |
| `fsc:w2v2_15ep_noise:unseen:accuracy` | 88.5% | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `fsc:w2v2_15ep:unseen:accuracy` | 92.8% | `results/M1_tanvir/w2v2_15ep/fsc/summary.json` |
| `fsc:whisper_small:unseen:accuracy` | 98.7% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `fsc:svm:random:accuracy` | 30.5% | `results/M4_shafil/svm/fsc/summary.json` |
| `fsc:random_forest:random:accuracy` | 31.0% | `results/M1_tanvir/random_forest/fsc/summary.json` |
| `fsc:w2v2_probe:random:accuracy` | 69.5% | `results/M4_shafil/w2v2_probe/fsc/summary.json` |
| `fsc:w2v2_15ep_noise:random:accuracy` | 100.0% | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `fsc:whisper_small:random:accuracy` | 99.0% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `fsc:noise:random_forest:clean` | 20.9% | `results/M1_tanvir/noise/random_forest_fsc.csv` |
| `fsc:noise:random_forest:20` | 4.9% | `results/M1_tanvir/noise/random_forest_fsc.csv` |
| `fsc:noise:random_forest:10` | 2.3% | `results/M1_tanvir/noise/random_forest_fsc.csv` |
| `fsc:noise:random_forest:5` | 2.2% | `results/M1_tanvir/noise/random_forest_fsc.csv` |
| `fsc:noise:w2v2_15ep:clean` | 92.8% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `fsc:noise:w2v2_15ep:20` | 92.1% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `fsc:noise:w2v2_15ep:10` | 65.5% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `fsc:noise:w2v2_15ep:5` | 30.7% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `fsc:noise:w2v2_15ep_noise:clean` | 88.5% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:w2v2_15ep_noise:20` | 86.8% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:w2v2_15ep_noise:10` | 82.1% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:w2v2_15ep_noise:5` | 74.5% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `l2arctic:random_forest:unseen:accuracy` | 17.0% | `results/M1_tanvir/random_forest/l2arctic/summary.json` |
| `l2arctic:whisper_small:unseen:accuracy` | 99.6% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |
| `fsc:wer:whisper_small` | 3.9% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `l2arctic:wer:whisper_small` | 10.0% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |

**slides.html → others/slides.pdf**

| Placeholder | Value | Source |
|---|---|---|
| `course:group` | 6 | `configs/config.yaml` |
| `course:code` | CSE445 | `configs/config.yaml` |
| `course:section` | 7 | `configs/config.yaml` |
| `fsc:svm:unseen:accuracy` | 22.3% | `results/M4_shafil/svm/fsc/summary.json` |
| `fsc:w2v2_15ep_noise:unseen:accuracy` | 88.5% | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `fsc:whisper_small:unseen:accuracy` | 98.7% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `l2arctic:random_forest:unseen:accuracy` | 17.0% | `results/M1_tanvir/random_forest/l2arctic/summary.json` |
| `l2arctic:w2v2_15ep_noise:unseen:accuracy` | 30.8% | `results/M1_tanvir/w2v2_15ep_noise/l2arctic/summary.json` |
| `l2arctic:whisper_small:unseen:accuracy` | 99.6% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |
| `fsc:noise:w2v2_15ep_noise:clean` | 88.5% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:w2v2_15ep_noise:5` | 74.5% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:w2v2_15ep:clean` | 92.8% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `fsc:noise:w2v2_15ep:5` | 30.7% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `fsc:noise:random_forest:clean` | 20.9% | `results/M1_tanvir/noise/random_forest_fsc.csv` |
| `fsc:noise:random_forest:5` | 2.2% | `results/M1_tanvir/noise/random_forest_fsc.csv` |
| `fsc:w2v2_3ep:unseen:accuracy` | 7.9% | `results/M3_mahir/w2v2_3ep/fsc/summary.json` |
| `fsc:w2v2_8ep_noise:unseen:accuracy` | 21.0% | `results/M2_rabbi/w2v2_8ep_noise/fsc/summary.json` |
| `h4:fsc:verdict` | does not hold | `results/hypotheses.csv` |
| `h4:l2arctic:verdict` | not yet computable | `results/hypotheses.csv` |
| `fsc:xgboost:unseen:accuracy` | 16.9% | `results/M2_rabbi/xgboost/fsc/summary.json` |
| `fsc:wavlm_15ep_noise:unseen:accuracy` | 33.6% | `results/M2_rabbi/wavlm_15ep_noise/fsc/summary.json` |
| `fsc:hubert_15ep_noise:unseen:accuracy` | TBD | not merged yet |
| `fsc:svm:random:accuracy` | 30.5% | `results/M4_shafil/svm/fsc/summary.json` |
| `fsc:svm:drop` | +8.2 | `results/all_results.csv` |
| `fsc:random_forest:random:accuracy` | 31.0% | `results/M1_tanvir/random_forest/fsc/summary.json` |
| `fsc:random_forest:unseen:accuracy` | 20.9% | `results/M1_tanvir/random_forest/fsc/summary.json` |
| `fsc:random_forest:drop` | +10.1 | `results/all_results.csv` |
| `fsc:w2v2_15ep_noise:random:accuracy` | 100.0% | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `fsc:w2v2_15ep_noise:drop` | +11.5 | `results/all_results.csv` |
| `fsc:whisper_small:random:accuracy` | 99.0% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `fsc:whisper_small:drop` | +0.3 | `results/all_results.csv` |
| `h1:fsc:verdict` | holds | `results/hypotheses.csv` |
| `h1:l2arctic:verdict` | does not hold | `results/hypotheses.csv` |
| `h2:fsc:verdict` | does not hold | `results/hypotheses.csv` |
| `h2:l2arctic:verdict` | does not hold | `results/hypotheses.csv` |
| `h3:fsc:verdict` | does not hold | `results/hypotheses.csv` |
| `h3:l2arctic:verdict` | not yet computable | `results/hypotheses.csv` |
| `h5:verdict` | holds | `results/hypotheses.csv` |
| `h5:p` | 0.003 | `results/hypotheses.csv` |
| `fsc:w2v2_untrained:unseen:accuracy` | 2.8% | `results/M4_shafil/w2v2_untrained/fsc/summary.json` |
| `fsc:w2v2_probe:unseen:accuracy` | 60.5% | `results/M4_shafil/w2v2_probe/fsc/summary.json` |
| `voices:english:n` | 6 | `results/demo_voices/system_voices.csv` |
| `voices:english:whisper_small` | 6/6 | `results/demo_voices/system_voices.csv` |
| `voices:english:w2v2_15ep` | 6/6 | `results/demo_voices/system_voices.csv` |
| `voices:english:random_forest` | 0/6 | `results/demo_voices/system_voices.csv` |
| `voices:any:n` | 8 | `results/demo_voices/system_voices.csv` |
| `voices:any:whisper_small` | 6/8 | `results/demo_voices/system_voices.csv` |
| `voices:any:w2v2_15ep` | 1/8 | `results/demo_voices/system_voices.csv` |
| `voices:any:random_forest` | 0/8 | `results/demo_voices/system_voices.csv` |
| `fsc:wer:whisper_small` | 3.9% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `l2arctic:wer:whisper_small` | 10.0% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |

<!-- end of numbers checklist -->
