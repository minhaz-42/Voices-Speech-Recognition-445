# Errors of `hubert_15ep_noise` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 453 wrong, accuracy 54.7%. Written by `python -m support.error_analysis --run hubert_15ep_noise --dataset fsc`; the same numbers are in `hubert_15ep_noise_fsc.csv`.

Of the wrong answers, 41.7% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | volume up (`FSC50`) | quieter (`FSC20`) | 18 | 18 of 20 | 0 | no | 2 |
| 2 | lamp off (`FSC14`) | quieter (`FSC20`) | 16 | 16 of 20 | 0 | no | 2 |
| 3 | switch the lights off (`FSC29`) | switch the lights on (`FSC30`) | 16 | 16 of 20 | 0 | no | 1 |
| 4 | lamp on (`FSC15`) | quieter (`FSC20`) | 15 | 15 of 20 | 0 | no | 2 |
| 5 | resume (`FSC21`) | quieter (`FSC20`) | 15 | 15 of 20 | 0 | no | 1 |
| 6 | volume mute (`FSC49`) | quieter (`FSC20`) | 15 | 15 of 20 | 0 | yes | 2 |
| 7 | heat down (`FSC04`) | quieter (`FSC20`) | 14 | 14 of 20 | 0 | yes | 2 |
| 8 | increase the heating in the bathroom (`FSC06`) | increase the temperature in the bathroom (`FSC10`) | 13 | 13 of 20 | 0 | yes | 1 |
| 9 | stop the music (`FSC23`) | turn off the music (`FSC35`) | 13 | 13 of 20 | 0 | yes | 2 |
| 10 | switch off the washroom lights (`FSC26`) | switch on the kitchen lights (`FSC28`) | 11 | 11 of 20 | 0 | no | 2 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| increase | 340 | 159 | 46.8% |
| activate | 260 | 140 | 53.8% |
| decrease | 180 | 102 | 56.7% |
| deactivate | 180 | 106 | 58.9% |
| bring | 20 | 20 | 100.0% |
| change language | 20 | 20 | 100.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 38 | 38.0% |
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 41 | 41.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 46 | 46.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 49 | 49.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 50 | 50.0% |
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 60 | 60.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 62 | 62.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 65 | 65.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 66 | 66.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 70 | 70.0% |
