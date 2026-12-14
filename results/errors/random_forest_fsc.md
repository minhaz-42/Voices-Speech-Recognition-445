# Errors of `random_forest` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 791 wrong, accuracy 20.9%. Written by `python -m support.error_analysis --run random_forest --dataset fsc`; the same numbers are in `random_forest_fsc.csv`.

Of the wrong answers, 27.1% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | increase the temperature in the bedroom (`FSC11`) | decrease the temperature in the bedroom (`FSC03`) | 9 | 9 of 20 | 3 | no | 1 |
| 2 | switch on the bathroom lights (`FSC27`) | switch off the washroom lights (`FSC26`) | 6 | 6 of 20 | 1 | no | 2 |
| 3 | increase the temperature in the bathroom (`FSC10`) | decrease the temperature in the bedroom (`FSC03`) | 5 | 5 of 20 | 1 | no | 2 |
| 4 | switch off the lamp (`FSC24`) | switch off the washroom lights (`FSC26`) | 5 | 5 of 20 | 0 | yes | 2 |
| 5 | switch the lights off (`FSC29`) | switch off the lights (`FSC25`) | 5 | 5 of 20 | 2 | yes | 2 |
| 6 | switch the lights on (`FSC30`) | switch off the washroom lights (`FSC26`) | 5 | 5 of 20 | 0 | no | 3 |
| 7 | turn up the heat in the kitchen (`FSC45`) | increase the heating in the kitchen (`FSC07`) | 5 | 5 of 20 | 0 | yes | 3 |
| 8 | decrease the temperature in the bedroom (`FSC03`) | increase the heating in the bathroom (`FSC06`) | 4 | 4 of 20 | 2 | no | 3 |
| 9 | increase the heating (`FSC05`) | decrease the temperature in the bedroom (`FSC03`) | 4 | 4 of 20 | 0 | no | 5 |
| 10 | lights off in the bedroom (`FSC16`) | turn down the volume (`FSC33`) | 4 | 4 of 20 | 1 | no | 4 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| deactivate | 180 | 30 | 16.7% |
| activate | 260 | 47 | 18.1% |
| bring | 20 | 4 | 20.0% |
| change language | 20 | 4 | 20.0% |
| increase | 340 | 81 | 23.8% |
| decrease | 180 | 43 | 23.9% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 7 | 7.0% |
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 17 | 17.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 17 | 17.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 22 | 22.0% |
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 22 | 22.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 23 | 23.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 23 | 23.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 24 | 24.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 24 | 24.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 30 | 30.0% |
