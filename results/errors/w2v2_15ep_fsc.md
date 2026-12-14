# Errors of `w2v2_15ep` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 72 wrong, accuracy 92.8%. Written by `python -m support.error_analysis --run w2v2_15ep --dataset fsc`; the same numbers are in `w2v2_15ep_fsc.csv`.

Of the wrong answers, 30.6% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | decrease the temperature in the bedroom (`FSC03`) | increase the temperature in the bedroom (`FSC11`) | 10 | 10 of 20 | 0 | no | 1 |
| 2 | lamp off (`FSC14`) | lamp on (`FSC15`) | 10 | 10 of 20 | 0 | no | 1 |
| 3 | increase the heating in the washroom (`FSC08`) | turn the heat up in the washroom (`FSC40`) | 4 | 4 of 20 | 0 | yes | 3 |
| 4 | thats too loud (`FSC31`) | thats too quiet (`FSC32`) | 4 | 4 of 20 | 0 | no | 1 |
| 5 | turn up the temperature (`FSC46`) | turn the temperature down (`FSC43`) | 4 | 4 of 20 | 0 | no | 2 |
| 6 | quieter (`FSC20`) | heat down (`FSC04`) | 3 | 3 of 20 | 0 | yes | 2 |
| 7 | turn the heat up (`FSC39`) | turn the heat down (`FSC38`) | 3 | 3 of 20 | 0 | no | 1 |
| 8 | increase the heating (`FSC05`) | increase the temperature (`FSC09`) | 2 | 2 of 20 | 0 | yes | 1 |
| 9 | resume (`FSC21`) | heat down (`FSC04`) | 2 | 2 of 20 | 0 | no | 2 |
| 10 | switch off the lights (`FSC25`) | switch off the lamp (`FSC24`) | 2 | 2 of 20 | 0 | yes | 1 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| deactivate | 180 | 160 | 88.9% |
| decrease | 180 | 161 | 89.4% |
| increase | 340 | 319 | 93.8% |
| activate | 260 | 248 | 95.4% |
| bring | 20 | 20 | 100.0% |
| change language | 20 | 20 | 100.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 77 | 77.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 86 | 86.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 86 | 86.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 93 | 93.0% |
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 95 | 95.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 95 | 95.0% |
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 98 | 98.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 98 | 98.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 100 | 100.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 100 | 100.0% |
