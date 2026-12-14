# Errors of `knn` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 925 wrong, accuracy 7.5%. Written by `python -m support.error_analysis --run knn --dataset fsc`; the same numbers are in `knn_fsc.csv`.

Of the wrong answers, 30.3% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | increase the temperature in the bathroom (`FSC10`) | increase the temperature in the washroom (`FSC12`) | 7 | 7 of 20 | 1 | yes | 1 |
| 2 | turn the heat up (`FSC39`) | increase the heating in the bathroom (`FSC06`) | 7 | 7 of 20 | 0 | yes | 5 |
| 3 | turn the heat up in the washroom (`FSC40`) | increase the temperature in the washroom (`FSC12`) | 7 | 7 of 20 | 1 | yes | 3 |
| 4 | increase the heating in the kitchen (`FSC07`) | increase the heating in the bathroom (`FSC06`) | 5 | 5 of 20 | 1 | yes | 1 |
| 5 | increase the temperature in the bedroom (`FSC11`) | increase the heating in the bathroom (`FSC06`) | 5 | 5 of 20 | 0 | yes | 2 |
| 6 | switch off the washroom lights (`FSC26`) | increase the temperature in the washroom (`FSC12`) | 5 | 5 of 20 | 1 | no | 5 |
| 7 | switch the lights on (`FSC30`) | increase the temperature in the washroom (`FSC12`) | 5 | 5 of 20 | 0 | no | 5 |
| 8 | turn down the volume (`FSC33`) | increase the temperature in the washroom (`FSC12`) | 5 | 5 of 20 | 0 | no | 5 |
| 9 | turn the heat down (`FSC38`) | increase the heating in the bathroom (`FSC06`) | 5 | 5 of 20 | 0 | no | 5 |
| 10 | turn up the temperature in the bedroom (`FSC47`) | increase the temperature in the bathroom (`FSC10`) | 5 | 5 of 20 | 0 | yes | 3 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| bring | 20 | 0 | 0.0% |
| change language | 20 | 0 | 0.0% |
| activate | 260 | 10 | 3.8% |
| deactivate | 180 | 10 | 5.6% |
| decrease | 180 | 11 | 6.1% |
| increase | 340 | 44 | 12.9% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 1 | 1.0% |
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 3 | 3.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 6 | 6.0% |
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 7 | 7.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 8 | 8.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 9 | 9.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 10 | 10.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 10 | 10.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 10 | 10.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 11 | 11.0% |
