# Errors of `w2v2_15ep_noise` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 346 wrong, accuracy 30.8%. Written by `python -m support.error_analysis --run w2v2_15ep_noise --dataset l2arctic`; the same numbers are in `w2v2_15ep_noise_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | It was a large canoe (`arctic_a0079`) | He will follow us soon (`arctic_a0102`) | 10 | 10 of 10 | 0 | yes | 5 |
| 2 | She was his now forever (`arctic_a0130`) | He will follow us soon (`arctic_a0102`) | 10 | 10 of 10 | 0 | yes | 5 |
| 3 | It's the aurora borealis (`arctic_a0015`) | He will follow us soon (`arctic_a0102`) | 9 | 9 of 10 | 0 | yes | 5 |
| 4 | Goodbye Pierre he shouted (`arctic_a0150`) | He will follow us soon (`arctic_a0102`) | 9 | 9 of 10 | 0 | yes | 5 |
| 5 | A shadow was creeping over Pierre's eyes (`arctic_a0083`) | Much replied Jeanne as tersely (`arctic_a0110`) | 6 | 6 of 10 | 0 | yes | 7 |
| 6 | For a full minute he crouched and listened (`arctic_a0093`) | Death had come with terrible suddenness (`arctic_a0086`) | 6 | 6 of 10 | 0 | yes | 8 |
| 7 | Robbery bribery fraud (`arctic_a0028`) | He will follow us soon (`arctic_a0102`) | 5 | 5 of 10 | 0 | yes | 5 |
| 8 | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | I came for information more out of curiosity than anything else (`arctic_a0058`) | 5 | 5 of 10 | 0 | yes | 11 |
| 9 | I have no idea replied Philip (`arctic_a0057`) | You you would not keep the truth from me (`arctic_a0101`) | 5 | 5 of 10 | 0 | yes | 9 |
| 10 | The men stared into each other's face (`arctic_a0062`) | You you would not keep the truth from me (`arctic_a0101`) | 5 | 5 of 10 | 0 | yes | 9 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Vietnamese | 100 | 19 | 19.0% |
| Spanish | 100 | 22 | 22.0% |
| Hindi | 100 | 30 | 30.0% |
| Korean | 100 | 33 | 33.0% |
| Mandarin | 100 | 50 | 50.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `HQTV` | male | Vietnamese | 50 | 8 | 16.0% |
| `ASI` | male | Hindi | 50 | 10 | 20.0% |
| `EBVS` | male | Spanish | 50 | 11 | 22.0% |
| `NJS` | female | Spanish | 50 | 11 | 22.0% |
| `PNV` | female | Vietnamese | 50 | 11 | 22.0% |
| `HJK` | female | Korean | 50 | 15 | 30.0% |
| `YKWK` | male | Korean | 50 | 18 | 36.0% |
| `TNI` | female | Hindi | 50 | 20 | 40.0% |
| `BWC` | male | Mandarin | 50 | 23 | 46.0% |
| `LXC` | female | Mandarin | 50 | 27 | 54.0% |
