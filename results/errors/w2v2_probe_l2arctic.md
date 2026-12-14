# Errors of `w2v2_probe` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 190 wrong, accuracy 62.0%. Written by `python -m support.error_analysis --run w2v2_probe --dataset l2arctic`; the same numbers are in `w2v2_probe_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | His face was streaming with blood (`arctic_a0082`) | It was Jeanne singing softly over beyond the rocks (`arctic_a0124`) | 3 | 3 of 10 | 2 | yes | 9 |
| 2 | Gad your letter came just in time (`arctic_a0008`) | Much replied Jeanne as tersely (`arctic_a0110`) | 2 | 2 of 10 | 2 | yes | 7 |
| 3 | It was his intention to return to Eileen and her father (`arctic_a0069`) | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | 2 | 2 of 10 | 0 | yes | 11 |
| 4 | It is the fire partly she said (`arctic_a0077`) | Much replied Jeanne as tersely (`arctic_a0110`) | 2 | 2 of 10 | 0 | yes | 7 |
| 5 | It was a large canoe (`arctic_a0079`) | She was his now forever (`arctic_a0130`) | 2 | 2 of 10 | 0 | yes | 4 |
| 6 | Death had come with terrible suddenness (`arctic_a0086`) | Much replied Jeanne as tersely (`arctic_a0110`) | 2 | 2 of 10 | 0 | yes | 6 |
| 7 | He will follow us soon (`arctic_a0102`) | It was a large canoe (`arctic_a0079`) | 2 | 2 of 10 | 0 | yes | 5 |
| 8 | Much replied Jeanne as tersely (`arctic_a0110`) | Gad your letter came just in time (`arctic_a0008`) | 2 | 2 of 10 | 2 | yes | 7 |
| 9 | It was Jeanne singing softly over beyond the rocks (`arctic_a0124`) | His face was streaming with blood (`arctic_a0082`) | 2 | 2 of 10 | 3 | yes | 9 |
| 10 | Her face was against his breast (`arctic_a0129`) | Yes it was a man who asked a stranger (`arctic_a0063`) | 2 | 2 of 10 | 1 | yes | 8 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Spanish | 100 | 60 | 60.0% |
| Hindi | 100 | 62 | 62.0% |
| Mandarin | 100 | 62 | 62.0% |
| Korean | 100 | 63 | 63.0% |
| Vietnamese | 100 | 63 | 63.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `HJK` | female | Korean | 50 | 28 | 56.0% |
| `TNI` | female | Hindi | 50 | 29 | 58.0% |
| `BWC` | male | Mandarin | 50 | 30 | 60.0% |
| `EBVS` | male | Spanish | 50 | 30 | 60.0% |
| `HQTV` | male | Vietnamese | 50 | 30 | 60.0% |
| `NJS` | female | Spanish | 50 | 30 | 60.0% |
| `LXC` | female | Mandarin | 50 | 32 | 64.0% |
| `ASI` | male | Hindi | 50 | 33 | 66.0% |
| `PNV` | female | Vietnamese | 50 | 33 | 66.0% |
| `YKWK` | male | Korean | 50 | 35 | 70.0% |
