# 🎙️ Speaker-Independent Spoken Phrase Recognition

**A Comparative Study of MFCC Classifiers, Fine-Tuned wav2vec 2.0 and Zero-Shot Whisper**

### Speech Recognition Systems · Course Project
**University Project | North South University (NSU)**

![Python](https://img.shields.io/badge/Python-3.11-blue)
![PyTorch](https://img.shields.io/badge/PyTorch-2.x-orange)
![HuggingFace](https://img.shields.io/badge/🤗%20HuggingFace-Transformers-yellow)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Final-brightgreen)

| Course | Section | Group | Instructor |
| :---: | :---: | :---: | :---: |
| CSE445 | 7 | 6 | MSRb |

<p align="center">
  <img src="images/poster_results.png" alt="TenVoices results poster" width="850">
</p>

<p align="center">
  <em>Results poster. Every number and chart on it is filled in from <code>results/</code> by <code>python -m support.presentation</code>.</em>
</p>

| Deliverable | File |
| :--- | :--- |
| Final report (8 pages) | [others/final_report.pdf](others/final_report.pdf) |
| Final presentation | [others/final_presentation.pptx](others/final_presentation.pptx) · [PDF](others/final_presentation.pdf) |
| One-minute demo video | [others/demo_video.mp4](others/demo_video.mp4) |
| Project update report (2 pages) | [others/update_report.pdf](others/update_report.pdf) |
| Project update presentation | [others/update_presentation.pptx](others/update_presentation.pptx) · [PDF](others/update_presentation.pdf) |
| Every model in one table | [results/all_results.csv](results/all_results.csv) · [image](images/all_results_table.png) |
| Verdicts of the five hypotheses | [results/hypotheses.csv](results/hypotheses.csv) |
| Each member's work | [contributions/](contributions/) |

## 📖 Overview
This project builds a **speech recognition system** that recognises which of **50 phrases or sentences** a person has spoken. We evaluate it on **TenVoices**: two **10-speaker** datasets that we select by script from published speech corpora, one of spoken commands and one of non-native English speakers. On both, we compare traditional machine learning, fine-tuned self-supervised speech models and a general-purpose speech-to-text model.

* **Traditional Machine Learning:** MFCC features with k-NN, SVM, Random Forest and XGBoost.
* **Deep Learning baseline:** wav2vec 2.0 with an untrained classification head (chance level).
* **Our approach:** wav2vec 2.0 **fine-tuned** for 3, 8 and 15 epochs with white-noise augmentation, plus WavLM Base+, HuBERT Base and a linear probe for comparison.
* **Open-vocabulary pipeline:** **Whisper** speech-to-text used **zero-shot**; its transcript is matched to the closest of the 50 phrases.

Every model is tested on a random 80/20 split (speakers seen in training) and with **speaker-independent 5-fold cross-validation** (speakers never heard), which is the headline result.

---

## 👥 Team: Who Does What
Each member owns one traditional model, one or two deep-learning runs, a part of the shared work and a set of files. **Each member's work** (tasks with status, results, the files they wrote and every commit under their name) is on one page per member in [contributions/](contributions/), and each member's runs are in their own folder in [results/](results/), with a `RUNS.md` showing each run in detail (model, how it was trained, every split, accuracy per speaker, confusion matrices), all written from the repository by `python -m support.contributions`. **Each member's working page** has their task cards, weekly faculty update and handoff log.

| Slot | Member | Responsible for | Models | Done | Work · page |
| :---: | :--- | :--- | :--- | :--- | :---: |
| M1 | **Tanvir Ahmed** (lead) | Data preparation, shared code (pre-processing, splits, training, evaluation, Whisper, inference), merging everyone's work, final aggregation and report | Random Forest · wav2vec 2.0 15 epochs with / without noise · Whisper | Plan and repository; both TenVoices subsets selected, checked and split; shared training and evaluation code; Random Forest, wav2vec 2.0 15 epochs and Whisper on both datasets; noise tests, speed benchmark, inference; every model on TenVoices-L2; the demo website; final aggregation, report and presentation | [work](contributions/M1_tanvir.md) · [page](docs/team/M1_tanvir.md) |
| M2 | **Md. Shahriar Rakib Rabbi** | Datasheet, dataset statistics, listen-check, subset release | XGBoost · wav2vec 2.0 8 epochs + noise · WavLM Base+ | Phrase loader `support/phrases.py`; datasheet, statistics and listen-check of 100 clips (T09); subset release (T26); XGBoost (T12); wav2vec 2.0 8 epochs (T16); WavLM Base+ 15 epochs (T44) | [work](contributions/M2_rabbi.md) · [page](docs/team/M2_rabbi.md) |
| M3 | **Mahir Ahmed** | Analysis plan, statistics, results table, hypothesis tests, error analysis | k-NN · wav2vec 2.0 3 epochs · HuBERT Base | The M3 tasks were completed on `main` by Tanvir in December 2026: analysis plan (T10), statistics (T33), results table (T20), hypothesis tests (T40), error analysis (T34), literature notes (T37), k-NN (T13), wav2vec 2.0 3 epochs (T17), HuBERT Base (T45) | [work](contributions/M3_mahir.md) · [page](docs/team/M3_mahir.md) |
| M4 | **Shafil Ahmed** | Figures, demo app, poster, slides, demo video | SVM · untrained baseline · linear probe | SVM (T14); untrained wav2vec 2.0 baseline (T18); linear probe on frozen wav2vec 2.0 (T46); visualisation module and figures (T35); first demo app, checked on his own voice (T36, T23); literature notes (T38); posters, slides and the first demo video (T39, T27) | [work](contributions/M4_shafil.md) · [page](docs/team/M4_shafil.md) |

Task board with every task, its owner and status: [docs/STATUS.md](docs/STATUS.md).

---

## 📊 Datasets
We do not record our own audio (the instructor confirmed that published data meets the brief). **TenVoices** is two 10-speaker subsets (5 female, 5 male each) of published datasets, selected by a script with fixed rules, so anyone with the source data gets the same clips.

| | **TenVoices-FSC** (main) | **TenVoices-L2** (accents) |
| :--- | :--- | :--- |
| **Source** | [Fluent Speech Commands](https://fluent.ai/research/fluent-speech-commands/) (Lugosch et al., Interspeech 2019) | [L2-ARCTIC](https://psi.engr.tamu.edu/l2-arctic-corpus/) v5.0 (Zhao et al., Interspeech 2018) |
| **What is said** | Smart-home commands, e.g. "turn on the lights", "put on the music", "turn up the heat in the kitchen" | Read sentences from the CMU ARCTIC prompts |
| **Speakers** | 10 of the 97, chosen by script | 10 non-native speakers: a female and a male each with Hindi, Mandarin, Spanish, Korean and Vietnamese as first language |
| **Classes** | 50 commands; many share most of their words | 50 sentences read by all 10 speakers |
| **Clips** | 1,000 (2 takes per speaker and command); 997 pass every quality check | 500 (1 per speaker and sentence) |
| **Status** | ✅ selected, checked and split | ✅ selected, checked and split (from a free copy of the corpus, `data/SOURCES.md`) |
| **Licence** | CC BY-NC-ND 4.0, academic research only | CC BY-NC 4.0 |

The audio is not in this repository: we publish the subset lists, the selection script and checksums. Sources, download steps and selection rules: [docs/DATASETS.md](docs/DATASETS.md) · datasheet: [data/README.md](data/README.md) · subset release archive: `outputs/release/tenvoices-subsets-v1.zip` (Rabbi, T26)

---

## 🧠 Methodology

### 1. Traditional Machine Learning (Baseline)
* **Features:** Librosa, 13 MFCCs + Δ + ΔΔ, each summarised by mean and standard deviation (78 values), then standardised.
* **Models:** k-NN, SVM, Random Forest and XGBoost; hyper-parameters chosen on validation data only.

### 2. Deep Learning Baseline (Untrained)
* `facebook/wav2vec2-base` with a new classification head for the 50 classes, evaluated **without training** (chance is 2%).

### 3. Our Approach: Fine-Tuning Self-Supervised Speech Models
* **Model:** `facebook/wav2vec2-base` + classification head, fine-tuned on the raw audio.
* **Training:** AdamW, learning rate 3e-5, 10% warm-up, batch size 4 accumulated to 8; 3, 8 and 15 epochs compared.
* **Augmentation:** white noise added to half of the training clips; a 15-epoch run without noise isolates its effect.
* **Model selection:** the best epoch is chosen on validation data, never on the test set.
* **Comparisons:** the same script fine-tunes WavLM Base+ and HuBERT Base; a linear probe trains only a logistic regression on frozen wav2vec 2.0 features.
* **Input:** clips padded to 6 s, never cut. **Hardware:** Google Colab GPU (T4) or Apple Silicon (MPS).

### 4. Open-Vocabulary Pipeline: Whisper (Zero-Shot)
* **Model:** `openai/whisper-small`, English, **no training** on our data.
* **Phrase matching:** transcript and phrases are normalised the same way; the phrase with the smallest word-level edit distance is the prediction, so Whisper fits the same tables as every other model.
* **Extra output:** word and character error rate per clip, speaker and first language.

### Evaluation
Per dataset: random 80/20 split (stratified, seed 42) and 5 speaker-independent folds (2 test speakers, 1 validation, 7 training; every speaker tested once). Metrics: accuracy, macro and weighted F1, confusion matrices, per-speaker accuracy, WER / CER for Whisper. Statistics: bootstrap confidence intervals, McNemar, Wilcoxon and Mann–Whitney tests. Hypotheses H1–H5 and the frozen analysis decisions: [docs/PROJECT_PLAN.md](docs/PROJECT_PLAN.md).

---

## 🏆 Results
Every number below is written from the files in [`results/`](results/) by `python -m support.report --readme`; the same numbers are in the [report](others/final_report.pdf). Each member's runs are in their own folder ([`M1_tanvir/`](results/M1_tanvir/), [`M2_rabbi/`](results/M2_rabbi/), [`M3_mahir/`](results/M3_mahir/), [`M4_shafil/`](results/M4_shafil/)), each with a `RUNS.md` showing every run in detail.

<!-- results: written by python -m support.report --readme; do not edit by hand -->

**TenVoices-FSC**: accuracy on unseen speakers (5 speaker-independent folds pooled, with the 95% bootstrap interval) and on seen speakers (random split); chance is 2%.

| Model | Slot | Unseen speakers (95% CI) | Macro F1, unseen | Folds: mean ± SD | Seen speakers | Drop (points) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| MFCC + k-NN | M3 | **7.5%** (5.9–9.2) | 0.067 | 7.5 ± 2.1 | 16.0% | +8.5 |
| MFCC + SVM | M4 | **22.3%** (19.7–24.8) | 0.219 | 22.3 ± 2.7 | 30.5% | +8.2 |
| MFCC + Random Forest | M1 | **20.9%** (18.5–23.5) | 0.199 | 20.9 ± 3.8 | 31.0% | +10.1 |
| MFCC + XGBoost | M2 | **16.9%** (14.6–19.3) | 0.158 | 16.9 ± 1.6 | 22.0% | +5.1 |
| wav2vec 2.0, untrained head | M4 | **2.8%** (1.8–3.8) | 0.006 | 2.8 ± 0.6 | 2.5% | −0.3 |
| wav2vec 2.0 frozen + linear probe | M4 | **60.5%** (57.6–63.5) | 0.610 | 60.5 ± 14.6 | 69.5% | +9.0 |
| wav2vec 2.0, 3 epochs | M3 | **7.9%** (6.3–9.6) | 0.044 | 7.9 ± 3.9 | 2.0% | −5.9 |
| wav2vec 2.0, 8 epochs + noise | M2 | **21.0%** (18.5–23.5) | 0.198 | 21.0 ± 16.0 | 40.5% | +19.5 |
| wav2vec 2.0, 15 epochs + noise | M1 | **88.5%** (86.4–90.4) | 0.881 | 88.5 ± 10.4 | 100.0% | +11.5 |
| wav2vec 2.0, 15 epochs | M1 | **92.8%** (91.2–94.4) | 0.927 | 92.8 ± 6.5 | 85.5% | −7.3 |
| WavLM Base+, 15 epochs + noise | M2 | **33.6%** (30.7–36.6) | 0.354 | 33.6 ± 28.0 | 39.0% | +5.4 |
| HuBERT Base, 15 epochs + noise | M3 | **54.7%** (51.6–57.7) | 0.524 | 54.7 ± 11.6 | 54.5% | −0.2 |
| Whisper small, zero-shot | M1 | **98.7%** (98.0–99.3) | 0.987 | 98.7 ± 0.9 | 99.0% | +0.3 |

**TenVoices-L2**: accuracy on unseen speakers (5 speaker-independent folds pooled, with the 95% bootstrap interval) and on seen speakers (random split); chance is 2%.

| Model | Slot | Unseen speakers (95% CI) | Macro F1, unseen | Folds: mean ± SD | Seen speakers | Drop (points) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| MFCC + k-NN | M3 | **8.2%** (5.8–10.6) | 0.072 | 8.2 ± 2.5 | 1.0% | −7.2 |
| MFCC + SVM | M4 | **15.4%** (12.4–18.6) | 0.149 | 15.4 ± 5.3 | 11.0% | −4.4 |
| MFCC + Random Forest | M1 | **17.0%** (13.8–20.4) | 0.149 | 17.0 ± 2.5 | 9.0% | −8.0 |
| MFCC + XGBoost | M2 | **11.0%** (8.4–13.8) | 0.103 | 11.0 ± 3.2 | 11.0% | +0.0 |
| wav2vec 2.0, untrained head | M4 | **3.0%** (1.6–4.6) | 0.009 | 3.0 ± 1.4 | 3.0% | +0.0 |
| wav2vec 2.0 frozen + linear probe | M4 | **62.0%** (57.8–66.2) | 0.619 | 62.0 ± 1.2 | 60.0% | −2.0 |
| wav2vec 2.0, 3 epochs | M3 | **4.4%** (2.8–6.2) | 0.020 | 4.4 ± 1.1 | 3.0% | −1.4 |
| wav2vec 2.0, 8 epochs + noise | M2 | **13.4%** (10.4–16.4) | 0.088 | 13.4 ± 3.1 | 14.0% | +0.6 |
| wav2vec 2.0, 15 epochs + noise | M1 | **30.8%** (26.8–35.0) | 0.256 | 30.8 ± 12.2 | 52.0% | +21.2 |
| wav2vec 2.0, 15 epochs | M1 | **80.0%** (76.4–83.4) | 0.792 | 80.0 ± 11.2 | 79.0% | −1.0 |
| WavLM Base+, 15 epochs + noise | M2 | **83.6%** (80.2–86.8) | 0.844 | 83.6 ± 7.2 | 70.0% | −13.6 |
| HuBERT Base, 15 epochs + noise | M3 | **27.0%** (23.2–31.0) | 0.221 | 27.0 ± 10.2 | 30.0% | +3.0 |
| Whisper small, zero-shot | M1 | **99.6%** (99.0–100.0) | 0.996 | 99.6 ± 0.5 | 100.0% | +0.4 |

**Hypotheses** (fixed before any model was trained; decided by `python -m support.hypotheses`):

| Hypothesis | Dataset | Measure (points) | Value | p | Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **H1** Fine-tuned wav2vec 2.0 beats the best traditional model on unseen speakers | TenVoices-FSC | accuracy: fine-tuned − MFCC | +66.2 | < 0.001 | **holds** |
| **H1** Fine-tuned wav2vec 2.0 beats the best traditional model on unseen speakers | TenVoices-L2 | accuracy: fine-tuned − MFCC | +13.8 | < 0.001 | **does not hold** |
| **H2** Traditional models depend more on knowing the speaker | TenVoices-FSC | drop: MFCC − fine-tuned | −3.3 | – | **does not hold** |
| **H2** Traditional models depend more on knowing the speaker | TenVoices-L2 | drop: MFCC − fine-tuned | −29.2 | – | **does not hold** |
| **H3** White-noise augmentation improves robustness | TenVoices-FSC | smaller gain at 10, 5 dB | +16.6 | – | **does not hold** |
| **H3** White-noise augmentation improves robustness | TenVoices-L2 | smaller gain at 10, 5 dB | +18.2 | – | **does not hold** |
| **H4** Longer fine-tuning has diminishing returns | TenVoices-FSC | gain 3→8 − gain 8→15 | −54.4 | – | **does not hold** |
| **H4** Longer fine-tuning has diminishing returns | TenVoices-L2 | gain 3→8 − gain 8→15 | −8.4 | – | **does not hold** |
| **H5** A general-purpose speech-to-text model struggles more with non-native speech | TenVoices-L2 vs TenVoices-FSC | median WER: L2 − FSC | +4.2 | 0.003 | **holds** |

**Noise robustness, TenVoices-FSC** (unseen speakers; white noise added to the test clips, identical for every model):

| Model | Clean | 20 dB | 10 dB | 5 dB |
| :--- | :---: | :---: | :---: | :---: |
| MFCC + Random Forest | 20.9% | 4.9% | 2.3% | 2.2% |
| wav2vec 2.0, 15 epochs + noise | 88.5% | 86.8% | 82.1% | 74.5% |
| wav2vec 2.0, 15 epochs | 92.8% | 92.1% | 65.5% | 30.7% |

**Noise robustness, TenVoices-L2** (unseen speakers; white noise added to the test clips, identical for every model):

| Model | Clean | 20 dB | 10 dB | 5 dB |
| :--- | :---: | :---: | :---: | :---: |
| MFCC + Random Forest | 17.0% | 2.8% | 2.0% | 2.2% |
| wav2vec 2.0, 15 epochs + noise | 30.8% | 30.4% | 27.8% | 20.8% |
| wav2vec 2.0, 15 epochs | 80.0% | 49.6% | 6.2% | 2.6% |

<!-- end of results -->

<p align="center">
  <img src="images/report/overview.png" alt="Accuracy of every model on seen and unseen speakers" width="850">
</p>

**What the results show**

* **Pre-training decides the ranking.** Zero-shot Whisper is the most accurate system on both datasets without any training on our clips; frozen wav2vec 2.0 features with a logistic regression beat every MFCC model by a wide margin; MFCC statistics with classical classifiers stay far below both on speakers they have not heard.
* **Fine-tuning needs data and time.** On TenVoices-FSC (700 training clips per fold) fine-tuned wav2vec 2.0 clearly beats the linear probe; on TenVoices-L2 (350 clips per fold) the same recipe stays below it, and passes it only when trained without noise augmentation. The model starts to learn only after about three epochs, so the 3- and 8-epoch runs stop too early. The same 15-epoch recipe ranks the other self-supervised models differently on the two datasets (WavLM Base+ is far below wav2vec 2.0 on TenVoices-FSC and far above it on TenVoices-L2; HuBERT Base is below it on both), and every setting was trained once, so these comparisons are indicative only.
* **Noise training buys robustness at a price.** The model trained with white noise stays usable at 5 dB where the model trained without it collapses, but it loses more accuracy on clean audio than hypothesis H3 allowed, and far more on the small TenVoices-L2, where the augmentation slows the learning. MFCC models fall close to chance level as soon as noise is added.
* **Accents raise Whisper's word errors, not its phrase errors.** Its word error rate is higher on the non-native speakers of TenVoices-L2, mainly for three of the five first languages, yet matching the transcript to the nearest sentence still finds the right one almost every time.
* **Failed hypotheses are reported as they are.** The hypotheses and their pass criteria were fixed before any model was trained; the report discusses why some of them did not hold in the form we stated them.

<p align="center">
  <img src="images/report/learning_curves.png" alt="Validation accuracy per epoch of the fine-tuned models" width="850">
</p>
<p align="center">
  <img src="images/report/noise.png" alt="Accuracy against the noise added to the test clips" width="850">
</p>

* **Errors:** which commands each model confuses, and accuracy per kind of request, speaker and first language: [results/errors/](results/errors/).
* **Speed** (`results/M1_tanvir/benchmark_fsc.csv`): time per clip and model size of fine-tuned wav2vec 2.0 and Random Forest; both are fast enough for live use.
* **Confusion matrices and more figures** per member: [M1](results/M1_tanvir/README.md) · [M2](results/M2_rabbi/README.md) · [M3](results/M3_mahir/README.md) · [M4](results/M4_shafil/README.md).
* **Dataset quality:** datasheet [data/README.md](data/README.md), statistics figure `images/dataset_fsc.png`, and a listen-check of 100 clips (`data/listen_check_fsc.csv`).

### Demo website
`python app.py` starts the **demo website**, a local site in three steps: (1) give it a voice, by pressing one of the real recorded voices, speaking into the microphone or uploading an audio or video clip; (2) see the command it detected in large type, with the language it heard and Whisper's transcript; (3) see what each recogniser answered and how often it is right on new voices. The answer is always one of the 50 commands; a weak match is called the closest command. The one-minute video [others/demo_video.mp4](others/demo_video.mp4) shows it running on real voices; its voice-over is a synthetic ElevenLabs voice (elevenlabs.io).

The real voices are not ours and not from our training data: nine volunteers of the SLURP dataset (audio CC BY-NC 4.0), each speaking one of the 50 commands in English, and six recordings from Tatoeba (CC BY-NC 4.0 and CC BY 4.0) of such commands in German, Russian, French, Spanish and Japanese. `python docs/sources/demo_video/get_real_voices.py outputs/real_voices` downloads them (audio is never in git); the site offers twelve of them as examples. On the nine English clips Whisper found the command for 8, our fine-tuned wav2vec 2.0 for 4 and Random Forest for 1; on the six other-language clips Whisper named the language every time and its translation reached the exact command once and a closely related one three times ([results/demo_voices/real_voices.csv](results/demo_voices/real_voices.csv), every clip and every answer). A demonstration, not an evaluation, but a reminder that a model trained on ten speakers loses accuracy on recordings made elsewhere.

<p align="center">
  <img src="images/demo_site.png" alt="The Earshot demo website" width="850">
</p>

---

## 📁 Repository Structure
```text
Voices-Speech-Recognition-445/
|-- README.md               this page: overview, team, results, how to run
|-- main.py                 inference: audio / video / microphone -> top-5 phrases
|-- requirements.txt
|-- AGENTS.md, CLAUDE.md    rules for members and AI assistants
|-- contributions/          ONE PAGE PER MEMBER FOR THE FACULTY: tasks, results, files, commits (generated)
|-- configs/config.yaml     every setting (paths, audio, models, training)
|-- support/                ALL code, one shared module per job (code map: support/README.md)
|-- tests/                  unit tests for every module
|-- notebooks/              Colab notebook for GPU training
|-- data/                   subset lists, phrase lists, splits, sources (audio is not in git)
|-- results/                ONE FOLDER PER MEMBER: their runs, figures, README and RUNS.md (every run in detail)
|   |-- M1_tanvir/          Tanvir's runs, noise tests, benchmark and figures
|   |-- M2_rabbi/           Rabbi's runs and figures
|   |-- M3_mahir/           The M3 runs (k-NN, wav2vec 2.0 3 epochs, HuBERT)
|   `-- M4_shafil/          Shafil's runs and figures
|-- images/                 posters, figures of the report (images/report/), other figures
|-- others/                 the five files the course asks for: final and update report (PDF),
|                           final and update presentation (PPTX, plus a PDF copy), demo video
`-- docs/
    |-- sources/            templates of the reports, slides and posters; demo video scripts
    |-- team/               ONE PAGE PER MEMBER: role, files, tasks, faculty update, task cards
    |-- STATUS.md           task board and merge log
    |-- PROJECT_PLAN.md     design, hypotheses, evaluation protocol, file ownership, risks
    |-- DATASETS.md         dataset sources, licences, selection rules
    |-- RUNS.md             how to run any model, locally or on Colab
    `-- CONTRIBUTING.md     the workflow as plain git commands
```

---

## 🛠️ Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/minhaz-42/Voices-Speech-Recognition-445.git
    cd Voices-Speech-Recognition-445
    ```

2.  **Create a virtual environment with Python 3.11 (Recommended):**
    ```bash
    python3.11 -m venv venv
    # Windows
    .\venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

---

## 🚀 Usage
Run every command from the repository root; scripts in `support/` run as modules (`python -m support.<name>`). Getting the audio and running a model step by step: [docs/RUNS.md](docs/RUNS.md).

| Command | Purpose |
| :--- | :--- |
| `python -m unittest discover -s tests -v` | Run the unit tests |
| `python -m support.config` | Print the settings and resolved paths |
| `python -m support.audio clip.wav [--out clip_16k.wav]` | Pre-process one clip (mono, 16 kHz, trimmed, normalised, padded to 6 s) |
| `python -m support.whisper_asr clip.wav` | Transcribe a clip with Whisper (zero-shot) and show the 5 nearest phrases |
| `python -m support.select_subsets --dataset fsc` | Select a 10-speaker subset from the downloaded dataset |
| `python -m support.qc_report --dataset fsc` | Quality report of a subset |
| `python -m support.dataset --dataset fsc --build` | Processed 16 kHz copies + manifest (checks every clip's SHA-256) |
| `python -m support.make_splits --dataset fsc` | Random 80/20 split + 5 speaker-independent folds, leakage-checked |
| `python -m support.classical --dataset fsc --model svm --split all` | Train and evaluate a traditional model (`random_forest`, `xgboost`, `knn`, `svm`) |
| `python -m support.train_wav2vec2 --dataset fsc --epochs 15 --noise white` | Fine-tune wav2vec 2.0 on every split (`--untrained` for the baseline, `--model` for WavLM / HuBERT); Colab: `notebooks/train_wav2vec2.ipynb` |
| `python -m support.whisper_asr --dataset fsc --split all` | Zero-shot Whisper on the same test clips, with WER per speaker and first language |
| `python -m support.dataset_stats --dataset fsc` | Generate dataset duration statistics and demographics figure (`images/dataset_fsc.png`, Rabbi, T09) |
| `python -m support.make_release` | Package the subset release archive with checksums (`outputs/release/tenvoices-subsets-v1.zip`, Rabbi, T26) |
| `python -m support.evaluate --dataset fsc --run random_forest` | Rebuild a run's metrics, reports and confusion matrices |
| `python -m support.noise_test --run w2v2_15ep_noise --dataset fsc` | Accuracy with white noise at 20 / 10 / 5 dB |
| `python main.py --audio clip.wav --model <saved model>` | Top-5 phrases for an audio file (also `--video`, `--mic`, `--asr whisper`, `--benchmark N`) |
| `python app.py` | The live demo website (real voices, microphone or file; `--samples <folder>`, `--no-whisper`, `--device cpu`, `--port`) |
| `python docs/sources/demo_video/get_real_voices.py outputs/real_voices` | Download the real voices of the demo (SLURP volunteers, Tatoeba speakers) |
| `python -m support.results_table` | Every run in `results/` → `results/all_results.csv`, per-speaker tables and `images/all_results_table.png` |
| `python -m support.hypotheses` | Verdicts of H1–H5, exactly as fixed in advance → `results/hypotheses.csv` |
| `python -m support.error_analysis --all` | Most-confused phrases, accuracy per category, speaker and first language → `results/errors/` |
| `python -m support.report_figures` · `python -m support.report` | Figures of the report (`images/report/`) and the report itself (`others/final_report.pdf`); `--readme` rewrites the results block of this page |
| `python -m support.presentation` · `python -m support.slides_pptx` | Poster and slides filled from `results/`, then `others/final_presentation.pptx` |
| `python -m support.report --update` · `python -m support.slides_pptx --update` | The project update report and presentation (`others/update_report.pdf`, `others/update_presentation.pptx`) |
| `python -m support.contributions` | One page per member in `contributions/`: tasks, results, files and commits, from the repository (T50) |

---

## 🔮 Future Work
* **Longer and repeated training:** more epochs or a higher learning rate, with several seeds, since even the 15-epoch runs had not finished learning.
* **Milder and realistic noise:** a narrower noise range that costs less clean accuracy, and noise other than white noise.
* **More speakers:** all 97 speakers of Fluent Speech Commands, to measure how accuracy grows with the number of training speakers.
* **Non-native speech:** fine-tune Whisper or a CTC model on accented speech, and record the same commands with Bangladeshi speakers.

---

## 🔒 Ethics & Licences
* **No new recordings:** we record no one and store no personal data. Both datasets were collected and released by their authors; speakers appear only under the datasets' own anonymous IDs.
* **Licences respected:** Fluent Speech Commands (CC BY-NC-ND 4.0, academic research only) and L2-ARCTIC (CC BY-NC 4.0) are used non-commercially and cited. Their audio stays in a private team folder and is never committed or re-published.

---

## 🔄 Team Workflow
Every member works on their own branch (`dev_shahriar`, `dev_mahir`, `dev_shafil`), by hand or with any AI assistant, pushes at the end of every session and opens a pull request; Tanvir reviews and merges into `main`. Steps: [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) · rules for assistants: [AGENTS.md](AGENTS.md).

---

## 📄 License
* **Code, subset lists and selection script:** [MIT](LICENSE).
* **Audio:** not distributed here. Fluent Speech Commands: CC BY-NC-ND 4.0 ([Lugosch et al., 2019](https://arxiv.org/abs/1904.03670)); L2-ARCTIC: CC BY-NC 4.0 ([Zhao et al., 2018](https://doi.org/10.21437/Interspeech.2018-1110)).
