# Errors of `svm` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 777 wrong, accuracy 22.3%. Written by `python -m support.error_analysis --run svm --dataset fsc`; the same numbers are in `svm_fsc.csv`.

Of the wrong answers, 27.5% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | put on the music (`FSC19`) | play the music (`FSC18`) | 5 | 5 of 20 | 2 | yes | 2 |
| 2 | increase the heating in the bathroom (`FSC06`) | decrease the temperature in the bedroom (`FSC03`) | 4 | 4 of 20 | 0 | no | 3 |
| 3 | increase the heating in the kitchen (`FSC07`) | decrease the temperature in the bedroom (`FSC03`) | 4 | 4 of 20 | 2 | no | 3 |
| 4 | increase the temperature (`FSC09`) | increase the temperature in the bedroom (`FSC11`) | 4 | 4 of 20 | 1 | yes | 3 |
| 5 | increase the temperature in the bathroom (`FSC10`) | decrease the temperature in the bedroom (`FSC03`) | 4 | 4 of 20 | 2 | no | 2 |
| 6 | increase the temperature in the bedroom (`FSC11`) | decrease the temperature in the bedroom (`FSC03`) | 4 | 4 of 20 | 3 | no | 1 |
| 7 | start the music (`FSC22`) | stop the music (`FSC23`) | 4 | 4 of 20 | 1 | no | 1 |
| 8 | thats too loud (`FSC31`) | turn off the lamp (`FSC34`) | 4 | 4 of 20 | 1 | no | 4 |
| 9 | turn on the bathroom lights (`FSC36`) | switch off the washroom lights (`FSC26`) | 4 | 4 of 20 | 0 | no | 3 |
| 10 | volume up (`FSC50`) | lamp off (`FSC14`) | 4 | 4 of 20 | 3 | no | 2 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| change language | 20 | 3 | 15.0% |
| activate | 260 | 49 | 18.8% |
| increase | 340 | 65 | 19.1% |
| deactivate | 180 | 39 | 21.7% |
| decrease | 180 | 60 | 33.3% |
| bring | 20 | 7 | 35.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 11 | 11.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 16 | 16.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 16 | 16.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 18 | 18.0% |
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 23 | 23.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 24 | 24.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 26 | 26.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 28 | 28.0% |
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 30 | 30.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 31 | 31.0% |
