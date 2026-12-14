# Errors of `svm` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 423 wrong, accuracy 15.4%. Written by `python -m support.error_analysis --run svm --dataset l2arctic`; the same numbers are in `svm_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | It's the aurora borealis (`arctic_a0015`) | It was a large canoe (`arctic_a0079`) | 3 | 3 of 10 | 1 | yes | 5 |
| 2 | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | A big canvas tent was the first thing to come within his vision (`arctic_a0095`) | 3 | 3 of 10 | 1 | yes | 13 |
| 3 | How could he explain his possession of the sketch (`arctic_a0042`) | Her face was against his breast (`arctic_a0129`) | 3 | 3 of 10 | 2 | yes | 8 |
| 4 | It is the fire partly she said (`arctic_a0077`) | There has been a change she interrupted him (`arctic_a0075`) | 3 | 3 of 10 | 0 | yes | 7 |
| 5 | He will follow us soon (`arctic_a0102`) | It was a large canoe (`arctic_a0079`) | 3 | 3 of 10 | 1 | yes | 5 |
| 6 | He had no excuse for the feelings which were aroused in him (`arctic_a0115`) | I'm playing a single hand in what looks like a losing game (`arctic_a0010`) | 3 | 3 of 10 | 0 | yes | 12 |
| 7 | Goodbye Pierre he shouted (`arctic_a0150`) | It's the aurora borealis (`arctic_a0015`) | 3 | 3 of 10 | 0 | yes | 4 |
| 8 | He turned sharply and faced Gregson across the table (`arctic_a0009`) | Philip snatched at the letter which Gregson held out to him (`arctic_a0061`) | 2 | 2 of 10 | 0 | yes | 10 |
| 9 | It's the aurora borealis (`arctic_a0015`) | She was his now forever (`arctic_a0130`) | 2 | 2 of 10 | 0 | yes | 5 |
| 10 | Robbery bribery fraud (`arctic_a0028`) | It's the aurora borealis (`arctic_a0015`) | 2 | 2 of 10 | 0 | yes | 4 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Mandarin | 100 | 9 | 9.0% |
| Korean | 100 | 12 | 12.0% |
| Spanish | 100 | 16 | 16.0% |
| Hindi | 100 | 17 | 17.0% |
| Vietnamese | 100 | 23 | 23.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `BWC` | male | Mandarin | 50 | 3 | 6.0% |
| `HJK` | female | Korean | 50 | 5 | 10.0% |
| `TNI` | female | Hindi | 50 | 5 | 10.0% |
| `LXC` | female | Mandarin | 50 | 6 | 12.0% |
| `NJS` | female | Spanish | 50 | 7 | 14.0% |
| `YKWK` | male | Korean | 50 | 7 | 14.0% |
| `EBVS` | male | Spanish | 50 | 9 | 18.0% |
| `HQTV` | male | Vietnamese | 50 | 10 | 20.0% |
| `ASI` | male | Hindi | 50 | 12 | 24.0% |
| `PNV` | female | Vietnamese | 50 | 13 | 26.0% |
