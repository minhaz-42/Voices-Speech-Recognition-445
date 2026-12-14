# Errors of `w2v2_15ep` on `l2arctic` (unseen speakers)

Pooled test predictions of the speaker-independent folds: 500 clips, 100 wrong, accuracy 80.0%. Written by `python -m support.error_analysis --run w2v2_15ep --dataset l2arctic`; the same numbers are in `w2v2_15ep_l2arctic.csv`.

## Most-confused phrase pairs

| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |
|---|---|---|---|---|---|---|---|
| 1 | It was a large canoe (`arctic_a0079`) | He will follow us soon (`arctic_a0102`) | 9 | 9 of 10 | 0 | yes | 5 |
| 2 | It was his intention to return to Eileen and her father (`arctic_a0069`) | A big canvas tent was the first thing to come within his vision (`arctic_a0095`) | 5 | 5 of 10 | 0 | yes | 12 |
| 3 | Pierre obeys me when we are together (`arctic_a0118`) | You you would not keep the truth from me (`arctic_a0101`) | 5 | 5 of 10 | 0 | yes | 9 |
| 4 | It's the aurora borealis (`arctic_a0015`) | He will follow us soon (`arctic_a0102`) | 4 | 4 of 10 | 0 | yes | 5 |
| 5 | Her own betrayal of herself was like tonic to Philip (`arctic_a0044`) | What was the object of your little sensation (`arctic_a0071`) | 3 | 3 of 10 | 0 | yes | 10 |
| 6 | His immaculate appearance was gone (`arctic_a0059`) | Much replied Jeanne as tersely (`arctic_a0110`) | 3 | 3 of 10 | 0 | yes | 5 |
| 7 | There has been a change she interrupted him (`arctic_a0075`) | Do you know that you are shaking my confidence in you (`arctic_a0109`) | 3 | 3 of 10 | 0 | yes | 11 |
| 8 | I was about to do this when cooler judgment prevailed (`arctic_a0025`) | He had no excuse for the feelings which were aroused in him (`arctic_a0115`) | 2 | 2 of 10 | 0 | yes | 12 |
| 9 | He unfolded a long typewritten letter and handed it to Gregson (`arctic_a0033`) | I'm playing a single hand in what looks like a losing game (`arctic_a0010`) | 2 | 2 of 10 | 0 | yes | 11 |
| 10 | He looked at the handkerchief more closely (`arctic_a0048`) | Yes it was a man who asked a stranger (`arctic_a0063`) | 2 | 2 of 10 | 0 | yes | 9 |

## Accuracy per first language

| First language | Clips | Correct | Accuracy |
|---|---|---|---|
| Korean | 100 | 62 | 62.0% |
| Hindi | 100 | 77 | 77.0% |
| Vietnamese | 100 | 84 | 84.0% |
| Mandarin | 100 | 86 | 86.0% |
| Spanish | 100 | 91 | 91.0% |

## Accuracy per speaker (hardest first)

| Speaker | Gender | First language | Clips | Correct | Accuracy |
|---|---|---|---|---|---|
| `HJK` | female | Korean | 50 | 27 | 54.0% |
| `YKWK` | male | Korean | 50 | 35 | 70.0% |
| `ASI` | male | Hindi | 50 | 37 | 74.0% |
| `TNI` | female | Hindi | 50 | 40 | 80.0% |
| `HQTV` | male | Vietnamese | 50 | 42 | 84.0% |
| `PNV` | female | Vietnamese | 50 | 42 | 84.0% |
| `BWC` | male | Mandarin | 50 | 43 | 86.0% |
| `LXC` | female | Mandarin | 50 | 43 | 86.0% |
| `EBVS` | male | Spanish | 50 | 44 | 88.0% |
| `NJS` | female | Spanish | 50 | 47 | 94.0% |
