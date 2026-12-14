# Errors of `w2v2_3ep` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 478 wrong, accuracy 4.4%. Written by `python -m support.error_analysis --run w2v2_3ep --dataset l2arctic`; the same numbers are in `w2v2_3ep_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | Gad your letter came just in time (`arctic_a0008`) | It was a large canoe (`arctic_a0079`) | 7 | 7 of 10 | 0 | yes | 7 |
| 2 | Much replied Jeanne as tersely (`arctic_a0110`) | It was a large canoe (`arctic_a0079`) | 7 | 7 of 10 | 0 | yes | 5 |
| 3 | It's the aurora borealis (`arctic_a0015`) | It was a large canoe (`arctic_a0079`) | 6 | 6 of 10 | 0 | yes | 5 |
| 4 | He looked at the handkerchief more closely (`arctic_a0048`) | It was a large canoe (`arctic_a0079`) | 6 | 6 of 10 | 0 | yes | 7 |
| 5 | His face was streaming with blood (`arctic_a0082`) | It was a large canoe (`arctic_a0079`) | 6 | 6 of 10 | 0 | yes | 5 |
| 6 | He will follow us soon (`arctic_a0102`) | It was a large canoe (`arctic_a0079`) | 6 | 6 of 10 | 3 | yes | 5 |
| 7 | Pierre obeys me when we are together (`arctic_a0118`) | It was a large canoe (`arctic_a0079`) | 6 | 6 of 10 | 0 | yes | 7 |
| 8 | His immaculate appearance was gone (`arctic_a0059`) | It was a large canoe (`arctic_a0079`) | 5 | 5 of 10 | 0 | yes | 5 |
| 9 | The men stared into each other's face (`arctic_a0062`) | It was a large canoe (`arctic_a0079`) | 5 | 5 of 10 | 0 | yes | 7 |
| 10 | A shadow was creeping over Pierre's eyes (`arctic_a0083`) | It was a large canoe (`arctic_a0079`) | 5 | 5 of 10 | 0 | yes | 6 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Spanish | 100 | 3 | 3.0% |
| Hindi | 100 | 4 | 4.0% |
| Korean | 100 | 4 | 4.0% |
| Vietnamese | 100 | 5 | 5.0% |
| Mandarin | 100 | 6 | 6.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `ASI` | male | Hindi | 50 | 1 | 2.0% |
| `NJS` | female | Spanish | 50 | 1 | 2.0% |
| `EBVS` | male | Spanish | 50 | 2 | 4.0% |
| `HJK` | female | Korean | 50 | 2 | 4.0% |
| `HQTV` | male | Vietnamese | 50 | 2 | 4.0% |
| `LXC` | female | Mandarin | 50 | 2 | 4.0% |
| `YKWK` | male | Korean | 50 | 2 | 4.0% |
| `PNV` | female | Vietnamese | 50 | 3 | 6.0% |
| `TNI` | female | Hindi | 50 | 3 | 6.0% |
| `BWC` | male | Mandarin | 50 | 4 | 8.0% |
