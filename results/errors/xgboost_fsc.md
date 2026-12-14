# Errors of `xgboost` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 831 wrong, accuracy 16.9%. Written by `python -m support.error_analysis --run xgboost --dataset fsc`; the same numbers are in `xgboost_fsc.csv`.

Of the wrong answers, 30.0% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | decrease the temperature in the bedroom (`FSC03`) | increase the temperature in the bedroom (`FSC11`) | 5 | 5 of 20 | 3 | no | 1 |
| 2 | increase the heating in the bathroom (`FSC06`) | increase the heating in the washroom (`FSC08`) | 5 | 5 of 20 | 0 | yes | 1 |
| 3 | switch off the lights (`FSC25`) | switch on the kitchen lights (`FSC28`) | 5 | 5 of 20 | 1 | no | 2 |
| 4 | turn off the lamp (`FSC34`) | turn on the bathroom lights (`FSC36`) | 5 | 5 of 20 | 1 | no | 3 |
| 5 | turn the volume up (`FSC44`) | turn down the volume (`FSC33`) | 5 | 5 of 20 | 2 | no | 2 |
| 6 | increase the temperature in the bathroom (`FSC10`) | decrease the temperature in the bedroom (`FSC03`) | 4 | 4 of 20 | 0 | no | 2 |
| 7 | lights off in the bedroom (`FSC16`) | lamp on (`FSC15`) | 4 | 4 of 20 | 1 | no | 5 |
| 8 | make the music softer (`FSC17`) | increase the heating in the washroom (`FSC08`) | 4 | 4 of 20 | 0 | no | 5 |
| 9 | put on the music (`FSC19`) | play the music (`FSC18`) | 4 | 4 of 20 | 1 | yes | 2 |
| 10 | switch the lights off (`FSC29`) | switch off the lights (`FSC25`) | 4 | 4 of 20 | 1 | yes | 2 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| deactivate | 180 | 14 | 7.8% |
| change language | 20 | 2 | 10.0% |
| activate | 260 | 27 | 10.4% |
| decrease | 180 | 37 | 20.6% |
| increase | 340 | 84 | 24.7% |
| bring | 20 | 5 | 25.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 10 | 10.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 12 | 12.0% |
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 12 | 12.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 13 | 13.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 15 | 15.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 17 | 17.0% |
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 19 | 19.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 20 | 20.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 24 | 24.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 27 | 27.0% |
