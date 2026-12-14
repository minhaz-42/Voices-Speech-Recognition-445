# Errors of `whisper_small` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 2 wrong, accuracy 99.6%. Written by `python -m support.error_analysis --run whisper_small --dataset l2arctic`; the same numbers are in `whisper_small_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | It's the aurora borealis (`arctic_a0015`) | It is the fire partly she said (`arctic_a0077`) | 1 | 1 of 10 | 0 | yes | 6 |
| 2 | It was a large canoe (`arctic_a0079`) | It is the fire partly she said (`arctic_a0077`) | 1 | 1 of 10 | 0 | yes | 6 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Spanish | 100 | 99 | 99.0% |
| Vietnamese | 100 | 99 | 99.0% |
| Hindi | 100 | 100 | 100.0% |
| Korean | 100 | 100 | 100.0% |
| Mandarin | 100 | 100 | 100.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `HQTV` | male | Vietnamese | 50 | 49 | 98.0% |
| `NJS` | female | Spanish | 50 | 49 | 98.0% |
| `ASI` | male | Hindi | 50 | 50 | 100.0% |
| `BWC` | male | Mandarin | 50 | 50 | 100.0% |
| `EBVS` | male | Spanish | 50 | 50 | 100.0% |
| `HJK` | female | Korean | 50 | 50 | 100.0% |
| `LXC` | female | Mandarin | 50 | 50 | 100.0% |
| `PNV` | female | Vietnamese | 50 | 50 | 100.0% |
| `TNI` | female | Hindi | 50 | 50 | 100.0% |
| `YKWK` | male | Korean | 50 | 50 | 100.0% |
