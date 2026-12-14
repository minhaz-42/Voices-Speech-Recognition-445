# results/errors/: what the models get wrong

Written by `python -m support.error_analysis --run <run> --dataset <dataset>` (task T34) from the pooled test predictions of the 5 speaker-independent folds, so every clip is judged by a model that never heard its speaker.

- `<run>_<dataset>.csv`: the 10 most-confused phrase pairs (true → recognised, with texts and counts), accuracy per phrase category, per speaker and, on TenVoices-L2, per first language.
- `<run>_<dataset>.md`: the same as a page to read.

Every number below is from those files.

## k-NN on TenVoices-FSC ([knn_fsc.md](knn_fsc.md))

- **Almost everything is wrong:** 925 of 1,000 clips (accuracy 7.5%; chance is 2%).
- **The clearest errors are between commands that differ in one word.** The most frequent one is "increase the temperature in the bathroom" recognised as "increase the temperature in the washroom" (7 of that phrase's 20 clips); "increase the heating in the kitchen" → "… in the bathroom" (5 of 20) is of the same kind. The features are the mean and standard deviation of each MFCC over the whole clip, so the order of the sounds is lost and two commands that share most of their words look alike.
- **Two phrases attract unrelated commands.** "increase the temperature in the washroom" and "increase the heating in the bathroom" are the recognised phrase in 9 of the 10 most frequent errors, also for commands with no word in common with them, such as "switch the lights on" or "turn down the volume" (5 of 20 clips each, 5 words apart). Only 30.3% of all wrong answers stay within the same kind of request, so most errors are not near-misses.
- **By kind of request:** *increase* commands do best (12.9%, the largest group with 17 of the 50 phrases), *activate* worst among the larger groups (3.8%); the two single-phrase groups (*bring*, *change language*) are never recognised.
- **By speaker:** from 1% to 11%; no speaker is recognised well, so the weakness is in the features and the classifier, not in particular voices.
