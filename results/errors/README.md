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

## wav2vec 2.0, 3 epochs, on TenVoices-FSC ([w2v2_3ep_fsc.md](w2v2_3ep_fsc.md))

- **Still close to chance:** 921 of 1,000 clips are wrong (accuracy 7.9%; chance is 2%).
- **The model answers with a few favourite phrases, whatever was said.** "switch on the kitchen lights" is the recognised phrase in 8 of the 10 most frequent errors, for commands as different as "turn up the temperature" (16 of 20 clips) and "decrease the temperature in the bedroom" (11 of 20). In the prediction files of the run (`results/M3_mahir/w2v2_3ep/fsc/predictions_fold*.csv`) only 27 of the 50 phrases are ever answered, and three of them ("change the language", "switch on the kitchen lights", "switch off the lamp") make up 538 of the 921 wrong answers.
- **The errors are not near-misses:** only 19.8% of the wrong answers stay within the same kind of request, the lowest share of all runs on this dataset. The two exceptions in the list, "increase the heating in the washroom" and "… in the kitchen" recognised as "… in the bathroom" (12 and 11 of 20), differ in one word.
- **By speaker:** from 2% to 13%; no speaker is recognised well. After three epochs the new classification layer has not yet learned to separate the phrases, so the weakness is the length of training, not particular voices.

## HuBERT Base, 15 epochs + noise, on TenVoices-FSC ([hubert_15ep_noise_fsc.md](hubert_15ep_noise_fsc.md))

- **About half right:** 453 of 1,000 clips are wrong (accuracy 54.7%).
- **Short commands collapse onto one phrase.** "quieter" is the recognised phrase in 6 of the 10 most frequent errors: "volume up" (18 of 20 clips), "lamp off" (16), "lamp on" (15), "resume" (15), "volume mute" (15) and "heat down" (14). All of these are commands of one or two words; in the prediction files of the run, "quieter" is answered for 104 of the 453 wrong clips.
- **The other frequent errors are near-misses:** "switch the lights off" → "switch the lights on" (16 of 20), "increase the heating in the bathroom" → "increase the temperature in the bathroom" (13 of 20) and "stop the music" → "turn off the music" (13 of 20) differ in one or two words, and in the last two pairs both commands ask for the same thing. 41.7% of all wrong answers stay within the same kind of request, the highest share of all runs on this dataset.
- **By kind of request:** the two single-phrase groups (*bring*, *change language*) are always recognised; the four larger groups lie between 46.8% (*increase*) and 58.9% (*deactivate*).
- **By speaker:** from 38% to 70%, a wider spread than for k-NN, so the model has learned the phrases for some voices better than for others.
