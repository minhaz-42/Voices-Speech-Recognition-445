# 📋 TenVoices: Status Board

> **Source of truth for what is merged into `main`.** Only M1 edits this file; members record their progress on their own page in [docs/team/](team/) and M1 copies it here when merging (rules in [AGENTS.md](../AGENTS.md)). Every task's card is at the end of its owner's page.
> **Legend:** ⬜ to do · 🟡 in progress · ✅ done and merged · ✖ cancelled · 👤 needs a person (dataset access, listening, video)

**Nobody waits for anyone.** Every member task below depends only on work that is already merged (shared code ✅, TenVoices-FSC subsets and splits ✅) or on the member's own earlier tasks. Work that needs everyone's results is split: members write and test the code; the lead runs it once on all merged results at the end (T24). TenVoices-L2 is prepared and run by the lead (T47).

**Current phase:** complete: every run on both datasets is in `results/`, the analysis is run on all of them, and the report, presentations and demo video are in `others/`. Feature freeze (T24) on 2026-12-15, tagged `v1.0`.
**Next up:** 👤 the team submits (T28): the five files in `others/` (the PDF copies of the two presentations are there for showing them anywhere) and the repository link; every member rehearses their part of the presentation with the script (`docs/sources/presentation_script.html`, about 2 minutes each). No task is open.
**Last updated:** 2026-12-15 by Tanvir Ahmed (M1)

## 👥 Team

| Slot | Member | Branch | Traditional model | Deep-learning runs | Main workstream |
|---|---|---|---|---|---|
| M1 | [Tanvir Ahmed](team/M1_tanvir.md) (lead, merges) | `main` | Random Forest | wav2vec 2.0 15 epochs with and without noise, Whisper zero-shot | Data preparation, shared code, Whisper, noise tests, inference, TenVoices-L2, final aggregation |
| M2 | [Md. Shahriar Rakib Rabbi](team/M2_rabbi.md) | `dev_shahriar` (merged) | XGBoost | wav2vec 2.0 8 epochs + noise, **WavLM Base+** 15 epochs + noise | Datasheet, listen-check, dataset statistics, subset release |
| M3 | [Mahir Ahmed](team/M3_mahir.md) | `dev_mahir` | k-NN | wav2vec 2.0 3 epochs, **HuBERT Base** 15 epochs + noise | Analysis plan, statistics, results table, hypothesis tests, error analysis |
| M4 | [Shafil Ahmed](team/M4_shafil.md) | `dev_shafil` | SVM | Untrained baseline, **linear probe** on frozen wav2vec 2.0 | Visualisation, demo app, poster, slides, video |

## 💬 How to work

Use whatever you have: Claude Code, another AI assistant, or no assistant at all. The steps and the result are the same.

**Members (M2–M4)**
- **With an assistant that works in the repository** (Claude Code, Codex, Cursor, Copilot, Gemini CLI, …): say *"I'm Mahir (M3). What is completed? Then complete my next tasks."* It follows [AGENTS.md](../AGENTS.md), works on your branch and, when you say *"Wrap up and push"*, updates your progress file and faculty update, commits, pushes and opens a pull request.
- **With a chat assistant (ChatGPT, Gemini, …) or by hand:** follow [CONTRIBUTING.md](CONTRIBUTING.md). It has the git commands, a ready-made prompt, and the list of files to give the assistant for each task card.
- **Running a model:** [docs/RUNS.md](RUNS.md) shows how to get the audio and run any model on TenVoices-FSC, locally or on Colab.
- Either way, tell Tanvir which tasks are ready to merge.

**Lead (M1)**
1. Your own tasks work the same way, directly on `main`.
2. When a member's branch is ready: *"Merge dev_mahir."* The merge routine is in [AGENTS.md](../AGENTS.md).

A task is ✅ here once it is merged. Finished work that is not merged yet shows ✅ on the member's page, and counts as done for that member's own next tasks.

## 🗂️ Task Board

Runs are done when their results for TenVoices-FSC (random split + 5 folds) are in the member's folder, `results/<slot>_<name>/<run>/fsc/`. The same command for TenVoices-L2 is run by M1 in T47.

### M2 · Rabbi

| ID | Task (→ done when) | Depends on | Status | Done by · date |
|---|---|---|---|---|
| T12 | **XGBoost** with the shared runner → `results/M2_rabbi/xgboost/fsc/` | — | ✅ | Rabbi · 2026-10-20 |
| T16 | **wav2vec 2.0, 8 epochs + white noise** → `results/M2_rabbi/w2v2_8ep_noise/fsc/` | — | ✅ | Rabbi · 2026-10-20 |
| T44 | **WavLM Base+, 15 epochs + white noise** (same script, `--model microsoft/wavlm-base-plus`) → `results/M2_rabbi/wavlm_15ep_noise/fsc/` | — | ✅ | Rabbi · 2026-10-20 |
| T09 | Datasheet `data/README.md` for TenVoices-FSC (sources, selection, QC, statistics, licences) + dataset statistics figure + 👤 listen-check of the 100 marked clips → `data/listen_check_fsc.csv` | — | ✅ | Rabbi · 2026-10-20 |
| T26 | Subset release: subset and phrase lists, selection and QC scripts, datasheet, checksums (no audio) as a GitHub Release draft | T09 | ✅ | Rabbi · 2026-10-20 |

### M3 · Mahir

Mahir is unavailable, so Tanvir completes the M3 tasks on `main` (2026-12-14); they stay M3's tasks here.

| ID | Task (→ done when) | Depends on | Status | Done by · date |
|---|---|---|---|---|
| T10 | `docs/ANALYSIS_PLAN.md`: the full analysis, consistent with the *Frozen analysis decisions* in PROJECT_PLAN.md (it no longer gates any run) | — | ✅ | Tanvir (for M3) · 2026-12-14 |
| T33 | `support/stats.py`: bootstrap CI, McNemar, Wilcoxon, Mann–Whitney + hand-computed tests | — | ✅ | Tanvir (for M3) · 2026-12-14 |
| T37 | Literature notes: MFCC, classical classifiers, speaker-independent evaluation | — | ✅ | Tanvir (for M3) · 2026-12-14 |
| T13 | **k-NN** with the shared runner → `results/M3_mahir/knn/fsc/` | — | ✅ | Tanvir (for M3) · 2026-12-14 |
| T17 | **wav2vec 2.0, 3 epochs** (no noise) → `results/M3_mahir/w2v2_3ep/fsc/` | — | ✅ | Tanvir (for M3) · 2026-12-14 |
| T45 | **HuBERT Base, 15 epochs + white noise** (same script, `--model facebook/hubert-base-ls960`) → `results/M3_mahir/hubert_15ep_noise/fsc/` | — | ✅ | Tanvir (for M3) · 2026-12-14 |
| T20 | `support/results_table.py`: every run in `results/` → `results/all_results.csv` + table image; seen vs unseen speakers, per speaker, bootstrap CIs; tested on synthetic and your own runs | T33 | ✅ | Tanvir (for M3) · 2026-12-14 |
| T34 | `support/error_analysis.py`: most-confused phrase pairs, accuracy per phrase category and speaker, for any run; write-up for your own runs → `results/errors/` | T13 | ✅ | Tanvir (for M3) · 2026-12-14 |
| T40 | `support/hypotheses.py`: H1–H5 exactly as frozen, from whatever runs exist → `results/hypotheses.csv`; tested on synthetic results (M1 runs it on all results in T24) | T10, T20, T33 | ✅ | Tanvir (for M3) · 2026-12-14 |

### M4 · Shafil

| ID | Task (→ done when) | Depends on | Status | Done by · date |
|---|---|---|---|---|
| T35 | `support/visualization.py` + tests + example figures ✅ (`images/example_*.png`) | — | ✅ | Shafil · 2026-10-23 |
| T36 | Demo skeleton `app.py` (Gradio) | T35 | ✅ | Shafil · 2026-10-18 |
| T38 | Literature notes: self-supervised speech models ✅ (`docs/literature/self_supervised_speech.md`) | — | ✅ | Shafil · 2026-10-18 |
| T39 | Planning poster v2 | — | ✅ | Shafil · 2026-10-18 |
| T14 | **SVM** with the shared runner → `results/M4_shafil/svm/fsc/` ✅ (unseen speakers 0.223, random split 0.305) | — | ✅ | Shafil · 2026-10-18 |
| T18 | **Untrained wav2vec 2.0 baseline** (`--untrained`) → `results/M4_shafil/w2v2_untrained/fsc/` ✅ (unseen speakers 0.028, random split 0.025; chance 0.02) | — | ✅ | Shafil · 2026-10-18 |
| T46 | **Linear probe:** `support/embeddings.py` (frozen wav2vec 2.0, mean-pooled) + logistic regression with the shared runner → `results/M4_shafil/w2v2_probe/fsc/` ✅ (unseen speakers 0.605, random split 0.695) | — | ✅ | Shafil · 2026-10-18 |
| T23 | Demo connected to `support.inference` with your SVM model (top-5 + confidence chart); `python -m support.visualization --results` draws the figures of every run in `results/` ✅ (on 3 of Shafil's own recordings: SVM 0/3, linear probe 0/3, Whisper 3/3; `results/demo_check/`) | T14, T35, T36 | ✅ | Shafil · 2026-10-23 |
| T27 | Results poster, slides and 1-minute demo video, with numbers and figures generated from `results/` (regenerated by one command in T28): poster (`images/poster_results.png`) and slides (`docs/sources/slides.pdf`) by `python -m support.presentation`; demo video (62 s, on the draft GitHub Release; how it was made: `docs/sources/demo_video_script.md`) | T23 | ✅ | Shafil · 2026-10-26 |

### M1 · Tanvir

| ID | Task (→ done when) | Depends on | Status | Done by · date |
|---|---|---|---|---|
| T11 | Features, shared runner and evaluation ✅; **Random Forest** → `results/M1_tanvir/random_forest/fsc/` ✅ (FSC: random split 0.310, unseen speakers 0.209) | — | ✅ | Tanvir · 2026-10-17 |
| T30 | **Whisper zero-shot** → `results/M1_tanvir/whisper_small/{fsc,l2arctic}/` ✅: FSC unseen speakers 0.987, WER 0.039; L2 unseen speakers 0.996, WER 0.100 (per first language 0.040–0.168) | — | ✅ | Tanvir · 2026-10-17 |
| T15 | Training script + Colab notebook ✅; **wav2vec 2.0, 15 epochs + white noise** → `results/M1_tanvir/w2v2_15ep_noise/fsc/` ✅ (unseen speakers 0.885, random split 1.000); models in `outputs/models/` (to Drive) | — | ✅ FSC | Tanvir · 2026-10-17 |
| T19 | **wav2vec 2.0, 15 epochs without noise** → `results/M1_tanvir/w2v2_15ep/fsc/` ✅ (unseen speakers 0.928, random split 0.855) | — | ✅ FSC | Tanvir · 2026-10-17 |
| T21 | Noise tests → `results/M1_tanvir/noise/` ✅ (unseen speakers at 10 / 5 dB: with noise training 0.821 / 0.745, without 0.655 / 0.307; clean 0.885 vs 0.928); H3 decided in T24 | T15, T19 | ✅ FSC | Tanvir · 2026-10-17 |
| T22 | `main.py`, inference, CI ✅; benchmark → `results/M1_tanvir/benchmark_fsc.csv` ✅ (wav2vec 2.0: 38.2 ms per clip on MPS, 74.9 ms on CPU) | T15 | ✅ | Tanvir · 2026-10-17 |
| T48 | **One results folder for M1:** every run of Tanvir's (`random_forest`, `w2v2_15ep_noise`, `w2v2_15ep`, `whisper_small`), the noise tests, the benchmark and the confusion matrices → `results/M1_tanvir/` (`result_folders` in the config; `support.evaluate.run_dir` / `list_runs` find it) | — | ✅ | Tanvir · 2026-10-17 |
| T49 | **Figures beyond confusion matrices:** `support/figures.py` draws, from the result files only, seen vs unseen speakers, fine-tuning curves, noise robustness, accuracy per speaker, confidence (right vs wrong, rejecting uncertain answers), speed vs accuracy and Whisper's errors → `results/M1_tanvir/figures/` (gallery: `results/M1_tanvir/README.md`) | T48 | ✅ | Tanvir · 2026-10-17 |
| T50 | **One page per member for the faculty:** `support/contributions.py` writes `contributions/README.md` and `contributions/<slot>_<name>.md` from the repository: tasks and status (this board), results (`summary.json` of each run), files created or changed and every commit (git history of `main`); plus `<slot>_<name>_runs.md`: each run's model, training settings, data sizes, every split, accuracy per speaker and confusion matrices; team in `team` of the config; rerun after every merge | — | ✅ | Tanvir · 2026-10-23 |
| T51 | **One results folder per member:** Rabbi's runs → `results/M2_rabbi/`, Shafil's → `results/M4_shafil/`, Mahir's go to `results/M3_mahir/`, like `results/M1_tanvir/` (`result_folders` in the config; confusion matrices in `<folder>/figures/confusion/`, figures by `python -m support.figures --folder <folder>`); each folder has a `README.md` and a generated `RUNS.md` with every run in detail | T48, T50 | ✅ | Tanvir · 2026-10-23 |
| T47 | **TenVoices-L2:** data from a free copy of L2-ARCTIC (no form): 10 speakers × 50 sentences = 500 clips, QC 500 / 500, splits (each fold holds out one first language); **all 13 models run on it** (unseen speakers: Whisper 0.996, WavLM 0.836, wav2vec 2.0 15 epochs 0.800, linear probe 0.620, wav2vec 2.0 15 epochs + noise 0.308, HuBERT 0.270, Random Forest 0.170); noise tests of Random Forest and both 15-epoch wav2vec 2.0 runs; H1–H5 decided on it | — | ✅ | Tanvir · 2026-10-17 (data) … 2026-12-15 (runs) |

### At the end (needs everyone's merged work)

| ID | Task (→ done when) | Owner | Depends on | Status | Done by · date |
|---|---|---|---|---|---|
| T24 | Run T20 (results table), T40 (hypotheses), T34 (errors) and T23's figure command on all merged results; clean-environment reproducibility check → **feature freeze** | M1 | all runs, T20, T23, T34, T40, T47 | ✅ | Tanvir · 2026-12-15 |
| T25 | Final report (paper format, exactly 8 pages, `others/final_report.pdf`) and README with real results, using the T37 / T38 literature notes; project update report (`others/update_report.pdf`, 2 pages) | M1 | T24 | ✅ | Tanvir · 2026-12-15 |
| T28 | Final checklist (every number matches `results/`) ✅, poster and slides regenerated (T27 command) ✅, tag `v1.0` ✅; 👤 submit (the team) | all | T25, T26, T27 | ✅ · 👤 submit | Tanvir · 2026-12-15 |

### ✅ Done

| ID | Task | Owner | Done by · date |
|---|---|---|---|
| T00 | Project plan, README, poster, phrase list, guides, board; revised for two published datasets; analysis decisions frozen | M1 | Tanvir · 2026-10-01 … 2026-10-17 |
| T01 | Repository, pinned environment, config, audio pre-processing + tests | M1 | Tanvir · 2026-10-04 |
| T03 | `support/metrics.py` + tests | M3 slot | Tanvir · 2026-10-04 |
| T29 | Whisper pipeline code + tests | M1 | Tanvir · 2026-10-17 |
| T41 | Fluent Speech Commands downloaded and checked against the paper (`data/SOURCES.md`); L2-ARCTIC moved to T47 | M1 | Tanvir · 2026-10-17 |
| T42 | `support/select_subsets.py`; **TenVoices-FSC** selected: 10 speakers (5 F, 5 M) × 50 phrases × 2 takes = 1,000 clips | M1 | Tanvir · 2026-10-17 |
| T43 | `support/qc_report.py`; TenVoices-FSC: 997 / 1,000 clips pass, 3 flagged for clipping | M1 | Tanvir · 2026-10-17 |
| T08 | Processed copies, manifest, random split + 5 speaker-independent folds of TenVoices-FSC, leakage tests | M1 | Tanvir · 2026-10-17 |

### ✖ Cancelled

| ID | Was | Why |
|---|---|---|
| T02, T04–T07, T31, T32 | Recorder, pilot, recording sessions, recording QC | We use published datasets (2026-10-17) |

## 📝 Handoff Log (newest first)

### 2026-12-18 · Tanvir Ahmed (M1) · simpler formal slides, one project title, presentation script (T27, T25, T36)

- **Slides simplified** (`docs/sources/slides.template.html`, both decks now share `docs/sources/slides.css`): formal style with one navy, one blue accent and greys (no amber, green or red), one message per slide, large numbers, fewer tables. The final deck now follows a research-talk order in 11 slides: title; the core problem; dataset; system architecture; phase 1 (MFCC models) method, then results and why they fail; phase 2 pivot to wav2vec 2.0; training strategy; seen-vs-unseen comparison chart; the demo website; conclusion and future work. Parts: Tanvir 1–3, Rabbi 4–6, Mahir 7–8, Shafil 9–11. The title slide shows each member's student ID from `configs/config.yaml`; every number still comes from `results/`. `others/final_presentation.pptx` / `.pdf` and `others/update_presentation.pptx` / `.pdf` rebuilt.
- **One project title**, set once in `configs/config.yaml` (`course.title`, `course.subtitle`): *Speaker-Independent Spoken Phrase Recognition: A Comparative Study of MFCC Classifiers, Fine-Tuned wav2vec 2.0 and Zero-Shot Whisper*. Used by the final and update report (heading, subtitle; the update report adds "Project Update"), both decks, both posters, the README heading and the PPTX metadata. "TenVoices" now names only the data (TenVoices-FSC, TenVoices-L2); the demo is called "the demo website" in the documents, and the site's own header reads "Spoken Phrase Recognition".
- **Demo:** new site picture `images/demo_site.png` (replaces `images/earshot.png`); `others/demo_video.mp4` re-recorded on the renamed site, with the three voice-over lines that named the old names regenerated in the same ElevenLabs voice; the recorder now ignores stray mouse or key scrolling.
- **Report figures** redrawn by a second session (commit 4b1b114: `support/report_figures.py`, `images/report/`); the report now shows the new Fig. 1 image and updated captions. Final report still exactly 8 pages, update report 2 pages, no TBD.
- **Presentation script:** `docs/sources/presentation_script.html`, matched to the new slide order (about 2 minutes per member, optional sentences to reach 1.5 minutes, short answers to likely questions), also given to the team as a PDF.
- **Environment:** the project venv's PyTorch had lost `torch/lib/libtorch_cpu.dylib` (deleted 17 Dec); `torch==2.14.1` reinstalled from `requirements.txt`, all tests pass.

### 2026-12-16 · Tanvir Ahmed (M1) · presentation files open everywhere; PDF copies (T27, T28)

- **The PPTX files could not be opened.** Tested on this Mac: Keynote refused every file that had the speaker-notes pages python-pptx writes (the same slides without notes opened at once). `support/slides_pptx.py` now writes a plain package: 16:9 page without the template's 4:3 type, one picture per slide (1920 × 1080), no notes pages, no thumbnail or printer settings; the group and names are kept in the file properties and in each picture's alt text. `others/final_presentation.pptx` (11 slides) and `others/update_presentation.pptx` (5 slides) were rebuilt from the same rendered slides and both open in Keynote and LibreOffice (PowerPoint is not installed here to test).
- **PDF copies:** `others/final_presentation.pdf` and `others/update_presentation.pdf`, identical to `docs/sources/slides.pdf` and `update_slides.pdf`, are written next to the PPTX files by the same command. `others/` now holds the five course files plus these two copies (rule updated in AGENTS.md).
- **Tests:** `tests/test_slides_pptx.py` checks that the package has no notes pages, thumbnail or printer settings and that the PDF copy is written.

### 2026-12-15 · Tanvir Ahmed (M1) · Earshot redesigned; demo video re-recorded with real voices (T36, T27, after `v1.0`)

- **Site redesigned** (`support/web/`): navy and azure theme (Plus Jakarta Sans and Inter, both OFL, bundled), white cards on a light page, and three numbered steps on one screen: **1 Give it a voice** (real voices to press, microphone, upload of audio or video), **2 What Earshot heard** (the command in large type with the language heard and Whisper's transcript), **3 What each recogniser answered** (one card per recogniser, in plain words, with its accuracy on new voices and whether it gave the same answer). The session table also shows what was really said.
- **The answer is always one of the 50 commands.** When Whisper's transcript is far from all of them, the site labels its nearest command "closest command" and shows the low word match (`verdict.guess` in `/api/analyse`). The evaluated pipeline and `results/` are unchanged.
- **Language heard** (demo only): `support.inference.detect_language` asks Whisper which language is spoken, with its probability; the site shows it on every answer and says "language unclear" below 50%.
- **Real voices instead of text to speech.** `docs/sources/demo_video/get_real_voices.py` downloads 15 clips into `outputs/real_voices/` (never committed): nine volunteers of the SLURP dataset (audio CC BY-NC 4.0), each speaking one of the 50 commands (4 men, 5 women; 4 native, 5 non-native speakers), and six Tatoeba recordings of such commands in German, Russian, French, Spanish and Japanese (CC BY-NC 4.0 / CC BY 4.0). Clips and expected commands were fixed before any model heard them. The site offers twelve as examples (`show` in `clips.csv`; `app.py --samples`, `/api/meta` → `samples`, `/samples/<file>`).
- **Check of all 15 clips** (`results/demo_voices/real_voices.csv`, by `app.py --check-list`): English: Whisper 8 of 9, fine-tuned wav2vec 2.0 4 of 9, Random Forest 1 of 9. Other languages, after Whisper's translation: exact command 1 of 6 (a closely related one in three more); language named correctly for 14 of 15 clips. A demonstration, not an evaluation; the report (Section VII, reference [20]) gives these numbers next to the text-to-speech check, which is unchanged (`system_voices.csv`).
- **Demo video re-recorded** (`others/demo_video.mp4`, 59.5 s, 1.7 MB): a scripted one-minute story (the question, what Earshot is, two English voices and a German one, the measured result) told by a voice-over, with the same words as captions. The voice-over is the ElevenLabs voice "Brian" (a synthetic male voice, generated on elevenlabs.io with a free account; credited in the last caption); every line was transcribed and checked, and it never speaks over a real voice. Every answer, language, command and number on screen or in the voice-over is compared with the files by `record_demo.py`. `edit_demo.py` fills the video up to one minute and starts the soundtrack with the picture. The voices shown are examples chosen after the check, among the clips Whisper recognises; `docs/sources/demo_video_script.md` says so and gives the full table. New picture of the site for the report, slides and README (`images/earshot.png`, by `demo_video/screenshot.py`).
- **Unchanged:** every experiment result, the hypotheses and the update report and presentation. The final report is still exactly 8 pages. Tagged `v1.2`; with a voice-over `v1.3`; with the new script and the ElevenLabs voice `v1.4`.

### 2026-12-15 · Tanvir Ahmed (M1) · all runs finished; final aggregation, report and feature freeze (T45, T47, T24, T25, T28)

- **Every run is in:** 13 model settings × 2 datasets = 26 runs, each on the random split and the 5 speaker-independent folds. The last ones: HuBERT on FSC (T45, the last M3 task: 0.545 seen / 0.547 unseen speakers) and, on TenVoices-L2 (T47, random split / unseen speakers): wav2vec 2.0 3 epochs 0.030 / 0.044, 8 epochs + noise 0.140 / 0.134, 15 epochs + noise 0.520 / 0.308, 15 epochs without noise 0.790 / 0.800, WavLM 0.700 / 0.836, HuBERT 0.300 / 0.270. Noise tests on L2 for both 15-epoch runs (`results/M1_tanvir/noise/`).
- **Final verdicts (`results/hypotheses.csv`):** H1 holds on TenVoices-FSC only (on L2 the gain over the best MFCC model is 13.8 points, significant but below the 20 required); H2 holds on neither dataset; H3 holds on neither (noise training helps at 10 and 5 dB but costs 4.3 points on clean FSC audio and 49.2 on L2, more than the 2 allowed); H4 holds on neither; H5 holds (p = 0.003). The criteria frozen on 2026-10-17 were not changed.
- **Not predicted, and reported as measured:** on TenVoices-L2 the noise-trained wav2vec 2.0 (0.308) is far below the same model without noise (0.800) and below WavLM with the same noise recipe (0.836), while on FSC WavLM (0.336) is far below wav2vec 2.0 (0.885). Every setting was trained once with one seed, so the report calls the comparisons between encoders indicative only.
- **T24:** `support.results_table`, `support.hypotheses`, `support.error_analysis --all`, `support.report_figures`, `support.figures` for every member folder and `support.visualization` run on all 26 runs; write-up across models in `results/errors/README.md`. **Reproducibility check:** a fresh clone with a new Python 3.11 environment from `requirements.txt` passes all 294 tests, and rebuilding the results table, the hypotheses, the report page and the README block there gives files identical to the committed ones.
- **T25:** `others/final_report.pdf` is exactly 8 pages with no open number; every number in it is listed with its source file in `docs/sources/report_numbers.md`. README results block, slides, poster and `others/final_presentation.pptx` rebuilt from the same files. The update report and update presentation still describe the repository of 26 October 2026 and did not change.
- **T28:** numbers checklists regenerated (`docs/sources/report_numbers.md`, `docs/sources/README.md`); tag `v1.0`. **Left for the team (👤):** submit the five files in `others/` and the repository link.

### 2026-12-14 · Tanvir Ahmed (M1) · `others/` holds only the five course files; project update report and presentation (T25, T27)

- **`others/` now holds exactly the five files the course manual lists:** `final_report.pdf`, `final_presentation.pptx`, `update_report.pdf`, `update_presentation.pptx`, `demo_video.mp4`. Everything else that was there (templates and filled pages of the report, slides and posters, the numbers checklists, the demo-video scripts and their guide, the folder README) moved to **`docs/sources/`** with its history; nothing else goes into `others/` from now on.
- **Project update report** (`others/update_report.pdf`, 2 pages, same IEEE layout and header as the final report) and **project update presentation** (`others/update_presentation.pptx`, 5 slides for 4 minutes: a title slide that introduces everyone and one slide per member, footer with group number and all names). Both were written on 2026-12-14 and describe the repository as it was on 26 October 2026: they use only the ten runs on TenVoices-FSC and the two on TenVoices-L2 that were merged by then (`UPDATE_RUNS` in `support/report.py`; their result files have not changed since), and a test checks that the two templates refer to no later run.
- **Commands:** `python -m support.report --update`; `python -m support.presentation`, then `python -m support.slides_pptx --update`. `support/report.py`, `support/presentation.py` and `support/slides_pptx.py` read and write `docs/sources/`; only the five deliverables are written to `others/`.
- **AI tools:** the final report (reference 19) and the update report (reference 8) cite Claude, used by all four members as a coding agent, as the course manual asks.

### 2026-12-14 · Tanvir Ahmed (M1) · course manual: report, presentation and demo brought in line (T25, T27, T36, T23)

- **Course manual applied.** `others/` now holds what the course asks for: `final_report.pdf` (IEEE two-column, header with course, section, group, names and IDs above the first page's top margin; in progress until the last runs finish), `final_presentation.pptx` (9-minute talk: four 2-minute parts, one per member, and a marked 1-minute video; footer with group number and all names on every slide; light theme) and `demo_video.mp4`. Still missing there: the update report (PDF) and update presentation (PPTX) of the 12th class.
- **Course details** (code, section, group, student IDs) are in `configs/config.yaml` (`course`, `team[].student_id`); the report header and the slide footer read them.
- **Demo rebuilt as the Earshot website** (T36, T23 redesigned on top of Shafil's demo): `python app.py` serves a local site (FastAPI, pages in `support/web/`) that shows the detected command, Whisper's transcript and each recogniser's answer side by side, the signal panels and the results read from `results/`; an "any language" mode translates with Whisper before matching (demo only). `requirements.txt`: `gradio` replaced by `fastapi`, `uvicorn`, `httpx`.
- **Demo video re-recorded** (T27): 58 s, 0.8 MB, with sound, every answer on screen checked against the clip table, seven text-to-speech voices in five languages. Check of 14 such clips in `results/demo_voices/system_voices.csv`: six English accents: Whisper 6/6, fine-tuned wav2vec 2.0 6/6, Random Forest 0/6; eight other languages with translation: Whisper 6/8, wav2vec 2.0 1/8, Random Forest 0/8. Synthetic voices: a demonstration, not an evaluation. Shafil's own-voice check (`results/demo_check/`) is unchanged.
- **New code for the deliverables:** `support/report.py` (fills `docs/sources/report.template.html` from `results/`, numbers listed in `docs/sources/report_numbers.md`), `support/report_figures.py` (`images/report/`), `support/slides_pptx.py`; tests for each.
- **Runs finished since the last entry:** wav2vec 2.0 3 epochs on FSC (T17): random split 0.020, unseen speakers 0.079, so **H4 does not hold on FSC** (gain +13.1 points from 3 to 8 epochs, +67.5 from 8 to 15); untrained baseline on L2: 0.030 / 0.030; Random Forest noise test on L2.

### 2026-12-14 · Tanvir Ahmed (M1) · M3 tasks T10, T33, T37, T13, T20, T34, T40 (for Mahir, who is unavailable) · first TenVoices-L2 runs (T47)

- **Done (M3 tasks, by Tanvir on `main`):**
  - T33 `support/stats.py`: bootstrap interval, exact McNemar, Wilcoxon over speakers, Mann–Whitney U; 16 tests with hand-computed values.
  - T13 k-NN on TenVoices-FSC: random split 0.160, unseen speakers 0.075 (`results/M3_mahir/knn/fsc/summary.json`).
  - T20 `support/results_table.py` → `results/all_results.csv`, `results/per_speaker_<dataset>.csv`, `images/all_results_table.png`; 11 tests.
  - T34 `support/error_analysis.py` → `results/errors/`; k-NN on FSC written up in `results/errors/README.md`; 12 tests.
  - T40 `support/hypotheses.py` → `results/hypotheses.csv`; 24 tests on synthetic results with known verdicts.
  - T10 `docs/ANALYSIS_PLAN.md`: documents the decisions frozen on 2026-10-17 unchanged (it was written after the FSC runs and says so).
  - T37 `docs/literature/classical_and_evaluation.md`: 8 references, each checked against its DOI record.
- **Verdicts so far (`results/hypotheses.csv`, TenVoices-FSC):** H1 pass (wav2vec 2.0 0.885 vs the best MFCC model, SVM, 0.223 on unseen speakers); H2 fail (drop 0.082 for SVM, 0.115 for wav2vec 2.0); H3 fail (better in noise, but 4.3 points lost on clean audio, more than the 2 allowed); H5 pass (median per-speaker WER 0.081 on L2 vs 0.039 on FSC). H4 and every L2 verdict wait for the runs below.
- **T47 so far (TenVoices-L2, random split / unseen speakers):** k-NN 0.010 / 0.082, SVM 0.110 / 0.154, XGBoost 0.110 / 0.110, linear probe 0.600 / 0.620 (Random Forest 0.090 / 0.170 and Whisper were already there).
- **Running on Tanvir's laptop:** wav2vec 2.0 3 epochs (T17) and HuBERT (T45) on FSC; the untrained baseline and wav2vec 2.0 3 / 8 / 15 epochs, WavLM and HuBERT on L2 (T47).
- **Next:** commit each run as it finishes, noise tests on L2, then T24, T25, T28.

### 2026-12-14 · Tanvir Ahmed (M1) · Merged dev_shafil: T27 · merged the `main.py` fix for Windows

- **Merged:** pull request #4 from `dev_shafil`. Only M4's files, tests and page changed, plus the two poster images, now under 1 MB (`images/poster_results.png` 0.33 MB, `images/poster.png` 0.35 MB; `support.presentation` shrinks every rendered PNG). The 62 s demo video is on the draft GitHub Release, not in git; it moves into the `v1.0` release in T28. With this, every M4 task is ✅.
- **Merged:** pull request #3 (`fix/windows-console-utf8`): `main.py` prints UTF-8, so the score bars no longer crash a Windows console.
- **Tests:** 195 run, all pass.
- **Environment:** on Tanvir's laptop two libraries of the venv had lost a file (`torch`, `llvmlite`); both reinstalled at the pinned versions, nothing in `requirements.txt` changed.
- **Next:** Mahir is unavailable, so Tanvir completes the M3 tasks; then T47, T24, T25, T28.

### 2026-10-23 · Tanvir Ahmed (M1) · T27 (results poster redesigned)

- **Done:** the results poster (`images/poster_results.png`, template `docs/sources/poster_results.template.html`) is now an academic conference poster in light greens: NSU logo, title, the four members and the department at the top, three columns below. Text is cut to captions; diagrams carry the content: the two datasets and the 5-fold speaker split as pictures, the pipeline, accuracy on unseen speakers, seen vs unseen, pre-training vs fine-tuning, three confusion matrices (MFCC + Random Forest, wav2vec 2.0, Whisper), white noise, accents and the live demo clip. Every number and chart still comes from `results/` through `python -m support.presentation`; the slides are unchanged.
- **Open:** the advisor / course line waits for the instructor's name; `images/poster_results.png` is 1.1 MB (limit 1 MB); the planning poster `images/poster.png` in the README is unchanged.

### 2026-10-23 · Tanvir Ahmed (M1) · T51 (one results folder per member)

- **Done:** every member's runs are now in their own folder, like Tanvir's: `results/M2_rabbi/` (`xgboost/`, `w2v2_8ep_noise/`, `wavlm_15ep_noise/`), `results/M4_shafil/` (`svm/`, `w2v2_untrained/`, `w2v2_probe/`) and `results/M3_mahir/` for Mahir's runs. Moved with `git mv`; no number changed. Their confusion matrices moved from `images/confusion/` to `<folder>/figures/confusion/`, and `python -m support.figures --folder M2_rabbi` / `M4_shafil` drew the same figures as for Tanvir (seen vs unseen, fine-tuning curves, per speaker, confidence). Each folder has a `README.md` and a generated `RUNS.md`.
- **Fixed:** `support/figures.py` crashed on the untrained baseline (no trained epoch); such runs are now left out of the fine-tuning curves.
- **Members:** merge `main` into your branch before your next run; the shared scripts then write into your folder by themselves. `results/demo_check/` stays where `support.presentation` reads it.
- **Docs:** README, AGENTS.md, PROJECT_PLAN.md, RUNS.md, the board and the task cards use the new paths.

### 2026-10-23 · Tanvir Ahmed (M1) · T50 (runs pages)

- **Runs pages:** `python -m support.contributions` also writes `results/<slot>_<name>/RUNS.md`: for each run its model, how it was trained (settings from `summary.json`), data sizes, every split with the kept setting or epoch, the fold mean ± SD, accuracy per test speaker and the confusion matrices.
- **Tests:** `tests/test_contributions.py` extended (7 tests).

### 2026-10-23 · Tanvir Ahmed (M1) · T50 (one page per member)

- **Done:** `python -m support.contributions` writes `contributions/` for the faculty: an overview and one page per member with their role and models, their tasks and status from this board, their results with the `summary.json` each number comes from, the files they created or changed, and every commit under their name (from the git history of `main`, merge commits not counted). The team (names, git names, GitHub, branch, runs) is the new `team` section of `configs/config.yaml`. Nothing on the pages is typed by hand; the merge routine in AGENTS.md now reruns the command after every merge.
- **Also:** README shows Shafil's results (SVM, untrained baseline, linear probe) and work, and links every member's page; the M2 branch is `dev_shahriar` in AGENTS.md, CONTRIBUTING.md, PROJECT_PLAN.md and `support/README.md`; Shafil's git user.name is filled in.
- **Tests:** `tests/test_contributions.py` (new; a small git repository with two authors, a rename and a merge).

### 2026-10-23 · Tanvir Ahmed (M1) · Merged dev_shafil: T14, T18, T23, T35, T36, T38, T39, T46 (T27 in part)

- **Merged:** pull request #2 from `dev_shafil` (88 commits). Only M4's files, tests, run folders, figures and page changed; no audio, model weights or personal data; Shafil's page marks the eight tasks ✅. T27 stays 🟡: poster and slides are done, the 👤 demo video is still to film.
- **Results (TenVoices-FSC, unseen speakers / random split):** SVM 0.223 / 0.305; untrained wav2vec 2.0 0.028 / 0.025 (chance 0.02); linear probe on frozen wav2vec 2.0 0.605 / 0.695. Demo on 3 of Shafil's own recordings: SVM 0/3, linear probe 0/3, Whisper 3/3 (`results/demo_check/shafil_voice_fsc.csv`).
- **New code:** `support/visualization.py` (clip and results figures), `support/embeddings.py` (frozen wav2vec 2.0 features), `support/presentation.py` (fills the poster and slide templates in `others/` from `results/` and writes a numbers checklist with each number's source file in `docs/sources/README.md`), `app.py` (demo).
- **Checked:** the numbers in the poster and slides checklist match their result files. The results poster still shows T16 and T44 (0.210, 0.336), which are to be rerun; `python -m support.presentation` refreshes it afterwards.
- **Open:** `images/poster_results.png` is 1.3 MB, above the 1 MB limit (`images/poster.png` was already 2.4 MB). Shafil's *Requests for the lead*: ownership entries for `support/presentation.py` and the new files in `others/`, commands for AGENTS.md, the Windows console fix in `main.py` (pull request #3), `load_phrases(dataset=...)`, and GitHub Actions, which does not start any job because of a billing lock on the owner's account.
- **Tests:** 187 pass on the merged result.

### 2026-10-17 · Tanvir Ahmed (M1) · T49 (new figures)

- **Done:** `python -m support.figures --folder M1_tanvir` draws 9 figures (7 kinds) into `results/M1_tanvir/figures/`, only from the files in `results/M1_tanvir/` and the fold lists: seen vs unseen speakers (dumbbell, each fold as a dot), fine-tuning curves (both 15-epoch runs, mean and range of the folds, kept epoch), noise robustness (unseen and seen speakers, range of the folds), accuracy per speaker (FSC, L2), confidence of right vs wrong answers with an accuracy-vs-rejection curve (FSC, L2), speed vs accuracy, and Whisper's error rates per first language, speaker and clip. A figure whose inputs are missing is skipped, so the same command works when the L2 wav2vec 2.0 runs arrive.
- **Seen in the figures (numbers from the result files):** both fold-1 speakers are the hardest for the noise-trained wav2vec 2.0 (71% and 70%; fold 1 0.705, the other folds 0.89–0.96); the kept epoch is late (12–15 for the noise run), so validation accuracy was still rising; wav2vec 2.0's wrong answers get lower scores than its right ones.
- **Also:** T11 and T30 marked ✅ on the M1 page (they were already ✅ here). The runs of `M1_tanvir` are listed in the order RF, 15 ep, 15 ep + noise, Whisper, which fixes one colour per run across all figures.
- **Not overlapping:** Shafil's T23 figures command (every run of every member) is unchanged; these figures are for M1's own experiments.
- **Tests:** 146 pass (`tests/test_figures.py` is new).

### 2026-10-20 · Md. Shahriar Rakib Rabbi (M2) · Merged dev_shahriar: T02, T12, T09, T26, T16, T44

- **Merged branch:** `dev_shahriar` merged into `main` via Pull Request #1. All 6 tasks owned by Member 2 are complete.
- **T02:** Phrase catalog loader and checks in `support/phrases.py` (6 unit tests).
- **T12:** XGBoost evaluated on 78 MFCC statistics across 50 classes for TenVoices-FSC: random split accuracy 22.0%, unseen speakers pooled accuracy 16.9% ± 1.6% (`results/xgboost/fsc/summary.json`).
- **T09:** Complete dataset documentation: `support/dataset_stats.py`, dataset summary table (`data/subsets/stats_fsc.csv`), distribution figure (`images/dataset_fsc.png`), 100-clip audio listen-check audit (`data/listen_check_fsc.csv`, 100% transcript match), and the full 7-section Datasheet in `data/README.md`.
- **T26:** Subset release packager `support/make_release.py` and unit tests: packaged 27 metadata, prompt, and split files into `tenvoices-subsets-v1.zip` (169.6 KB) with SHA256 checksums without redistributing audio.
- **T16:** wav2vec 2.0 (8 epochs + white noise) on TenVoices-FSC: random split accuracy 40.5%, unseen speakers pooled accuracy 21.0% ± 16.0% (`results/w2v2_8ep_noise/fsc/summary.json`).
- **T44:** WavLM Base+ (15 epochs + white noise) on TenVoices-FSC: random split accuracy 39.0%, unseen speakers pooled accuracy 33.6% ± 28.0% (`results/wavlm_15ep_noise/fsc/summary.json`).
- **Files added/updated:** 60 files across `support/`, `tests/`, `data/`, `results/`, `images/`, `docs/team/M2_rabbi.md`.
- **Tests:** All 148 repository tests pass.

### 2026-10-17 · Tanvir Ahmed (M1) · T48 (M1's results in one folder)

- **Done:** Tanvir's results no longer mix with the members' runs: `results/M1_tanvir/` holds the runs `random_forest/`, `w2v2_15ep_noise/`, `w2v2_15ep/`, `whisper_small/`, the noise tests (`noise/`), `benchmark_fsc.csv` and the confusion matrices (`figures/confusion/`). Files moved with `git mv`; no number changed.
- **How:** `result_folders` in `configs/config.yaml` lists the runs kept in a member folder. `support/evaluate.py` gained `result_folder`, `results_root`, `figures_root` and `list_runs`; `run_dir`, `save_run` and `support/noise_test.py` use them, so re-running any of these runs writes to the same folder. The Colab notebook zips the run's real folder.
- **Members:** nothing changes for their own runs (`results/<run>/<dataset>/`, `images/confusion/`). Mahir's T20 / T40 and Shafil's T23 cards now say to find runs with `support.evaluate.list_runs()` rather than building `results/<run>/` paths.
- **Tests:** 138 pass (new: member-folder layout, a run listed twice, noise tests in the member folder).

### 2026-10-17 · Tanvir Ahmed (M1) · T19, T21, T22 (all M1 work planned for today is done)

- **T19** wav2vec 2.0, 15 epochs, no noise: unseen speakers 0.928, random split 0.855 (`results/M1_tanvir/w2v2_15ep/fsc/summary.json`).
- **T21** noise tests (same white noise per clip for every model, `results/M1_tanvir/noise/`): with noise augmentation the model keeps 0.821 / 0.745 at 10 / 5 dB vs 0.655 / 0.307 without, but loses 4.3 points on clean audio (H3 allows 2); the official H3 verdict comes from T40's code in T24. Random Forest falls to chance at 20 dB.
- **T22** benchmark (`results/M1_tanvir/benchmark_fsc.csv`): wav2vec 2.0 38.2 ms per clip on MPS / 74.9 ms on CPU, 378 MB; Random Forest 13.7 ms, 76 MB.
- **Models:** `outputs/models/w2v2_15ep_noise/` and `w2v2_15ep/` (2.1 GB each, gitignored) on Tanvir's Mac; upload to the Drive (`TenVoices/models/`) so the demo (T23) can use them.
- **Next (after next week's project update):** wav2vec 2.0 and members' runs on TenVoices-L2 (T47), merges, T24, T25, T28.

### 2026-10-17 · Tanvir Ahmed (M1) · T47 (TenVoices-L2 without the form)

- **Done:** TenVoices-L2 now comes from a free Hugging Face copy of L2-ARCTIC (`NathanRoll/l2-arctic-dataset`: 15 of the 24 speakers × the same 150 prompts, original 44.1 kHz WAV). Its transcripts match the CMU ARCTIC prompt list (2,183 / 2,250 identical, the rest spelling variants or actual readings), and its speaker labels match the corpus table (`data/SOURCES.md`). `support/l2arctic_from_hf.py` unpacks it into the corpus layout, so the selection code is unchanged.
- **Design change (before any L2 model was trained):** the copy lacks some planned speakers (it has one Arabic speaker and only one female Hindi speaker), so TenVoices-L2 is now one female and one male for each of **Hindi, Mandarin, Spanish, Korean, Vietnamese**: TNI/ASI, LXC/BWC, NJS/EBVS, HJK/YKWK, PNV/HQTV. **Every fold now holds out one whole first language** (before: 3 of 5). H5 is unchanged. Updated: `configs/config.yaml`, `docs/DATASETS.md` (M2's file; noted on Rabbi's page), `docs/PROJECT_PLAN.md`, `README.md`, the T10 card on Mahir's page.
- **Data:** 500 clips (10 speakers × 50 sentences), 25.9 min of speech; QC 500 / 500 pass; random split 360 / 40 / 100 and 5 folds in `data/splits/l2arctic/`.
- **Random Forest on L2:** random split 0.090, unseen speakers 0.170 ± 0.025 (`results/M1_tanvir/random_forest/l2arctic/summary.json`). Seen speakers score *lower* here: each L2 speaker reads each sentence once, so in the random split the speaker's voice pulls the MFCC model towards that speaker's other sentences (stable over 5 seeds: 0.08–0.11). Evidence for H2's "depends on the speaker".
- **Tests:** 135 pass (the synthetic L2 fixtures follow the new design; `tests/test_l2arctic_from_hf.py` is new).

### 2026-10-17 · Tanvir Ahmed (M1) · T00 (simpler layout, one page per member)

- **Done:** the repository is easier to read and every member's work is in one place.
  - **One page per member** in `docs/team/` (`M1_tanvir.md`, `M2_rabbi.md`, `M3_mahir.md`, `M4_shafil.md`): role, files, models, task status, faculty update, requests, handoff log, and at the end that member's **task cards**. The 25 separate cards in `docs/tasks/` and the 4 pages in `docs/progress/` are merged into these pages; nothing was dropped.
  - **All code in `support/`:** `tools/select_subsets.py`, `tools/qc_report.py` and `tools/make_splits.py` moved there; run them as `python -m support.select_subsets` etc.
  - `CONTRIBUTING.md` and `tasks/RUNS.md` moved to `docs/`; the poster source moved to `docs/sources/poster.html`; the report template to `docs/team/individual_report_template.md`.
  - **README:** a *Team: Who Does What* table (responsibilities, models, done so far, next, link to each page) and the first measured results on TenVoices-FSC (Random Forest, Whisper), taken from `results/`.
- **Files:** moved as above; links and module paths updated in `AGENTS.md`, `README.md`, `docs/`, `support/`, `tests/`, `configs/config.yaml`. All tests pass.
- **For members:** after `git merge origin/main`, your page is `docs/team/<slot>_<name>.md`; your task cards are at the end of it.

### 2026-10-17 · Tanvir Ahmed (M1) · T00 (no member waits for another), T42, T43, T08

- **Why:** members' tasks waited for each other (data selection by M2, the analysis plan by M3, everyone's runs for the results table and figures). Now every member task depends only on merged work or on the member's own tasks.
- **Data preparation done by M1 and merged:** **TenVoices-FSC** selected by `support/select_subsets.py` (10 speakers, 5 F and 5 M, × 50 phrases × 2 takes = **1,000 clips**, 24 min of speech; 29,980 of 30,043 source clips eligible), QC by `support/qc_report.py` (**997 / 1,000 pass**, 3 flagged for clipping), and the random split (720 / 80 / 200) plus 5 speaker-independent folds in `data/splits/fsc/`. Members get the audio themselves ([docs/RUNS.md](RUNS.md)); `support/dataset.py --build` checks every clip's SHA-256. TenVoices-L2 moves to M1 (T47, needs the form 👤).
- **Analysis decisions frozen** in `docs/PROJECT_PLAN.md` before any model was trained (pooled folds, which runs H1–H4 compare, the H5 test, no multiple-comparison correction, bootstrap settings), so T10 no longer gates any run.
- **New independent model per member (exploratory, E10):** WavLM Base+ (M2, T44), HuBERT Base (M3, T45), linear probe on frozen wav2vec 2.0 (M4, T46). The shared code supports them already (`--model …`; `--features w2v2 --model logreg`).
- **Aggregation split:** M3 writes and tests the results table (T20), error analysis (T34) and hypothesis tests (T40); M4 writes the figures command and connects the demo to their own SVM (T23); M1 runs them on all merged results at the end (T24).
- **Board:** reorganised by member. New task cards: RUNS.md, T09, T12–T14, T16–T18, T20, T23, T26, T27, T34, T40, T44–T46; T41 and T42 cards removed (done).
- **Next:** M1 runs Random Forest (T11) and Whisper (T30) on FSC, then the wav2vec 2.0 runs (T15, T19). Members can start every task on their page now.

### 2026-10-17 · Tanvir Ahmed (M1) · T08, T11, T15, T21, T22, T30 (code)

- **Done:** all of M1's pipeline code, each with unit tests on synthetic audio, so the experiments can start as soon as the subsets exist. The tasks stay 🟡 because their runs wait for data:
  - **T08** `support/dataset.py` (SHA-256-checked processed copies + manifest, split loader) and `support/make_splits.py` (random 80/20 split and 5 speaker-independent folds, 1 F + 1 M test speakers, same first language on TenVoices-L2, leakage checks).
  - **T11** `support/features.py` (78 MFCC statistics, cached), `support/evaluate.py` (one evaluation for every model; folds pooled, mean ± std) and `support/classical.py` (Random Forest / XGBoost / k-NN / SVM, grid on validation only). The grids are in `configs/config.yaml`.
  - **T15** `support/train_wav2vec2.py` (`--epochs`, `--noise white`, `--untrained`; best epoch on validation; fp16 on CUDA), `support/noise.py`, `support/device.py` and `notebooks/train_wav2vec2.ipynb` (Colab). One real training step of `facebook/wav2vec2-base` on real FSC clips runs on Apple MPS.
  - **T22** `support/inference.py` + `main.py` (audio, video via ffmpeg, microphone; top-5; `--asr whisper`; `--benchmark`) and `.github/workflows/tests.yml`. GitHub did not start the first run: *"account is locked due to a billing issue"* (fix in the GitHub account settings).
  - **T30** `support/whisper_asr.py --dataset … --split …` (each clip transcribed once; WER per speaker and first language for H5); the tests use a fixture copy of the old phrase list.
  - **T21** `support/noise_test.py` (the same white noise for every model, per clip and SNR, for paired tests of H3).
- **Found and fixed:** on macOS, PyTorch and XGBoost in one Python process crash (XGBoost after PyTorch) or hang (the other way round). The tools keep them in separate processes, `classical.py` refuses XGBoost when PyTorch is loaded, and the PyTorch tests run in a child process (`tests/_wav2vec2_check.py`). Full suite: **125 tests**, about 10 s.
- **Files:** `support/{dataset,features,evaluate,classical,noise,device,train_wav2vec2,inference,noise_test,whisper_asr}.py`, `support/make_splits.py`, `main.py`, `notebooks/train_wav2vec2.ipynb`, `.github/workflows/tests.yml`, `configs/config.yaml`, `tests/` (+ `_synthetic.py`, `_wav2vec2_check.py`, `fixtures/`), `support/README.md`, `AGENTS.md`, `README.md`, `docs/team/M1_tanvir.md`.
- **For others:** M2's `select_subsets.py` must write `data/subsets/<dataset>.csv` with the columns in DATASETS.md §2. `support/dataset.py` checks them. M4's demo can call `support.inference.load_recognizer(path).predict(samples, rate)`. M3's `stats.py` can pair noise-test predictions by `utt_id` and `snr_db`.
- **Next (M1):** once T43 and T10 are merged: build the processed copies and splits (T08), then the Random Forest (T11), then wav2vec 2.0 (T15 / T19) and Whisper (T30).

### 2026-10-17 · Tanvir Ahmed (M1) · T00 (instructor confirmation)

- **Decision:** the instructor confirmed that the brief needs the data, not our own recordings: published datasets are acceptable. The two-dataset plan stands as it is.
- **Files:** `docs/PROJECT_PLAN.md` (open decision closed, risk removed), `docs/STATUS.md`, `docs/team/M1_tanvir.md`.
- **Blockers:** none.

### 2026-10-17 · Tanvir Ahmed (M1) · T41 (Fluent Speech Commands)

- **Done (by M1, at the lead's decision, to unblock the data work):** downloaded **Fluent Speech Commands** into `data/raw/fsc/` and checked it against the paper: 23,132 / 3,118 / 3,793 clips, 77 / 10 / 10 speakers, 30,043 WAV files all present, 248 phrasings, 31 intents, speaker demographics included. Source, reasons and SHA-256 are in `data/SOURCES.md`. The official route is a Google Group that needs a Google account. The old direct link is dead, and the Zenodo and `superb_demo` copies in DATASETS.md §1 are not the original archive (repackaged / a tiny demo subset), so that section should be updated (M2).
- **Still open in T41:** **L2-ARCTIC** needs the publisher's form (name, email, affiliation; the link arrives by email) 👤. Both archives still need to go to the team Drive (`TenVoices/raw/`).
- **Next:** Rabbi can start **T42** on the FSC half now (`data/raw/fsc/` locally, or the archive from Drive once uploaded).

### 2026-10-17 · Tanvir Ahmed (M1) · T00 (all code visible)

- **Done:** the empty placeholder folders (`results/`, `notebooks/`, `others/`, `outputs/`, `data/raw/`, `data/processed/`, `data/splits/`) now have a README instead of `.gitkeep`, saying what goes there and which task fills it. They match the two-dataset layout. `support/README.md` is a code map of every module on `main` (task, owner, tests) and explains how to see unmerged code. New rule in `AGENTS.md` and `CONTRIBUTING.md`: members push their branch at the end of **every** session, unfinished work included (`T33: work in progress`), and open the pull request as a **draft** from the first push, so M1 can read all code before merging. M1 merges only pull requests marked ready.
- **Files:** `AGENTS.md`, `CONTRIBUTING.md`, `README.md`, `support/README.md`, the placeholder READMEs, `.gitignore`, `docs/STATUS.md`.
- **Blockers:** none.

### 2026-10-17 · Tanvir Ahmed (M1) · T00 (two published datasets)

- **Decision:** we no longer record our own speakers. TenVoices is now two 10-speaker subsets of published datasets, selected by script: **TenVoices-FSC** (main; Fluent Speech Commands, 10 speakers × 50 spoken commands × 2 takes, up to 1,000 clips, CC BY-NC-ND 4.0) and **TenVoices-L2** (accents; L2-ARCTIC v5.0, the 4 Hindi speakers plus a female and a male each from Arabic, Mandarin and Spanish × 50 shared sentences, 500 clips, CC BY-NC 4.0). Both papers and licences were checked on their official pages.
- **What changes:** every model now runs on both datasets with the same splits protocol (random 80/20 + speaker-independent 5 folds). On TenVoices-L2, each fold's test pair shares a first language, so folds 3–5 test accents never heard in training. H3 uses synthetic white noise only (no real noisy takes). **H5 is redrafted:** Whisper's per-speaker WER is higher on TenVoices-L2 than on TenVoices-FSC; T10 fixes the exact wording. New RQ6 (do the findings hold on both datasets?) and E9 (accents).
- **Tasks:** recording tasks cancelled (T02, T04–T07, T31, T32; see the table above). New M2 tasks **T41** (get both datasets, start now), **T42** (selection script), **T43** (QC). T08, T09, T21, T26, T30 reworded. The demo (T36) will show the 50 TenVoices-FSC commands.
- **Files:** `docs/PROJECT_PLAN.md` (v3.0), `docs/DATASETS.md` (new, replaces the recording protocol), `docs/DATA_COLLECTION_PROTOCOL.md` and `docs/consent_form.md` (removed), `docs/STATUS.md`, `AGENTS.md`, `CONTRIBUTING.md`, `README.md`, `configs/config.yaml` (new `datasets` section), `tools/__init__.py`, `data/README.md`, `docs/team/` (T02 removed; T41, T42 new; T10, T33, T35, T36, T39 updated), `docs/team/` (lead notes and task tables).
- **Kept on purpose:** `data/prompts/phrases.csv` and `support/phrases.py` stay until T42 replaces them, because `tests/test_whisper_asr.py` still uses the old list (moved to a fixture in T30).
- **Next:** Rabbi starts T41 today. Tanvir asks the instructor whether published-data subsets satisfy "gather a dataset".
- **Blockers:** the Fluent Speech Commands access link could not be tested; DATASETS.md lists public copies and how to check them against the paper.

### 2026-10-17 · Tanvir Ahmed (M1) · T29

- **Done:** `support/whisper_asr.py`. Whisper's English normaliser on both sides, with neighbouring digit groups joined, leading zeros dropped and `6.30` read as a time, so spoken and written numbers, times and phone numbers compare equal. Also WER / CER per clip and per corpus, nearest-phrase matching (WER, ties by CER) with a demo-only rejection threshold, a batched `WhisperTranscriber` (CUDA > MPS > CPU), and `run_clip_list` writing `predictions.csv` (`utt_id, speaker_id, label, pred, transcript, wer, cer, match_wer, rejected`) + `metrics.json`. New `whisper` section in `configs/config.yaml`. 18 offline tests (no model download); all 61 tests pass.
- **Smoke test (not a result):** 16 clips of 8 phrases spoken by two macOS text-to-speech voices (Indian and British English), kept outside the repo. `openai/whisper-small` ran on MPS and matched every clip to the right phrase, while misspelling local names (Mohakhali, Sylhet, Sreemangal). That is what H5 tests on real recordings.
- **Files:** `support/whisper_asr.py`, `tests/test_whisper_asr.py`, `configs/config.yaml`, `AGENTS.md`, `README.md`, `docs/STATUS.md`, `docs/team/M1_tanvir.md`.
- **Notes:** T11's `support/evaluate.py` should read the same `utt_id, speaker_id, label, pred` columns. T30 adds `--split`. The first run downloads the model (~1 GB) into the Hugging Face cache.
- **Next:** M1 has no other unblocked task until T02 → T04; merge member branches as they come in.

### 2026-10-17 · Tanvir Ahmed (M1) · T00 (any assistant or by hand)

- **Done:** members no longer need Claude. The rules moved to **`AGENTS.md`**, which many coding assistants read automatically; `CLAUDE.md` now only imports it. **`CONTRIBUTING.md`** gives the whole workflow as plain git commands, with a ready-made prompt for chat assistants. **Task cards** in `docs/team/` (T02, T10, T29, T33, T35–T39) say exactly which files to create, which existing functions to use, what to test and when a task is done, and list the files to paste into a chat assistant.
- **Files:** `AGENTS.md` (new), `CLAUDE.md`, `CONTRIBUTING.md` (new), `docs/team/` (new), `docs/STATUS.md`, `docs/PROJECT_PLAN.md`, `README.md`, `docs/team/`.
- **Next:** members start their start-now tasks from the cards; M1 does T29.
- **Blockers:** none.

### 2026-10-17 · Tanvir Ahmed (M1) · T00 (team of four, branch per member)

- **Done:** Mahir Ahmed takes **M3** (evaluation) and Shafil Ahmed takes **M4** (visualisation, demo, presentation). Every member now works on their own branch (`dev_rabbi`, `dev_mahir`, `dev_shafil`), edits only the files they own, and records progress and a plain-language **faculty update** in `docs/team/<slot>_<name>.md`; M1 reviews, merges and keeps this board.
- **Re-balanced tasks:** M1 keeps the complex shared work (splits, shared runners, training, Whisper, noise tests T21, inference). M3 gets statistics (T33), results tables (T20 → T40), error analysis (T34) and literature notes (T37). M4 gets the visualisation module (T35), demo skeleton (T36), literature notes (T38) and poster v2 (T39). Recording is split per member: M2 S05–S06 (T06), M3 S03 + S07–S08 (T31), M4 S04 + S09–S10 (T32); M1 records only S01.
- **Start now (no recordings needed):** M3: T10, T33, T37 · M4: T35, T36, T38, T39 · M1: T29.
- **T02 change for M2:** the recorder writes metadata one file per speaker, so recordings made on different branches merge cleanly.
- **Files:** `CLAUDE.md`, `README.md`, `docs/STATUS.md`, `docs/PROJECT_PLAN.md`, `docs/DATA_COLLECTION_PROTOCOL.md`, `docs/team/individual_report_template.md`, `docs/team/` (new).
- **Blockers:** Mahir needs a GitHub collaborator invite (username needed). Mahir's and Shafil's git user.name are still *(add)* in `CLAUDE.md`.

### 2026-10-17 · Tanvir Ahmed (M1) · T00 (Whisper pipeline)

- **Done:** added a fourth stage, **Whisper used zero-shot** (speech-to-text, then the nearest of the 50 phrases), to the plan, README and team guide: research question RQ5, hypothesis **H5** (Whisper errs most on Bangladeshi names and places, where fine-tuned wav2vec 2.0 beats it), experiment E8, WER / CER metrics, methodology section 4, results-table row. New tasks **T29** (pipeline code, can start now) and **T30** (runs on the dataset, test H5, transcript mode in `main.py`), both M1.
- **Files:** `docs/PROJECT_PLAN.md`, `README.md`, `CLAUDE.md`, `docs/STATUS.md`.
- **Next:** H5 goes into the analysis plan (T10) before it is frozen.
- **Blockers:** none.

### 2026-10-07 · Md. Shahriar Rakib Rabbi (M2) · T02 in progress

- **Done:** Added `support/phrases.py` to load and validate the 50-phrase catalog, including category counts, unique IDs and noisy-take flags. Added six unit tests in `tests/test_phrases.py`.
- **Validation:** Focused phrase tests, Python compilation and editor diagnostics pass. The full suite is blocked in the current Python 3.14 environment because `numpy` is not installed; the project targets Python 3.11.
- **Next:** Build the recording-plan generator and Gradio recorder using `load_phrases()`.
- **Blockers:** Python 3.11/dependencies are not installed in the current environment; no project code blocker.

### 2026-10-04 · Tanvir Ahmed (M3) · T03

- **Done:** `support/metrics.py`: `compute_metrics` (accuracy, macro F1, weighted F1), `classification_report_table` (per-class precision / recall / F1 / support + averages), `confusion_matrix_table`, `plot_confusion_matrix` (row-normalised or counts, readable at 50 classes, saves PNG/PDF/SVG), `accuracy_by_group` and `per_speaker_accuracy` (also works per category). 14 tests against a hand-computed 6-clip example (accuracy 4/6, macro F1 59/90, weighted F1 61/90).
- **Files:** `support/metrics.py`, `tests/test_metrics.py`, `docs/STATUS.md`.
- **Notes:** F1 is averaged over the classes that occur in the true or predicted labels. Pass the full phrase list as `labels` to reports and confusion matrices, so every model's tables share the same row order. `support/evaluate.py` (T11) should call these functions rather than sklearn directly.
- **Next:** T10 (analysis plan, M3) waits for T08. M1 / M3 / M4 have nothing unblocked until M2 finishes T02.
- **Blockers:** none for this task.

### 2026-10-04 · Tanvir Ahmed (M1) · T01

- **Done:** `configs/config.yaml` (seed, paths, audio settings); `support/config.py` (`load_config`, `resolve_path`); `support/audio.py` (read, int16 → float, mono, resample to 16 kHz, trim silence with a 0.1 s margin, peak-normalise to −1 dBFS, zero-pad to 6 s; a clip still longer than 6 s after trimming raises an error instead of being cut; `save_wav`; CLI). 23 unit tests. A spoken sample (44.1 kHz) loads as 6.00 s of 16 kHz mono at −1.0 dBFS.
- **Files:** `configs/config.yaml`, `support/__init__.py`, `support/config.py`, `support/audio.py`, `tools/__init__.py`, `tests/test_config.py`, `tests/test_audio.py`, `requirements.txt`, `README.md`, `CLAUDE.md`.
- **Notes for everyone:**
    - `requirements.txt` is now pinned (Python 3.11). torchaudio was removed: nothing uses it, and pip paired it with a mismatched torch. On Colab, keep the preinstalled torch (command in `requirements.txt`).
    - Run scripts as modules from the repo root: `python -m support.audio clip.wav`, `python -m tools.recorder ...`. `tools/` is a package, so M2's recorder can `from support.audio import ...`.
    - Use `support.audio.preprocess` for microphone arrays (accepts int16) and `load_audio(path, pad=False)` when padding would distort the result (MFCC statistics).
- **Next:** M2 starts T02 (recorder). M3 can start T03 (metrics).
- **Blockers:** Rabbi's collaborator invite needs Rabbi's GitHub username (Settings → Collaborators on the repo page).

### 2026-10-01 · Tanvir Ahmed (M1) · T00 (revision)

- **Done:** switched the method to spoken phrase recognition with 50 phrases, following the pipeline traditional ML → untrained baseline → fine-tuned wav2vec 2.0 (3 / 8 / 15 epochs, white noise). Rewrote the plan, README, protocol, phrase list (`data/prompts/phrases.csv`), poster and this board (new tasks T01–T28).
- **Next:** finish T01 (M1). Once T01 is pushed, M2 can start T02 and M3 can start T03.
- **Blockers:** Rabbi's GitHub username is needed to add him as a collaborator.

### 2026-10-01 · Tanvir Ahmed (M1) · T01 (part 1)

- **Done:** published the repo at https://github.com/minhaz-42/Voices-Speech-Recognition-445 and pushed all planning files.
- **Next:** finish T01 (M1).

### 2026-10-01 · Tanvir Ahmed (M1) · T00

- **Done:** project plan, README, poster, data-collection protocol, consent form, `CLAUDE.md` and this status board.
