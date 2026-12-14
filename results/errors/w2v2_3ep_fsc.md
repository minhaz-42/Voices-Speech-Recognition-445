# Errors of `w2v2_3ep` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 921 wrong, accuracy 7.9%. Written by `python -m support.error_analysis --run w2v2_3ep --dataset fsc`; the same numbers are in `w2v2_3ep_fsc.csv`.

Of the wrong answers, 19.8% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | turn up the temperature (`FSC46`) | switch on the kitchen lights (`FSC28`) | 16 | 16 of 20 | 0 | no | 4 |
| 2 | increase the temperature (`FSC09`) | switch on the kitchen lights (`FSC28`) | 15 | 15 of 20 | 0 | no | 4 |
| 3 | turn the temperature down (`FSC43`) | switch on the kitchen lights (`FSC28`) | 14 | 14 of 20 | 0 | no | 4 |
| 4 | turn up the temperature in the bedroom (`FSC47`) | switch on the kitchen lights (`FSC28`) | 14 | 14 of 20 | 0 | no | 6 |
| 5 | turn the lights on in the kitchen (`FSC42`) | switch on the kitchen lights (`FSC28`) | 13 | 13 of 20 | 0 | yes | 5 |
| 6 | increase the heating in the washroom (`FSC08`) | increase the heating in the bathroom (`FSC06`) | 12 | 12 of 20 | 0 | yes | 1 |
| 7 | decrease the temperature in the bedroom (`FSC03`) | switch on the kitchen lights (`FSC28`) | 11 | 11 of 20 | 0 | no | 6 |
| 8 | increase the heating in the kitchen (`FSC07`) | increase the heating in the bathroom (`FSC06`) | 11 | 11 of 20 | 0 | yes | 1 |
| 9 | increase the temperature in the bathroom (`FSC10`) | switch on the kitchen lights (`FSC28`) | 10 | 10 of 20 | 0 | no | 6 |
| 10 | increase the temperature in the washroom (`FSC12`) | switch on the kitchen lights (`FSC28`) | 10 | 10 of 20 | 0 | no | 6 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| decrease | 180 | 4 | 2.2% |
| deactivate | 180 | 12 | 6.7% |
| activate | 260 | 22 | 8.5% |
| increase | 340 | 31 | 9.1% |
| bring | 20 | 3 | 15.0% |
| change language | 20 | 7 | 35.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 2 | 2.0% |
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 2 | 2.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 7 | 7.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 8 | 8.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 8 | 8.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 8 | 8.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 9 | 9.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 9 | 9.0% |
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 13 | 13.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 13 | 13.0% |
