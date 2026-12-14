# Errors of `knn` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 459 wrong, accuracy 8.2%. Written by `python -m support.error_analysis --run knn --dataset l2arctic`; the same numbers are in `knn_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | Gad your letter came just in time (`arctic_a0008`) | Philip snatched at the letter which Gregson held out to him (`arctic_a0061`) | 5 | 5 of 10 | 0 | yes | 10 |
| 2 | He turned sharply and faced Gregson across the table (`arctic_a0009`) | Philip snatched at the letter which Gregson held out to him (`arctic_a0061`) | 4 | 4 of 10 | 2 | yes | 10 |
| 3 | I'm playing a single hand in what looks like a losing game (`arctic_a0010`) | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | 3 | 3 of 10 | 1 | yes | 11 |
| 4 | He looked at the handkerchief more closely (`arctic_a0048`) | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | 3 | 3 of 10 | 0 | yes | 10 |
| 5 | I have no idea replied Philip (`arctic_a0057`) | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | 3 | 3 of 10 | 0 | yes | 11 |
| 6 | I came for information more out of curiosity than anything else (`arctic_a0058`) | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | 3 | 3 of 10 | 0 | yes | 11 |
| 7 | A big canvas tent was the first thing to come within his vision (`arctic_a0095`) | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | 3 | 3 of 10 | 0 | yes | 13 |
| 8 | You you would not keep the truth from me (`arctic_a0101`) | A big canvas tent was the first thing to come within his vision (`arctic_a0095`) | 3 | 3 of 10 | 0 | yes | 12 |
| 9 | Two years ago I gave up civilization for this (`arctic_a0122`) | I came for information more out of curiosity than anything else (`arctic_a0058`) | 3 | 3 of 10 | 0 | yes | 11 |
| 10 | I'm playing a single hand in what looks like a losing game (`arctic_a0010`) | He had no excuse for the feelings which were aroused in him (`arctic_a0115`) | 2 | 2 of 10 | 1 | yes | 12 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Korean | 100 | 4 | 4.0% |
| Hindi | 100 | 8 | 8.0% |
| Vietnamese | 100 | 9 | 9.0% |
| Mandarin | 100 | 10 | 10.0% |
| Spanish | 100 | 10 | 10.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `HJK` | female | Korean | 50 | 2 | 4.0% |
| `TNI` | female | Hindi | 50 | 2 | 4.0% |
| `YKWK` | male | Korean | 50 | 2 | 4.0% |
| `BWC` | male | Mandarin | 50 | 3 | 6.0% |
| `EBVS` | male | Spanish | 50 | 4 | 8.0% |
| `PNV` | female | Vietnamese | 50 | 4 | 8.0% |
| `HQTV` | male | Vietnamese | 50 | 5 | 10.0% |
| `ASI` | male | Hindi | 50 | 6 | 12.0% |
| `NJS` | female | Spanish | 50 | 6 | 12.0% |
| `LXC` | female | Mandarin | 50 | 7 | 14.0% |
