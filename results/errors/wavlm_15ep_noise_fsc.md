# Errors of `wavlm_15ep_noise` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 664 wrong, accuracy 33.6%. Written by `python -m support.error_analysis --run wavlm_15ep_noise --dataset fsc`; the same numbers are in `wavlm_15ep_noise_fsc.csv`.

Of the wrong answers, 38.7% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | decrease the temperature in the bedroom (`FSC03`) | increase the temperature in the washroom (`FSC12`) | 20 | 20 of 20 | 0 | no | 2 |
| 2 | increase the heating in the kitchen (`FSC07`) | increase the temperature in the washroom (`FSC12`) | 20 | 20 of 20 | 0 | yes | 2 |
| 3 | increase the heating in the washroom (`FSC08`) | increase the temperature in the washroom (`FSC12`) | 20 | 20 of 20 | 0 | yes | 1 |
| 4 | increase the temperature in the bathroom (`FSC10`) | increase the temperature in the washroom (`FSC12`) | 20 | 20 of 20 | 0 | yes | 1 |
| 5 | increase the temperature in the bedroom (`FSC11`) | increase the temperature in the washroom (`FSC12`) | 20 | 20 of 20 | 0 | yes | 1 |
| 6 | turn up the heat in the kitchen (`FSC45`) | increase the temperature in the washroom (`FSC12`) | 20 | 20 of 20 | 0 | yes | 4 |
| 7 | lamp off (`FSC14`) | lamp on (`FSC15`) | 16 | 16 of 20 | 0 | no | 1 |
| 8 | quieter (`FSC20`) | lamp on (`FSC15`) | 16 | 16 of 20 | 0 | no | 2 |
| 9 | resume (`FSC21`) | lamp on (`FSC15`) | 16 | 16 of 20 | 0 | yes | 2 |
| 10 | turn the lights on in the kitchen (`FSC42`) | increase the temperature in the washroom (`FSC12`) | 16 | 16 of 20 | 0 | no | 4 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| increase | 340 | 92 | 27.1% |
| decrease | 180 | 56 | 31.1% |
| activate | 260 | 96 | 36.9% |
| deactivate | 180 | 68 | 37.8% |
| bring | 20 | 8 | 40.0% |
| change language | 20 | 16 | 80.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 4 | 4.0% |
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 7 | 7.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 17 | 17.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 17 | 17.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 18 | 18.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 18 | 18.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 61 | 61.0% |
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 63 | 63.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 65 | 65.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 66 | 66.0% |
