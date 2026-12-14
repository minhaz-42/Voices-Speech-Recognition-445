# Errors of `w2v2_untrained` on `fsc` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 1000 clips, 972 wrong, accuracy 2.8%. Written by `python -m support.error_analysis --run w2v2_untrained --dataset fsc`; the same numbers are in `w2v2_untrained_fsc.csv`.

Of the wrong answers, 22.7% are another phrase of the **same category** (the same kind of request).

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | increase the temperature in the washroom (`FSC12`) | kitchen lights on (`FSC13`) | 19 | 19 of 20 | 0 | no | 6 |
| 2 | increase the temperature in the bathroom (`FSC10`) | kitchen lights on (`FSC13`) | 17 | 17 of 20 | 0 | no | 6 |
| 3 | increase the temperature in the bedroom (`FSC11`) | kitchen lights on (`FSC13`) | 17 | 17 of 20 | 0 | no | 6 |
| 4 | make the music softer (`FSC17`) | kitchen lights on (`FSC13`) | 17 | 17 of 20 | 0 | no | 4 |
| 5 | increase the heating in the bathroom (`FSC06`) | kitchen lights on (`FSC13`) | 16 | 16 of 20 | 3 | no | 6 |
| 6 | increase the heating in the washroom (`FSC08`) | kitchen lights on (`FSC13`) | 16 | 16 of 20 | 0 | no | 6 |
| 7 | switch on the bathroom lights (`FSC27`) | kitchen lights on (`FSC13`) | 16 | 16 of 20 | 0 | yes | 5 |
| 8 | turn the lights on in the kitchen (`FSC42`) | kitchen lights on (`FSC13`) | 16 | 16 of 20 | 0 | yes | 5 |
| 9 | switch on the kitchen lights (`FSC28`) | kitchen lights on (`FSC13`) | 15 | 15 of 20 | 0 | yes | 4 |
| 10 | turn on the bathroom lights (`FSC36`) | kitchen lights on (`FSC13`) | 15 | 15 of 20 | 0 | yes | 5 |

## Accuracy per phrase category

| Category | Clips | Correct | Accuracy |
|---|---|---|---|
| bring | 20 | 0 | 0.0% |
| decrease | 180 | 0 | 0.0% |
| increase | 340 | 3 | 0.9% |
| deactivate | 180 | 8 | 4.4% |
| activate | 260 | 12 | 4.6% |
| change language | 20 | 5 | 25.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `7B4XmNppyrCK977p` | male | English (United States) | 100 | 2 | 2.0% |
| `7NqqnAOPVVSKnxyv` | male | English (United States) | 100 | 2 | 2.0% |
| `NgXwdx5KkZI5GRWa` | female | English (United States) | 100 | 2 | 2.0% |
| `2ojo7YRL7Gck83Z3` | female | English (United States) | 100 | 3 | 3.0% |
| `9EWlVBQo9rtqRYdy` | male | English (United States) | 100 | 3 | 3.0% |
| `M4ybygBlWqImBn9oZ` | female | English (United States) | 100 | 3 | 3.0% |
| `R3mexpM2YAtdPbL7` | female | English (United States) | 100 | 3 | 3.0% |
| `W4XOzzNEbrtZz4dW` | male | English (United States) | 100 | 3 | 3.0% |
| `k5bqyxx2lzIbrlg9` | male | English (United States) | 100 | 3 | 3.0% |
| `zZezMeg5XvcbRdg3` | female | English (United States) | 100 | 4 | 4.0% |
