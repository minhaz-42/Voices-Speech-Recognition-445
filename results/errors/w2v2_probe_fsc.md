# Errors of `w2v2_probe` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 395 wrong, accuracy 60.5%. Written by `python -m support.error_analysis --run w2v2_probe --dataset fsc`; the same numbers are in `w2v2_probe_fsc.csv`.

Of the wrong answers, 38.2% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | decrease the temperature in the bedroom (`FSC03`) | increase the temperature in the bedroom (`FSC11`) | 5 | 5 of 20 | 5 | no | 1 |
| 2 | increase the temperature in the bedroom (`FSC11`) | decrease the temperature in the bedroom (`FSC03`) | 5 | 5 of 20 | 5 | no | 1 |
| 3 | turn the temperature down (`FSC43`) | turn up the temperature in the bedroom (`FSC47`) | 5 | 5 of 20 | 0 | no | 4 |
| 4 | increase the temperature in the bathroom (`FSC10`) | increase the temperature in the bedroom (`FSC11`) | 4 | 4 of 20 | 2 | yes | 1 |
| 5 | turn up the temperature in the bedroom (`FSC47`) | decrease the temperature in the bedroom (`FSC03`) | 4 | 4 of 20 | 2 | no | 2 |
| 6 | increase the heating in the washroom (`FSC08`) | increase the heating in the bathroom (`FSC06`) | 3 | 3 of 20 | 0 | yes | 1 |
| 7 | increase the temperature (`FSC09`) | decrease the temperature in the bedroom (`FSC03`) | 3 | 3 of 20 | 0 | no | 4 |
| 8 | increase the temperature in the bedroom (`FSC11`) | turn up the temperature in the bedroom (`FSC47`) | 3 | 3 of 20 | 0 | yes | 2 |
| 9 | increase the temperature in the washroom (`FSC12`) | decrease the temperature in the bedroom (`FSC03`) | 3 | 3 of 20 | 0 | no | 2 |
| 10 | increase the temperature in the washroom (`FSC12`) | increase the temperature in the bathroom (`FSC10`) | 3 | 3 of 20 | 2 | yes | 1 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| activate | 260 | 138 | 53.1% |
| deactivate | 180 | 101 | 56.1% |
| increase | 340 | 214 | 62.9% |
| decrease | 180 | 123 | 68.3% |
| change language | 20 | 14 | 70.0% |
| bring | 20 | 15 | 75.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 34 | 34.0% |
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 37 | 37.0% |
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 46 | 46.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 54 | 54.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 65 | 65.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 67 | 67.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 70 | 70.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 75 | 75.0% |
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 78 | 78.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 79 | 79.0% |
