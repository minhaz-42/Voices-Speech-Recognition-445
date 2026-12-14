# results/M3_mahir/: the M3 runs

The runs of the M3 workstream (Mahir Ahmed's slot) are written here by the shared scripts (`result_folders` in `configs/config.yaml`), so they never mix with the other members' runs. They were run by Tanvir on `main` in December 2026, as Mahir was unavailable.

**Every run in detail, with all its numbers: [RUNS.md](RUNS.md)** (model, how it was trained, every split, accuracy per speaker, confusion matrices; written from the files in this folder by `python -m support.contributions`).

| Path | What |
|---|---|
| `knn/{fsc,l2arctic}/` | k-NN on MFCC features (T13, T47) |
| `w2v2_3ep/{fsc,l2arctic}/` | wav2vec 2.0 fine-tuned 3 epochs, no noise (T17, T47) |
| `hubert_15ep_noise/{fsc,l2arctic}/` | HuBERT Base fine-tuned 15 epochs with white-noise augmentation (T45, T47) |
| `figures/confusion/` | Confusion matrices of every run (random split and pooled folds) |
| `figures/*.png` | The figures below |

Each run folder holds `summary.json` (random split, pooled folds, each fold, mean ± std, settings), `predictions_<split>.csv`, and `random/` and `folds/` with metrics, classification report, per-speaker accuracy and confusion matrix. What these runs get wrong is analysed in [`results/errors/`](../errors/README.md).

**Redraw every figure:** `python -m support.figures --folder M3_mahir` (no GPU). Every figure is drawn from the files in this folder only.

## Figures

### Seen vs unseen speakers
![Seen vs unseen speakers](figures/seen_vs_unseen.png)

Hollow circle: random split (the test speakers were also heard in training). Diamond: the 5 speaker-independent folds pooled. Small dots: each fold.

### Fine-tuning curves
![Fine-tuning curves, TenVoices-FSC](figures/training_curves_fsc.png)
![Fine-tuning curves, TenVoices-L2](figures/training_curves_l2arctic.png)

Loss and validation accuracy per epoch: the mean of the 5 folds with their range, every fold as a thin line, and a star at the epoch that was kept. In three epochs the loss has barely moved from its starting value, which is why the 3-epoch run stays near chance level.

### Accuracy per speaker
![Accuracy per speaker, TenVoices-FSC](figures/per_speaker_fsc.png)
![Accuracy per speaker, TenVoices-L2](figures/per_speaker_l2arctic.png)

### Confidence
![Confidence, TenVoices-FSC](figures/confidence_fsc.png)
![Confidence, TenVoices-L2](figures/confidence_l2arctic.png)
