# Errors of `random_forest` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 415 wrong, accuracy 17.0%. Written by `python -m support.error_analysis --run random_forest --dataset l2arctic`; the same numbers are in `random_forest_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | Pearce's little eyes were fixed on him shrewdly (`arctic_a0056`) | She was sleeping under his protection as sweetly as a child (`arctic_a0104`) | 3 | 3 of 10 | 1 | yes | 11 |
| 2 | If you only could know how I thank you (`arctic_a0107`) | If I ever needed a fighter in my life I need one now (`arctic_a0011`) | 3 | 3 of 10 | 1 | yes | 11 |
| 3 | Much replied Jeanne as tersely (`arctic_a0110`) | There has been a change she interrupted him (`arctic_a0075`) | 3 | 3 of 10 | 0 | yes | 8 |
| 4 | Pierre obeys me when we are together (`arctic_a0118`) | I have no idea replied Philip (`arctic_a0057`) | 3 | 3 of 10 | 0 | yes | 7 |
| 5 | Goodbye Pierre he shouted (`arctic_a0150`) | It's the aurora borealis (`arctic_a0015`) | 3 | 3 of 10 | 1 | yes | 4 |
| 6 | He turned sharply and faced Gregson across the table (`arctic_a0009`) | Philip snatched at the letter which Gregson held out to him (`arctic_a0061`) | 2 | 2 of 10 | 0 | yes | 10 |
| 7 | I'm playing a single hand in what looks like a losing game (`arctic_a0010`) | I came for information more out of curiosity than anything else (`arctic_a0058`) | 2 | 2 of 10 | 0 | yes | 12 |
| 8 | If I ever needed a fighter in my life I need one now (`arctic_a0011`) | Robbery bribery fraud (`arctic_a0028`) | 2 | 2 of 10 | 0 | yes | 13 |
| 9 | If I ever needed a fighter in my life I need one now (`arctic_a0011`) | I have no idea replied Philip (`arctic_a0057`) | 2 | 2 of 10 | 1 | yes | 12 |
| 10 | It's the aurora borealis (`arctic_a0015`) | She was his now forever (`arctic_a0130`) | 2 | 2 of 10 | 1 | yes | 5 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Mandarin | 100 | 14 | 14.0% |
| Hindi | 100 | 16 | 16.0% |
| Korean | 100 | 17 | 17.0% |
| Vietnamese | 100 | 17 | 17.0% |
| Spanish | 100 | 21 | 21.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `BWC` | male | Mandarin | 50 | 5 | 10.0% |
| `TNI` | female | Hindi | 50 | 6 | 12.0% |
| `PNV` | female | Vietnamese | 50 | 7 | 14.0% |
| `HJK` | female | Korean | 50 | 8 | 16.0% |
| `LXC` | female | Mandarin | 50 | 9 | 18.0% |
| `YKWK` | male | Korean | 50 | 9 | 18.0% |
| `ASI` | male | Hindi | 50 | 10 | 20.0% |
| `EBVS` | male | Spanish | 50 | 10 | 20.0% |
| `HQTV` | male | Vietnamese | 50 | 10 | 20.0% |
| `NJS` | female | Spanish | 50 | 11 | 22.0% |
