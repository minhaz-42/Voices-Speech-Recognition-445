# Literature notes: classical speech classifiers and evaluation

Background for report section 2 (related work), classical side, and for explaining the traditional baselines (T11–T14), the speaker-independent folds and the statistical tests in `support/stats.py` (T33). Task T37 (M3).

Every reference below was checked against its DOI record (title, authors, venue, year), and its abstract was read on the publisher's page or, where that page could not be opened, in an open copy or index. Self-supervised models and the two command datasets (Speech Commands, Fluent Speech Commands) are covered in [self_supervised_speech.md](self_supervised_speech.md) (T38); Whisper is covered by M1. The Wilcoxon and Mann–Whitney tests are standard rank tests with no entry here; how we use them is fixed in the evaluation protocol of [PROJECT_PLAN.md](../PROJECT_PLAN.md).

## Papers

### 1. MFCC features for speech recognition

##### MFCC features for word recognition (Davis, 1980)
- **Reference:** S. B. Davis, P. Mermelstein. "Comparison of Parametric Representations for Monosyllabic Word Recognition in Continuously Spoken Sentences." *IEEE Transactions on Acoustics, Speech, and Signal Processing*, vol. 28, no. 4, pp. 357–366, 1980. https://doi.org/10.1109/TASSP.1980.1163420
- **What they did:** They compared five ways of describing the speech signal (mel-frequency cepstrum, linear-frequency cepstrum, linear-prediction cepstrum, linear-prediction spectrum and reflection coefficients) for recognising phonetically similar one-syllable words in continuous speech. For each one, word templates were built and the test words were aligned to them in time by dynamic warping. Ten mel-frequency cepstral coefficients computed every 6.4 ms did best (96.5% and 95.0% for the two speakers), which the authors attribute to their better match with the perceptually relevant parts of the short-term spectrum.
- **What we take from it:** It is the origin of the features behind all our traditional models: 13 MFCCs with delta and delta-delta (`support/features.py`). Unlike the paper, we do not match coefficient sequences in time but reduce each clip to the mean and standard deviation of every coefficient (78 values), which drops the order of the sounds, a limit to keep in mind when phrases share most of their words.

### 2. Classical classifiers on speech features

Our four traditional models are general-purpose classifiers applied to the 78 MFCC values, so the entries below are the papers that define the methods we actually run. k-NN is the nearest-neighbour rule of Cover and Hart (1967, https://doi.org/10.1109/TIT.1967.1053964), reference 3 in the project plan.

##### Support-vector networks (Cortes, 1995)
- **Reference:** C. Cortes, V. Vapnik. "Support-Vector Networks." *Machine Learning*, vol. 20, no. 3, pp. 273–297, 1995. https://doi.org/10.1007/BF00994018
- **What they did:** They introduce the support-vector network for two-class problems: the inputs are mapped non-linearly into a space of very high dimension, and a linear decision surface is built there. The paper extends the earlier method, which needed training data that could be separated without error, to data that cannot. They show good generalisation with polynomial input transformations and compare the method with classical learning algorithms on an optical character recognition benchmark.
- **What we take from it:** Our SVM run is this method with an RBF kernel instead of a polynomial one (scikit-learn `SVC` on standardised features); the library combines two-class machines to cover our 50 phrases. The tolerance for training errors (`C`) and the kernel width (`gamma`) are chosen on the validation part of each split.

##### Random Forests (Breiman, 2001)
- **Reference:** L. Breiman. "Random Forests." *Machine Learning*, vol. 45, no. 1, pp. 5–32, 2001. https://doi.org/10.1023/A:1010933404324
- **What they did:** A random forest is a set of decision trees, each grown with its own independent random choices, that vote on the class. Breiman shows that the generalisation error settles to a limit as trees are added, and that it depends on how strong the single trees are and how correlated they are with each other. Choosing each split from a random subset of the features gives error rates that compare well with AdaBoost and are more robust to noise; internal estimates also measure the importance of each variable.
- **What we take from it:** It is our Random Forest run (`support/classical.py`). Because the error settles as trees are added, we fix the forest at 300 trees and tune only the tree depth and the minimum leaf size.

##### XGBoost (Chen, 2016)
- **Reference:** T. Chen, C. Guestrin. "XGBoost: A Scalable Tree Boosting System." *Proc. 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (KDD '16)*, pp. 785–794, 2016. https://doi.org/10.1145/2939672.2939785 · https://arxiv.org/abs/1603.02754
- **What they did:** They describe XGBoost, an end-to-end system for tree boosting, where trees are added one after another. It contributes a sparsity-aware algorithm for sparse data and a weighted quantile sketch for approximate tree learning, and uses knowledge of cache access, data compression and sharding to scale to billions of examples with far fewer resources than existing systems.
- **What we take from it:** It is the library behind our XGBoost run, and the boosting counterpart of Random Forest: both are tree ensembles on the same 78 features, one built in sequence and one built independently. The paper's strengths are scale and sparse data, neither of which applies to our small, dense feature table, so we use it as a strong standard model for tabular features, not for its speed.

### 3. Speaker-independent evaluation

Both command datasets in our sibling note point the same way. Fluent Speech Commands, the source of TenVoices-FSC, is divided so that no speaker appears in more than one of its train, validation and test splits (Lugosch et al., 2019), and Speech Commands was recorded from as many people as possible because keyword-spotting models are more useful when they are speaker-independent (Warden, 2018). The entry below gives the general argument.

##### Subject-wise versus record-wise cross-validation (Saeb, 2017)
- **Reference:** S. Saeb, L. Lonini, A. Jayaraman, D. C. Mohr, K. P. Kording. "The need to approximate the use-case in clinical machine learning." *GigaScience*, vol. 6, no. 5, gix019, 2017. https://doi.org/10.1093/gigascience/gix019
- **What they did:** They compare two ways of cross-validating when each person contributes many records: record-wise, where records are split at random so the same person can be in training and test, and subject-wise, where all records of a person stay on one side. With a public dataset and a simulation they show that record-wise validation often greatly overestimates accuracy, and in a systematic review they find it in almost half of the studies that predict clinical outcomes from accelerometers, wearables or smartphones. Their point is that the relation between training and test data must mirror the intended use, here a newly recruited person.
- **What we take from it:** Our random 80/20 split is record-wise and our 5 folds are subject-wise, with the speaker as the subject. The paper is about clinical sensor data, not speech, but our clips are grouped by speaker in the same way, so the folds (2 unseen test speakers each) are the headline and the random split is reported only as the seen-speaker condition; the gap between the two is what hypothesis H2 measures.

### 4. Comparing classifiers statistically

##### Statistical tests for comparing classifiers (Dietterich, 1998)
- **Reference:** T. G. Dietterich. "Approximate Statistical Tests for Comparing Supervised Classification Learning Algorithms." *Neural Computation*, vol. 10, no. 7, pp. 1895–1923, 1998. https://doi.org/10.1162/089976698300017197
- **What they did:** The article reviews five tests for deciding whether one learning algorithm outperforms another on a task and measures by experiment how often each reports a difference that is not there (type I error). A test for the difference of two proportions and a paired t-test over several random train-test splits have a high type I error in some situations and should not be used, and a paired t-test over 10-fold cross-validation has a somewhat raised one. McNemar's test and a new test based on five repetitions of 2-fold cross-validation (5×2 cv) have acceptable type I error; for algorithms that can be run only once, McNemar's test is the only acceptable one.
- **What we take from it:** Fine-tuning wav2vec 2.0 is too costly to repeat many times, so every model is trained once per fold and two models are compared with McNemar's test on the pooled-fold predictions (H1), the situation for which the paper recommends it. It also warns against paired t-tests over resampled splits, which we do not use.

##### McNemar's test (McNemar, 1947)
- **Reference:** Q. McNemar. "Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages." *Psychometrika*, vol. 12, no. 2, pp. 153–157, 1947. https://doi.org/10.1007/BF02295996
- **What they did:** The note deals with two proportions that are correlated because they are measured on the same individuals. It gives two formulas for judging whether their difference is significant and points out that one of them is equivalent to a chi-square test.
- **What we take from it:** Two models scored on the same clips give exactly such correlated proportions. `support/stats.py` counts the clips that only one of the two models gets right and, because these counts can be small, applies the exact binomial form of the test to them instead of the chi-square approximation (two-sided, α = 0.05).

##### The bootstrap (Efron, 1979)
- **Reference:** B. Efron. "Bootstrap Methods: Another Look at the Jackknife." *The Annals of Statistics*, vol. 7, no. 1, pp. 1–26, 1979. https://doi.org/10.1214/aos/1176344552
- **What they did:** Efron asks how to estimate the sampling distribution of a quantity computed from one random sample when the underlying distribution is unknown. He introduces a general method, the bootstrap, and shows that it works on a range of estimation problems and that the older jackknife is a linear approximation of it. The examples include the variance of the sample median and error rates in linear discriminant analysis.
- **What we take from it:** It is the basis of our 95% intervals for accuracy: the test clips are resampled with replacement 10,000 times and the interval is read off the 2.5th and 97.5th percentiles of the resampled accuracies (the percentile interval described in later bootstrap texts). Resampling clips treats them as independent although clips of one speaker are related, so the intervals should be read together with the per-speaker results.

## Summary

Mel-frequency cepstral coefficients have been a standard description of speech for recognition since Davis and Mermelstein (1980) found that they outperformed linear-frequency and linear-prediction parameters for word recognition. Once each clip is reduced to a fixed-length vector of such features, general-purpose classifiers can be applied directly: nearest neighbours (Cover and Hart, 1967), support-vector machines (Cortes and Vapnik, 1995), random forests (Breiman, 2001) and gradient-boosted trees (Chen and Guestrin, 2016), which together form our traditional stage. How such models are tested matters as much as the models: when one person contributes many recordings, splitting the recordings at random lets the same voice appear in training and test and can greatly overestimate accuracy (Saeb et al., 2017), and Fluent Speech Commands is likewise distributed with splits that share no speakers (Lugosch et al., 2019). We therefore report a random split only as the seen-speaker condition and take speaker-independent 5-fold cross-validation as the headline. To compare two models on the same test clips we follow Dietterich (1998), who found McNemar's test (McNemar, 1947) to be the only one of five tests with acceptable type I error when a model can be trained only once, and we attach bootstrap intervals (Efron, 1979) to every accuracy. Together, these choices make the traditional models a clearly specified reference for the fine-tuned and zero-shot models.
