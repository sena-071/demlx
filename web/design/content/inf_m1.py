"""Statistical Inference and Testing, module 1: Sampling and estimation."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('inf-m1', 'Sampling and Estimation')

L1 = lesson(
    'inf-l1', 'Sampling Distributions and the Central Limit Theorem', 'inf-m1',
    objectives=[
        'Explain what a sampling distribution is and why every statistic computed from a sample has one',
        'Compute the standard error of a mean and of a proportion, and tell it apart from the standard deviation',
        'State the central limit theorem, check it by simulation, and judge when it can be relied on',
        'Recognise sampling designs, such as clustered samples, that make the simple formulas too optimistic',
    ],
    prerequisites=[
        'Statistics for ML: mean, variance, standard deviation and the normal distribution',
        'NumPy arrays and random number generators',
    ],
    references=[
        ('openintro-ims', 'Chapter 13, Inference with mathematical models: the central limit theorem'),
        ('isl', 'Section 3.1.2, Assessing the accuracy of the coefficient estimates: standard errors'),
        ('numpy-random', 'Random Generator'),
        ('scipy-stats', 'Statistical functions: skew and the distributions'),
    ],
    blocks=[
        P('''A clinic in Nouakchott wants to know how long patients wait. It cannot time every visit, so it times 40 and
           reports their average: 17.5 minutes. If it had timed a different 40 patients, it would have got a
           different number. How different? That question, how much a statistic would change from one sample to
           another, is the foundation of everything in this course. Confidence intervals, p-values and tests are all
           ways of answering it.'''),
        H('One statistic, many possible samples'),
        P('''Imagine repeating the clinic's survey thousands of times, each time with a new random sample of the same
           size, and writing down the mean each time. The distribution of those means is the sampling distribution of
           the mean. You never see it in practice, because you only have one sample, but a computer can build it by
           simulation. The population below is synthetic: a million waiting times drawn from an exponential
           distribution with a mean of 20 minutes, which is strongly skewed, like most waiting times. A few patients
           wait a very long time.'''),
        CODE('python', '''
            import numpy as np
            from scipy import stats

            rng = np.random.default_rng(0)
            population = rng.exponential(20, 1_000_000)          # waiting times in minutes
            print(f"population mean {population.mean():.2f}, sd {population.std():.2f}, "
                  f"skewness {stats.skew(population):.2f}")

            all_means = {}
            for n in [2, 10, 50]:
                means = rng.choice(population, size=(10_000, n)).mean(axis=1)   # 10,000 samples of size n
                all_means[n] = means
                print(f"n={n:<3} mean of means {means.mean():.2f}  sd of means {means.std():.2f}  "
                      f"sigma/sqrt(n) {population.std() / np.sqrt(n):.2f}  skewness {stats.skew(means):.2f}")
            ''', result='''
            population mean 19.99, sd 20.03, skewness 2.01
            n=2   mean of means 19.88  sd of means 14.13  sigma/sqrt(n) 14.16  skewness 1.43
            n=10  mean of means 19.99  sd of means 6.32  sigma/sqrt(n) 6.33  skewness 0.61
            n=50  mean of means 19.98  sd of means 2.87  sigma/sqrt(n) 2.83  skewness 0.29
            ''', run=True, chain=True),
        P('''Three facts appear in the table. First, the sample means are centred on the population mean, about 20,
           whatever the sample size: the sample mean is an unbiased estimate. Second, their spread shrinks as the
           sample grows, and it matches the population standard deviation divided by the square root of n. Third,
           their skewness falls from 2.01 in the population towards 0: the distribution of the mean becomes more
           symmetric, and more normal, as n grows. The second fact has a name and a formula.'''),
        H('The standard error'),
        F(r'\mathrm{SE}(\bar{x}) = \frac{\sigma}{\sqrt{n}} \approx \frac{s}{\sqrt{n}}',
          (r'\bar{x}', 'the sample mean'),
          (r'\sigma', 'the standard deviation of the population, usually unknown'),
          ('s', 'the sample standard deviation, computed with n - 1 in the denominator, which replaces sigma in practice'),
          ('n', 'the sample size')),
        P('''The standard error is the standard deviation of the sampling distribution. It measures how far a sample
           mean typically lands from the population mean. The square root is the important part: to halve the
           standard error you need four times as much data, and to divide it by ten you need a hundred times as
           much. That is why the first few hundred observations teach you a lot and the next hundred thousand teach
           you comparatively little.'''),
        TABLE(['', 'Standard deviation', 'Standard error'], [
            ['Describes', 'How spread out individual values are', 'How much a statistic varies between samples'],
            ['Changes with n?', 'No: it is a property of the population', 'Yes: it shrinks like 1 / sqrt(n)'],
            ['Waiting-time example', 'About 20 minutes between patients', 'About 2.8 minutes for a mean of 50 patients'],
            ['Use it to', 'Describe variability, flag unusual values', 'Build intervals and tests for the statistic'],
        ]),
        H('The central limit theorem'),
        P('''The third fact is the central limit theorem. For independent observations from a population with a finite
           variance, the distribution of the sample mean approaches a normal distribution as n grows, whatever the
           shape of the population. That is remarkable: you can describe the uncertainty of a mean with a normal
           curve even when the data themselves are nothing like normal.'''),
        F(r'\bar{x} \;\overset{\text{approx.}}{\sim}\; \mathcal{N}\!\left(\mu,\; \frac{\sigma^2}{n}\right) \quad \text{for large } n',
          (r'\mu', 'the population mean'),
          (r'\sigma^2 / n', 'the variance of the sample mean, the square of the standard error'),
          (r'\mathcal{N}', 'the normal distribution')),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fig, axes = plt.subplots(1, 3, figsize=(9, 2.8), sharey=False)
            for ax, n in zip(axes, [2, 10, 50]):
                ax.hist(all_means[n], bins=50, density=True, color="#0072B2")
                ax.set_title(f"means of n = {n}")
                ax.set_xlabel("minutes")
            axes[0].set_ylabel("density")
            fig.tight_layout()
            ''', result='', run=True, chain=True, figure='inf-clt'),
        FIG('inf-clt', 'Three histograms of 10,000 sample means. For n = 2 the histogram is strongly skewed to the right with a long tail. For n = 10 it is less skewed. For n = 50 it is nearly symmetric and bell-shaped, centred at 20 minutes, and much narrower.',
            '''Sampling distributions of the mean waiting time for samples of 2, 10 and 50 patients. The population is
               strongly skewed, yet the distribution of the mean becomes narrower and closer to a normal curve as the
               sample grows.'''),
        P('''How large is large enough? It depends on how skewed the population is. For roughly symmetric data, ten
           observations are often plenty. For waiting times, with skewness 2, n = 50 still leaves a little skewness
           (0.29). For heavily skewed quantities such as incomes or insurance claims, where a few values are enormous,
           several hundred may be needed. The common rule "n of 30 is enough" is a habit, not a theorem. When in doubt,
           simulate, as above, or use the bootstrap from lesson 3.'''),
        H('What you can compute from one sample'),
        P('''In practice the clinic has one sample, not ten thousand. The formula lets it estimate the standard error
           anyway, replacing the unknown sigma with the sample standard deviation.'''),
        CODE('python', '''
            sample = rng.choice(population, 40)
            print(f"sample mean {sample.mean():.2f}, sample sd {sample.std(ddof=1):.2f}, "
                  f"SE {sample.std(ddof=1) / np.sqrt(40):.2f}")
            ''', result='''
            sample mean 17.53, sample sd 16.22, SE 2.57
            ''', run=True, chain=True),
        P('''This sample's mean of 17.53 is 2.5 minutes below the true 20, about one standard error, which is entirely
           ordinary. Its estimated standard error of 2.57 is close to the true value of 20.03 / sqrt(40) = 3.17 but
           not equal to it, because the sample standard deviation is itself an estimate. Lesson 3 turns this into a
           confidence interval, using the t distribution to account for that extra uncertainty.'''),
        H('Proportions have standard errors too'),
        P('''Every statistic has a sampling distribution: medians, correlations, model accuracies, regression
           coefficients. For a proportion, the standard error has a simple formula. A survey of 400 households finds
           152 with a home internet connection, a proportion of 0.38.'''),
        F(r'\mathrm{SE}(\hat{p}) = \sqrt{\frac{\hat{p}\,(1-\hat{p})}{n}}',
          (r'\hat{p}', 'the sample proportion, here 152 / 400 = 0.38'),
          ('n', 'the number of households surveyed')),
        P('''Here the standard error is about 0.024, or 2.4 percentage points. The same formula explains why a test-set
           accuracy measured on 200 examples is uncertain by about 3 percentage points: model evaluation is sampling
           too, and two models whose test accuracies differ by one point on 200 examples cannot be told apart. The
           standard error is largest when the proportion is near 0.5 and shrinks towards the extremes, so a rare
           outcome needs a careful look at absolute rather than relative error.'''),
        H('Sampling distributions in machine learning'),
        P('''Model evaluation is sampling. A test set is one sample from the population of cases the model will meet,
           so a test accuracy is a sample proportion with a standard error. A model with accuracy 0.85 on 200 test
           examples has a standard error of about sqrt(0.85 × 0.15 / 200) = 0.025, so its true accuracy could easily
           be anywhere from 0.80 to 0.90. Cross-validation fold scores vary for the same reason, and their spread is a
           rough guide to that uncertainty. When two models are scored on the same test set, compare them on the
           same examples, case by case, rather than comparing two separate intervals: the differences between paired
           results vary much less than the results themselves.'''),
        H('Simulation as a tool'),
        P('''The simulation at the start of this lesson is a method you can reuse whenever the theory is hard or its
           assumptions are doubtful. Build a population that resembles your data, or take your data as the
           population. Draw many samples the way the real sample was drawn. Compute the statistic on each. Look at the
           spread. Ten thousand repetitions take seconds and answer questions that would need pages of algebra: how
           variable is a median of 15 values, how skewed is a ratio, how often does a rule of thumb fail. Fix the
           random seed so that the result can be reproduced and checked.'''),
        H('Finite populations'),
        P('''The formulas assume the population is much larger than the sample. When you sample a large share of a
           finite population, for example 300 of a company's 500 employees, each draw tells you more than the formula
           credits, because there is less left unknown. The finite population correction multiplies the standard
           error by sqrt((N - n) / (N - 1)), about 0.63 for 300 of 500. When the sample is under about 5% of the
           population, the correction is negligible and is usually ignored.'''),
        H('When the formulas are too optimistic'),
        P('''Every formula above assumes that observations are independent: each one is a separate draw from the
           population. Real data often break this. If the survey visits 20 villages and interviews 20 households in
           each, households in the same village share roads, prices and network coverage, so they resemble each
           other. The 400 interviews carry less information than 400 independent ones, and s / sqrt(n) understates
           the true standard error, sometimes by a factor of two or more. The same happens with repeated
           measurements of the same patients, students in the same class and days in the same week. The fix is to
           analyse at the level where independence holds, or to use methods built for clustered data, and the
           warning sign is any sample collected in groups.'''),
        WARN('''The law of large numbers and the central limit theorem are different statements. The first says the
                sample mean gets close to the population mean as n grows. The second describes the shape of its
                errors along the way. Neither says anything about a biased sample: a large sample of the wrong
                people gives a precise estimate of the wrong number.'''),
        H('Common mistakes'),
        LIST(
            'Reporting the standard deviation where the standard error is needed, or the reverse.',
            'Assuming a normal sampling distribution for small samples from very skewed data.',
            'Using s / sqrt(n) for clustered or repeated measurements, which understates the uncertainty.',
            'Believing a big sample fixes a biased sampling method.',
            'Forgetting that a test-set metric is a sample statistic with its own standard error.',
            'Reading a single simulation run as exact; repeat it with another seed to see how stable the numbers are.',
        ),
        EX('ex1', 'Simulate a standard error',
           'Check the formula sigma / sqrt(n) by simulation.',
           '''With rng = np.random.default_rng(5), draw 5,000 samples of size 25 from a uniform distribution on
              [0, 10] in one call (size=(5000, 25)) and take the mean of each row. Print the mean of the sample means,
              their standard deviation, and the theoretical standard error sigma / sqrt(25), where the standard
              deviation of a uniform distribution on [0, 10] is 10 / sqrt(12). Use three decimals and the labels in the
              expected output.''',
           solution='''
            import numpy as np

            rng = np.random.default_rng(5)
            means = rng.uniform(0, 10, size=(5000, 25)).mean(axis=1)
            sigma = 10 / np.sqrt(12)
            print(f"mean of the sample means: {means.mean():.3f}")
            print(f"sd of the sample means:   {means.std():.3f}")
            print(f"sigma / sqrt(n):          {sigma / np.sqrt(25):.3f}")
            ''',
           expected='''
            mean of the sample means: 5.001
            sd of the sample means:   0.582
            sigma / sqrt(n):          0.577
            ''',
           hint='mean(axis=1) averages across each row, giving one mean per sample.',
           hints=['The theoretical value is (10 / np.sqrt(12)) / np.sqrt(25).'],
           checks=['size=(5000, 25)', 'mean(axis=1)', 'np.sqrt(12)'],
           starter='''
            import numpy as np

            rng = np.random.default_rng(5)
            ''',
           explanation='''The simulated standard deviation of the means, 0.582, agrees with the formula's 0.577 to
              within simulation noise. The means are centred on 5, the mean of the uniform distribution.'''),
        EX('ex2', 'Standard error of a proportion',
           'Quantify the uncertainty of a survey result.',
           '''152 of 400 surveyed households have a home internet connection. Compute the proportion p, its standard
              error sqrt(p (1 - p) / n) and the approximate 95% interval p plus or minus 1.96 standard errors. Print
              them in one line in the format shown.''',
           solution='''
            import numpy as np

            k, n = 152, 400
            p = k / n
            se = np.sqrt(p * (1 - p) / n)
            print(f"p = {p:.3f}, SE = {se:.4f}, approximate 95% interval [{p - 1.96 * se:.3f}, {p + 1.96 * se:.3f}]")
            ''',
           expected='''
            p = 0.380, SE = 0.0243, approximate 95% interval [0.332, 0.428]
            ''',
           hint='The proportion is 152 / 400.',
           hints=['Format the standard error with four decimals and the interval ends with three.'],
           checks=['np.sqrt(p * (1 - p) / n)', '1.96 * se'],
           starter='''
            import numpy as np

            k, n = 152, 400
            ''',
           explanation='''The survey supports a statement like "between about 33% and 43% of households", which is
              more honest than "38%". The interval relies on the normal approximation, which is reasonable here
              because both n p and n (1 - p) are well above 10.'''),
        SUMMARY(
            'A statistic computed from a sample has a sampling distribution: the values it would take over many samples.',
            'The standard error, sigma / sqrt(n) for a mean, measures that spread; it shrinks with the square root of n.',
            'By the central limit theorem, the sample mean is approximately normal for large n, whatever the population shape.',
            'Skewed populations need larger samples before the normal approximation is good; simulate when unsure.',
            'Clustered or repeated observations break independence and make the simple standard errors too small.',
        ),
    ])

L2 = lesson(
    'inf-l2', 'Estimators: Bias, Variance and Mean Squared Error', 'inf-m1',
    objectives=[
        'Define an estimator and judge it by its bias, its variance and its mean squared error',
        'Prove by simulation why the sample variance divides by n - 1, and when dividing by n is still better',
        'Explain shrinkage: accepting a little bias to remove a lot of variance',
        'Find a maximum likelihood estimate for a simple model and connect these ideas to regularisation in ML',
    ],
    prerequisites=[
        'Lesson 1 of this module: sampling distributions and standard errors',
        'Mathematics for ML: expectation and variance',
    ],
    references=[
        ('esl', 'Section 7.3, The bias-variance decomposition'),
        ('isl', 'Section 2.2.2, The bias-variance trade-off'),
        ('openintro-ims', 'Chapter 11 and 12, Foundations of inference'),
        ('numpy-random', 'Random Generator'),
    ],
    blocks=[
        P('''An estimator is a rule that turns a sample into a guess about the population: the sample mean for the
           population mean, the sample proportion for a population proportion, a fitted coefficient for the true
           effect of a variable. Different rules can estimate the same quantity, and they are not equally good. This
           lesson gives you the vocabulary to compare them, bias, variance and mean squared error, and shows a result
           that surprises many people: the unbiased estimator is not always the best one. The same trade-off returns
           in machine learning, where it explains why regularised models predict better.'''),
        H('Judging an estimator'),
        P('''Picture an archer shooting at a target. Bias is how far the centre of the arrows lies from the bullseye.
           Variance is how scattered the arrows are around their own centre. An archer can be unbiased but erratic,
           or tightly grouped but off-centre. What matters for any single shot is the typical distance from the
           bullseye, and that combines both.'''),
        F(r'\mathrm{MSE}(\hat\theta) = \mathbb{E}\big[(\hat\theta - \theta)^2\big] = \underbrace{\big(\mathbb{E}[\hat\theta] - \theta\big)^2}_{\text{bias}^2} + \underbrace{\mathrm{Var}(\hat\theta)}_{\text{variance}}',
          (r'\theta', 'the true value being estimated'),
          (r'\hat\theta', 'the estimator, which varies from sample to sample'),
          (r'\mathbb{E}', 'the average over all possible samples')),
        P('''The mean squared error is the average squared distance between the estimate and the truth, over all
           possible samples. It splits exactly into the squared bias plus the variance. An estimator with zero bias
           has an MSE equal to its variance. An estimator with a small bias can still have a lower MSE if its
           variance is much smaller.'''),
        H('Why the sample variance divides by n - 1'),
        P('''The natural way to estimate a population variance is to average the squared deviations from the sample
           mean, dividing by n. That estimate is biased low. The deviations are measured from the sample mean, which
           is pulled towards the sample, so the deviations are smaller than they would be from the true mean. The
           correction, due to Friedrich Bessel, divides by n - 1 instead. The simulation draws 100,000 samples of
           size 5 from a normal distribution with variance 4 and computes both estimates.'''),
        CODE('python', '''
            import numpy as np

            rng = np.random.default_rng(1)
            true_var = 4.0
            samples = rng.normal(10, 2, size=(100_000, 5))
            for name, ddof in [("divide by n", 0), ("divide by n-1", 1)]:
                v = samples.var(axis=1, ddof=ddof)
                bias = v.mean() - true_var
                var = v.var()
                mse = np.mean((v - true_var) ** 2)
                print(f"{name:<14} mean {v.mean():.3f}  bias {bias:+.3f}  variance {var:.3f}  MSE {mse:.3f}  "
                      f"bias^2+var {bias**2 + var:.3f}")
            ''', result='''
            divide by n    mean 3.192  bias -0.808  variance 5.121  MSE 5.774  bias^2+var 5.774
            divide by n-1  mean 3.990  bias -0.010  variance 8.002  MSE 8.002  bias^2+var 8.002
            ''', run=True),
        P('''Dividing by n gives estimates that average 3.19 instead of 4: a bias of -0.8, which is exactly the
           theoretical (n - 1)/n = 0.8 times the true variance. Dividing by n - 1 removes the bias. The last two
           columns confirm the decomposition: MSE equals bias squared plus variance in both rows. And the surprise is
           in the MSE column. The biased estimator has a lower mean squared error, 5.77 against 8.00, because it is
           less variable. Unbiasedness is a useful property, especially when many estimates are averaged, but it is
           not the same as accuracy.'''),
        F(r's^2 = \frac{1}{n-1}\sum_{i=1}^{n} (x_i - \bar{x})^2',
          ('s^2', 'the unbiased sample variance; NumPy computes it with ddof=1, pandas uses it by default'),
          (r'\bar{x}', 'the sample mean'),
          ('n - 1', 'the degrees of freedom: one is used up by estimating the mean')),
        TIP('''NumPy's var and std divide by n unless you pass ddof=1; pandas divides by n - 1 by default. The same data
               can therefore give two different standard deviations in the same notebook. Pass ddof explicitly.'''),
        H('Shrinkage: buying lower variance with a little bias'),
        P('''Suppose you estimate a mean from only 10 noisy observations, and you have reason to think the true value
           is near zero. Multiplying the sample mean by a factor c below 1 pulls every estimate towards zero. That
           introduces bias, but it also shrinks the variance by a factor of c squared. Whether it helps depends on how
           far the truth is from zero compared with the noise.'''),
        CODE('python', '''
            import numpy as np

            rng = np.random.default_rng(2)
            mu = 0.5                                   # the true mean, small relative to the noise
            x = rng.normal(mu, 2, size=(100_000, 10))
            for c in [1.0, 0.8, 0.5]:
                est = c * x.mean(axis=1)
                print(f"c={c}: bias {est.mean() - mu:+.3f}  variance {est.var():.3f}  MSE {np.mean((est - mu) ** 2):.3f}")
            ''', result='''
            c=1.0: bias +0.002  variance 0.402  MSE 0.402
            c=0.8: bias -0.098  variance 0.257  MSE 0.267
            c=0.5: bias -0.249  variance 0.101  MSE 0.163
            ''', run=True),
        P('''Halving every estimate cuts the MSE from 0.40 to 0.16. This works here because the true mean, 0.5, is small
           compared with the standard error of the mean, 2 / sqrt(10), about 0.63. If the true mean were 5, the same
           shrinkage would add a bias of 2.5 and make things far worse. Shrinkage is a bet that the truth is near the
           point you shrink towards, and it pays off when data are scarce and noisy.'''),
        P('''This is exactly what ridge regression and the L2 penalty in neural networks do. They shrink coefficients
           towards zero, accepting bias to reduce the variance that comes from fitting noise. Training Your First Model
           showed the effect on validation scores; here you can see why it works. Lesson 9 of this course returns to
           the same decomposition for a model's predictions.'''),
        H('Where estimators come from: maximum likelihood'),
        P('''Many estimators are found by one principle: choose the parameter value under which the observed data are
           most probable. This is maximum likelihood. For 7 successes in 10 independent trials with success
           probability p, the probability of the data is proportional to p to the power 7 times (1 - p) to the power
           3. Evaluating it over a grid shows where it peaks.'''),
        F(r'L(p) = p^{k}(1-p)^{n-k}, \qquad \hat{p}_{\mathrm{ML}} = \arg\max_p L(p) = \frac{k}{n}',
          ('L(p)', 'the likelihood: the probability of the observed data as a function of p'),
          ('k, n', 'the number of successes and the number of trials')),
        CODE('python', '''
            import numpy as np

            p = np.linspace(0.01, 0.99, 99)
            likelihood = p**7 * (1 - p) ** 3
            print(f"likelihood is highest at p = {p[likelihood.argmax()]:.2f}")
            ''', result='''
            likelihood is highest at p = 0.70
            ''', run=True),
        P('''The maximum is at 0.70, the sample proportion, which calculus confirms in general: the maximum likelihood
           estimate of a proportion is k / n. Logistic regression and most neural network losses are maximum
           likelihood in disguise: minimising log loss is the same as maximising the likelihood of the labels.
           Maximum likelihood estimates are not always unbiased; the divide-by-n variance above is the maximum
           likelihood estimate for a normal distribution. But they are consistent, meaning they converge to the truth
           as n grows, and for large samples their variance is as small as any reasonable estimator's.'''),
        H('Consistency in practice'),
        P('''Consistency is the minimum you should ask of an estimator: with enough data, it should land on the
           truth. Both variance estimators above are consistent, because the difference between dividing by n and by
           n - 1 vanishes as n grows. An inconsistent estimator stays wrong however much data you collect. A model
           evaluated on a test set drawn from a different population than the one it will serve is an example: more
           test data only makes the wrong number more precise. When someone reports a very precise estimate, ask
           first whether it is an estimate of the right quantity.'''),
        H('Bias in the estimator, bias in the sample'),
        P('''The bias in this lesson is a property of the rule applied to a random sample. A different and usually
           larger kind of bias comes from how the sample was collected. Average customer tenure computed from the
           customers you have today is biased upwards, because the customers who left early are missing: survivorship
           bias. Satisfaction measured from voluntary survey responses over-represents people with strong opinions.
           No choice of estimator corrects for a sample that systematically excludes part of the population. The fix
           is in the design of the data collection, or in an explicit model of who is missing and why.'''),
        H('Estimators in machine learning'),
        TABLE(['Quantity', 'Estimator', 'Typical bias'], [
            ['A model\'s error on future data', 'Error on a held-out test set', 'Unbiased if the test set is used once and is representative'],
            ['The same, after choosing among many models', 'The best validation score', 'Optimistic: the winner was partly chosen for its luck'],
            ['A linear model\'s coefficients', 'Least squares', 'Unbiased under the model\'s assumptions, but high variance with many correlated features'],
            ['The same, regularised', 'Ridge or lasso', 'Biased towards zero, lower variance, often lower prediction error'],
        ]),
        P('''The second row explains a habit from Training Your First Model: after selecting a model by its validation
           score, report its performance on a test set that played no part in the choice. The best of twenty
           validation scores is an estimator with a built-in upward bias, and the more candidates you compare, the
           larger it becomes.'''),
        H('Properties worth knowing'),
        TABLE(['Property', 'Meaning', 'Example'], [
            ['Unbiased', 'Correct on average over all samples', 'The sample mean; s squared with n - 1'],
            ['Consistent', 'Converges to the truth as n grows', 'Both variance estimators above'],
            ['Efficient', 'Lowest variance among unbiased estimators', 'The mean for normal data, compared with the median'],
            ['Robust', 'Not thrown off by a few extreme values', 'The median, compared with the mean'],
        ]),
        P('''No estimator wins on every property. The median is less efficient than the mean for normal data, as one of
           the exercises shows, but far more robust when a few values are wildly wrong, such as a waiting time
           entered in seconds instead of minutes. Choosing an estimator is choosing which risk you prefer to carry.'''),
        H('Common mistakes'),
        LIST(
            'Treating unbiased as a synonym for accurate; MSE is what measures typical error.',
            'Mixing NumPy\'s default ddof=0 with pandas\'s default ddof=1 without noticing.',
            'Shrinking towards a value with no reason to expect the truth to be near it.',
            'Assuming a maximum likelihood estimate is unbiased in small samples.',
            'Reporting the best of many validation scores as an estimate of future performance.',
        ),
        EX('ex1', 'A biased estimator and its correction',
           'Estimate the upper end of a uniform distribution.',
           '''Data come from a uniform distribution on [0, theta] with theta = 10. The largest observation is an
              obvious estimator of theta, but it can never exceed theta, so it is biased low. With
              rng = np.random.default_rng(6), draw 100,000 samples of size 5 (size=(100_000, 5)). For the estimators
              max and (n + 1) / n * max, print the mean, the bias and the MSE as in the expected output.''',
           solution='''
            import numpy as np

            rng = np.random.default_rng(6)
            theta, n = 10, 5
            x = rng.uniform(0, theta, size=(100_000, n))
            mx = x.max(axis=1)
            corrected = (n + 1) / n * mx
            for name, est in [("max", mx), ("(n+1)/n * max", corrected)]:
                print(f"{name:<14} mean {est.mean():.3f}  bias {est.mean() - theta:+.3f}  "
                      f"MSE {np.mean((est - theta) ** 2):.3f}")
            ''',
           expected='''
            max            mean 8.332  bias -1.668  MSE 4.787
            (n+1)/n * max  mean 9.998  bias -0.002  MSE 2.885
            ''',
           hint='x.max(axis=1) gives the largest value in each sample.',
           hints=['The bias is the mean of the estimates minus theta; the MSE is the mean of the squared errors.'],
           checks=['x.max(axis=1)', '(n + 1) / n * mx', 'np.mean((est - theta) ** 2)'],
           starter='''
            import numpy as np

            rng = np.random.default_rng(6)
            theta, n = 10, 5
            ''',
           explanation='''The maximum of five uniform draws averages n / (n + 1) of theta, here 8.33. Scaling by 6/5
              removes the bias, and in this case it also lowers the MSE, from 4.79 to 2.89, because the bias was
              the larger part of the error.'''),
        EX('ex2', 'Mean or median?',
           'Compare the variance of two unbiased estimators of the centre.',
           '''With rng = np.random.default_rng(7), draw 50,000 samples of size 11 from a normal distribution with mean
              50 and standard deviation 10. For the row means and the row medians, print the bias (mean of the
              estimates minus 50, three decimals with a sign) and the variance (two decimals), then the ratio of the
              median's variance to the mean's.''',
           solution='''
            import numpy as np

            rng = np.random.default_rng(7)
            x = rng.normal(50, 10, size=(50_000, 11))
            for name, est in [("mean", x.mean(axis=1)), ("median", np.median(x, axis=1))]:
                print(f"{name:<7} bias {est.mean() - 50:+.3f}  variance {est.var():.2f}")
            print(f"variance ratio median/mean: {np.median(x, axis=1).var() / x.mean(axis=1).var():.2f}")
            ''',
           expected='''
            mean    bias +0.015  variance 9.00
            median  bias -0.001  variance 13.49
            variance ratio median/mean: 1.50
            ''',
           hint='np.median(x, axis=1) takes the median of each row.',
           hints=['The variance of the mean should be close to 10 squared divided by 11, about 9.1.'],
           checks=['np.median(x, axis=1)', 'x.mean(axis=1)', '.var()'],
           starter='''
            import numpy as np

            rng = np.random.default_rng(7)
            ''',
           explanation='''Both are unbiased for normal data, but the median's variance is 1.5 times larger, so it needs
              about 50% more data for the same precision. In large samples the ratio approaches pi / 2, about 1.57.
              The median earns its place when the data contain outliers, not when they are clean and normal.'''),
        SUMMARY(
            'An estimator is judged by its bias, its variance and its mean squared error, and MSE = bias squared + variance.',
            'The sample variance divides by n - 1 to be unbiased, yet dividing by n can give a lower MSE.',
            'Shrinkage trades a little bias for a large cut in variance, which is the idea behind ridge regression.',
            'Maximum likelihood chooses the parameter that makes the observed data most probable; for a proportion it is k / n.',
            'No estimator is best on every property: efficiency and robustness often pull in opposite directions.',
        ),
    ])

L3 = lesson(
    'inf-l3', 'Confidence Intervals and the Bootstrap', 'inf-m1',
    objectives=[
        'Build a t-based confidence interval for a mean and explain what its confidence level does and does not mean',
        'Check an interval\'s real coverage by simulation, and see when the t interval falls short',
        'Construct bootstrap intervals for statistics with no simple formula, by hand and with scipy.stats.bootstrap',
        'Report an estimate with its uncertainty in language a decision maker can use',
    ],
    prerequisites=[
        'Lessons 1 and 2 of this module',
        'Statistics for ML: confidence intervals (an introduction)',
    ],
    references=[
        ('openintro-ims', 'Chapter 12, Confidence intervals with bootstrapping, and Chapter 19, Inference for a single mean'),
        ('scipy-bootstrap', 'scipy.stats.bootstrap'),
        ('scipy-stats', 'scipy.stats.t'),
        ('esl', 'Section 8.2, The bootstrap and maximum likelihood methods'),
    ],
    blocks=[
        P('''A point estimate alone hides how much it could be wrong. "Patients wait 26.7 minutes on average" sounds
           precise; "between 17.6 and 35.8 minutes, with 95% confidence" tells the clinic that its sample of 40
           cannot pin the answer down to better than about ten minutes either way. This lesson builds that kind of
           interval, checks whether the promised 95% is real, and introduces the bootstrap, a resampling method that
           gives intervals for almost any statistic without a formula.'''),
        H('The t interval for a mean'),
        P('''From lesson 1, the sample mean is approximately normal around the true mean with a spread of one standard
           error. So the true mean usually lies within about two standard errors of the sample mean. Because the
           standard error is itself estimated from the sample, the multiplier comes from Student's t distribution,
           which has heavier tails than the normal and approaches it as the sample grows.'''),
        F(r'\bar{x} \;\pm\; t_{0.975,\,n-1} \cdot \frac{s}{\sqrt{n}}',
          (r'\bar{x}', 'the sample mean'),
          (r't_{0.975,\,n-1}', 'the 97.5th percentile of the t distribution with n - 1 degrees of freedom: 2.023 for n = 40, 1.960 in the limit'),
          (r's / \sqrt{n}', 'the estimated standard error')),
        CODE('python', '''
            import numpy as np
            from scipy import stats

            rng = np.random.default_rng(4)
            wait = rng.exponential(20, 40).round(1)                 # 40 waiting times in minutes
            m, se = wait.mean(), wait.std(ddof=1) / np.sqrt(len(wait))
            lo, hi = stats.t.interval(0.95, df=len(wait) - 1, loc=m, scale=se)
            print(f"mean {m:.2f}, 95% CI [{lo:.2f}, {hi:.2f}], t critical {stats.t.ppf(0.975, 39):.3f}")
            ''', result='''
            mean 26.68, 95% CI [17.60, 35.75], t critical 2.023
            ''', run=True, chain=True),
        H('What 95% means'),
        P('''The 95% describes the method, not this particular interval. If the clinic repeated its survey many times
           and built an interval each time, about 95% of those intervals would contain the true mean. Any single
           interval either contains it or does not; the clinic cannot know which. Saying "there is a 95% probability
           that the true mean is between 17.6 and 35.8" is the common misreading. It is tempting and nearly harmless
           in casual speech, but it is wrong in the frequentist framework used here, and it leads to real errors when
           people start treating overlapping intervals as tests.'''),
        P('''Because the promise is about repeated use, it can be checked by simulation: draw many samples from a
           population whose mean you know, build an interval from each, and count how often the interval covers the
           truth.'''),
        CODE('python', '''
            import numpy as np
            from scipy import stats

            n, mu, reps = 15, 20.0, 10_000
            rng = np.random.default_rng(3)
            hits = 0
            for _ in range(reps):
                s = rng.exponential(mu, n)                               # skewed population
                lo, hi = stats.t.interval(0.95, df=n - 1, loc=s.mean(), scale=s.std(ddof=1) / np.sqrt(n))
                hits += lo <= mu <= hi
            print(f"t-interval coverage with n=15 from a skewed population: {hits / reps:.3f}")

            rng = np.random.default_rng(3)
            hits = 0
            for _ in range(reps):
                s = rng.normal(mu, 5, n)                                 # normal population
                lo, hi = stats.t.interval(0.95, df=n - 1, loc=s.mean(), scale=s.std(ddof=1) / np.sqrt(n))
                hits += lo <= mu <= hi
            print(f"t-interval coverage with n=15 from a normal population: {hits / reps:.3f}")
            ''', result='''
            t-interval coverage with n=15 from a skewed population: 0.915
            t-interval coverage with n=15 from a normal population: 0.952
            ''', run=True),
        P('''With normal data the t interval delivers what it promises: 95.2% coverage. With 15 observations from the
           skewed waiting-time distribution it covers the truth only 91.5% of the time, because the sampling
           distribution of the mean is still skewed at that size (lesson 1) while the interval is symmetric. The
           shortfall shrinks as n grows. This kind of simulation is the honest way to check any interval method
           before you rely on it for your data.'''),
        H('The bootstrap'),
        P('''What about a median, a ratio, a correlation or the difference between two models' accuracies? Many
           statistics have no simple standard-error formula. The bootstrap, introduced by Bradley Efron in 1979,
           replaces the formula with computation. The idea: the sample is the best picture you have of the
           population, so draw many new samples from the sample itself, with replacement, compute the statistic on
           each, and use the spread of those values as the sampling distribution.'''),
        LIST(
            'Draw n values from the sample with replacement: some values appear twice or more, others not at all.',
            'Compute the statistic on this resample.',
            'Repeat thousands of times.',
            'Take the 2.5th and 97.5th percentiles of the resampled statistics as a 95% interval (the percentile method).',
        ),
        CODE('python', '''
            boots = np.array([np.median(rng.choice(wait, len(wait))) for _ in range(5000)])
            print(f"median {np.median(wait):.2f}, "
                  f"manual bootstrap 95% CI [{np.percentile(boots, 2.5):.2f}, {np.percentile(boots, 97.5):.2f}]")

            res = stats.bootstrap((wait,), np.median, confidence_level=0.95, n_resamples=9999,
                                  method="percentile", rng=np.random.default_rng(0))
            print(f"scipy.stats.bootstrap 95% CI [{res.confidence_interval.low:.2f}, {res.confidence_interval.high:.2f}]")
            ''', result='''
            median 18.15, manual bootstrap 95% CI [11.65, 26.70]
            scipy.stats.bootstrap 95% CI [11.65, 26.60]
            ''', run=True, chain=True),
        P('''The median waiting time is 18.2 minutes, much lower than the mean of 26.7, because a few patients waited a
           very long time. Its 95% bootstrap interval runs from about 11.7 to 26.6. The manual loop and SciPy give
           nearly the same interval, 26.7 against 26.6 at the top, because the exact endpoints of a bootstrap depend
           on the random resamples; always fix the generator for reproducible results. scipy.stats.bootstrap defaults to the BCa method, a bias-corrected refinement that
           usually covers better than the plain percentile method for skewed statistics. The interval is not
           symmetric around the median, which is correct: the data allow more room above than below.'''),
        H('Intervals for a difference'),
        P('''Decisions are often about differences: is the new clinic schedule faster than the old one? The standard
           error of a difference between two independent means combines both standard errors, and the interval is
           built in the same way, with the t multiplier from Welch's degrees of freedom (lesson 5).'''),
        F(r'\mathrm{SE}(\bar{x}_1 - \bar{x}_2) = \sqrt{\frac{s_1^2}{n_1} + \frac{s_2^2}{n_2}}',
          (r's_1, s_2', 'the sample standard deviations of the two groups'),
          (r'n_1, n_2', 'the two sample sizes')),
        P('''A frequent mistake is to compare two separate intervals and conclude "no difference" because they overlap.
           Two 95% intervals can overlap even when the difference between the means is clearly significant, because
           the standard error of the difference is smaller than the sum of the two standard errors. Build the
           interval for the difference itself, or run the test from lesson 5.'''),
        H('Choosing the confidence level'),
        P('''95% is a convention, not a law. A 90% interval uses the multiplier 1.645 instead of 1.96 and is about 16%
           narrower; a 99% interval uses 2.576 and is about 31% wider. Higher confidence buys a lower chance of
           missing the truth at the price of a vaguer statement. Choose the level before looking at the results, and
           state it every time; an interval without its level cannot be interpreted.'''),
        H('How much data for a useful interval?'),
        P('''Turn the interval formula around to plan a study. To estimate a mean to within plus or minus E with about
           95% confidence, you need roughly n = (1.96 σ / E) squared observations, where σ is a guess of the standard
           deviation from a pilot study or past data. For waiting times with a standard deviation near 28 minutes,
           a margin of 5 minutes needs about (1.96 × 28 / 5)², roughly 120 patients. Doing this calculation before
           collecting data avoids the common outcome of a study that is too small to answer its own question.'''),
        H('When the bootstrap fails'),
        LIST(
            'Very small samples: with 8 observations, the resamples cannot show values the sample never contained.',
            'Statistics that depend on extremes, such as the maximum: a resample can never exceed the sample maximum.',
            'Dependent data: resampling individual days of a time series destroys the dependence; block bootstraps resample runs of consecutive values instead.',
            'Clustered data: resample whole clusters (villages, patients), not individual rows.',
        ),
        H('Intervals for model metrics'),
        P('''The bootstrap is the standard way to put an interval around a model's test metric. Resample the test set
           with replacement, recompute the metric (accuracy, F1, ROC AUC, mean absolute error) on each resample, and
           take percentiles. It needs no formula and works for metrics that have none. To compare two models, resample
           the test cases once per round and compute both models' metrics on the same resample, then take the
           percentiles of the difference: this paired bootstrap accounts for the fact that both models face the same
           hard and easy cases. If the 95% interval for the difference in ROC AUC runs from -0.004 to 0.021, the data
           do not show that the new model is better, whatever its point estimate says. Remember the limits from the
           previous section: if test cases come in groups, such as several transactions per customer, resample
           customers, not transactions.'''),
        H('Reporting uncertainty'),
        P('''An interval is only useful if the people reading it understand it. Good practice is to give the estimate,
           the interval, the confidence level and the method, then translate it into a decision: "The median wait is
           18 minutes (95% bootstrap interval 12 to 27 minutes, from 40 patients). A target of 15 minutes is within
           the interval, so this sample cannot tell whether it is met; four times as many patients would roughly halve
           the interval's width." Note the last clause: the square root law from lesson 1 tells you how much data a
           useful answer costs.'''),
        P('''You may also meet Bayesian credible intervals. They come from a different framework, in which the unknown
           mean is given a probability distribution, and for them the statement "a 95% probability that the mean lies
           in this range" is correct, given the prior assumptions. With plenty of data and weak priors, the two kinds
           of interval are often numerically close; their interpretations still differ, so say which one you
           computed.'''),
        TABLE(['Situation', 'Interval to use'], [
            ['Mean, roughly normal data or large n', 't interval'],
            ['Mean, small n and skewed data', 'Bootstrap (BCa), or transform the data first'],
            ['Proportion, n p and n (1 - p) above about 10', 'Normal approximation, p plus or minus 1.96 SE'],
            ['Proportion, rare events or small n', 'Wilson or exact intervals (statsmodels proportion_confint)'],
            ['Median, ratio, model metric', 'Bootstrap'],
        ]),
        H('Common mistakes'),
        LIST(
            'Saying the true value has a 95% probability of lying in a computed interval.',
            'Using the normal multiplier 1.96 instead of the t multiplier for small samples.',
            'Trusting a t interval for small, skewed samples without checking coverage.',
            'Bootstrapping rows of time series or clustered data as if they were independent.',
            'Reporting a bootstrap interval without fixing the random generator, so it cannot be reproduced.',
            'Concluding that two groups do not differ because their separate intervals overlap.',
            'Quoting an interval without saying which method produced it.',
            'Planning a study without first estimating how many observations a useful interval needs.',
        ),
        EX('ex1', 'A t interval by hand',
           'Compute a 95% t interval from the formula and check it against SciPy.',
           '''times holds ten delivery times in minutes. Compute the mean, the standard error (with ddof=1) and the
              t critical value stats.t.ppf(0.975, df=n - 1). Print them, then the interval mean plus or minus
              t critical times SE "by hand", then the interval from stats.t.interval, in the format shown.''',
           solution='''
            import numpy as np
            from scipy import stats

            times = np.array([12.1, 15.4, 9.8, 22.0, 17.5, 13.3, 19.9, 11.2, 14.8, 16.0])
            n = len(times)
            m = times.mean()
            se = times.std(ddof=1) / np.sqrt(n)
            tcrit = stats.t.ppf(0.975, df=n - 1)
            print(f"mean {m:.2f}, SE {se:.3f}, t critical {tcrit:.3f}")
            print(f"by hand: [{m - tcrit * se:.2f}, {m + tcrit * se:.2f}]")
            lo, hi = stats.t.interval(0.95, df=n - 1, loc=m, scale=se)
            print(f"scipy:   [{lo:.2f}, {hi:.2f}]")
            ''',
           expected='''
            mean 15.20, SE 1.215, t critical 2.262
            by hand: [12.45, 17.95]
            scipy:   [12.45, 17.95]
            ''',
           hint='With ten values there are nine degrees of freedom.',
           hints=['stats.t.interval takes the confidence level, df, loc (the mean) and scale (the standard error).'],
           checks=['times.std(ddof=1)', 'stats.t.ppf(0.975', 'stats.t.interval(0.95'],
           starter='''
            import numpy as np
            from scipy import stats

            times = np.array([12.1, 15.4, 9.8, 22.0, 17.5, 13.3, 19.9, 11.2, 14.8, 16.0])
            ''',
           explanation='''With nine degrees of freedom the multiplier is 2.262 rather than 1.96, which widens the
              interval by about 15% to account for estimating the standard deviation from only ten values.'''),
        EX('ex2', 'A bootstrap interval for the mean',
           'Resample by hand.',
           '''Using the same ten times, with rng = np.random.default_rng(8), build 10,000 bootstrap means: each is the
              mean of rng.choice(times, size=len(times), replace=True). Print the 2.5th and 97.5th percentiles as a
              95% interval, in the format shown.''',
           solution='''
            import numpy as np

            times = np.array([12.1, 15.4, 9.8, 22.0, 17.5, 13.3, 19.9, 11.2, 14.8, 16.0])
            rng = np.random.default_rng(8)
            boot = np.array([rng.choice(times, size=len(times), replace=True).mean() for _ in range(10_000)])
            print(f"bootstrap 95% interval for the mean: [{np.percentile(boot, 2.5):.2f}, {np.percentile(boot, 97.5):.2f}]")
            ''',
           expected='''
            bootstrap 95% interval for the mean: [13.04, 17.50]
            ''',
           hint='A list comprehension can build the 10,000 resampled means.',
           hints=['np.percentile(boot, [2.5, 97.5]) returns both ends; two separate calls work too.'],
           checks=['replace=True', 'np.percentile(boot, 2.5)', 'np.random.default_rng(8)'],
           starter='''
            import numpy as np

            times = np.array([12.1, 15.4, 9.8, 22.0, 17.5, 13.3, 19.9, 11.2, 14.8, 16.0])
            rng = np.random.default_rng(8)
            ''',
           explanation='''The bootstrap interval, 13.0 to 17.5, is narrower than the t interval of 12.5 to 18.0. With
              only ten values the percentile bootstrap tends to be too narrow, because resamples cannot vary more than
              the sample itself does. For small samples, prefer the t interval or BCa.'''),
        SUMMARY(
            'A 95% confidence interval comes from a method that covers the true value in 95% of repeated samples.',
            'The t interval, mean plus or minus t times SE, is reliable for roughly normal data or large samples.',
            'Simulation checks real coverage; small skewed samples can fall well short of the promised level.',
            'The bootstrap resamples the data to give intervals for statistics without formulas, such as the median.',
            'Bootstrap with care for small samples, extremes, time series and clusters, and always fix the random seed.',
        ),
    ])

LESSONS = [L1, L2, L3]

QUIZ = quiz('inf-m1-quiz', 'Module 1 quiz: Sampling and estimation', 'inf-m1', difficulty='Intermediate', minutes=12, questions=[
    Q('mcq', 'What does the standard error of a sample mean measure?',
      ['The spread of individual values in the population', 'How much the sample mean would vary from one sample to another',
       'The bias of the sample mean', 'The largest possible error of the mean'], 1,
      '''The standard error is the standard deviation of the sampling distribution of the statistic.''',
      ('openintro-ims', 'Standard error')),
    Q('math', 'A sample of 100 has standard deviation 30. What is the standard error of its mean?',
      ['3', '0.3', '30', '300'], 0,
      '''SE = s / sqrt(n) = 30 / 10 = 3.''',
      ('isl', 'Section 3.1.2, Standard errors')),
    Q('mcq', 'To halve the standard error of a mean, how must the sample size change?',
      ['Double it', 'Multiply it by four', 'Multiply it by eight', 'Halve it'], 1,
      '''SE is proportional to 1 / sqrt(n), so halving it needs four times the data.''',
      ('openintro-ims', 'Standard error and sample size')),
    Q('true-false', 'True or false: the central limit theorem says that a large sample\'s values will be normally distributed.',
      ['True', 'False'], 1,
      '''It describes the distribution of the sample mean over repeated samples, not of the individual values, which
       keep the shape of the population.''',
      ('openintro-ims', 'Chapter 13, The central limit theorem')),
    Q('scenario', '''A survey interviews 20 households in each of 20 villages and computes a standard error as s / sqrt(400).
       What is the main concern?''',
      ['The sample is too large', 'Households in the same village are alike, so the observations are not independent and the standard error is too small',
       'The median should be used instead', 'Nothing; 400 is enough for the central limit theorem'],
      1, '''Clustered sampling reduces the effective sample size. The simple formula understates the uncertainty.''',
      ('openintro-ims', 'Sampling designs and independence')),
    Q('code-output', 'What does this print?',
      ['1.6 2.0', '2.0 1.6', '2.0 2.0', '1.6 1.6'], 0,
      '''The mean is 4 and the squared deviations sum to 4 + 0 + 0 + 0 + 4 = 8. NumPy's var divides by n by default
       (ddof=0): 8 / 5 = 1.6. With ddof=1 it divides by n - 1: 8 / 4 = 2.0.''',
      ('numpy-random', 'NumPy statistics and ddof'),
      code='''
        import numpy as np
        x = np.array([2, 4, 4, 4, 6], dtype=float)
        print(round(x.var(), 1), round(x.var(ddof=1), 1))
        '''),
    Q('mcq', 'An estimator has bias 0.3 and variance 0.16. What is its mean squared error?',
      ['0.25', '0.46', '0.19', '0.09'], 0,
      '''MSE = bias squared + variance = 0.09 + 0.16 = 0.25.''',
      ('esl', 'Section 7.3, The bias-variance decomposition')),
    Q('scenario', 'A colleague says: "Our 95% confidence interval is [12, 18], so there is a 95% chance the true mean is in it." What is the best correction?',
      ['That is exactly right', 'The 95% describes how often the method\'s intervals cover the truth over repeated samples; this interval either contains it or not',
       'The interval should be 90%', 'Confidence intervals only apply to proportions'],
      1, '''Confidence is a property of the procedure. The common phrasing is a misreading in the frequentist framework.''',
      ('openintro-ims', 'Interpreting confidence intervals')),
    Q('multiple-answer', '''In which situations is a plain bootstrap of individual rows likely to give misleading intervals?
       (1) Daily sales from a time series. (2) Patients measured several times each. (3) The maximum of a sample.
       (4) The median of 500 independent observations.''',
      ['1, 2 and 3', '4 only', '1 and 4', 'All four'], 0,
      '''Dependence (1, 2) and statistics driven by extremes (3) break the plain bootstrap. The median of 500
       independent values is a good use of it.''',
      ('scipy-bootstrap', 'scipy.stats.bootstrap')),
    Q('mcq', 'For 7 successes in 10 independent trials, what is the maximum likelihood estimate of the success probability?',
      ['0.5', '0.7', '0.3', '0.07'], 1,
      '''The likelihood p^7 (1 - p)^3 is largest at p = k / n = 0.7.''',
      ('esl', 'Section 8.2.2, Maximum likelihood inference')),
])
