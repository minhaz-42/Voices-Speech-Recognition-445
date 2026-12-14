# Errors of `wavlm_15ep_noise` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 82 wrong, accuracy 83.6%. Written by `python -m support.error_analysis --run wavlm_15ep_noise --dataset l2arctic`; the same numbers are in `wavlm_15ep_noise_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | It was his intention to return to Eileen and her father (`arctic_a0069`) | I came for information more out of curiosity than anything else (`arctic_a0058`) | 9 | 9 of 10 | 0 | yes | 11 |
| 2 | She was his now forever (`arctic_a0130`) | It was a large canoe (`arctic_a0079`) | 7 | 7 of 10 | 0 | yes | 4 |
| 3 | Goodbye Pierre he shouted (`arctic_a0150`) | It was a large canoe (`arctic_a0079`) | 7 | 7 of 10 | 0 | yes | 5 |
| 4 | It's the aurora borealis (`arctic_a0015`) | It was a large canoe (`arctic_a0079`) | 6 | 6 of 10 | 0 | yes | 5 |
| 5 | A big canvas tent was the first thing to come within his vision (`arctic_a0095`) | I came for information more out of curiosity than anything else (`arctic_a0058`) | 6 | 6 of 10 | 0 | yes | 13 |
| 6 | His face was streaming with blood (`arctic_a0082`) | It was a large canoe (`arctic_a0079`) | 5 | 5 of 10 | 0 | yes | 5 |
| 7 | He will follow us soon (`arctic_a0102`) | It was a large canoe (`arctic_a0079`) | 5 | 5 of 10 | 4 | yes | 5 |
| 8 | Robbery bribery fraud (`arctic_a0028`) | It was a large canoe (`arctic_a0079`) | 4 | 4 of 10 | 0 | yes | 5 |
| 9 | It was a large canoe (`arctic_a0079`) | He will follow us soon (`arctic_a0102`) | 4 | 4 of 10 | 5 | yes | 5 |
| 10 | Robbery bribery fraud (`arctic_a0028`) | He will follow us soon (`arctic_a0102`) | 3 | 3 of 10 | 0 | yes | 5 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Vietnamese | 100 | 76 | 76.0% |
| Hindi | 100 | 78 | 78.0% |
| Spanish | 100 | 82 | 82.0% |
| Korean | 100 | 89 | 89.0% |
| Mandarin | 100 | 93 | 93.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `HQTV` | male | Vietnamese | 50 | 35 | 70.0% |
| `ASI` | male | Hindi | 50 | 38 | 76.0% |
| `EBVS` | male | Spanish | 50 | 40 | 80.0% |
| `TNI` | female | Hindi | 50 | 40 | 80.0% |
| `PNV` | female | Vietnamese | 50 | 41 | 82.0% |
| `NJS` | female | Spanish | 50 | 42 | 84.0% |
| `YKWK` | male | Korean | 50 | 44 | 88.0% |
| `HJK` | female | Korean | 50 | 45 | 90.0% |
| `LXC` | female | Mandarin | 50 | 46 | 92.0% |
| `BWC` | male | Mandarin | 50 | 47 | 94.0% |
