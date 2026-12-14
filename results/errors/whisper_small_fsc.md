# Errors of `whisper_small` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 13 wrong, accuracy 98.7%. Written by `python -m support.error_analysis --run whisper_small --dataset fsc`; the same numbers are in `whisper_small_fsc.csv`.

Of the wrong answers, 38.5% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | decrease the temperature in the bedroom (`FSC03`) | increase the temperature in the bedroom (`FSC11`) | 3 | 3 of 20 | 0 | no | 1 |
| 2 | put on the music (`FSC19`) | play the music (`FSC18`) | 2 | 2 of 20 | 0 | yes | 2 |
| 3 | bring my shoes (`FSC01`) | switch off the washroom lights (`FSC26`) | 1 | 1 of 20 | 0 | no | 5 |
| 4 | kitchen lights on (`FSC13`) | lamp on (`FSC15`) | 1 | 1 of 20 | 0 | yes | 2 |
| 5 | lamp off (`FSC14`) | lamp on (`FSC15`) | 1 | 1 of 20 | 0 | no | 1 |
| 6 | put on the music (`FSC19`) | start the music (`FSC22`) | 1 | 1 of 20 | 0 | yes | 2 |
| 7 | switch off the lights (`FSC25`) | quieter (`FSC20`) | 1 | 1 of 20 | 0 | no | 4 |
| 8 | volume mute (`FSC49`) | play the music (`FSC18`) | 1 | 1 of 20 | 0 | no | 3 |
| 9 | volume mute (`FSC49`) | thats too quiet (`FSC32`) | 1 | 1 of 20 | 0 | no | 3 |
| 10 | volume up (`FSC50`) | turn the heat up (`FSC39`) | 1 | 1 of 20 | 0 | yes | 3 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| bring | 20 | 19 | 95.0% |
| decrease | 180 | 175 | 97.2% |
| activate | 260 | 256 | 98.5% |
| deactivate | 180 | 178 | 98.9% |
| increase | 340 | 339 | 99.7% |
| change language | 20 | 20 | 100.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 96 | 96.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 97 | 97.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 99 | 99.0% |
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 99 | 99.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 99 | 99.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 99 | 99.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 99 | 99.0% |
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 99 | 99.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 100 | 100.0% |
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 100 | 100.0% |
