# docs/sources/

The sources of the files in [`others/`](../../others/): the five the course manual asks for, plus a PDF copy of each presentation (for showing it on any computer):

| File in `others/` | What | Written by | Source here |
|---|---|---|---|
| `final_report.pdf` | The 8-page final report (T25) | `python -m support.report` | `report.template.html` |
| `final_presentation.pptx` | The final presentation (T27, T28) | `python -m support.presentation`, then `python -m support.slides_pptx` | `slides.template.html` |
| `final_presentation.pdf` | The same slides as a PDF | `python -m support.slides_pptx` (a copy of `slides.pdf`) | `slides.template.html` |
| `update_report.pdf` | The two-page project update report | `python -m support.report --update` | `update_report.template.html` |
| `update_presentation.pptx` | The project update presentation (4 minutes, one slide per member) | `python -m support.presentation`, then `python -m support.slides_pptx --update` | `update_slides.template.html` |
| `update_presentation.pdf` | The same slides as a PDF | `python -m support.slides_pptx --update` (a copy of `update_slides.pdf`) | `update_slides.template.html` |
| `demo_video.mp4` | The one-minute video of the demo website on real voices, narrated by an ElevenLabs voice (59.5 s, 1.7 MB) | the scripts in `demo_video/` | `demo_video_script.md` |

Numbers are never typed by hand. Every `*.template.html` contains placeholders such as `{{fsc:svm:unseen:accuracy}}`; the commands above fill them from `results/` and `configs/config.yaml`, write the filled page next to the template (`report.html`, `slides.html`, …) and render it. **Edit the templates, never the filled pages.** A run that does not exist yet shows `TBD`.

- **Reports.** `report_numbers.md` and `update_report_numbers.md` list every number of each report with the file it comes from.
- **Project update.** The update report and the update slides describe the repository on 26 October 2026 and use only the runs that were merged by then (`UPDATE_RUNS` in `support/report.py`; their result files have not changed since). A test checks that the two templates refer to no later run.
- **Slides.** `slides.pdf` and `update_slides.pdf` are the rendered slides; the PPTX files are made from them, one picture per slide, so they always show the same slides, and a copy of each PDF is put next to its PPTX. The PPTX files are kept plain (16:9, one picture per slide, no speaker-notes pages) so that PowerPoint, Keynote, Google Slides and LibreOffice all open them.
- **Posters.** `poster.html` is the planning poster (rendered image: `images/poster.png`); `poster_results.template.html` is the results poster (`images/poster_results.png`), filled by `python -m support.presentation`.
- **Presentation script.** `presentation_script.html`: the words for each member's part of the final slides (about 2 minutes each), with short answers to likely questions; every number matches the slides. Render it with headless Chrome (`support.presentation.render`).
- **Demo video.** `demo_video/` downloads the real voices, records the running demo website and cuts the video; `demo_video_script.md` explains how.

```bash
python -m support.visualization --results results --out images   # the results figures the poster uses
python -m support.report_figures                                  # the figures of the report
python -m support.report && python -m support.report --update     # both reports
python -m support.presentation                                    # poster, final slides, update slides, checklist below
python -m support.slides_pptx && python -m support.slides_pptx --update   # both PPTX files and their PDF copies
```

<!-- numbers checklist: written by python -m support.presentation -->

### Numbers checklist (generated, do not edit by hand)

**poster_results.html → images/poster_results.png**

| Placeholder | Value | Source |
|---|---|---|
| `course:title` | Speaker-Independent Spoken Phrase Recognition | `configs/config.yaml` |
| `course:subtitle` | A Comparative Study of MFCC Classifiers, Fine-Tuned wav2vec 2.0 and Zero-Shot Whisper | `configs/config.yaml` |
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
| `fsc:hubert_15ep_noise:unseen:accuracy` | 54.7% | `results/M3_mahir/hubert_15ep_noise/fsc/summary.json` |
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

**slides.html → docs/sources/slides.pdf**

| Placeholder | Value | Source |
|---|---|---|
| `course:title` | Speaker-Independent Spoken Phrase Recognition | `configs/config.yaml` |
| `course:subtitle` | A Comparative Study of MFCC Classifiers, Fine-Tuned wav2vec 2.0 and Zero-Shot Whisper | `configs/config.yaml` |
| `course:group` | 6 | `configs/config.yaml` |
| `course:code` | CSE445 | `configs/config.yaml` |
| `course:section` | 7 | `configs/config.yaml` |
| `member:m1:id` | 2231047642 | `configs/config.yaml` |
| `member:m2:id` | 2321937642 | `configs/config.yaml` |
| `member:m3:id` | 2232069642 | `configs/config.yaml` |
| `member:m4:id` | 2231927042 | `configs/config.yaml` |
| `fsc:knn:unseen:accuracy` | 7.5% | `results/M3_mahir/knn/fsc/summary.json` |
| `fsc:xgboost:unseen:accuracy` | 16.9% | `results/M2_rabbi/xgboost/fsc/summary.json` |
| `fsc:random_forest:unseen:accuracy` | 20.9% | `results/M1_tanvir/random_forest/fsc/summary.json` |
| `fsc:svm:unseen:accuracy` | 22.3% | `results/M4_shafil/svm/fsc/summary.json` |
| `fsc:svm:random:accuracy` | 30.5% | `results/M4_shafil/svm/fsc/summary.json` |
| `fsc:noise:random_forest:clean` | 20.9% | `results/M1_tanvir/noise/random_forest_fsc.csv` |
| `fsc:noise:random_forest:5` | 2.2% | `results/M1_tanvir/noise/random_forest_fsc.csv` |
| `fsc:w2v2_untrained:unseen:accuracy` | 2.8% | `results/M4_shafil/w2v2_untrained/fsc/summary.json` |
| `fsc:w2v2_probe:unseen:accuracy` | 60.5% | `results/M4_shafil/w2v2_probe/fsc/summary.json` |
| `fsc:w2v2_15ep_noise:unseen:accuracy` | 88.5% | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `fsc:w2v2_3ep:unseen:accuracy` | 7.9% | `results/M3_mahir/w2v2_3ep/fsc/summary.json` |
| `fsc:w2v2_8ep_noise:unseen:accuracy` | 21.0% | `results/M2_rabbi/w2v2_8ep_noise/fsc/summary.json` |
| `fsc:random_forest:random:accuracy` | 31.0% | `results/M1_tanvir/random_forest/fsc/summary.json` |
| `fsc:w2v2_probe:random:accuracy` | 69.5% | `results/M4_shafil/w2v2_probe/fsc/summary.json` |
| `fsc:w2v2_15ep_noise:random:accuracy` | 100.0% | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `fsc:w2v2_15ep:random:accuracy` | 85.5% | `results/M1_tanvir/w2v2_15ep/fsc/summary.json` |
| `fsc:w2v2_15ep:unseen:accuracy` | 92.8% | `results/M1_tanvir/w2v2_15ep/fsc/summary.json` |
| `fsc:whisper_small:random:accuracy` | 99.0% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `fsc:whisper_small:unseen:accuracy` | 98.7% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `fsc:w2v2_15ep_noise:unseen:macro_f1` | 0.881 | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `l2arctic:whisper_small:unseen:accuracy` | 99.6% | `results/M1_tanvir/whisper_small/l2arctic/summary.json` |
| `l2arctic:w2v2_15ep:unseen:accuracy` | 80.0% | `results/M1_tanvir/w2v2_15ep/l2arctic/summary.json` |
| `l2arctic:random_forest:unseen:accuracy` | 17.0% | `results/M1_tanvir/random_forest/l2arctic/summary.json` |
| `fsc:noise:w2v2_15ep_noise:5` | 74.5% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:w2v2_15ep:5` | 30.7% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |

**update_slides.html → docs/sources/update_slides.pdf**

| Placeholder | Value | Source |
|---|---|---|
| `course:title` | Speaker-Independent Spoken Phrase Recognition | `configs/config.yaml` |
| `course:subtitle` | A Comparative Study of MFCC Classifiers, Fine-Tuned wav2vec 2.0 and Zero-Shot Whisper | `configs/config.yaml` |
| `course:group` | 6 | `configs/config.yaml` |
| `course:code` | CSE445 | `configs/config.yaml` |
| `course:section` | 7 | `configs/config.yaml` |
| `update:date` | 26 October 2026 | `support/report.py` |
| `fsc:svm:unseen:accuracy` | 22.3% | `results/M4_shafil/svm/fsc/summary.json` |
| `fsc:w2v2_untrained:unseen:accuracy` | 2.8% | `results/M4_shafil/w2v2_untrained/fsc/summary.json` |
| `fsc:w2v2_15ep_noise:unseen:accuracy` | 88.5% | `results/M1_tanvir/w2v2_15ep_noise/fsc/summary.json` |
| `fsc:noise:w2v2_15ep_noise:5` | 74.5% | `results/M1_tanvir/noise/w2v2_15ep_noise_fsc.csv` |
| `fsc:noise:w2v2_15ep:5` | 30.7% | `results/M1_tanvir/noise/w2v2_15ep_fsc.csv` |
| `fsc:whisper_small:unseen:accuracy` | 98.7% | `results/M1_tanvir/whisper_small/fsc/summary.json` |
| `fsc:w2v2_8ep_noise:unseen:accuracy` | 21.0% | `results/M2_rabbi/w2v2_8ep_noise/fsc/summary.json` |
| `fsc:wavlm_15ep_noise:unseen:accuracy` | 33.6% | `results/M2_rabbi/wavlm_15ep_noise/fsc/summary.json` |
| `fsc:xgboost:unseen:accuracy` | 16.9% | `results/M2_rabbi/xgboost/fsc/summary.json` |
| `fsc:w2v2_probe:unseen:accuracy` | 60.5% | `results/M4_shafil/w2v2_probe/fsc/summary.json` |
| `demo:whisper_small` | 3/3 | `results/demo_check/shafil_voice_fsc.csv` |
| `demo:svm` | 0/3 | `results/demo_check/shafil_voice_fsc.csv` |

<!-- end of numbers checklist -->
