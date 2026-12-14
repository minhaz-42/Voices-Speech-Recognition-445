# Errors of `w2v2_8ep_noise` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 433 wrong, accuracy 13.4%. Written by `python -m support.error_analysis --run w2v2_8ep_noise --dataset l2arctic`; the same numbers are in `w2v2_8ep_noise_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | It was a large canoe (`arctic_a0079`) | He will follow us soon (`arctic_a0102`) | 7 | 7 of 10 | 0 | yes | 5 |
| 2 | His face was streaming with blood (`arctic_a0082`) | You you would not keep the truth from me (`arctic_a0101`) | 6 | 6 of 10 | 0 | yes | 9 |
| 3 | It's the aurora borealis (`arctic_a0015`) | He will follow us soon (`arctic_a0102`) | 5 | 5 of 10 | 0 | yes | 5 |
| 4 | Yes it was a man who asked a stranger (`arctic_a0063`) | Much replied Jeanne as tersely (`arctic_a0110`) | 5 | 5 of 10 | 1 | yes | 9 |
| 5 | Death had come with terrible suddenness (`arctic_a0086`) | Much replied Jeanne as tersely (`arctic_a0110`) | 5 | 5 of 10 | 0 | yes | 6 |
| 6 | Goodbye Pierre he shouted (`arctic_a0150`) | He will follow us soon (`arctic_a0102`) | 5 | 5 of 10 | 0 | yes | 5 |
| 7 | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | If I ever needed a fighter in my life I need one now (`arctic_a0011`) | 4 | 4 of 10 | 0 | yes | 12 |
| 8 | I have no idea replied Philip (`arctic_a0057`) | Robbery bribery fraud (`arctic_a0028`) | 4 | 4 of 10 | 0 | yes | 6 |
| 9 | His immaculate appearance was gone (`arctic_a0059`) | Much replied Jeanne as tersely (`arctic_a0110`) | 4 | 4 of 10 | 0 | yes | 5 |
| 10 | The men stared into each other's face (`arctic_a0062`) | Much replied Jeanne as tersely (`arctic_a0110`) | 4 | 4 of 10 | 0 | yes | 7 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Vietnamese | 100 | 10 | 10.0% |
| Korean | 100 | 12 | 12.0% |
| Spanish | 100 | 12 | 12.0% |
| Hindi | 100 | 15 | 15.0% |
| Mandarin | 100 | 18 | 18.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `ASI` | male | Hindi | 50 | 3 | 6.0% |
| `HQTV` | male | Vietnamese | 50 | 3 | 6.0% |
| `EBVS` | male | Spanish | 50 | 5 | 10.0% |
| `HJK` | female | Korean | 50 | 5 | 10.0% |
| `NJS` | female | Spanish | 50 | 7 | 14.0% |
| `PNV` | female | Vietnamese | 50 | 7 | 14.0% |
| `YKWK` | male | Korean | 50 | 7 | 14.0% |
| `BWC` | male | Mandarin | 50 | 9 | 18.0% |
| `LXC` | female | Mandarin | 50 | 9 | 18.0% |
| `TNI` | female | Hindi | 50 | 12 | 24.0% |
