# Errors of `xgboost` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 445 wrong, accuracy 11.0%. Written by `python -m support.error_analysis --run xgboost --dataset l2arctic`; the same numbers are in `xgboost_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | He will follow us soon (`arctic_a0102`) | She was his now forever (`arctic_a0130`) | 5 | 5 of 10 | 1 | yes | 5 |
| 2 | Do you know that you are shaking my confidence in you (`arctic_a0109`) | It fairly clubbed me into recognizing it (`arctic_a0021`) | 4 | 4 of 10 | 0 | yes | 11 |
| 3 | If I ever needed a fighter in my life I need one now (`arctic_a0011`) | I have no idea replied Philip (`arctic_a0057`) | 3 | 3 of 10 | 0 | yes | 12 |
| 4 | I have no idea replied Philip (`arctic_a0057`) | Gad your letter came just in time (`arctic_a0008`) | 3 | 3 of 10 | 2 | yes | 7 |
| 5 | There has been a change she interrupted him (`arctic_a0075`) | It is the fire partly she said (`arctic_a0077`) | 3 | 3 of 10 | 0 | yes | 7 |
| 6 | Much replied Jeanne as tersely (`arctic_a0110`) | The men stared into each other's face (`arctic_a0062`) | 3 | 3 of 10 | 1 | yes | 7 |
| 7 | Gad your letter came just in time (`arctic_a0008`) | I have no idea replied Philip (`arctic_a0057`) | 2 | 2 of 10 | 3 | yes | 7 |
| 8 | I'm playing a single hand in what looks like a losing game (`arctic_a0010`) | I came for information more out of curiosity than anything else (`arctic_a0058`) | 2 | 2 of 10 | 0 | yes | 12 |
| 9 | I'm playing a single hand in what looks like a losing game (`arctic_a0010`) | If you only could know how I thank you (`arctic_a0107`) | 2 | 2 of 10 | 1 | yes | 12 |
| 10 | If I ever needed a fighter in my life I need one now (`arctic_a0011`) | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | 2 | 2 of 10 | 0 | yes | 12 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Mandarin | 100 | 8 | 8.0% |
| Spanish | 100 | 9 | 9.0% |
| Korean | 100 | 10 | 10.0% |
| Hindi | 100 | 12 | 12.0% |
| Vietnamese | 100 | 16 | 16.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `BWC` | male | Mandarin | 50 | 3 | 6.0% |
| `NJS` | female | Spanish | 50 | 3 | 6.0% |
| `TNI` | female | Hindi | 50 | 3 | 6.0% |
| `YKWK` | male | Korean | 50 | 4 | 8.0% |
| `LXC` | female | Mandarin | 50 | 5 | 10.0% |
| `EBVS` | male | Spanish | 50 | 6 | 12.0% |
| `HJK` | female | Korean | 50 | 6 | 12.0% |
| `HQTV` | male | Vietnamese | 50 | 7 | 14.0% |
| `ASI` | male | Hindi | 50 | 9 | 18.0% |
| `PNV` | female | Vietnamese | 50 | 9 | 18.0% |
