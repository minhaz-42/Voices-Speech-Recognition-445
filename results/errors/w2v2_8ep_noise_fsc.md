# Errors of `w2v2_8ep_noise` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 790 wrong, accuracy 21.0%. Written by `python -m support.error_analysis --run w2v2_8ep_noise --dataset fsc`; the same numbers are in `w2v2_8ep_noise_fsc.csv`.

Of the wrong answers, 31.5% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | increase the temperature in the bedroom (`FSC11`) | increase the temperature in the washroom (`FSC12`) | 10 | 10 of 20 | 0 | yes | 1 |
| 2 | lamp off (`FSC14`) | lamp on (`FSC15`) | 10 | 10 of 20 | 0 | no | 1 |
| 3 | increase the heating in the washroom (`FSC08`) | increase the temperature in the washroom (`FSC12`) | 9 | 9 of 20 | 0 | yes | 1 |
| 4 | thats too loud (`FSC31`) | lamp on (`FSC15`) | 9 | 9 of 20 | 0 | no | 3 |
| 5 | decrease the temperature in the bedroom (`FSC03`) | increase the temperature in the washroom (`FSC12`) | 8 | 8 of 20 | 0 | no | 2 |
| 6 | increase the heating in the bathroom (`FSC06`) | increase the temperature in the bathroom (`FSC10`) | 8 | 8 of 20 | 1 | yes | 1 |
| 7 | resume (`FSC21`) | quieter (`FSC20`) | 8 | 8 of 20 | 2 | no | 1 |
| 8 | stop the music (`FSC23`) | thats too quiet (`FSC32`) | 8 | 8 of 20 | 0 | no | 3 |
| 9 | turn the heat up (`FSC39`) | thats too quiet (`FSC32`) | 8 | 8 of 20 | 0 | yes | 4 |
| 10 | turn the lights on in the kitchen (`FSC42`) | increase the temperature in the washroom (`FSC12`) | 8 | 8 of 20 | 0 | no | 4 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| change language | 20 | 3 | 15.0% |
| activate | 260 | 42 | 16.2% |
| bring | 20 | 4 | 20.0% |
| deactivate | 180 | 40 | 22.2% |
| increase | 340 | 78 | 22.9% |
| decrease | 180 | 43 | 23.9% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 4 | 4.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 4 | 4.0% |
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 5 | 5.0% |
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 6 | 6.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 20 | 20.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 25 | 25.0% |
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 26 | 26.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 40 | 40.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 40 | 40.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 40 | 40.0% |
