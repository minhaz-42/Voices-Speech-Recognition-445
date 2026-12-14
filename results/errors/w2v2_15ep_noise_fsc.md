# Errors of `w2v2_15ep_noise` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 115 wrong, accuracy 88.5%. Written by `python -m support.error_analysis --run w2v2_15ep_noise --dataset fsc`; the same numbers are in `w2v2_15ep_noise_fsc.csv`.

Of the wrong answers, 33.0% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | lamp off (`FSC14`) | lamp on (`FSC15`) | 15 | 15 of 20 | 0 | no | 1 |
| 2 | increase the temperature in the bedroom (`FSC11`) | decrease the temperature in the bedroom (`FSC03`) | 9 | 9 of 20 | 8 | no | 1 |
| 3 | decrease the temperature in the bedroom (`FSC03`) | increase the temperature in the bedroom (`FSC11`) | 8 | 8 of 20 | 9 | no | 1 |
| 4 | increase the heating in the bathroom (`FSC06`) | increase the temperature in the bathroom (`FSC10`) | 8 | 8 of 20 | 0 | yes | 1 |
| 5 | turn the lights on in the kitchen (`FSC42`) | switch on the kitchen lights (`FSC28`) | 8 | 8 of 20 | 0 | yes | 5 |
| 6 | put on the music (`FSC19`) | turn off the music (`FSC35`) | 4 | 4 of 20 | 0 | no | 2 |
| 7 | stop the music (`FSC23`) | start the music (`FSC22`) | 4 | 4 of 20 | 3 | no | 1 |
| 8 | switch off the lights (`FSC25`) | switch the lights on (`FSC30`) | 4 | 4 of 20 | 0 | no | 2 |
| 9 | kitchen lights on (`FSC13`) | lights off in the bedroom (`FSC16`) | 3 | 3 of 20 | 0 | no | 5 |
| 10 | start the music (`FSC22`) | stop the music (`FSC23`) | 3 | 3 of 20 | 4 | no | 1 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| deactivate | 180 | 147 | 81.7% |
| activate | 260 | 226 | 86.9% |
| increase | 340 | 305 | 89.7% |
| bring | 20 | 18 | 90.0% |
| decrease | 180 | 169 | 93.9% |
| change language | 20 | 20 | 100.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 70 | 70.0% |
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 71 | 71.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 89 | 89.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 89 | 89.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 92 | 92.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 93 | 93.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 94 | 94.0% |
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 95 | 95.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 96 | 96.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 96 | 96.0% |
