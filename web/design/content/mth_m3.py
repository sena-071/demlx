"""Mathematics for Machine Learning, module 3: probability, Bayes' theorem and likelihood."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('mth-m3', 'Probability for Machine Learning')

L7 = lesson(
    'mth-l7', 'Random Variables, Expectation and Variance', 'mth-m3',
    objectives=[
        'Describe a random variable by its possible values and their probabilities',
        'Compute the expected value and the variance of a discrete random variable',
        'Apply the rules for expectations and variances of sums and of linear transformations',
        'Use expected values to compare decisions and explain a training loss as an estimate of an expected loss',
    ],
    prerequisites=[
        'Module 1 of this course: sums and NumPy',
        'Statistics for ML: what probability is (helpful, not required)',
    ],
    references=[
        ('mml-book', 'Section 6.4, Summary statistics and independence'),
        ('openintro-ims', 'Probability: random variables and expectation'),
        ('numpy-random', 'Random sampling with numpy.random.Generator'),
    ],
    blocks=[
        P('''A model never knows the future; it reasons about what is likely. Probability is the language for that
           reasoning, and this module covers the parts of it that machine learning uses every day. This first lesson
           introduces random variables, which turn uncertain outcomes into numbers, and the two numbers that
           summarise them: the expected value, a long-run average, and the variance, a measure of spread. You will
           compute both exactly and by simulation, learn the rules that make them easy to combine, and see why a
           training loss is really an estimate of an expected value.'''),
        H('Random variables'),
        P('''A random variable is a number whose value depends on chance: the face of a die, the number of customers
           who arrive at a pharmacy in an hour, tomorrow's maximum temperature in Atar. A discrete random variable
           takes separate values, usually counts, and is described by a probability mass function that gives the
           probability of each value. A continuous random variable can take any value in a range, such as a weight or
           a duration, and is described by a density, covered in lesson 9. The probabilities of all possible values
           always add up to 1.'''),
        H('Expected value: the long-run average'),
        P('''If you rolled a fair die thousands of times and averaged the results, the average would settle near 3.5.
           That long-run average is the expected value. It is computed by weighting each possible value by its
           probability and adding, exactly like a weighted mean. Note that 3.5 is not a value the die can show: the
           expected value describes the average, not a typical single outcome.'''),
        F(r'\mathbb{E}[X] = \sum_{x} x\, P(X = x)',
          (r'\mathbb{E}[X]', 'the expected value (mean) of the random variable X'),
          ('P(X = x)', 'the probability that X takes the value x'),
          (r'\sum_{x}', 'a sum over every possible value')),
        P('''The variance measures how far values typically fall from the expected value: it is the expected squared
           distance from the mean. Its square root, the standard deviation, is in the same units as X.'''),
        F(r'\mathrm{Var}(X) = \mathbb{E}\big[(X - \mu)^2\big] = \sum_{x} (x - \mu)^2\, P(X = x)',
          (r'\mu', 'the expected value of X'),
          (r'\mathrm{Var}(X)', 'the variance of X')),
        CODE('python', '''
            import numpy as np

            faces = np.arange(1, 7)
            p = np.full(6, 1 / 6)
            mu = np.sum(faces * p)
            var = np.sum((faces - mu) ** 2 * p)
            print(f"exact: mean {mu:.3f}, variance {var:.3f}, sd {np.sqrt(var):.3f}")

            rng = np.random.default_rng(0)
            rolls = rng.integers(1, 7, 100_000)
            print(f"simulated: mean {rolls.mean():.3f}, variance {rolls.var():.3f}")
            ''', result='''
            exact: mean 3.500, variance 2.917, sd 1.708
            simulated: mean 3.498, variance 2.910
            ''', run=True, chain=True),
        P('''One hundred thousand simulated rolls agree with the exact values to two decimals. This is the law of large
           numbers: the average of many independent draws converges to the expected value. It is why simulation is
           such a useful check on probability calculations, and why averages computed on large samples can be
           trusted.'''),
        H('Rules that make expectations easy'),
        TABLE(['Rule', 'In words'], [
            ['E[aX + b] = a E[X] + b', 'shifting and scaling a variable shifts and scales its mean'],
            ['Var(aX + b) = a² Var(X)', 'shifting does not change spread; scaling multiplies the variance by the square of the factor'],
            ['E[X + Y] = E[X] + E[Y]', 'means add, always, even for dependent variables'],
            ['Var(X + Y) = Var(X) + Var(Y)', 'variances add when X and Y are independent'],
        ]),
        CODE('python', '''
            two_dice = rng.integers(1, 7, 100_000) + rng.integers(1, 7, 100_000)
            print(f"sum of two dice: mean {two_dice.mean():.3f} (rule 7.000), "
                  f"variance {two_dice.var():.3f} (rule {2 * var:.3f})")
            ''', result='''
            sum of two dice: mean 7.002 (rule 7.000), variance 5.836 (rule 5.833)
            ''', run=True, chain=True),
        P('''The mean of the sum is 3.5 + 3.5 = 7 and, because the two dice are independent, its variance is
           2.917 + 2.917 = 5.833. The standard deviations do not add: the sum has standard deviation 2.42, not
           2 × 1.71 = 3.42, because high and low rolls partly cancel. This fact explains why averaging reduces noise:
           the standard deviation of the mean of n independent values is the single-value standard deviation divided
           by the square root of n, the standard error you meet in Statistical Inference.'''),
        H('When variables are not independent'),
        P('''The rule that variances add needs independence. In general, the variance of a sum has an extra term, twice
           the covariance of the two variables, which measures how they move together. When two quantities tend to be
           high together, such as the sales of two shops on the same street on a market day, the covariance is
           positive and the total varies more than the parts suggest. When one tends to be high while the other is
           low, the covariance is negative and the total is steadier. Diversification in finance, and averaging the
           predictions of different models in an ensemble, both rely on combining quantities whose errors are not
           perfectly correlated.'''),
        F(r'\mathrm{Var}(X + Y) = \mathrm{Var}(X) + \mathrm{Var}(Y) + 2\,\mathrm{Cov}(X, Y)',
          (r'\mathrm{Cov}(X, Y)', 'the covariance: the expected product of the deviations of X and Y from their means')),
        H('Expected values guide decisions'),
        P('''A trader in Nouakchott sends a parcel worth 2,000 ouguiya. The courier loses about 3% of parcels and offers
           insurance for 80 ouguiya. Without insurance, the expected loss is 2,000 × 0.03 = 60 ouguiya, less than the
           premium, so on average insurance costs more than it saves. That is how insurers stay in business. Yet a
           trader who cannot afford to lose 2,000 might still buy it, because the expected value ignores the spread of
           outcomes. Good decisions use the expected value and also ask how bad the bad cases are. (The figures are
           invented for the example.)'''),
        H('Expected loss in machine learning'),
        P('''What a model should do well is predict new data, which it has never seen. Its quality on new data is an
           expected value: the expected loss over the distribution of future examples, often called the risk. That
           expectation cannot be computed, because the distribution is unknown, so training minimises an average loss
           over the training examples instead, an estimate of the expected loss. A test set gives a second, unbiased
           estimate. Overfitting is the gap between them: the training average stops being a good estimate of the
           expectation once the model has tuned itself to the particular training examples.'''),
        F(r'R(f) = \mathbb{E}\big[\mathcal{L}(y, f(x))\big] \approx \frac{1}{n}\sum_{i=1}^{n} \mathcal{L}(y_i, f(x_i))',
          ('R(f)', 'the risk: the expected loss of model f on new data'),
          (r'\mathcal{L}(y, f(x))', 'the loss for one example, for instance the squared error'),
          (r'\frac{1}{n}\sum', 'the average over n examples, which estimates the expectation')),
        H('Common mistakes'),
        LIST(
            'Treating the expected value as the most likely outcome; a die never shows 3.5.',
            'Adding standard deviations instead of variances when combining independent variables.',
            'Adding variances of variables that are not independent.',
            'Deciding on expected value alone when the worst outcomes are unaffordable.',
            'Forgetting that np.var divides by n by default; for a known distribution that is correct, for a sample estimate use ddof=1.',
        ),
        EX('ex1', 'Expectation of a discrete distribution',
           'Compute the mean, variance and standard deviation from a probability table.',
           '''The number of customers arriving at a pharmacy in a ten-minute window takes the values 0 to 4 with
              probabilities 0.1, 0.2, 0.4, 0.2 and 0.1. Compute the expected value, the variance and the standard
              deviation and print them in the format shown.''',
           solution='''
            import numpy as np

            values = np.array([0, 1, 2, 3, 4])
            probs = np.array([0.1, 0.2, 0.4, 0.2, 0.1])
            E = np.sum(values * probs)
            V = np.sum((values - E) ** 2 * probs)
            print(f"E {E:.2f}, Var {V:.2f}, sd {np.sqrt(V):.3f}")
            ''',
           expected='''
            E 2.00, Var 1.20, sd 1.095
            ''',
           hint='Multiply each value by its probability and add.',
           hints=['The variance uses the squared distance of each value from E, weighted by its probability.'],
           checks=['np.sum(values * probs)', '(values - E) ** 2 * probs'],
           starter='''
            import numpy as np

            values = np.array([0, 1, 2, 3, 4])
            probs = np.array([0.1, 0.2, 0.4, 0.2, 0.1])
            ''',
           explanation='''The distribution is symmetric around 2, so the mean is 2. The squared distances 4, 1, 0, 1, 4
              weighted by the probabilities give 0.4 + 0.2 + 0 + 0.2 + 0.4 = 1.2.'''),
        EX('ex2', 'Scaling a random variable',
           'Check the linear-transformation rules by simulation.',
           '''With rng = np.random.default_rng(7), draw 100,000 daily temperatures in Celsius from a normal distribution
              with mean 30 and standard deviation 5, and convert them to Fahrenheit with F = 1.8 C + 32. Print the
              simulated mean and standard deviation of F, then the values the rules predict, in the format shown.''',
           solution='''
            import numpy as np

            rng = np.random.default_rng(7)
            c = rng.normal(30, 5, 100_000)
            f = 1.8 * c + 32
            print(f"simulated: mean {f.mean():.2f}, sd {f.std():.2f}")
            print(f"rule: mean {1.8 * 30 + 32:.2f}, sd {1.8 * 5:.2f}")
            ''',
           expected='''
            simulated: mean 85.99, sd 8.98
            rule: mean 86.00, sd 9.00
            ''',
           hint='E[aX + b] = a E[X] + b, and the standard deviation scales by the absolute value of a.',
           hints=['The shift of 32 changes the mean but not the spread.'],
           checks=['rng.normal(30, 5, 100_000)', '1.8 * c + 32'],
           starter='''
            import numpy as np

            rng = np.random.default_rng(7)
            ''',
           explanation='''The simulation agrees with the rules to within sampling noise. Scaling by 1.8 multiplies the
              standard deviation by 1.8 and the variance by 1.8 squared; adding 32 moves the whole distribution without
              changing its shape.'''),
        SUMMARY(
            'A random variable is a number determined by chance, described by the probabilities of its values.',
            'The expected value is the probability-weighted average; the variance is the expected squared distance from it.',
            'Means always add; variances add for independent variables; scaling by a multiplies the variance by a squared.',
            'Simulation checks probability calculations, thanks to the law of large numbers.',
            'A training loss is an average that estimates the expected loss on new data.',
        ),
    ])

L8 = lesson(
    'mth-l8', 'Bayes\' Theorem', 'mth-m3',
    objectives=[
        'Derive Bayes\' theorem from the definition of conditional probability',
        'Compute the probability of a condition given a positive test, using probabilities and natural frequencies',
        'Explain the base-rate fallacy and how prevalence drives the precision of a classifier',
        'Update a belief about a proportion with a Beta prior and observed successes and failures',
    ],
    prerequisites=[
        'Lesson 7 of this course: probability and expectation',
        'Statistics for ML: conditional probability (helpful, not required)',
    ],
    references=[
        ('mml-book', 'Section 6.3, Sum rule, product rule and Bayes\' theorem'),
        ('openintro-ims', 'Probability: conditional probability and Bayes\' theorem'),
        ('sklearn-nb', '1.9 Naive Bayes'),
        ('scipy-stats', 'scipy.stats.beta'),
    ],
    blocks=[
        P('''A screening test for a disease is 95% sensitive and 90% specific. A patient tests positive. What is the
           probability that they have the disease? Most people, including many doctors in published studies, answer
           around 90%. For a disease that affects 1% of the population, the true answer is under 9%. Bayes' theorem
           explains the gap, and the same arithmetic explains why a fraud model with excellent accuracy can still
           produce mostly false alarms. This lesson derives the theorem, makes it intuitive with natural frequencies
           and shows how it turns evidence into updated beliefs.'''),
        H('Conditional probability'),
        P('''The probability of A given B, written P(A | B), is the probability of A when we already know that B has
           happened. Knowing B shrinks the world to the cases where B is true; among those, we ask how often A is true
           as well.'''),
        F(r'P(A \mid B) = \frac{P(A \cap B)}{P(B)}',
          (r'P(A \mid B)', 'the probability of A given B'),
          (r'P(A \cap B)', 'the probability that A and B both happen'),
          ('P(B)', 'the probability of B, which must be greater than zero')),
        P('''Conditional probability is not symmetric. The probability that a person who has the disease tests positive,
           P(positive | disease), is the test's sensitivity, 95%. The probability that a person who tests positive has
           the disease, P(disease | positive), is what the patient wants to know, and it can be very different.
           Confusing the two is so common that it has a name: the prosecutor's fallacy, after its appearances in
           court.'''),
        H('Bayes\' theorem'),
        P('''Writing P(A and B) in two ways, as P(A | B) P(B) and as P(B | A) P(A), and setting them equal gives Bayes'
           theorem. It converts the probability we know, of the evidence given the condition, into the one we want, of
           the condition given the evidence.'''),
        F(r'P(D \mid +) = \frac{P(+ \mid D)\, P(D)}{P(+ \mid D)\, P(D) + P(+ \mid \neg D)\, P(\neg D)}',
          ('P(D)', 'the prior: the prevalence of the disease before testing'),
          (r'P(+ \mid D)', 'the sensitivity: the chance a sick person tests positive'),
          (r'P(+ \mid \neg D)', 'the false positive rate: 1 minus the specificity'),
          (r'P(D \mid +)', 'the posterior: the chance of disease after a positive test')),
        CODE('python', '''
            import numpy as np

            prevalence, sensitivity, specificity = 0.01, 0.95, 0.90
            p_positive = sensitivity * prevalence + (1 - specificity) * (1 - prevalence)
            posterior = sensitivity * prevalence / p_positive
            print(f"P(positive) {p_positive:.4f}, P(disease | positive) {posterior:.4f}")

            # the same with natural frequencies: imagine 10,000 people
            n = 10_000
            sick = n * prevalence
            true_pos = sick * sensitivity
            false_pos = (n - sick) * (1 - specificity)
            print(f"{sick:.0f} sick, {true_pos:.0f} true positives, {false_pos:.0f} false positives, "
                  f"share sick among positives {true_pos / (true_pos + false_pos):.4f}")
            ''', result='''
            P(positive) 0.1085, P(disease | positive) 0.0876
            100 sick, 95 true positives, 990 false positives, share sick among positives 0.0876
            ''', run=True, chain=True),
        P('''Natural frequencies make the answer obvious. Of 10,000 people, 100 are sick and 95 of them test positive.
           Of the 9,900 healthy people, 10% also test positive: 990. So 1,085 people test positive, and only 95 of
           them are sick, 8.8%. The healthy majority is so large that even a small false positive rate produces many
           more false alarms than there are true cases.'''),
        CODE('python', '''
            rng = np.random.default_rng(1)
            N = 1_000_000
            has_disease = rng.random(N) < prevalence
            positive = np.where(has_disease, rng.random(N) < sensitivity, rng.random(N) < 1 - specificity)
            print(f"simulated P(disease | positive) {has_disease[positive].mean():.4f}")
            ''', result='''
            simulated P(disease | positive) 0.0880
            ''', run=True, chain=True),
        H('Prevalence decides'),
        CODE('python', '''
            import matplotlib.pyplot as plt

            def posterior_after_positive(prior, sens=0.95, spec=0.90):
                return sens * prior / (sens * prior + (1 - spec) * (1 - prior))

            for prior in [0.001, 0.01, 0.1, 0.3]:
                print(f"prevalence {prior:<5}: P(disease | positive) {posterior_after_positive(prior):.4f}")
            second = posterior_after_positive(posterior_after_positive(0.01))
            print(f"after two independent positive tests at 1% prevalence: {second:.4f}")

            priors = np.linspace(0.001, 0.5, 300)
            fig, ax = plt.subplots()
            ax.plot(priors, posterior_after_positive(priors))
            ax.set_xlabel("prevalence before testing")
            ax.set_ylabel("P(disease | positive test)")
            ax.set_ylim(0, 1)
            ''', result='''
            prevalence 0.001: P(disease | positive) 0.0094
            prevalence 0.01 : P(disease | positive) 0.0876
            prevalence 0.1  : P(disease | positive) 0.5135
            prevalence 0.3  : P(disease | positive) 0.8028
            after two independent positive tests at 1% prevalence: 0.4769
            ''', run=True, chain=True, figure='mth-bayes-prevalence'),
        FIG('mth-bayes-prevalence', 'A curve rising steeply from near zero at low prevalence, passing about 0.5 at a prevalence of 0.1, and flattening towards 0.9 at a prevalence of 0.5.',
            '''The same test, 95% sensitive and 90% specific, means very different things in different populations.
               At 1% prevalence a positive result implies under 9% chance of disease; at 10% prevalence, about 51%.'''),
        P('''The same test means very different things in different populations. Used for screening, where the
           condition is rare, a positive result is weak evidence; used on patients who already have symptoms, where
           prevalence might be 30%, the same result is strong evidence. A second independent positive test applies
           Bayes' theorem again with the first posterior as the new prior, and lifts the probability to 48%. This is
           Bayesian updating: today's posterior is tomorrow's prior.'''),
        WARN('''Ignoring the prior is called the base-rate fallacy. It is the reason a classifier's precision cannot be
                judged without the prevalence in the population where it will be used: a fraud model tested on a
                balanced sample will show far higher precision than it achieves on real transactions, where fraud is
                rare. Models That Survive Contact covers this for imbalanced data.'''),
        H('Where the numbers come from'),
        P('''Every input to Bayes' theorem has to come from somewhere, and each source has its own uncertainty. The
           prior usually comes from records: a disease registry, last year's fraud rate, the share of emails that were
           spam last month. Sensitivity and specificity come from validation studies in which the true condition was
           known. If the validation population differs from the one where the test is used, for instance a fraud model
           validated on one country's transactions and deployed in another, the numbers may not transfer. A careful
           analysis reports the posterior for a range of plausible inputs rather than a single figure.'''),
        H('Bayes in machine learning'),
        P('''Naive Bayes classifiers apply the theorem directly. To classify an email, they combine the prior
           probability of spam with the probability of each word given spam or not spam, assuming, naively, that words
           are independent given the class. Even with that unrealistic assumption they are fast and often surprisingly
           good for text. Suppose 40% of emails are spam, and the word "prize" appears in 25% of spam but in 2% of
           legitimate email.'''),
        CODE('python', '''
            p_spam, p_word_spam, p_word_ham = 0.4, 0.25, 0.02
            p = p_word_spam * p_spam / (p_word_spam * p_spam + p_word_ham * (1 - p_spam))
            print(f"P(spam | 'prize') {p:.4f}")
            ''', result='''
            P(spam | 'prize') 0.8929
            ''', run=True, chain=True),
        H('Updating a belief about a proportion'),
        P('''Bayes' theorem also updates beliefs about unknown quantities. A cooperative tests a new seed variety on 10
           plots and 7 give a better harvest than the old variety. What is the success rate? A Beta distribution is a
           convenient way to express a belief about a proportion; Beta(2, 2) is a gentle prior centred on 0.5. After
           seeing s successes and f failures, the posterior is simply Beta(2 + s, 2 + f).'''),
        CODE('python', '''
            from scipy import stats

            for s, f in [(7, 3), (70, 30)]:
                post = stats.beta(2 + s, 2 + f)
                print(f"{s} of {s + f}: posterior mean {post.mean():.3f}, "
                      f"95% interval [{post.ppf(0.025):.3f}, {post.ppf(0.975):.3f}]")
            ''', result='''
            7 of 10: posterior mean 0.643, 95% interval [0.386, 0.861]
            70 of 100: posterior mean 0.692, 95% interval [0.601, 0.777]
            ''', run=True, chain=True),
        P('''With 10 plots, the posterior mean, 0.64, is pulled a little towards the prior's 0.5, and the interval is
           wide: the data are compatible with a success rate anywhere from about 0.39 to 0.86. With 100 plots and the
           same 70% success, the prior matters less, the mean moves to 0.69 and the interval narrows to 0.60 to 0.78.
           More evidence overwhelms the prior, which is reassuring: reasonable people who start with different priors
           end up agreeing once enough data arrive.'''),
        H('Common mistakes'),
        LIST(
            'Confusing P(evidence | condition) with P(condition | evidence).',
            'Ignoring the base rate when interpreting a positive test or a model alert.',
            'Judging a classifier\'s precision on a balanced test set when real data are imbalanced.',
            'Applying a second "independent" test that in fact shares the first test\'s errors.',
            'Choosing a prior after seeing the data to obtain a preferred answer.',
        ),
        EX('ex1', 'The probability behind an alert',
           'Write Bayes\' theorem as a function.',
           '''Write posterior(prior, sens, spec) returning the probability of the condition after a positive result.
              A fraud model has sensitivity 0.9 and specificity 0.98. Print, with four decimals and separated by a
              space, the probability of fraud after an alert when the fraud rate is 0.002, and when it is 0.05.''',
           solution='''
            def posterior(prior, sens, spec):
                return sens * prior / (sens * prior + (1 - spec) * (1 - prior))

            print(f"{posterior(0.002, 0.9, 0.98):.4f} {posterior(0.05, 0.9, 0.98):.4f}")
            ''',
           expected='''
            0.0827 0.7031
            ''',
           hint='The denominator is the total probability of an alert: true alerts plus false alerts.',
           hints=['The false alert rate is 1 - specificity = 0.02.'],
           checks=['(1 - spec) * (1 - prior)'],
           starter='''
            def posterior(prior, sens, spec):
                ...
            ''',
           explanation='''At a fraud rate of 0.2%, fewer than one alert in twelve is fraud, despite 98% specificity.
              At 5%, seven alerts in ten are. The model is the same; the population is not.'''),
        EX('ex2', 'Natural frequencies',
           'Count true and false alerts in a large population.',
           '''For 100,000 transactions with a fraud rate of 0.002, sensitivity 0.9 and specificity 0.98, compute the
              number of frauds, the number caught, the number of false alarms and the precision (caught divided by all
              alerts). Print them in the format shown.''',
           solution='''
            n = 100_000
            fraud = n * 0.002
            caught = fraud * 0.9
            false_alarms = (n - fraud) * (1 - 0.98)
            print(f"fraud {fraud:.0f}, caught {caught:.0f}, false alarms {false_alarms:.0f}, "
                  f"precision {caught / (caught + false_alarms):.3f}")
            ''',
           expected='''
            fraud 200, caught 180, false alarms 1996, precision 0.083
            ''',
           hint='False alarms come from the 99,800 legitimate transactions.',
           hints=['Precision is the same number as the posterior from exercise 1.'],
           checks=['(n - fraud) * (1 - 0.98)', 'caught / (caught + false_alarms)'],
           starter='''
            n = 100_000
            ''',
           explanation='''About 2,176 alerts contain only 180 frauds. Natural frequencies show at a glance why the
              investigation team will be swamped, which a single probability hides.'''),
        SUMMARY(
            'P(A | B) is the probability of A among the cases where B is true; it is not P(B | A).',
            'Bayes\' theorem turns P(evidence | condition) and a prior into P(condition | evidence).',
            'With a rare condition, even an accurate test or model produces mostly false positives.',
            'Natural frequencies make Bayesian reasoning easy to check and to explain.',
            'Bayesian updating uses today\'s posterior as tomorrow\'s prior; enough data overwhelm the prior.',
        ),
    ])

L9 = lesson(
    'mth-l9', 'Probability Distributions and Likelihood', 'mth-m3',
    objectives=[
        'Recognise the Bernoulli, binomial, Poisson, uniform, normal and exponential distributions and when each fits',
        'Compute probabilities with probability mass, density and cumulative distribution functions in SciPy',
        'Explain likelihood and find a maximum-likelihood estimate',
        'Show that log loss and squared error are negative log-likelihoods',
    ],
    prerequisites=[
        'Lessons 7 and 8 of this course',
        'Module 2 of this course: finding a minimum',
    ],
    references=[
        ('scipy-stats', 'Probability distributions in scipy.stats'),
        ('mml-book', 'Section 6.5, Gaussian distribution, and Section 8.3, Parameter estimation'),
        ('dl-book', 'Section 5.5, Maximum likelihood estimation'),
        ('sklearn-metrics', 'log_loss'),
    ],
    blocks=[
        P('''A probability distribution is a model of randomness: a rule that says how likely each outcome is. A
           handful of distributions describe an astonishing range of real situations, from the number of late parcels
           in a delivery round to measurement noise in a sensor. This lesson introduces the six you will meet most
           often, shows how to compute with them in SciPy, and then turns the question around. Instead of asking how
           likely the data are under a given distribution, it asks which distribution makes the observed data most
           likely. That idea, maximum likelihood, is where the loss functions of machine learning come from.'''),
        H('Discrete distributions'),
        TABLE(['Distribution', 'Models', 'Parameters', 'Mean', 'Variance'], [
            ['Bernoulli', 'one yes-or-no trial: does this customer churn?', 'p', 'p', 'p(1 - p)'],
            ['Binomial', 'the number of successes in n independent trials', 'n, p', 'np', 'np(1 - p)'],
            ['Poisson', 'the number of events in a fixed interval: calls per hour', 'lambda', 'lambda', 'lambda'],
        ]),
        F(r'P(X = k) = \binom{n}{k} p^k (1-p)^{n-k}, \qquad P(N = k) = \frac{\lambda^k e^{-\lambda}}{k!}',
          (r'\binom{n}{k}', 'the number of ways to choose which k of the n trials succeed'),
          ('p', 'the probability of success in one trial'),
          (r'\lambda', 'the average number of events per interval')),
        CODE('python', '''
            import numpy as np
            from scipy import stats

            # 10 loan applications, each approved with probability 0.2
            print(f"binomial: P(X = 3) {stats.binom.pmf(3, 10, 0.2):.4f}, P(X <= 3) {stats.binom.cdf(3, 10, 0.2):.4f}, "
                  f"mean {stats.binom.mean(10, 0.2):.1f}, variance {stats.binom.var(10, 0.2):.1f}")
            # a call centre receives 4 calls per hour on average
            print(f"poisson: P(N = 2) {stats.poisson.pmf(2, 4):.4f}, P(N >= 8) {stats.poisson.sf(7, 4):.4f}")
            ''', result='''
            binomial: P(X = 3) 0.2013, P(X <= 3) 0.8791, mean 2.0, variance 1.6
            poisson: P(N = 2) 0.1465, P(N >= 8) 0.0511
            ''', run=True, chain=True),
        P('''Every SciPy distribution offers the same methods. pmf gives the probability of exactly one value; cdf gives
           the probability of that value or less; sf, the survival function, gives the probability of more than a
           value, so P(N >= 8) is sf(7). A call centre that staffs for 7 calls an hour will be overwhelmed in about 5%
           of hours. The Poisson distribution assumes events occur independently at a constant average rate; when
           calls cluster, for instance after a network outage, the real variance is larger than the mean and the
           Poisson model underestimates busy hours.'''),
        H('Continuous distributions and densities'),
        P('''A continuous variable can take infinitely many values, so the probability of any single exact value is
           zero. Instead, a probability density function describes how probability is spread out, and the probability
           of a range is the area under the density over that range. A density is not a probability and can exceed 1:
           a normal distribution with standard deviation 0.1 has density 3.99 at its centre. The cumulative
           distribution function, the area to the left of a value, is a probability and is what you usually need.'''),
        TABLE(['Distribution', 'Models', 'Parameters'], [
            ['Uniform', 'any value in a range equally likely: a random number between 0 and 1', 'a, b'],
            ['Normal (Gaussian)', 'sums of many small effects: heights, measurement errors', 'mu, sigma'],
            ['Exponential', 'waiting times between independent events', 'scale = mean waiting time'],
        ]),
        F(r'f(x) = \frac{1}{\sigma\sqrt{2\pi}} \exp\!\left(-\frac{(x - \mu)^2}{2\sigma^2}\right)',
          ('f(x)', 'the normal density at x'),
          (r'\mu, \sigma', 'the mean and the standard deviation')),
        CODE('python', '''
            print(f"normal: P(height > 186) {stats.norm.sf(186, 170, 8):.4f}, "
                  f"middle 95% {stats.norm.ppf([0.025, 0.975], 170, 8).round(1)}")
            within = [stats.norm.cdf(k) - stats.norm.cdf(-k) for k in (1, 2, 3)]
            print(f"within 1, 2, 3 sd: {within[0]:.4f} {within[1]:.4f} {within[2]:.4f}")
            print(f"exponential, mean wait 10 min: P(T <= 5) {stats.expon.cdf(5, scale=10):.4f}, "
                  f"P(T > 20) {stats.expon.sf(20, scale=10):.4f}")
            print(f"a density can exceed 1: {stats.norm.pdf(0, 0, 0.1):.3f}")
            ''', result='''
            normal: P(height > 186) 0.0228, middle 95% [154.3 185.7]
            within 1, 2, 3 sd: 0.6827 0.9545 0.9973
            exponential, mean wait 10 min: P(T <= 5) 0.3935, P(T > 20) 0.1353
            a density can exceed 1: 3.989
            ''', run=True, chain=True),
        P('''For heights with mean 170 cm and standard deviation 8, about 2.3% exceed 186 cm, two standard deviations
           above the mean, and the middle 95% lie between 154 and 186. The 68-95-99.7 rule, the shares within one, two
           and three standard deviations, is worth remembering. The ppf method, the percent point function, is the
           inverse of the cdf: it returns the value below which a given share of the distribution lies. For waiting
           times with a mean of 10 minutes, 39% of waits are under 5 minutes and 14% exceed 20.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fig, axes = plt.subplots(2, 2, figsize=(8, 5.5))
            k = np.arange(0, 11)
            axes[0, 0].bar(k, stats.binom.pmf(k, 10, 0.2), width=0.7)
            axes[0, 0].set_title("binomial, n = 10, p = 0.2")
            axes[0, 0].set_xticks(range(0, 11, 2))
            k = np.arange(0, 13)
            axes[0, 1].bar(k, stats.poisson.pmf(k, 4), width=0.7)
            axes[0, 1].set_title("Poisson, lambda = 4")
            axes[0, 1].set_xticks(range(0, 13, 2))
            x = np.linspace(140, 200, 300)
            axes[1, 0].plot(x, stats.norm.pdf(x, 170, 8))
            axes[1, 0].set_title("normal, mean 170, sd 8")
            t = np.linspace(0, 50, 300)
            axes[1, 1].plot(t, stats.expon.pdf(t, scale=10))
            axes[1, 1].set_title("exponential, mean 10")
            for ax in axes[0]:
                ax.set_ylabel("probability")
            for ax in axes[1]:
                ax.set_ylabel("density")
            fig.tight_layout()
            ''', result='', run=True, chain=True, figure='mth-distributions'),
        FIG('mth-distributions', 'Four panels. Top left: bars for a binomial distribution with n = 10 and p = 0.2, highest at 2 and falling to almost nothing beyond 6. Top right: bars for a Poisson distribution with mean 4, highest at 3 and 4, with a long right tail. Bottom left: a symmetric bell-shaped normal density centred at 170. Bottom right: an exponential density starting high at zero and decaying steadily.',
            '''Four common distributions. Discrete distributions (top) assign probabilities to separate counts;
               continuous ones (bottom) spread probability as a density, and probabilities are areas under the
               curve.'''),
        H('Likelihood'),
        P('''So far the parameters were known and we asked about the data. In practice it is the other way round: the
           data are known and the parameters are not. The likelihood of a parameter value is the probability of the
           observed data if that value were true. A coin lands heads 7 times in 10 flips. If p = 0.5, the probability
           of this exact sequence is 0.5 to the power 10, about 0.00098; if p = 0.7, it is 0.7 to the power 7 times
           0.3 cubed, about 0.0022. The data are more likely under p = 0.7. The maximum-likelihood estimate is the
           parameter value that makes the data most likely of all.'''),
        F(r'\hat{p} = \underset{p}{\arg\max}\; \sum_{i=1}^{n} \Big[y_i \log p + (1 - y_i) \log(1 - p)\Big]',
          (r'\hat{p}', 'the maximum-likelihood estimate'),
          ('y_i', 'the i-th observation: 1 for heads, 0 for tails'),
          (r'\log', 'the natural logarithm, which turns the product of probabilities into a sum')),
        CODE('python', '''
            flips = np.array([1, 1, 0, 1, 1, 0, 1, 1, 1, 0])
            ps = np.linspace(0.01, 0.99, 99)
            log_lik = flips.sum() * np.log(ps) + (len(flips) - flips.sum()) * np.log(1 - ps)
            print(f"maximum-likelihood p {ps[log_lik.argmax()]:.2f}")
            ''', result='''
            maximum-likelihood p 0.70
            ''', run=True, chain=True),
        P('''The log-likelihood peaks at p = 0.70, the observed share of heads, which is what intuition suggests. We
           maximise the logarithm rather than the likelihood itself because the logarithm turns a product of many
           small probabilities into a sum, which is numerically stable, and because it has the same maximum.'''),
        H('Loss functions are negative log-likelihoods'),
        P('''Maximising a log-likelihood is the same as minimising its negative, and that negative is the loss function
           of a familiar model. For a classifier that predicts probabilities p for labels y that are 0 or 1, the
           average negative Bernoulli log-likelihood is exactly log loss, also called binary cross-entropy. For a
           regression with normally distributed errors, the negative log-likelihood is, apart from constants, the sum
           of squared errors.'''),
        CODE('python', '''
            from sklearn.metrics import log_loss
            from scipy.optimize import minimize

            y = np.array([1, 0, 1, 1])
            p = np.array([0.9, 0.2, 0.6, 0.7])
            nll = -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
            print(f"negative log-likelihood {nll:.4f}, sklearn log_loss {log_loss(y, p):.4f}")

            rng = np.random.default_rng(2)
            x = rng.uniform(0, 10, 100)
            target = 1 + 0.5 * x + rng.normal(0, 1, 100)
            gaussian_nll = lambda w: 0.5 * np.sum((target - (w[0] + w[1] * x)) ** 2)
            print("max likelihood:", np.round(minimize(gaussian_nll, [0, 0]).x, 3),
                  "least squares:", np.round(np.polyfit(x, target, 1)[::-1], 3))
            ''', result='''
            negative log-likelihood 0.2990, sklearn log_loss 0.2990
            max likelihood: [1.102 0.475] least squares: [1.102 0.475]
            ''', run=True, chain=True),
        P('''Both identities hold numerically. This is more than a curiosity. It tells you what each loss assumes:
           squared error is the right loss when errors are roughly normal with constant spread, and it is badly
           affected by outliers precisely because the normal distribution considers large errors extremely unlikely.
           Log loss punishes confident wrong probabilities severely, because the logarithm of a probability near zero
           is a large negative number. Choosing a loss is choosing a probability model for the data.'''),
        H('Common mistakes'),
        LIST(
            'Reading a density value as a probability; only areas under a density are probabilities.',
            'Using pmf when the question asks for "at most" (cdf) or "more than" (sf).',
            'Applying the Poisson distribution to events that cluster, which makes extremes more common than it predicts.',
            'Assuming every measurement is normal; incomes, waiting times and counts usually are not.',
            'Multiplying many probabilities directly instead of adding their logarithms.',
        ),
        EX('ex1', 'Late parcels',
           'Use the binomial distribution.',
           '''A courier delivers 12 parcels, each late independently with probability 0.1. Print the probability that
              none is late, the probability that at least two are late (use the survival function at 1) and the
              expected number of late parcels, in the format shown.''',
           solution='''
            from scipy import stats

            print(f"P(none late) {stats.binom.pmf(0, 12, 0.1):.4f}, "
                  f"P(at least 2 late) {stats.binom.sf(1, 12, 0.1):.4f}, "
                  f"expected {stats.binom.mean(12, 0.1):.1f}")
            ''',
           expected='''
            P(none late) 0.2824, P(at least 2 late) 0.3410, expected 1.2
            ''',
           hint='"At least 2" is "more than 1", which is sf(1).',
           hints=['P(none late) is 0.9 to the power 12.'],
           checks=['stats.binom.pmf(0, 12, 0.1)', 'stats.binom.sf(1, 12, 0.1)'],
           starter='''
            from scipy import stats
            ''',
           explanation='''Only 28% of rounds are perfect, and a third have two or more late parcels, even though each
              parcel is late only one time in ten. The independence assumption matters: a traffic jam that delays
              several parcels at once would make bad rounds more common.'''),
        EX('ex2', 'Log loss by hand',
           'Compute the negative log-likelihood of predicted probabilities.',
           '''For labels y and predicted probabilities p, compute the average negative log-likelihood
              -mean(y log p + (1 - y) log(1 - p)) and print it with four decimals next to sklearn's log_loss.''',
           solution='''
            import numpy as np
            from sklearn.metrics import log_loss

            y = np.array([1, 0, 0, 1, 1])
            p = np.array([0.8, 0.3, 0.1, 0.6, 0.95])
            nll = -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
            print(f"by hand {nll:.4f}, sklearn {log_loss(y, p):.4f}")
            ''',
           expected='''
            by hand 0.2495, sklearn 0.2495
            ''',
           hint='For a label of 1 only log p counts; for a label of 0 only log(1 - p).',
           hints=['np.log is the natural logarithm, which is what log_loss uses.'],
           checks=['np.log(1 - p)', 'log_loss(y, p)'],
           starter='''
            import numpy as np
            from sklearn.metrics import log_loss

            y = np.array([1, 0, 0, 1, 1])
            p = np.array([0.8, 0.3, 0.1, 0.6, 0.95])
            ''',
           explanation='''The least confident correct prediction, 0.6 for a positive, contributes the most. A single
              prediction of 0.01 for a true positive would add 4.6 / 5 = 0.92 on its own, which is how log loss
              punishes confident mistakes.'''),
        SUMMARY(
            'Binomial counts successes in n trials; Poisson counts events at a constant rate; both are discrete.',
            'Normal, uniform and exponential distributions are continuous; probabilities are areas under their densities.',
            'In SciPy, pmf or pdf, cdf, sf and ppf answer "exactly", "at most", "more than" and "which value".',
            'The maximum-likelihood estimate is the parameter value that makes the observed data most likely.',
            'Log loss is the Bernoulli negative log-likelihood and squared error the Gaussian one: a loss is a probability model.',
        ),
    ])

LESSONS = [L7, L8, L9]

QUIZ = quiz('mth-m3-quiz', 'Module 3 quiz: Probability for machine learning', 'mth-m3', difficulty='Beginner', minutes=10, questions=[
    Q('math', 'A random variable takes the values 0, 10 and 20 with probabilities 0.5, 0.3 and 0.2. What is its expected value?',
      ['7', '10', '3', '6'], 0,
      '''0 × 0.5 + 10 × 0.3 + 20 × 0.2 = 3 + 4 = 7.''',
      ('mml-book', 'Section 6.4')),
    Q('true-false', 'True or false: if X and Y are independent, the standard deviation of X + Y is the sum of their standard deviations.',
      ['True', 'False'], 1,
      '''Variances add for independent variables; standard deviations do not.''',
      ('openintro-ims', 'Random variables')),
    Q('mcq', 'What does the law of large numbers say?',
      ['Large numbers are more likely than small ones', 'The average of many independent draws approaches the expected value',
       'Every distribution becomes normal', 'Variances grow with the sample size'], 1,
      '''Averages of many independent draws converge to the expected value.''',
      ('openintro-ims', 'Probability')),
    Q('scenario', '''A disease affects 1 in 1,000 people. A test is 99% sensitive and 95% specific. Roughly what is the
       probability that a person who tests positive has the disease?''',
      ['About 2%', 'About 50%', 'About 95%', 'About 99%'], 0,
      '''Of 100,000 people, 100 are sick and 99 test positive; about 4,995 of the healthy also test positive. 99 / 5,094
       is about 2%.''',
      ('mml-book', 'Section 6.3')),
    Q('mcq', 'Which statement correctly describes the difference between P(positive | disease) and P(disease | positive)?',
      ['They are always equal', 'The first is the test\'s sensitivity; the second depends also on the prevalence',
       'The second is always larger', 'The first depends on the prevalence; the second does not'], 1,
      '''Sensitivity is a property of the test; the posterior also depends on how common the disease is.''',
      ('openintro-ims', 'Bayes\' theorem')),
    Q('mcq', 'Which distribution best models the number of customers who arrive at a counter in one hour, at a steady average rate?',
      ['Normal', 'Poisson', 'Uniform', 'Exponential'], 1,
      '''Counts of independent events in a fixed interval at a constant rate follow a Poisson distribution.''',
      ('scipy-stats', 'poisson')),
    Q('code-output', 'Which SciPy call gives the probability that a Poisson count with mean 4 is 8 or more?',
      ['stats.poisson.sf(7, 4)', 'stats.poisson.pmf(8, 4)', 'stats.poisson.cdf(8, 4)', 'stats.poisson.sf(8, 4)'], 0,
      '''sf(k) is P(N > k), so P(N >= 8) = P(N > 7) = sf(7).''',
      ('scipy-stats', 'rv_discrete.sf'),
      code='''
        from scipy import stats
        # P(N >= 8) for N ~ Poisson(4)
        '''),
    Q('true-false', 'True or false: a probability density can take values greater than 1.',
      ['True', 'False'], 0,
      '''A density is not a probability. A narrow normal distribution has a density far above 1 at its centre;
       only the area under it is bounded by 1.''',
      ('scipy-stats', 'norm.pdf')),
    Q('scenario', 'A coin shows 30 heads in 50 flips. What is the maximum-likelihood estimate of the probability of heads?',
      ['0.5', '0.6', '0.3', 'It cannot be estimated'], 1,
      '''For Bernoulli data, the maximum-likelihood estimate is the observed share: 30 / 50 = 0.6.''',
      ('dl-book', 'Section 5.5')),
    Q('multiple-answer', '''Which statements are true? (1) Log loss is the negative Bernoulli log-likelihood. (2) Minimising
       squared error is maximum likelihood under normally distributed errors. (3) Likelihood is the probability that the
       parameter is true. (4) Logarithms turn products of probabilities into sums.''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''Likelihood is the probability of the data given the parameter, not the probability of the parameter.''',
      ('dl-book', 'Section 5.5, Maximum likelihood estimation')),
])

FINAL = quiz('mth-final', 'Final quiz: Mathematics for Machine Learning', 'mth-m3', difficulty='Beginner', minutes=20, questions=[
    Q('mcq', 'In the expression x_i, what does the subscript i usually denote?',
      ['A power', 'A position in a list of values', 'The imaginary unit', 'The mean'], 1,
      '''Subscripts index positions; x_i is the value at position i.''',
      ('d2l', 'Notation')),
    Q('code-output', 'What does this print?',
      ['3', '4', '1', '2'], 3,
      '''argmin returns the position of the smallest value, 1, which is at index 2.''',
      ('numpy-basics', 'argmin'),
      code='''
        import numpy as np
        print(np.argmin(np.array([5, 3, 1, 4])))
        '''),
    Q('math', 'What is the dot product of (1, 2, 3) and (4, 0, -1)?',
      ['1', '4', '7', '-3'], 0,
      '''1 × 4 + 2 × 0 + 3 × (-1) = 4 - 3 = 1.''',
      ('mml-book', 'Section 3.2, Inner products')),
    Q('scenario', 'Why is cosine similarity preferred to Euclidean distance for comparing documents of different lengths?',
      ['It is faster to compute', 'It compares direction only, so a long and a short document on the same topic score as similar',
       'It is always positive', 'It needs no vectors'], 1,
      '''Euclidean distance grows with length differences; cosine ignores length.''',
      ('mml-book', 'Section 3.4')),
    Q('mcq', 'X has shape (100, 5) and w has shape (5,). What is the shape of X @ w?',
      ['(5,)', '(100,)', '(100, 5)', 'It is not defined'], 1,
      '''One dot product per row gives 100 values.''',
      ('numpy-linalg', 'matmul')),
    Q('mcq', 'Why should you prefer np.linalg.solve(A, b) to np.linalg.inv(A) @ b?',
      ['inv does not exist in NumPy', 'solve is faster and numerically more accurate', 'solve works for non-square matrices only', 'There is no difference'],
      1, '''Solving directly avoids forming the inverse, which is slower and less accurate.''',
      ('numpy-linalg', 'numpy.linalg.solve')),
    Q('math', 'What is the derivative of f(x) = x cubed at x = 2?',
      ['12', '8', '6', '3'], 0,
      '''f'(x) = 3x squared = 12 at x = 2.''',
      ('d2l', 'Section 2.4')),
    Q('scenario', 'You must predict every value in a dataset with one number, judged by squared error. Which number is best?',
      ['The median', 'The mean', 'The mode', 'The maximum'], 1,
      '''Setting the derivative of the sum of squared errors to zero gives the mean.''',
      ('mml-book', 'Chapter 5')),
    Q('mcq', 'What is a partial derivative?',
      ['A derivative computed approximately', 'The derivative with respect to one variable while the others are held fixed',
       'Half of a derivative', 'The derivative of a part of the data'], 1,
      '''Each partial derivative changes one variable at a time.''',
      ('mml-book', 'Section 5.2')),
    Q('find-the-bug', 'This chain-rule derivative of (5x - 2) squared is wrong. What is missing?',
      ['Nothing', 'The inner derivative, 5', 'A minus sign', 'The square'], 1,
      '''The derivative is 2(5x - 2) × 5; the code forgets the inner factor.''',
      ('d2l', 'Section 2.4, The chain rule'),
      code='''
        def derivative(x):
            return 2 * (5 * x - 2)
        '''),
    Q('scenario', 'Gradient descent on raw features (area in square metres, number of rooms) needs a tiny learning rate and converges slowly. What should you try first?',
      ['Add more features', 'Standardise the features', 'Use a larger learning rate', 'Remove the intercept'], 1,
      '''Features on very different scales make the loss steep in some directions and flat in others; scaling fixes it.''',
      ('d2l', 'Chapter 12')),
    Q('math', 'With learning rate 0.1, gradient descent on f(x) = x squared starts at x = 10. Where is x after one step?',
      ['8', '9', '2', '-10'], 0,
      '''The gradient is 2x = 20; x becomes 10 - 0.1 × 20 = 8.''',
      ('dl-book', 'Section 4.3')),
    Q('math', 'X has variance 4. What is the variance of 3X + 5?',
      ['36', '12', '17', '41'], 0,
      '''Var(aX + b) = a squared Var(X) = 9 × 4 = 36.''',
      ('mml-book', 'Section 6.4')),
    Q('scenario', 'A fraud model has 99% specificity and 90% sensitivity, and fraud affects 0.1% of transactions. Why are most of its alerts false?',
      ['The model is broken', 'Legitimate transactions vastly outnumber frauds, so 1% of them is many more than 90% of the frauds',
       'Sensitivity is too high', 'Specificity is irrelevant'], 1,
      '''Per 100,000 transactions: 90 frauds caught against about 999 false alarms.''',
      ('mml-book', 'Section 6.3')),
    Q('mcq', 'Which distribution models waiting times between independent random events?',
      ['Binomial', 'Exponential', 'Uniform', 'Bernoulli'], 1,
      '''The exponential distribution describes waiting times between events of a Poisson process.''',
      ('scipy-stats', 'expon')),
    Q('multiple-answer', '''Which statements are true? (1) Training minimises an average loss that estimates the expected loss
       on new data. (2) Log loss is a negative log-likelihood. (3) The gradient points towards the minimum. (4) The mean
       and the median minimise different losses.''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''The gradient points uphill; gradient descent moves against it.''',
      ('dl-book', 'Sections 4.3 and 5.5')),
])
