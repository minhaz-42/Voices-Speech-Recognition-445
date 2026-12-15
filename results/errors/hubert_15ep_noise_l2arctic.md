# Errors of `hubert_15ep_noise` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 365 wrong, accuracy 27.0%. Written by `python -m support.error_analysis --run hubert_15ep_noise --dataset l2arctic`; the same numbers are in `hubert_15ep_noise_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | He will follow us soon (`arctic_a0102`) | It was a large canoe (`arctic_a0079`) | 10 | 10 of 10 | 0 | yes | 5 |
| 2 | Pierre obeys me when we are together (`arctic_a0118`) | If you only could know how I thank you (`arctic_a0107`) | 10 | 10 of 10 | 0 | yes | 9 |
| 3 | It's the aurora borealis (`arctic_a0015`) | It was a large canoe (`arctic_a0079`) | 9 | 9 of 10 | 0 | yes | 5 |
| 4 | A big canvas tent was the first thing to come within his vision (`arctic_a0095`) | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | 9 | 9 of 10 | 0 | yes | 13 |
| 5 | You you would not keep the truth from me (`arctic_a0101`) | If you only could know how I thank you (`arctic_a0107`) | 9 | 9 of 10 | 0 | yes | 8 |
| 6 | Goodbye Pierre he shouted (`arctic_a0150`) | It was a large canoe (`arctic_a0079`) | 9 | 9 of 10 | 0 | yes | 5 |
| 7 | I came for information more out of curiosity than anything else (`arctic_a0058`) | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | 8 | 8 of 10 | 0 | yes | 11 |
| 8 | I'm playing a single hand in what looks like a losing game (`arctic_a0010`) | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | 7 | 7 of 10 | 0 | yes | 11 |
| 9 | I have no idea replied Philip (`arctic_a0057`) | If you only could know how I thank you (`arctic_a0107`) | 7 | 7 of 10 | 0 | yes | 9 |
| 10 | It was his intention to return to Eileen and her father (`arctic_a0069`) | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | 7 | 7 of 10 | 0 | yes | 11 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Spanish | 100 | 13 | 13.0% |
| Korean | 100 | 23 | 23.0% |
| Mandarin | 100 | 29 | 29.0% |
| Vietnamese | 100 | 29 | 29.0% |
| Hindi | 100 | 41 | 41.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `EBVS` | male | Spanish | 50 | 4 | 8.0% |
| `HJK` | female | Korean | 50 | 7 | 14.0% |
| `NJS` | female | Spanish | 50 | 9 | 18.0% |
| `HQTV` | male | Vietnamese | 50 | 10 | 20.0% |
| `LXC` | female | Mandarin | 50 | 12 | 24.0% |
| `YKWK` | male | Korean | 50 | 16 | 32.0% |
| `BWC` | male | Mandarin | 50 | 17 | 34.0% |
| `PNV` | female | Vietnamese | 50 | 19 | 38.0% |
| `ASI` | male | Hindi | 50 | 20 | 40.0% |
| `TNI` | female | Hindi | 50 | 21 | 42.0% |
