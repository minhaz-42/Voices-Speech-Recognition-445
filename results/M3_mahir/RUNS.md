# Mahir Ahmed (M3): runs and results

Every number on this page is read from the run's files in [results/](../../results/). **Unseen speakers:** speaker-independent 5-fold cross-validation, each fold tests speakers never heard in training (the headline). **Random split:** 80 / 20, the test speakers were also heard in training.

Runs: [k-NN, TenVoices-FSC](#k-nn--tenvoices-fsc) · [k-NN, TenVoices-L2](#k-nn--tenvoices-l2) · [wav2vec 2.0, 3 epochs, TenVoices-FSC](#wav2vec-20-3-epochs--tenvoices-fsc) · [wav2vec 2.0, 3 epochs, TenVoices-L2](#wav2vec-20-3-epochs--tenvoices-l2) · [HuBERT Base, 15 epochs + noise, TenVoices-FSC](#hubert-base-15-epochs--noise--tenvoices-fsc) · [HuBERT Base, 15 epochs + noise, TenVoices-L2](#hubert-base-15-epochs--noise--tenvoices-l2)

## k-NN · TenVoices-FSC

| | |
|---|---|
| **Model** | k-NN on 78 MFCC statistics per clip (13 MFCCs + deltas + delta-deltas, mean and standard deviation; FFT 512, hop 160, 40 mel bands) |
| **How** | Hyper-parameters chosen per split on the validation speakers (best validation accuracy); the choice is in the table below. |
| **Data** | random split 720 / 80 / 200; each fold 700 / 100 / 200 (train / validation / test clips) |
| **Run folder** | [results/M3_mahir/knn/fsc/](../../results/M3_mahir/knn/fsc/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 200 | 16.0% | 0.160 | n_neighbors=1, weights=uniform | 20.0% |
| Fold 1 | 200 | 5.0% | 0.044 | n_neighbors=1, weights=uniform | 15.0% |
| Fold 2 | 200 | 5.5% | 0.043 | n_neighbors=5, weights=uniform | 10.0% |
| Fold 3 | 200 | 9.5% | 0.087 | n_neighbors=3, weights=uniform | 8.0% |
| Fold 4 | 200 | 8.5% | 0.038 | n_neighbors=3, weights=uniform | 9.0% |
| Fold 5 | 200 | 9.0% | 0.069 | n_neighbors=5, weights=distance | 9.0% |
| **All folds (unseen speakers)** | 1000 | **7.5%** | **0.067** | fold mean 7.5% ± 2.1 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `2ojo7YRL7Gck83Z3` | 100 | 8 | 8.0% |
| `7B4XmNppyrCK977p` | 100 | 1 | 1.0% |
| `7NqqnAOPVVSKnxyv` | 100 | 9 | 9.0% |
| `9EWlVBQo9rtqRYdy` | 100 | 6 | 6.0% |
| `M4ybygBlWqImBn9oZ` | 100 | 11 | 11.0% |
| `NgXwdx5KkZI5GRWa` | 100 | 10 | 10.0% |
| `R3mexpM2YAtdPbL7` | 100 | 10 | 10.0% |
| `W4XOzzNEbrtZz4dW` | 100 | 7 | 7.0% |
| `k5bqyxx2lzIbrlg9` | 100 | 10 | 10.0% |
| `zZezMeg5XvcbRdg3` | 100 | 3 | 3.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M3_mahir/figures/confusion/knn_fsc_folds.png" alt="knn_fsc_folds" width="420"> <img src="../../results/M3_mahir/figures/confusion/knn_fsc_random.png" alt="knn_fsc_random" width="420">

## k-NN · TenVoices-L2

| | |
|---|---|
| **Model** | k-NN on 78 MFCC statistics per clip (13 MFCCs + deltas + delta-deltas, mean and standard deviation; FFT 512, hop 160, 40 mel bands) |
| **How** | Hyper-parameters chosen per split on the validation speakers (best validation accuracy); the choice is in the table below. |
| **Data** | random split 360 / 40 / 100; each fold 350 / 50 / 100 (train / validation / test clips) |
| **Run folder** | [results/M3_mahir/knn/l2arctic/](../../results/M3_mahir/knn/l2arctic/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 100 | 1.0% | 0.013 | n_neighbors=1, weights=uniform | 0.0% |
| Fold 1 | 100 | 8.0% | 0.061 | n_neighbors=3, weights=distance | 20.0% |
| Fold 2 | 100 | 10.0% | 0.073 | n_neighbors=7, weights=distance | 12.0% |
| Fold 3 | 100 | 10.0% | 0.072 | n_neighbors=7, weights=distance | 8.0% |
| Fold 4 | 100 | 4.0% | 0.031 | n_neighbors=7, weights=distance | 10.0% |
| Fold 5 | 100 | 9.0% | 0.062 | n_neighbors=1, weights=uniform | 6.0% |
| **All folds (unseen speakers)** | 500 | **8.2%** | **0.072** | fold mean 8.2% ± 2.5 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `ASI` | 50 | 6 | 12.0% |
| `BWC` | 50 | 3 | 6.0% |
| `EBVS` | 50 | 4 | 8.0% |
| `HJK` | 50 | 2 | 4.0% |
| `HQTV` | 50 | 5 | 10.0% |
| `LXC` | 50 | 7 | 14.0% |
| `NJS` | 50 | 6 | 12.0% |
| `PNV` | 50 | 4 | 8.0% |
| `TNI` | 50 | 2 | 4.0% |
| `YKWK` | 50 | 2 | 4.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M3_mahir/figures/confusion/knn_l2arctic_folds.png" alt="knn_l2arctic_folds" width="420"> <img src="../../results/M3_mahir/figures/confusion/knn_l2arctic_random.png" alt="knn_l2arctic_random" width="420">

## wav2vec 2.0, 3 epochs · TenVoices-FSC

| | |
|---|---|
| **Model** | `facebook/wav2vec2-base`, fine-tuned for 3 epochs |
| **How** | no noise augmentation; learning rate 3e-05, batch 4 × 2 accumulation steps, 10% warm-up, feature encoder frozen; the epoch with the best validation accuracy is kept; trained on `mps`. |
| **Data** | random split 720 / 80 / 200; each fold 700 / 100 / 200 (train / validation / test clips) |
| **Run folder** | [results/M3_mahir/w2v2_3ep/fsc/](../../results/M3_mahir/w2v2_3ep/fsc/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 200 | 2.0% | 0.001 | epoch 1 | 2.5% |
| Fold 1 | 200 | 2.0% | 0.001 | epoch 1 | 2.0% |
| Fold 2 | 200 | 13.0% | 0.085 | epoch 3 | 13.0% |
| Fold 3 | 200 | 7.5% | 0.019 | epoch 2 | 10.0% |
| Fold 4 | 200 | 9.0% | 0.034 | epoch 1 | 11.0% |
| Fold 5 | 200 | 8.0% | 0.014 | epoch 3 | 6.0% |
| **All folds (unseen speakers)** | 1000 | **7.9%** | **0.044** | fold mean 7.9% ± 3.9 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `2ojo7YRL7Gck83Z3` | 100 | 8 | 8.0% |
| `7B4XmNppyrCK977p` | 100 | 13 | 13.0% |
| `7NqqnAOPVVSKnxyv` | 100 | 8 | 8.0% |
| `9EWlVBQo9rtqRYdy` | 100 | 9 | 9.0% |
| `M4ybygBlWqImBn9oZ` | 100 | 9 | 9.0% |
| `NgXwdx5KkZI5GRWa` | 100 | 13 | 13.0% |
| `R3mexpM2YAtdPbL7` | 100 | 7 | 7.0% |
| `W4XOzzNEbrtZz4dW` | 100 | 2 | 2.0% |
| `k5bqyxx2lzIbrlg9` | 100 | 8 | 8.0% |
| `zZezMeg5XvcbRdg3` | 100 | 2 | 2.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M3_mahir/figures/confusion/w2v2_3ep_fsc_folds.png" alt="w2v2_3ep_fsc_folds" width="420"> <img src="../../results/M3_mahir/figures/confusion/w2v2_3ep_fsc_random.png" alt="w2v2_3ep_fsc_random" width="420">

## wav2vec 2.0, 3 epochs · TenVoices-L2

| | |
|---|---|
| **Model** | `facebook/wav2vec2-base`, fine-tuned for 3 epochs |
| **How** | no noise augmentation; learning rate 3e-05, batch 4 × 2 accumulation steps, 10% warm-up, feature encoder frozen; the epoch with the best validation accuracy is kept; trained on `mps`. |
| **Data** | random split 360 / 40 / 100; each fold 350 / 50 / 100 (train / validation / test clips) |
| **Run folder** | [results/M3_mahir/w2v2_3ep/l2arctic/](../../results/M3_mahir/w2v2_3ep/l2arctic/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 100 | 3.0% | 0.006 | epoch 2 | 2.5% |
| Fold 1 | 100 | 4.0% | 0.008 | epoch 3 | 10.0% |
| Fold 2 | 100 | 6.0% | 0.013 | epoch 2 | 8.0% |
| Fold 3 | 100 | 3.0% | 0.008 | epoch 2 | 4.0% |
| Fold 4 | 100 | 4.0% | 0.005 | epoch 1 | 4.0% |
| Fold 5 | 100 | 5.0% | 0.025 | epoch 3 | 8.0% |
| **All folds (unseen speakers)** | 500 | **4.4%** | **0.020** | fold mean 4.4% ± 1.1 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `ASI` | 50 | 1 | 2.0% |
| `BWC` | 50 | 4 | 8.0% |
| `EBVS` | 50 | 2 | 4.0% |
| `HJK` | 50 | 2 | 4.0% |
| `HQTV` | 50 | 2 | 4.0% |
| `LXC` | 50 | 2 | 4.0% |
| `NJS` | 50 | 1 | 2.0% |
| `PNV` | 50 | 3 | 6.0% |
| `TNI` | 50 | 3 | 6.0% |
| `YKWK` | 50 | 2 | 4.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M3_mahir/figures/confusion/w2v2_3ep_l2arctic_folds.png" alt="w2v2_3ep_l2arctic_folds" width="420"> <img src="../../results/M3_mahir/figures/confusion/w2v2_3ep_l2arctic_random.png" alt="w2v2_3ep_l2arctic_random" width="420">

## HuBERT Base, 15 epochs + noise · TenVoices-FSC

| | |
|---|---|
| **Model** | `facebook/hubert-base-ls960`, fine-tuned for 15 epochs |
| **How** | white noise added to 50% of the training clips at 5–30 dB SNR; learning rate 3e-05, batch 4 × 2 accumulation steps, 10% warm-up, feature encoder frozen; the epoch with the best validation accuracy is kept; trained on `mps`. |
| **Data** | random split 720 / 80 / 200; each fold 700 / 100 / 200 (train / validation / test clips) |
| **Run folder** | [results/M3_mahir/hubert_15ep_noise/fsc/](../../results/M3_mahir/hubert_15ep_noise/fsc/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 200 | 54.5% | 0.477 | epoch 13 | 53.8% |
| Fold 1 | 200 | 39.5% | 0.333 | epoch 14 | 41.0% |
| Fold 2 | 200 | 55.0% | 0.508 | epoch 15 | 56.0% |
| Fold 3 | 200 | 68.0% | 0.630 | epoch 13 | 63.0% |
| Fold 4 | 200 | 47.5% | 0.403 | epoch 14 | 48.0% |
| Fold 5 | 200 | 63.5% | 0.560 | epoch 15 | 66.0% |
| **All folds (unseen speakers)** | 1000 | **54.7%** | **0.524** | fold mean 54.7% ± 11.6 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `2ojo7YRL7Gck83Z3` | 100 | 65 | 65.0% |
| `7B4XmNppyrCK977p` | 100 | 60 | 60.0% |
| `7NqqnAOPVVSKnxyv` | 100 | 66 | 66.0% |
| `9EWlVBQo9rtqRYdy` | 100 | 49 | 49.0% |
| `M4ybygBlWqImBn9oZ` | 100 | 46 | 46.0% |
| `NgXwdx5KkZI5GRWa` | 100 | 50 | 50.0% |
| `R3mexpM2YAtdPbL7` | 100 | 70 | 70.0% |
| `W4XOzzNEbrtZz4dW` | 100 | 38 | 38.0% |
| `k5bqyxx2lzIbrlg9` | 100 | 62 | 62.0% |
| `zZezMeg5XvcbRdg3` | 100 | 41 | 41.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M3_mahir/figures/confusion/hubert_15ep_noise_fsc_folds.png" alt="hubert_15ep_noise_fsc_folds" width="420"> <img src="../../results/M3_mahir/figures/confusion/hubert_15ep_noise_fsc_random.png" alt="hubert_15ep_noise_fsc_random" width="420">

## HuBERT Base, 15 epochs + noise · TenVoices-L2

| | |
|---|---|
| **Model** | `facebook/hubert-base-ls960`, fine-tuned for 15 epochs |
| **How** | white noise added to 50% of the training clips at 5–30 dB SNR; learning rate 3e-05, batch 4 × 2 accumulation steps, 10% warm-up, feature encoder frozen; the epoch with the best validation accuracy is kept; trained on `mps`. |
| **Data** | random split 360 / 40 / 100; each fold 350 / 50 / 100 (train / validation / test clips) |
| **Run folder** | [results/M3_mahir/hubert_15ep_noise/l2arctic/](../../results/M3_mahir/hubert_15ep_noise/l2arctic/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 100 | 30.0% | 0.230 | epoch 14 | 20.0% |
| Fold 1 | 100 | 41.0% | 0.332 | epoch 14 | 32.0% |
| Fold 2 | 100 | 29.0% | 0.230 | epoch 12 | 38.0% |
| Fold 3 | 100 | 13.0% | 0.059 | epoch 8 | 24.0% |
| Fold 4 | 100 | 23.0% | 0.146 | epoch 13 | 24.0% |
| Fold 5 | 100 | 29.0% | 0.222 | epoch 15 | 38.0% |
| **All folds (unseen speakers)** | 500 | **27.0%** | **0.221** | fold mean 27.0% ± 10.2 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `ASI` | 50 | 20 | 40.0% |
| `BWC` | 50 | 17 | 34.0% |
| `EBVS` | 50 | 4 | 8.0% |
| `HJK` | 50 | 7 | 14.0% |
| `HQTV` | 50 | 10 | 20.0% |
| `LXC` | 50 | 12 | 24.0% |
| `NJS` | 50 | 9 | 18.0% |
| `PNV` | 50 | 19 | 38.0% |
| `TNI` | 50 | 21 | 42.0% |
| `YKWK` | 50 | 16 | 32.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M3_mahir/figures/confusion/hubert_15ep_noise_l2arctic_folds.png" alt="hubert_15ep_noise_l2arctic_folds" width="420"> <img src="../../results/M3_mahir/figures/confusion/hubert_15ep_noise_l2arctic_random.png" alt="hubert_15ep_noise_l2arctic_random" width="420">

---

Written by `python -m support.contributions` from the result files; do not edit by hand. Back to [Mahir Ahmed](../../contributions/M3_mahir.md) · [who did what](../../contributions/README.md)
