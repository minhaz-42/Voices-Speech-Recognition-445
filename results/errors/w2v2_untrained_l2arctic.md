# Errors of `w2v2_untrained` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 485 wrong, accuracy 3.0%. Written by `python -m support.error_analysis --run w2v2_untrained --dataset l2arctic`; the same numbers are in `w2v2_untrained_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | The men stared into each other's face (`arctic_a0062`) | Pearce's little eyes were fixed on him shrewdly (`arctic_a0056`) | 10 | 10 of 10 | 0 | yes | 8 |
| 2 | Her face was against his breast (`arctic_a0129`) | Pearce's little eyes were fixed on him shrewdly (`arctic_a0056`) | 10 | 10 of 10 | 0 | yes | 8 |
| 3 | It was a large canoe (`arctic_a0079`) | Pearce's little eyes were fixed on him shrewdly (`arctic_a0056`) | 9 | 9 of 10 | 0 | yes | 8 |
| 4 | The singing voice approached rapidly (`arctic_a0090`) | Pearce's little eyes were fixed on him shrewdly (`arctic_a0056`) | 9 | 9 of 10 | 0 | yes | 8 |
| 5 | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | It fairly clubbed me into recognizing it (`arctic_a0021`) | 8 | 8 of 10 | 0 | yes | 10 |
| 6 | He will follow us soon (`arctic_a0102`) | Pearce's little eyes were fixed on him shrewdly (`arctic_a0056`) | 8 | 8 of 10 | 0 | yes | 8 |
| 7 | She was his now forever (`arctic_a0130`) | Pearce's little eyes were fixed on him shrewdly (`arctic_a0056`) | 8 | 8 of 10 | 0 | yes | 8 |
| 8 | If I ever needed a fighter in my life I need one now (`arctic_a0011`) | It fairly clubbed me into recognizing it (`arctic_a0021`) | 7 | 7 of 10 | 0 | yes | 13 |
| 9 | It fairly clubbed me into recognizing it (`arctic_a0021`) | Pearce's little eyes were fixed on him shrewdly (`arctic_a0056`) | 7 | 7 of 10 | 1 | yes | 8 |
| 10 | His immaculate appearance was gone (`arctic_a0059`) | Pearce's little eyes were fixed on him shrewdly (`arctic_a0056`) | 7 | 7 of 10 | 0 | yes | 8 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Hindi | 100 | 2 | 2.0% |
| Mandarin | 100 | 2 | 2.0% |
| Spanish | 100 | 2 | 2.0% |
| Vietnamese | 100 | 4 | 4.0% |
| Korean | 100 | 5 | 5.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `ASI` | male | Hindi | 50 | 0 | 0.0% |
| `BWC` | male | Mandarin | 50 | 1 | 2.0% |
| `EBVS` | male | Spanish | 50 | 1 | 2.0% |
| `LXC` | female | Mandarin | 50 | 1 | 2.0% |
| `NJS` | female | Spanish | 50 | 1 | 2.0% |
| `PNV` | female | Vietnamese | 50 | 1 | 2.0% |
| `HJK` | female | Korean | 50 | 2 | 4.0% |
| `TNI` | female | Hindi | 50 | 2 | 4.0% |
| `HQTV` | male | Vietnamese | 50 | 3 | 6.0% |
| `YKWK` | male | Korean | 50 | 3 | 6.0% |
