# Shafil Ahmed (M4): runs and results

Every number on this page is read from the run's files in [results/](../../results/). **Unseen speakers:** speaker-independent 5-fold cross-validation, each fold tests speakers never heard in training (the headline). **Random split:** 80 / 20, the test speakers were also heard in training.

Runs: [SVM, TenVoices-FSC](#svm--tenvoices-fsc) · [SVM, TenVoices-L2](#svm--tenvoices-l2) · [wav2vec 2.0, untrained, TenVoices-FSC](#wav2vec-20-untrained--tenvoices-fsc) · [wav2vec 2.0, untrained, TenVoices-L2](#wav2vec-20-untrained--tenvoices-l2) · [wav2vec 2.0 linear probe, TenVoices-FSC](#wav2vec-20-linear-probe--tenvoices-fsc) · [wav2vec 2.0 linear probe, TenVoices-L2](#wav2vec-20-linear-probe--tenvoices-l2)

## SVM · TenVoices-FSC

| | |
|---|---|
| **Model** | SVM on 78 MFCC statistics per clip (13 MFCCs + deltas + delta-deltas, mean and standard deviation; FFT 512, hop 160, 40 mel bands) |
| **How** | Hyper-parameters chosen per split on the validation speakers (best validation accuracy); the choice is in the table below. |
| **Data** | random split 720 / 80 / 200; each fold 700 / 100 / 200 (train / validation / test clips) |
| **Run folder** | [results/M4_shafil/svm/fsc/](../../results/M4_shafil/svm/fsc/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 200 | 30.5% | 0.304 | C=10, gamma=0.01 | 26.2% |
| Fold 1 | 200 | 20.5% | 0.172 | C=10, gamma=scale | 24.0% |
| Fold 2 | 200 | 27.0% | 0.230 | C=1, gamma=0.01 | 27.0% |
| Fold 3 | 200 | 22.0% | 0.183 | C=1, gamma=0.01 | 17.0% |
| Fold 4 | 200 | 21.0% | 0.194 | C=1, gamma=0.01 | 25.0% |
| Fold 5 | 200 | 21.0% | 0.185 | C=10, gamma=scale | 15.0% |
| **All folds (unseen speakers)** | 1000 | **22.3%** | **0.219** | fold mean 22.3% ± 2.7 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `2ojo7YRL7Gck83Z3` | 100 | 18 | 18.0% |
| `7B4XmNppyrCK977p` | 100 | 23 | 23.0% |
| `7NqqnAOPVVSKnxyv` | 100 | 28 | 28.0% |
| `9EWlVBQo9rtqRYdy` | 100 | 26 | 26.0% |
| `M4ybygBlWqImBn9oZ` | 100 | 16 | 16.0% |
| `NgXwdx5KkZI5GRWa` | 100 | 31 | 31.0% |
| `R3mexpM2YAtdPbL7` | 100 | 16 | 16.0% |
| `W4XOzzNEbrtZz4dW` | 100 | 30 | 30.0% |
| `k5bqyxx2lzIbrlg9` | 100 | 24 | 24.0% |
| `zZezMeg5XvcbRdg3` | 100 | 11 | 11.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M4_shafil/figures/confusion/svm_fsc_folds.png" alt="svm_fsc_folds" width="420"> <img src="../../results/M4_shafil/figures/confusion/svm_fsc_random.png" alt="svm_fsc_random" width="420">

## SVM · TenVoices-L2

| | |
|---|---|
| **Model** | SVM on 78 MFCC statistics per clip (13 MFCCs + deltas + delta-deltas, mean and standard deviation; FFT 512, hop 160, 40 mel bands) |
| **How** | Hyper-parameters chosen per split on the validation speakers (best validation accuracy); the choice is in the table below. |
| **Data** | random split 360 / 40 / 100; each fold 350 / 50 / 100 (train / validation / test clips) |
| **Run folder** | [results/M4_shafil/svm/l2arctic/](../../results/M4_shafil/svm/l2arctic/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 100 | 11.0% | 0.108 | C=10, gamma=0.01 | 5.0% |
| Fold 1 | 100 | 17.0% | 0.134 | C=10, gamma=scale | 30.0% |
| Fold 2 | 100 | 9.0% | 0.068 | C=1, gamma=scale | 18.0% |
| Fold 3 | 100 | 16.0% | 0.151 | C=1, gamma=scale | 12.0% |
| Fold 4 | 100 | 12.0% | 0.091 | C=10, gamma=scale | 22.0% |
| Fold 5 | 100 | 23.0% | 0.207 | C=1, gamma=scale | 14.0% |
| **All folds (unseen speakers)** | 500 | **15.4%** | **0.149** | fold mean 15.4% ± 5.3 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `ASI` | 50 | 12 | 24.0% |
| `BWC` | 50 | 3 | 6.0% |
| `EBVS` | 50 | 9 | 18.0% |
| `HJK` | 50 | 5 | 10.0% |
| `HQTV` | 50 | 10 | 20.0% |
| `LXC` | 50 | 6 | 12.0% |
| `NJS` | 50 | 7 | 14.0% |
| `PNV` | 50 | 13 | 26.0% |
| `TNI` | 50 | 5 | 10.0% |
| `YKWK` | 50 | 7 | 14.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M4_shafil/figures/confusion/svm_l2arctic_folds.png" alt="svm_l2arctic_folds" width="420"> <img src="../../results/M4_shafil/figures/confusion/svm_l2arctic_random.png" alt="svm_l2arctic_random" width="420">

## wav2vec 2.0, untrained · TenVoices-FSC

| | |
|---|---|
| **Model** | `facebook/wav2vec2-base` with a new, untrained classification head (baseline) |
| **How** | Not trained: the pre-trained model is evaluated as it is. |
| **Data** | random split 720 / 80 / 200; each fold 700 / 100 / 200 (train / validation / test clips) |
| **Run folder** | [results/M4_shafil/w2v2_untrained/fsc/](../../results/M4_shafil/w2v2_untrained/fsc/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 200 | 2.5% | 0.004 | – | 2.5% |
| Fold 1 | 200 | 3.5% | 0.012 | – | 2.0% |
| Fold 2 | 200 | 2.0% | 0.003 | – | 2.0% |
| Fold 3 | 200 | 2.5% | 0.005 | – | 3.0% |
| Fold 4 | 200 | 3.0% | 0.006 | – | 3.0% |
| Fold 5 | 200 | 3.0% | 0.009 | – | 4.0% |
| **All folds (unseen speakers)** | 1000 | **2.8%** | **0.006** | fold mean 2.8% ± 0.6 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `2ojo7YRL7Gck83Z3` | 100 | 3 | 3.0% |
| `7B4XmNppyrCK977p` | 100 | 2 | 2.0% |
| `7NqqnAOPVVSKnxyv` | 100 | 2 | 2.0% |
| `9EWlVBQo9rtqRYdy` | 100 | 3 | 3.0% |
| `M4ybygBlWqImBn9oZ` | 100 | 3 | 3.0% |
| `NgXwdx5KkZI5GRWa` | 100 | 2 | 2.0% |
| `R3mexpM2YAtdPbL7` | 100 | 3 | 3.0% |
| `W4XOzzNEbrtZz4dW` | 100 | 3 | 3.0% |
| `k5bqyxx2lzIbrlg9` | 100 | 3 | 3.0% |
| `zZezMeg5XvcbRdg3` | 100 | 4 | 4.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M4_shafil/figures/confusion/w2v2_untrained_fsc_folds.png" alt="w2v2_untrained_fsc_folds" width="420"> <img src="../../results/M4_shafil/figures/confusion/w2v2_untrained_fsc_random.png" alt="w2v2_untrained_fsc_random" width="420">

## wav2vec 2.0, untrained · TenVoices-L2

| | |
|---|---|
| **Model** | `facebook/wav2vec2-base` with a new, untrained classification head (baseline) |
| **How** | Not trained: the pre-trained model is evaluated as it is. |
| **Data** | random split 360 / 40 / 100; each fold 350 / 50 / 100 (train / validation / test clips) |
| **Run folder** | [results/M4_shafil/w2v2_untrained/l2arctic/](../../results/M4_shafil/w2v2_untrained/l2arctic/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 100 | 3.0% | 0.010 | – | 2.5% |
| Fold 1 | 100 | 2.0% | 0.003 | – | 2.0% |
| Fold 2 | 100 | 2.0% | 0.002 | – | 2.0% |
| Fold 3 | 100 | 2.0% | 0.002 | – | 4.0% |
| Fold 4 | 100 | 5.0% | 0.022 | – | 6.0% |
| Fold 5 | 100 | 4.0% | 0.009 | – | 4.0% |
| **All folds (unseen speakers)** | 500 | **3.0%** | **0.009** | fold mean 3.0% ± 1.4 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `ASI` | 50 | 0 | 0.0% |
| `BWC` | 50 | 1 | 2.0% |
| `EBVS` | 50 | 1 | 2.0% |
| `HJK` | 50 | 2 | 4.0% |
| `HQTV` | 50 | 3 | 6.0% |
| `LXC` | 50 | 1 | 2.0% |
| `NJS` | 50 | 1 | 2.0% |
| `PNV` | 50 | 1 | 2.0% |
| `TNI` | 50 | 2 | 4.0% |
| `YKWK` | 50 | 3 | 6.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M4_shafil/figures/confusion/w2v2_untrained_l2arctic_folds.png" alt="w2v2_untrained_l2arctic_folds" width="420"> <img src="../../results/M4_shafil/figures/confusion/w2v2_untrained_l2arctic_random.png" alt="w2v2_untrained_l2arctic_random" width="420">

## wav2vec 2.0 linear probe · TenVoices-FSC

| | |
|---|---|
| **Model** | logistic regression on the frozen wav2vec 2.0 Base features of each clip (mean-pooled, `support/embeddings.py`) |
| **How** | Hyper-parameters chosen per split on the validation speakers (best validation accuracy); the choice is in the table below. |
| **Data** | random split 720 / 80 / 200; each fold 700 / 100 / 200 (train / validation / test clips) |
| **Run folder** | [results/M4_shafil/w2v2_probe/fsc/](../../results/M4_shafil/w2v2_probe/fsc/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 200 | 69.5% | 0.687 | C=1 | 75.0% |
| Fold 1 | 200 | 41.5% | 0.382 | C=0.01 | 68.0% |
| Fold 2 | 200 | 76.5% | 0.757 | C=1 | 70.0% |
| Fold 3 | 200 | 62.0% | 0.612 | C=0.1 | 62.0% |
| Fold 4 | 200 | 72.0% | 0.709 | C=0.1 | 69.0% |
| Fold 5 | 200 | 50.5% | 0.522 | C=0.01 | 37.0% |
| **All folds (unseen speakers)** | 1000 | **60.5%** | **0.610** | fold mean 60.5% ± 14.6 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `2ojo7YRL7Gck83Z3` | 100 | 34 | 34.0% |
| `7B4XmNppyrCK977p` | 100 | 78 | 78.0% |
| `7NqqnAOPVVSKnxyv` | 100 | 70 | 70.0% |
| `9EWlVBQo9rtqRYdy` | 100 | 79 | 79.0% |
| `M4ybygBlWqImBn9oZ` | 100 | 65 | 65.0% |
| `NgXwdx5KkZI5GRWa` | 100 | 75 | 75.0% |
| `R3mexpM2YAtdPbL7` | 100 | 54 | 54.0% |
| `W4XOzzNEbrtZz4dW` | 100 | 46 | 46.0% |
| `k5bqyxx2lzIbrlg9` | 100 | 67 | 67.0% |
| `zZezMeg5XvcbRdg3` | 100 | 37 | 37.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M4_shafil/figures/confusion/w2v2_probe_fsc_folds.png" alt="w2v2_probe_fsc_folds" width="420"> <img src="../../results/M4_shafil/figures/confusion/w2v2_probe_fsc_random.png" alt="w2v2_probe_fsc_random" width="420">

## wav2vec 2.0 linear probe · TenVoices-L2

| | |
|---|---|
| **Model** | logistic regression on the frozen wav2vec 2.0 Base features of each clip (mean-pooled, `support/embeddings.py`) |
| **How** | Hyper-parameters chosen per split on the validation speakers (best validation accuracy); the choice is in the table below. |
| **Data** | random split 360 / 40 / 100; each fold 350 / 50 / 100 (train / validation / test clips) |
| **Run folder** | [results/M4_shafil/w2v2_probe/l2arctic/](../../results/M4_shafil/w2v2_probe/l2arctic/) |

| Split | Test clips | Accuracy | Macro F1 | Kept | Validation accuracy |
|---|---:|---:|---:|---|---:|
| Random split (seen speakers) | 100 | 60.0% | 0.547 | C=1 | 47.5% |
| Fold 1 | 100 | 62.0% | 0.586 | C=1 | 70.0% |
| Fold 2 | 100 | 62.0% | 0.580 | C=0.1 | 52.0% |
| Fold 3 | 100 | 60.0% | 0.589 | C=1 | 52.0% |
| Fold 4 | 100 | 63.0% | 0.604 | C=0.1 | 58.0% |
| Fold 5 | 100 | 63.0% | 0.599 | C=0.01 | 56.0% |
| **All folds (unseen speakers)** | 500 | **62.0%** | **0.619** | fold mean 62.0% ± 1.2 | |

Accuracy per test speaker (each speaker scored by the fold that held it out):

| Speaker | Test clips | Correct | Accuracy |
|---|---:|---:|---:|
| `ASI` | 50 | 33 | 66.0% |
| `BWC` | 50 | 30 | 60.0% |
| `EBVS` | 50 | 30 | 60.0% |
| `HJK` | 50 | 28 | 56.0% |
| `HQTV` | 50 | 30 | 60.0% |
| `LXC` | 50 | 32 | 64.0% |
| `NJS` | 50 | 30 | 60.0% |
| `PNV` | 50 | 33 | 66.0% |
| `TNI` | 50 | 29 | 58.0% |
| `YKWK` | 50 | 35 | 70.0% |

Confusion matrices (unseen-speaker folds · random split):

<img src="../../results/M4_shafil/figures/confusion/w2v2_probe_l2arctic_folds.png" alt="w2v2_probe_l2arctic_folds" width="420"> <img src="../../results/M4_shafil/figures/confusion/w2v2_probe_l2arctic_random.png" alt="w2v2_probe_l2arctic_random" width="420">

---

Written by `python -m support.contributions` from the result files; do not edit by hand. Back to [Shafil Ahmed](../../contributions/M4_shafil.md) · [who did what](../../contributions/README.md)
