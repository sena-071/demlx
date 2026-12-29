"""Statistical Inference and Testing, module 2: Hypothesis testing."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('inf-m2', 'Hypothesis Testing')

L4 = lesson(
    'inf-l4', 'Hypothesis Tests and What a p-Value Means', 'inf-m2',
    objectives=[
        'Set up a null and an alternative hypothesis and explain the logic of a test as "could chance alone explain this?"',
        'Run a permutation test by hand and with scipy.stats.permutation_test, and read its p-value correctly',
        'Distinguish type I and type II errors and explain why "not significant" does not mean "no effect"',
        'Control false discoveries when running many tests, with the Bonferroni correction',
    ],
    prerequisites=[
        'Module 1 of this course: sampling distributions, standard errors and intervals',
        'Python loops and NumPy random generators',
    ],
    references=[
        ('asa-pvalues', 'The six principles on p-values'),
        ('openintro-ims', 'Chapter 11, Hypothesis testing with randomization'),
        ('scipy-stats', 'scipy.stats.permutation_test'),
        ('nist-eda', 'Section 1.3.5, Quantitative techniques: hypothesis tests'),
    ],
    blocks=[
        P('''A delivery company tries a new route on 25 trips and compares them with 25 trips on the old route. The new
           route's trips average 1.8 minutes less. Is the new route faster, or did it just get luckier traffic? A
           hypothesis test answers a narrow version of that question: if the route made no difference at all, how
           surprising would a gap of 1.8 minutes be? This lesson builds that logic from a simulation you can run
           yourself, before any formula, and then spends as much time on what a p-value does not tell you as on what
           it does.'''),
        H('The logic, in four steps'),
        LIST(
            'State a null hypothesis, H0: the thing you would like to rule out. Here, the route makes no difference to delivery time.',
            'Choose a test statistic that measures departure from H0: the difference between the two average times.',
            'Work out how that statistic behaves if H0 were true: its null distribution.',
            'Compare the observed statistic with the null distribution. If it would be rare under H0, the data are evidence against H0.',
        ),
        P('''The alternative hypothesis, H1, is what you accept evidence for when H0 is rejected: the route changes
           delivery time (two-sided), or the new route is faster (one-sided). Decide which before looking at the
           data; choosing the direction afterwards halves the p-value dishonestly.'''),
        H('A permutation test'),
        P('''If the route made no difference, the labels "old" and "new" are arbitrary: any trip could have carried
           either label. So shuffle the labels many times, recompute the difference each time, and see how often
           chance alone produces a gap as large as the one observed. The data below are synthetic.'''),
        CODE('python', '''
            import numpy as np
            from scipy import stats

            rng = np.random.default_rng(10)
            old = rng.normal(34, 6, 25).round(1)        # delivery minutes, old route
            new = rng.normal(30, 6, 25).round(1)        # new route
            observed = old.mean() - new.mean()
            print(f"old mean {old.mean():.2f}, new mean {new.mean():.2f}, difference {observed:.2f}")

            pooled = np.concatenate([old, new])
            diffs = np.empty(10_000)
            for i in range(10_000):
                shuffled = rng.permutation(pooled)        # reassign the labels at random
                diffs[i] = shuffled[:25].mean() - shuffled[25:].mean()
            p_value = np.mean(np.abs(diffs) >= abs(observed))
            print(f"permutation p-value {p_value:.4f}")
            ''', result='''
            old mean 31.97, new mean 30.13, difference 1.84
            permutation p-value 0.1778
            ''', run=True, chain=True),
        P('''About 18% of random relabellings produce a gap at least as large as 1.84 minutes, in either direction. So a
           difference this size is quite ordinary when the route does nothing, and these 50 trips are not convincing
           evidence that it helps. The p-value is exactly that number: the probability, computed assuming H0 is true,
           of a result at least as extreme as the one observed.'''),
        F(r'p = P\big(|T| \ge |t_{\mathrm{obs}}| \;\big|\; H_0\big)',
          ('T', 'the test statistic, a random quantity under the null hypothesis'),
          (r't_{\mathrm{obs}}', 'the value of the statistic in the actual data'),
          (r'\mid H_0', 'computed in a world where the null hypothesis is true')),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fig, ax = plt.subplots()
            ax.hist(diffs, bins=60, color="#0072B2")
            for x in (observed, -observed):
                ax.axvline(x, color="#D55E00", linestyle="--", linewidth=2)
            ax.set_xlabel("difference in mean minutes after shuffling the labels")
            ax.set_ylabel("number of shuffles")
            ''', result='', run=True, chain=True, figure='inf-perm-null'),
        FIG('inf-perm-null', 'A bell-shaped histogram of 10,000 differences in means after shuffling, centred at zero and spreading from about -5 to 5 minutes. Dashed vertical lines at plus and minus 1.84 cut off moderate tails on both sides.',
            '''The null distribution of the difference in means, built by shuffling the route labels. The dashed lines
               mark the observed difference and its mirror image; the share of shuffles beyond them, about 18%, is the
               two-sided p-value.'''),
        P('''SciPy packages the same procedure, and the classical t-test from lesson 5 approximates it with a formula.
           All three give similar answers here.'''),
        CODE('python', '''
            res = stats.permutation_test((old, new), lambda a, b: a.mean() - b.mean(),
                                         n_resamples=9999, rng=np.random.default_rng(0))
            print(f"scipy permutation_test p-value {res.pvalue:.4f}")
            print(f"Welch t-test p-value {stats.ttest_ind(old, new, equal_var=False).pvalue:.4f}")
            ''', result='''
            scipy permutation_test p-value 0.1752
            Welch t-test p-value 0.1782
            ''', run=True, chain=True),
        H('The twist: the route really is faster'),
        P('''Look back at the code. The simulation drew the new route's times from a distribution with a mean of 30
           minutes and the old route's from 34. The new route is faster by 4 minutes, by construction. The test still
           failed to detect it, because 25 trips per route with a standard deviation of 6 minutes are not enough to
           separate a 4-minute effect from noise reliably, and this particular sample happened to show only 1.84.
           That is a type II error, and it is common. A large p-value means the data are compatible with no effect;
           it does not show that there is no effect. Lesson 6 shows how to compute, before collecting data, how
           likely a study is to detect an effect of a given size.'''),
        TABLE(['', 'H0 true (no effect)', 'H0 false (real effect)'], [
            ['Reject H0', 'Type I error: a false positive, probability alpha', 'Correct: a detection, probability = power'],
            ['Do not reject H0', 'Correct', 'Type II error: a missed effect, probability beta = 1 - power'],
        ]),
        H('Significance levels and decisions'),
        P('''A test becomes a decision rule by fixing a significance level alpha in advance, often 0.05: reject H0 when
           p < alpha. Alpha is then the type I error rate: when H0 is true, the rule rejects it in 5% of studies. You
           can check that claim by simulation, running thousands of t-tests on two groups drawn from the same
           distribution.'''),
        CODE('python', '''
            rng = np.random.default_rng(1)
            ps = np.array([stats.ttest_ind(rng.normal(0, 1, 30), rng.normal(0, 1, 30)).pvalue for _ in range(20_000)])
            print(f"share of p-values below 0.05: {np.mean(ps < 0.05):.3f}; below 0.01: {np.mean(ps < 0.01):.3f}")
            ''', result='''
            share of p-values below 0.05: 0.047; below 0.01: 0.010
            ''', run=True, chain=True),
        P('''When there is no effect, p-values are spread evenly between 0 and 1, so 5% of them fall below 0.05 and 1%
           below 0.01, give or take simulation noise. That is what the significance level promises, and also its
           cost: in a world with no effects, one study in twenty still finds something "significant".'''),
        H('One-sided or two-sided?'),
        P('''A two-sided test counts extreme results in both directions as evidence against H0; a one-sided test counts
           only one direction. One-sided tests are legitimate when only one direction could ever change the decision,
           for example a regulator checking that bags are not under-filled, and when that was decided before the data
           were seen. In most comparisons, a surprising result in the "wrong" direction would matter too, so
           two-sided tests are the default. A one-sided p-value is half the two-sided one, which is exactly why
           choosing it after seeing the data is a form of cheating.'''),
        H('Tests and intervals: two views of one calculation'),
        P('''For the common tests, a two-sided test at alpha = 0.05 rejects H0 exactly when the 95% confidence
           interval for the difference excludes the value H0 predicts, usually zero. So the interval contains
           everything the test says and more: it also shows which effect sizes remain plausible. A difference with an
           interval of 0.1 to 9.8 minutes is significant but very imprecise; an interval of -0.3 to 0.4 is not
           significant but tells you that any effect is small. Report the interval even when the question was framed as
           a test.'''),
        H('What a p-value is not'),
        P('''In 2016 the American Statistical Association published a statement on p-values because their misuse had
           become widespread. Its central points are worth learning by heart:'''),
        LIST(
            'A p-value is not the probability that the null hypothesis is true. It is computed assuming H0 is true.',
            'It is not the probability that the result arose "by chance alone".',
            'A small p-value does not measure the size or importance of an effect: a trivial effect is significant with enough data (lesson 6).',
            'A large p-value is not evidence that H0 is true; the study may simply be too small.',
            'Scientific conclusions and business decisions should not rest on whether p crosses 0.05 alone.',
            'Proper inference needs full reporting: every test that was run, not only the significant ones.',
        ),
        H('Many tests, many false alarms'),
        P('''Run 20 independent tests at alpha = 0.05 when no effect exists, and the chance that at least one comes out
           significant is 1 - 0.95 to the power 20, about 64%. This is how dashboards that test every metric every week
           and analyses that test every subgroup produce a steady stream of "discoveries" that never replicate. The
           Bonferroni correction controls the chance of any false positive across a family of m tests by testing each
           at alpha / m.'''),
        CODE('python', '''
            rng = np.random.default_rng(12)
            fam = np.array([stats.ttest_ind(rng.normal(0, 1, (20, 30)), rng.normal(0, 1, (20, 30)), axis=1).pvalue
                            for _ in range(5000)])                 # 5,000 families of 20 null tests
            print(f"formula {1 - 0.95**20:.3f}; simulated {np.mean((fam < 0.05).any(axis=1)):.3f}; "
                  f"with Bonferroni {np.mean((fam < 0.05 / 20).any(axis=1)):.3f}")
            ''', result='''
            formula 0.642; simulated 0.644; with Bonferroni 0.051
            ''', run=True, chain=True),
        P('''Bonferroni brings the family-wise false positive rate back to about 5%. Its price is power: each test now
           needs much stronger evidence, so real effects are missed more often. Alternatives such as the Holm method
           (slightly more powerful, same guarantee) and the Benjamini-Hochberg procedure (which controls the expected
           share of false discoveries instead) are available in statsmodels.stats.multitest. The most effective
           protection is simpler: decide in advance which few comparisons matter, and report all the tests you ran.'''),
        H('Tests in machine learning work'),
        P('''You will meet hypothesis tests in three places in ML practice. A/B tests compare a new model with the
           current one on live traffic, and need everything in this module: a fixed sample size, a pre-registered
           metric and honest reporting. Model comparisons on a single test set can use a paired test on the cases
           both models scored, such as McNemar's test for two classifiers. And feature screening, testing hundreds of
           features for association with the target, is a multiple-testing problem in disguise: at alpha = 0.05,
           five in every hundred useless features will look predictive. Cross-validation fold scores are not
           independent, because the training sets overlap, so a plain t-test on them overstates the evidence;
           corrected tests or repeated cross-validation are needed.'''),
        WARN('''"p-hacking" means trying analyses until one gives p < 0.05: dropping outliers, adding covariates,
                testing subgroups, stopping data collection when the result looks good. Each step seems reasonable;
                together they turn the 5% false positive rate into something much larger. Write the analysis plan
                before you see the outcome data.'''),
        H('Common mistakes'),
        LIST(
            'Reading p as the probability that H0 is true, or that the result is a fluke.',
            'Treating "not significant" as proof of no effect.',
            'Choosing a one-sided test after seeing which direction the data went.',
            'Running many tests and reporting only the significant ones.',
            'Treating 0.049 and 0.051 as fundamentally different results.',
            'Reporting a test without the interval that shows how large the effect could be.',
        ),
        EX('ex1', 'A permutation test by hand',
           'Implement the shuffle-and-count logic.',
           '''a and b hold the scores of two small groups. Compute the observed difference in means (a minus b). With
              rng = np.random.default_rng(3), shuffle the pooled values 20,000 times with rng.permutation, and count the
              shuffles whose absolute difference (first six minus last six) is at least the absolute observed
              difference. Print the observed difference and the p-value in the format shown.''',
           solution='''
            import numpy as np

            a = np.array([12.0, 14.5, 11.8, 15.2, 13.9, 16.1])
            b = np.array([10.2, 11.9, 12.4, 10.8, 11.1, 12.7])
            obs = a.mean() - b.mean()
            pooled = np.concatenate([a, b])
            rng = np.random.default_rng(3)
            count = 0
            for _ in range(20_000):
                perm = rng.permutation(pooled)
                if abs(perm[:6].mean() - perm[6:].mean()) >= abs(obs):
                    count += 1
            print(f"observed difference {obs:.2f}, permutation p-value {count / 20_000:.4f}")
            ''',
           expected='''
            observed difference 2.40, permutation p-value 0.0203
            ''',
           hint='np.concatenate([a, b]) pools the twelve values; rng.permutation returns a shuffled copy.',
           hints=['After shuffling, the first six values play the role of group a and the last six of group b.',
                  'The p-value is the count divided by the number of shuffles.'],
           checks=['rng.permutation(pooled)', 'abs(obs)', 'count / 20_000'],
           starter='''
            import numpy as np

            a = np.array([12.0, 14.5, 11.8, 15.2, 13.9, 16.1])
            b = np.array([10.2, 11.9, 12.4, 10.8, 11.1, 12.7])
            rng = np.random.default_rng(3)
            ''',
           explanation='''Only about 2% of random relabellings give a gap as large as 2.40, so at alpha = 0.05 you would
              reject the hypothesis that the groups come from the same distribution. With only 12 values there are
              924 distinct ways to split them into two groups of six, so the p-value can only take a limited set of
              values; the simulation estimates it.'''),
        EX('ex2', 'Bonferroni in practice',
           'Count discoveries with and without a correction.',
           '''pvals holds the p-values of ten tests from one analysis. Print how many are below 0.05, then how many are
              below the Bonferroni threshold 0.05 / 10, in the format shown.''',
           solution='''
            import numpy as np

            pvals = np.array([0.001, 0.008, 0.012, 0.030, 0.041, 0.049, 0.20, 0.35, 0.62, 0.90])
            m = len(pvals)
            print("below 0.05:", int((pvals < 0.05).sum()))
            print("Bonferroni (0.05 / 10):", int((pvals < 0.05 / m).sum()))
            ''',
           expected='''
            below 0.05: 6
            Bonferroni (0.05 / 10): 1
            ''',
           hint='A comparison on a NumPy array gives an array of True and False; sum() counts the True values.',
           hints=['The Bonferroni threshold is 0.05 divided by the number of tests, here 0.005.'],
           checks=['pvals < 0.05', '0.05 / m', '.sum()'],
           starter='''
            import numpy as np

            pvals = np.array([0.001, 0.008, 0.012, 0.030, 0.041, 0.049, 0.20, 0.35, 0.62, 0.90])
            ''',
           explanation='''Six results look significant on their own, but only one survives the correction. Several of
              the others may well be real; Bonferroni is deliberately strict. The Holm method would keep the same one
              here, and Benjamini-Hochberg, which tolerates a small share of false discoveries, would keep three.'''),
        SUMMARY(
            'A test asks how surprising the data would be if the null hypothesis were true; the p-value quantifies that.',
            'A permutation test builds the null distribution by shuffling labels, with no formula needed.',
            'Alpha is the false positive rate when H0 is true; power is the chance of detecting a real effect.',
            'A p-value is not the probability that H0 is true, and a large one is not evidence of no effect.',
            'Many tests produce false discoveries; correct for them and report every test you ran.',
        ),
    ])

L5 = lesson(
    'inf-l5', 't-Tests: One Sample, Two Samples and Paired', 'inf-m2',
    objectives=[
        'Choose between the one-sample, two-sample (Student or Welch) and paired t-tests from the design of a study',
        'Compute each t statistic by hand and confirm it with scipy.stats',
        'Explain why pairing removes variation between subjects and can turn an invisible effect into a clear one',
        'Check the assumptions of a t-test and know the alternatives when they fail',
    ],
    prerequisites=[
        'Lesson 4: hypothesis tests and p-values',
        'Module 1: standard errors and the t distribution',
    ],
    references=[
        ('nist-ttest', '1.3.5.3 Two-sample t-test for equal means'),
        ('scipy-ttest-1samp', 'ttest_1samp'),
        ('scipy-ttest-ind', 'ttest_ind, including equal_var=False for Welch\'s test'),
        ('scipy-ttest-rel', 'ttest_rel'),
        ('openintro-ims', 'Chapters 19 to 21, Inference for means'),
    ],
    blocks=[
        P('''The t-test, published in 1908 by William Gosset under the pen name "Student" while he worked on quality
           control at a brewery, is still the most used test in applied statistics. It compares means when the
           standard deviation has to be estimated from the data. There are three versions, and the choice between
           them depends on how the data were collected, not on which gives the smallest p-value. This lesson shows
           each one, computed by hand so that the formula stops being a black box, and confirmed with SciPy.'''),
        H('The shape of every t statistic'),
        P('''All three versions share one idea: the difference you observed, divided by its standard error. A t of 3
           means the observed difference is three standard errors away from what the null hypothesis predicts. The
           p-value then comes from the t distribution with the right degrees of freedom.'''),
        F(r't = \frac{\text{observed difference} - \text{difference under } H_0}{\text{standard error of the difference}}',
          ('t', 'the test statistic: how many standard errors separate the data from the null hypothesis')),
        H('Where the t distribution comes from'),
        P('''If the population standard deviation were known, the statistic would follow a normal distribution, and
           1.96 would be the 5% two-sided cut-off. In practice the standard deviation is estimated from the same small
           sample, and that estimate is sometimes too small, which inflates t. Gosset worked out the exact
           distribution of the statistic under normal data: it has heavier tails than the normal, and how much
           heavier depends on the degrees of freedom. The cut-offs show the effect: 2.571 with 5 degrees of freedom,
           2.228 with 10, 2.042 with 30, approaching 1.960 as the sample grows. For large samples the difference
           between t and normal disappears, which is why many formulas in this course use 1.96 for large n.'''),
        H('One sample: against a fixed value'),
        P('''A mill fills flour bags labelled 500 g. An inspector weighs 30 bags. The question is whether the mean fill
           differs from 500 g, which is a comparison of one sample with a fixed number.'''),
        F(r't = \frac{\bar{x} - \mu_0}{s / \sqrt{n}}, \qquad \mathrm{df} = n - 1',
          (r'\mu_0', 'the value under the null hypothesis, here 500 g'),
          (r'\bar{x}, s', 'the sample mean and standard deviation'),
          ('df', 'degrees of freedom of the t distribution')),
        CODE('python', '''
            import numpy as np
            from scipy import stats

            rng = np.random.default_rng(20)
            bags = rng.normal(497.5, 6, 30).round(1)            # synthetic weights in grams
            t_manual = (bags.mean() - 500) / (bags.std(ddof=1) / np.sqrt(len(bags)))
            r = stats.ttest_1samp(bags, 500)
            print(f"mean {bags.mean():.2f}, sd {bags.std(ddof=1):.2f}, t by hand {t_manual:.3f}, "
                  f"scipy t {r.statistic:.3f}, p {r.pvalue:.4f}")
            print(f"one-sided p (mean < 500): {stats.ttest_1samp(bags, 500, alternative='less').pvalue:.4f}")
            ''', result='''
            mean 495.77, sd 6.20, t by hand -3.734, scipy t -3.734, p 0.0008
            one-sided p (mean < 500): 0.0004
            ''', run=True),
        P('''The bags average 4.2 g under the label, 3.7 standard errors below 500, and a p-value of 0.0008 says such a
           shortfall would be very rare if the true mean were 500 g. The one-sided p-value is half the two-sided one,
           because only shortfalls count as extreme. Use it only if the question was one-sided before the data were
           seen, as it might be for a regulator who cares only about under-filling.'''),
        H('Two independent samples: Student and Welch'),
        P('''Two schools give the same exam. Are their mean scores different? The students in each school are separate
           people, so the samples are independent. Student's original test assumes both groups have the same
           variance and pools them. Welch's version, from 1947, drops that assumption and adjusts the degrees of
           freedom. It loses almost nothing when the variances are equal and protects you when they are not, so it is
           the sensible default.'''),
        F(r't = \frac{\bar{x}_1 - \bar{x}_2}{\sqrt{\dfrac{s_1^2}{n_1} + \dfrac{s_2^2}{n_2}}}',
          (r'\bar{x}_1, \bar{x}_2', 'the two sample means'),
          (r's_1^2, s_2^2', 'the two sample variances, not pooled'),
          (r'n_1, n_2', 'the two sample sizes; the degrees of freedom come from the Welch-Satterthwaite formula')),
        CODE('python', '''
            import numpy as np
            from scipy import stats

            rng = np.random.default_rng(21)
            a = rng.normal(62, 8, 40).round()        # exam scores, school A
            b = rng.normal(57, 14, 35).round()       # school B, more spread out
            print(f"A mean {a.mean():.2f} sd {a.std(ddof=1):.2f}; B mean {b.mean():.2f} sd {b.std(ddof=1):.2f}")
            student = stats.ttest_ind(a, b)
            welch = stats.ttest_ind(a, b, equal_var=False)
            print(f"Student t {student.statistic:.3f} p {student.pvalue:.4f}; "
                  f"Welch t {welch.statistic:.3f} p {welch.pvalue:.4f} df {welch.df:.1f}")
            se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
            print(f"Welch by hand t {(a.mean() - b.mean()) / se:.3f}")
            ''', result='''
            A mean 63.05 sd 8.00; B mean 55.29 sd 10.87
            Student t 3.552 p 0.0007; Welch t 3.481 p 0.0009 df 61.8
            Welch by hand t 3.481
            ''', run=True),
        P('''School A scores 7.8 points higher on average, and both versions agree that a gap this large is very unlikely
           if the schools' true means were equal. The Welch degrees of freedom, 61.8, are below the 73 that Student's
           test uses, which reflects the unequal spreads. Note what the test does not say: it does not say why the
           schools differ. Intake, teaching, resources and the day of the exam are all candidates. A t-test on
           observational data measures a difference, not its cause.'''),
        TIP('''In SciPy, ttest_ind uses Student's pooled test by default. Pass equal_var=False for Welch's test unless
               you have a good reason to assume equal variances.'''),
        H('Paired samples: the same subjects twice'),
        P('''Twelve patients have their blood pressure measured before and after a month on a new treatment. The two
           columns are not independent samples: each "after" belongs to a "before" from the same person. Patients
           differ a great deal from each other, by 15 mmHg or more, while the treatment effect is about 5. The paired
           test works on the differences within each patient, which removes the variation between patients
           entirely.'''),
        F(r't = \frac{\bar{d}}{s_d / \sqrt{n}}, \qquad d_i = x_i^{\text{before}} - x_i^{\text{after}}',
          (r'\bar{d}, s_d', 'the mean and standard deviation of the within-subject differences'),
          ('n', 'the number of subjects (pairs)')),
        CODE('python', '''
            import numpy as np
            from scipy import stats

            rng = np.random.default_rng(22)
            before = rng.normal(140, 15, 12).round()                  # systolic blood pressure, mmHg
            after = (before - rng.normal(5, 4, 12)).round()
            d = before - after
            paired = stats.ttest_rel(before, after)
            unpaired = stats.ttest_ind(before, after)
            print(f"mean difference {d.mean():.2f}, sd of differences {d.std(ddof=1):.2f}")
            print(f"paired t {paired.statistic:.3f} p {paired.pvalue:.5f}; "
                  f"unpaired t {unpaired.statistic:.3f} p {unpaired.pvalue:.4f}")
            print(f"paired by hand t {d.mean() / (d.std(ddof=1) / np.sqrt(len(d))):.3f}")
            ''', result='''
            mean difference 5.00, sd of differences 4.82
            paired t 3.590 p 0.00424; unpaired t 0.666 p 0.5125
            paired by hand t 3.590
            ''', run=True),
        P('''The same numbers give p = 0.004 with the paired test and p = 0.51 with the unpaired one. The unpaired test
           compares the 5 mmHg change with the 15 mmHg differences between patients and sees nothing. The paired test
           compares it with the 4.8 mmHg variation in how much each patient changed, and sees it clearly. Pairing is
           one of the most powerful tools in study design: before and after measurements, twins, matched customers,
           or two models evaluated on the same test cases. Using an unpaired test on paired data throws that power
           away; using a paired test on unrelated samples is simply wrong.'''),
        H('Comparing two models fairly'),
        P('''Paired thinking applies directly to model evaluation. When two models are scored on the same test cases,
           each case is a pair: both models face the same easy and hard examples. Comparing their per-case errors with
           a paired test, or their per-case correctness with McNemar's test, is far more sensitive than comparing two
           overall scores as if they came from different data. Be careful with cross-validation: the fold scores of
           two models are paired by fold, but the folds share most of their training data, so the scores are not
           independent and a plain paired t-test on them is too optimistic. Repeated cross-validation with many
           splits, and reporting the spread of the differences rather than a p-value, is a safer habit.'''),
        H('Outliers and the t-test'),
        P('''Means and standard deviations are sensitive to extreme values, and so is t. A single mis-keyed value, a
           waiting time of 600 minutes instead of 60, shifts its group's mean and inflates its standard deviation,
           which can hide a real difference or create a false one. Look at the data before testing: a strip plot or a
           box plot of each group shows outliers at once. Correct values that are errors, keep values that are real,
           and when real extreme values are part of the process, prefer a rank-based test or a comparison of medians
           and say so in the report.'''),
        H('Which test?'),
        TABLE(['Design', 'Test', 'SciPy'], [
            ['One group against a fixed value', 'One-sample t-test', 'ttest_1samp(x, mu0)'],
            ['Two separate groups', 'Welch two-sample t-test', 'ttest_ind(a, b, equal_var=False)'],
            ['The same subjects measured twice, or matched pairs', 'Paired t-test', 'ttest_rel(before, after)'],
            ['Three or more groups', 'One-way ANOVA (lesson 7)', 'f_oneway(*groups)'],
        ]),
        H('Assumptions, and what to do when they fail'),
        LIST(
            'Independence: observations (or pairs) are independent of each other. This is the assumption that matters most, and no test can check it; it comes from the design.',
            'Approximate normality of the sample mean: guaranteed for large samples by the central limit theorem, questionable for small samples from skewed data.',
            'For Student\'s version only, equal variances. Welch removes this assumption.',
        ),
        P('''When samples are small and clearly skewed, or contain extreme outliers, use a permutation test (lesson 4),
           which needs no normality, or a rank-based test: the Mann-Whitney U test (scipy.stats.mannwhitneyu) for two
           independent groups and the Wilcoxon signed-rank test (scipy.stats.wilcoxon) for pairs. These compare
           distributions through ranks rather than means, so they answer a slightly different question, and they are
           robust to outliers. A log transformation is another option for positive, right-skewed data such as
           incomes or waiting times; the test then compares geometric means.'''),
        H('Checking assumptions without fooling yourself'),
        P('''Formal normality tests such as Shapiro-Wilk are a poor gate in front of a t-test. With small samples, where
           normality matters, they rarely have the power to detect a problem; with large samples, where it matters
           little, they flag harmless departures. Look instead: a histogram or Q-Q plot of each group, or of the
           differences for a paired test, shows strong skew and outliers. If the picture is worrying, run a
           permutation test as a check. When the two answers agree, report the t-test; when they disagree, trust the
           permutation test and say why.'''),
        H('Reporting a t-test'),
        P('''A complete report gives the means and standard deviations of each group, the difference with a
           confidence interval, the test used, the t statistic with its degrees of freedom, and the p-value. For the
           schools: "School A scored 7.8 points higher than school B (95% CI 3.3 to 12.2; Welch t(61.8) = 3.48,
           p = 0.0009)." The interval carries more information than the p-value: it shows the plausible size of the
           difference, which is what a decision maker needs.'''),
        H('Common mistakes'),
        LIST(
            'Analysing paired measurements with an independent-samples test.',
            'Using Student\'s pooled test when the groups have very different spreads.',
            'Running a t-test on small, heavily skewed samples without checking the result with a permutation test.',
            'Reporting only "p < 0.05" without the size of the difference and its interval.',
            'Reading a difference between observational groups as the effect of the factor that defines them.',
        ),
        EX('ex1', 'A one-sample t-test by hand',
           'Compute the statistic and confirm it with SciPy.',
           '''x holds the weights in grams of ten bags labelled 500 g. Compute t = (mean - 500) / (s / sqrt(n)) with the
              sample standard deviation (ddof=1), then run stats.ttest_1samp(x, 500). Print both t values and the
              p-value in the format shown.''',
           solution='''
            import numpy as np
            from scipy import stats

            x = np.array([502.1, 498.4, 495.0, 497.6, 499.9, 494.8, 496.3, 501.0, 493.7, 497.2])
            t = (x.mean() - 500) / (x.std(ddof=1) / np.sqrt(len(x)))
            r = stats.ttest_1samp(x, 500)
            print(f"t by hand {t:.3f}, scipy t {r.statistic:.3f}, p {r.pvalue:.4f}")
            ''',
           expected='''
            t by hand -2.733, scipy t -2.733, p 0.0231
            ''',
           hint='The standard error is x.std(ddof=1) / np.sqrt(len(x)).',
           hints=['ttest_1samp returns an object with statistic and pvalue attributes.'],
           checks=['x.std(ddof=1)', 'stats.ttest_1samp(x, 500)'],
           starter='''
            import numpy as np
            from scipy import stats

            x = np.array([502.1, 498.4, 495.0, 497.6, 499.9, 494.8, 496.3, 501.0, 493.7, 497.2])
            ''',
           explanation='''The mean is 2.6 g under the label and 2.7 standard errors from 500, giving p = 0.023. With ten
              bags this is moderate evidence of under-filling; a regulator would want a larger sample before acting.'''),
        EX('ex2', 'Paired or unpaired?',
           'See how much the choice of test matters.',
           '''before and after are the reaction times of eight drivers, in hundredths of a second, before and after a
              training course. Print the p-value of the paired test (five decimals) and of the independent-samples
              test (three decimals), in the format shown.''',
           solution='''
            import numpy as np
            from scipy import stats

            before = np.array([82, 75, 90, 68, 77, 85, 72, 80], dtype=float)
            after = np.array([79, 73, 86, 67, 74, 81, 71, 77], dtype=float)
            print(f"paired p {stats.ttest_rel(before, after).pvalue:.5f}, "
                  f"unpaired p {stats.ttest_ind(before, after).pvalue:.3f}")
            ''',
           expected='''
            paired p 0.00042, unpaired p 0.440
            ''',
           hint='ttest_rel is the paired test; ttest_ind treats the two arrays as separate groups.',
           hints=['Each driver appears in both arrays, at the same position.'],
           checks=['stats.ttest_rel(before, after)', 'stats.ttest_ind(before, after)'],
           starter='''
            import numpy as np
            from scipy import stats

            before = np.array([82, 75, 90, 68, 77, 85, 72, 80], dtype=float)
            after = np.array([79, 73, 86, 67, 74, 81, 71, 77], dtype=float)
            ''',
           explanation='''Every driver improved, by 1 to 4 units, so the paired test is decisive (p = 0.0004). The
              drivers differ from each other by up to 22 units, which swamps the improvement in an unpaired
              comparison (p = 0.44). The design, not a preference, determines which test is right: these are paired
              measurements.'''),
        SUMMARY(
            'Every t statistic is an observed difference divided by its standard error.',
            'Use the one-sample test against a fixed value, Welch\'s test for two independent groups, and the paired test for repeated measurements.',
            'Pairing removes variation between subjects and can make a small, consistent effect clearly detectable.',
            'Independence comes from the design; normality matters for small skewed samples, where permutation or rank tests are safer.',
            'Report the difference with its confidence interval, the test, t with its degrees of freedom, and p.',
        ),
    ])

L6 = lesson(
    'inf-l6', 'Power, Effect Size and Practical Significance', 'inf-m2',
    objectives=[
        'Define statistical power and estimate it by simulation and with statsmodels',
        'Compute Cohen\'s d and explain why an effect size must accompany every p-value',
        'Plan the sample size of a study for a given effect, alpha and power',
        'Separate statistical significance from practical importance in large and small samples',
    ],
    prerequisites=[
        'Lessons 4 and 5 of this module',
    ],
    references=[
        ('asa-pvalues', 'Principle 5: a p-value does not measure the size of an effect'),
        ('openintro-ims', 'Section 16.3 and Chapter 20, Power and sample size'),
        ('scipy-ttest-ind', 'ttest_ind'),
        ('statsmodels-anova', 'statsmodels statistics: power and sample size calculations'),
    ],
    blocks=[
        P('''Lesson 4 ended with a route that really was faster by 4 minutes, yet a test on 50 trips missed it. Was
           that bad luck or bad planning? Power analysis answers the question before the data are collected: given
           the size of effect that matters, how many observations does a study need to have a good chance of
           detecting it? And effect sizes answer the opposite worry, the significant result that is too small to
           matter. Together they turn hypothesis testing from a ritual into a tool for decisions.'''),
        H('Effect size: how big, not just whether'),
        P('''A p-value mixes two things: the size of the effect and the amount of data. An effect size separates out
           the first. For a difference in means, the standard choice is Cohen's d, the difference expressed in units
           of the standard deviation.'''),
        F(r'd = \frac{\bar{x}_1 - \bar{x}_2}{s_p}, \qquad s_p = \sqrt{\frac{(n_1-1)s_1^2 + (n_2-1)s_2^2}{n_1+n_2-2}}',
          ('d', 'the standardised difference between the means'),
          ('s_p', 'the pooled standard deviation of the two groups'),
          (r'n_1, n_2', 'the group sizes')),
        P('''Jacob Cohen suggested reading d = 0.2 as small, 0.5 as medium and 0.8 as large, but he also warned that
           these labels are a last resort. Whether an effect matters depends on the field: a d of 0.1 in a blood
           pressure drug taken by millions can save lives, while a d of 0.5 in a marketing test of two button colours
           may not pay for the change. Report the effect in its natural units too: "4 minutes faster" or "7.8 exam
           points" is easier to judge than "d = 0.8".'''),
        H('Power: the chance of detecting a real effect'),
        P('''Power is the probability that a test rejects H0 when a specific alternative is true. It depends on four
           things: the effect size, the sample size, the noise and alpha. The most direct way to see it is to
           simulate: draw many studies from a world where the effect is real, and count how often the test detects
           it.'''),
        CODE('python', '''
            import numpy as np
            from scipy import stats
            from statsmodels.stats.power import TTestIndPower

            rng = np.random.default_rng(30)
            for n in [20, 50, 100]:
                detected = np.mean([stats.ttest_ind(rng.normal(0.5, 1, n), rng.normal(0, 1, n)).pvalue < 0.05
                                    for _ in range(4000)])
                print(f"d=0.5, n={n} per group: power {detected:.3f}")

            analysis = TTestIndPower()
            print(f"statsmodels power n=50: {analysis.power(effect_size=0.5, nobs1=50, alpha=0.05):.3f}")
            ''', result='''
            d=0.5, n=20 per group: power 0.336
            d=0.5, n=50 per group: power 0.697
            d=0.5, n=100 per group: power 0.935
            statsmodels power n=50: 0.697
            ''', run=True, chain=True),
        P('''With 20 per group, a study of a medium effect detects it only a third of the time; two studies in three
           would wrongly report "no significant difference". With 100 per group, power is 94%. The simulation and the
           analytical calculation in statsmodels agree. Lesson 4's route study had a true d of 4 / 6 = 0.67 and 25
           trips per route, which gives a power of about 64%: roughly one study in three like it would miss the effect.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            ns = np.arange(5, 201)
            fig, ax = plt.subplots()
            for d in [0.2, 0.5, 0.8]:
                ax.plot(ns, [analysis.power(effect_size=d, nobs1=n, alpha=0.05) for n in ns], label=f"d = {d}")
            ax.axhline(0.8, color="#9CA3AF", linestyle="--", linewidth=1.5)
            ax.set_xlabel("observations per group")
            ax.set_ylabel("power")
            ax.set_ylim(0, 1.02)
            ax.legend(frameon=False, loc="lower right")
            ''', result='', run=True, chain=True, figure='inf-power-curve'),
        FIG('inf-power-curve', 'Three rising curves of power against observations per group, from 5 to 200. The curve for d = 0.8 passes 0.8 power at about 26 per group, the curve for d = 0.5 at about 64, and the curve for d = 0.2 is still near 0.5 at 200. A dashed horizontal line marks 0.8.',
            '''Power of a two-sample t-test at alpha = 0.05 for small, medium and large effects. The dashed line marks
               the conventional target of 80% power. Small effects need hundreds of observations per group.'''),
        H('Planning a sample size'),
        P('''Turned around, the same calculation gives the sample size needed for a target power. The convention is 80%
           power at alpha = 0.05, which means accepting a one-in-five chance of missing the effect you designed for.'''),
        CODE('python', '''
            print(f"n per group for 80% power at d=0.5: {analysis.solve_power(effect_size=0.5, power=0.8, alpha=0.05):.1f}")
            print(f"n per group for 80% power at d=0.2: {analysis.solve_power(effect_size=0.2, power=0.8, alpha=0.05):.1f}")
            ''', result='''
            n per group for 80% power at d=0.5: 63.8
            n per group for 80% power at d=0.2: 393.4
            ''', run=True, chain=True),
        P('''A medium effect needs 64 per group; a small one needs 394, more than six times as many, because the required
           sample grows with the inverse square of the effect size. That inverse square is why small effects are so
           expensive to study, and why "we'll just run a quick test" usually cannot detect the modest improvements most
           product changes actually produce. The hardest input is the effect size itself. Use the smallest effect that
           would change your decision, not the effect you hope for: designing for an optimistic effect produces an
           underpowered study.'''),
        F(r'n \approx \frac{2\,(z_{1-\alpha/2} + z_{1-\beta})^2}{d^2}',
          (r'z_{1-\alpha/2}', '1.96 for a two-sided test at alpha = 0.05'),
          (r'z_{1-\beta}', '0.84 for 80% power'),
          ('d', 'the effect size to detect; the formula gives about 63 for d = 0.5, close to the exact 63.8')),
        H('The minimum detectable effect'),
        P('''Often the sample size is fixed by budget or by traffic, and the useful question is reversed: with the data
           we can afford, what is the smallest effect we would reliably detect? With 50 per group, at 80% power and
           alpha = 0.05, solve_power(nobs1=50, power=0.8, alpha=0.05) gives d of about 0.57. If the effects that
           matter are smaller than that, the study cannot answer its question, and it is better to know before
           spending the money than after.'''),
        H('Power for proportions'),
        P('''Many experiments compare rates: conversion, churn, defaults. Small differences between rates need very
           large samples. Detecting an increase in conversion from 10% to 11%, a 10% relative improvement, with 80%
           power needs about 14,700 users per group, using statsmodels' proportion_effectsize and NormalIndPower.
           That is why small companies often cannot run informative A/B tests on rare conversions, and why
           experiments on large platforms are planned in weeks of traffic rather than days.'''),
        H('Significant but trivial'),
        P('''With enough data, any difference becomes significant. Two groups of 200,000 users whose mean scores differ by
           0.4 points on a scale with a standard deviation of 15:'''),
        CODE('python', '''
            rng = np.random.default_rng(31)
            x = rng.normal(100.0, 15, 200_000)
            y = rng.normal(100.3, 15, 200_000)
            r = stats.ttest_ind(x, y)
            d = (y.mean() - x.mean()) / np.sqrt((x.var(ddof=1) + y.var(ddof=1)) / 2)
            print(f"difference {y.mean() - x.mean():.3f}, p {r.pvalue:.1e}, Cohen d {d:.3f}")
            ''', result='''
            difference 0.395, p 8.7e-17, Cohen d 0.026
            ''', run=True, chain=True),
        P('''A p-value of 10 to the power -17 sounds overwhelming, but the effect is 0.026 standard deviations, almost
           certainly too small to matter. Large online experiments, national datasets and model logs routinely produce
           results like this. The confidence interval for the difference, here roughly 0.30 to 0.49 points, shows the
           size directly and lets the reader decide whether it matters. Always report it.'''),
        H('Underpowered studies exaggerate'),
        P('''Low power has a less obvious cost. When a study is too small, the only way it can reach significance is
           by observing an unusually large effect, so the significant results it does produce overestimate the truth.
           The simulation runs 20,000 studies of a true effect of d = 0.2 with 50 per group.'''),
        CODE('python', '''
            rng = np.random.default_rng(32)
            estimates, significant = [], []
            for _ in range(20_000):
                a = rng.normal(0.2, 1, 50)
                b = rng.normal(0, 1, 50)
                estimates.append((a.mean() - b.mean()) / np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2))
                significant.append(stats.ttest_ind(a, b).pvalue < 0.05)
            estimates, significant = np.array(estimates), np.array(significant)
            print(f"power {significant.mean():.3f}; mean d, all studies {estimates.mean():.3f}; "
                  f"mean d, significant studies {estimates[significant].mean():.3f}")
            ''', result='''
            power 0.167; mean d, all studies 0.202; mean d, significant studies 0.499
            ''', run=True, chain=True),
        P('''Across all studies the estimates average the true 0.2. Only 17% reach significance, and those average
           0.50, two and a half times the real effect. If only significant studies are published or acted on, the
           field, or the company, believes in an effect far larger than reality, and later, larger studies
           "fail to replicate" it. Adequate power is the cure, and so is reporting every result, significant or not.'''),
        H('Not significant, but possibly important'),
        P('''The opposite case is just as common and more dangerous. A small pilot study of a new treatment finds a
           promising effect with p = 0.20. "No significant effect" is the wrong summary. The right one comes from the
           interval: if it runs from a small harm to a large benefit, the study was too small to tell, and the
           conclusion is "inconclusive; a larger study is needed", not "the treatment does not work". Many useful
           interventions have been abandoned because an underpowered study was read as a negative result.'''),
        TABLE(['Result', 'Effect size', 'What to conclude'], [
            ['Significant', 'Large enough to matter', 'Evidence of an important effect'],
            ['Significant', 'Too small to matter', 'A real but unimportant effect; usually large samples'],
            ['Not significant', 'Interval includes important values', 'Inconclusive; likely underpowered'],
            ['Not significant', 'Interval excludes important values', 'Evidence that any effect is too small to matter'],
        ]),
        P('''The last row is the only one that supports "no meaningful effect", and it requires a narrow interval
           around zero, which takes a large study. Formal versions of this idea, called equivalence tests, test
           whether an effect lies within a margin you declare unimportant.'''),
        H('A power checklist'),
        LIST(
            'Write down the decision the study informs and the smallest effect that would change it, in natural units.',
            'Estimate the noise, the standard deviation or the baseline rate, from past data or a small pilot.',
            'Fix alpha and the target power before collecting data; 0.05 and 80% are conventions, not laws, and costly mistakes justify stricter values.',
            'Compute the sample size, add a margin for dropouts and missing data, and check that it is affordable.',
            'If it is not affordable, change the design: pair the measurements, reduce noise, choose a more sensitive metric, or accept that the study can only detect larger effects and say so in advance.',
            'Record the plan, including the analysis, before the data arrive.',
        ),
        P('''This list takes an hour and prevents the most expensive outcome in applied statistics: a study that runs for
           months and ends with an answer that cannot be interpreted, however carefully it was analysed.'''),
        H('Power in machine learning experiments'),
        P('''The same logic applies when comparing models. A test set of 500 cases cannot reliably detect a one-point
           improvement in accuracy, and an A/B test of a recommendation model needs a power calculation on the
           business metric before it starts. Fix the sample size in advance and do not stop the experiment as soon
           as the result looks good: repeatedly checking and stopping at the first significant result inflates the
           false positive rate well beyond alpha.'''),
        H('Common mistakes'),
        LIST(
            'Reporting a p-value without an effect size or confidence interval.',
            'Concluding "no effect" from a non-significant, underpowered study.',
            'Planning a sample size around the effect you hope for rather than the smallest effect that matters.',
            'Celebrating a tiny but significant effect from a huge sample.',
            'Stopping an experiment early because the result crossed p < 0.05.',
            'Trusting the effect size of a small significant study; it is probably an overestimate.',
            'Ignoring the minimum detectable effect when the sample size is fixed by budget.',
        ),
        EX('ex1', 'Cohen\'s d',
           'Compute a standardised effect size.',
           '''g1 and g2 hold the scores of two groups of eight. Compute the pooled standard deviation
              sqrt(((n1 - 1) s1^2 + (n2 - 1) s2^2) / (n1 + n2 - 2)), with variances using ddof=1, and Cohen's d as
              (mean of g1 - mean of g2) / pooled sd. Print both in the format shown.''',
           solution='''
            import numpy as np

            g1 = np.array([71, 68, 75, 80, 66, 73, 77, 70], dtype=float)
            g2 = np.array([65, 62, 70, 68, 60, 66, 71, 64], dtype=float)
            sp = np.sqrt(((len(g1) - 1) * g1.var(ddof=1) + (len(g2) - 1) * g2.var(ddof=1)) / (len(g1) + len(g2) - 2))
            print(f"pooled sd {sp:.3f}, Cohen's d {(g1.mean() - g2.mean()) / sp:.3f}")
            ''',
           expected='''
            pooled sd 4.272, Cohen's d 1.580
            ''',
           hint='g1.var(ddof=1) is the sample variance of the first group.',
           hints=['With equal group sizes the pooled variance is just the average of the two variances.'],
           checks=['var(ddof=1)', 'len(g1) + len(g2) - 2', '/ sp'],
           starter='''
            import numpy as np

            g1 = np.array([71, 68, 75, 80, 66, 73, 77, 70], dtype=float)
            g2 = np.array([65, 62, 70, 68, 60, 66, 71, 64], dtype=float)
            ''',
           explanation='''The groups differ by 1.58 pooled standard deviations, a very large effect. With only eight
              per group the estimate itself is uncertain; a confidence interval for d would be wide.'''),
        EX('ex2', 'How many participants?',
           'Plan a study before collecting data.',
           '''A training programme is worth rolling out only if it improves scores by at least d = 0.3. Use
              TTestIndPower().solve_power with effect_size=0.3, power=0.8 and alpha=0.05 to find the number per group,
              and print it with one decimal and rounded up to a whole person, in the format shown.''',
           solution='''
            import numpy as np
            from statsmodels.stats.power import TTestIndPower

            n = TTestIndPower().solve_power(effect_size=0.3, power=0.8, alpha=0.05)
            print(f"n per group: {n:.1f}, round up to {int(np.ceil(n))}")
            ''',
           expected='''
            n per group: 175.4, round up to 176
            ''',
           hint='solve_power finds whichever argument you leave out; here that is nobs1.',
           hints=['np.ceil rounds up; wrap it in int() to print a whole number.'],
           checks=['solve_power(effect_size=0.3, power=0.8, alpha=0.05)', 'np.ceil(n)'],
           starter='''
            import numpy as np
            from statsmodels.stats.power import TTestIndPower
            ''',
           explanation='''About 176 participants per group, 352 in total, give an 80% chance of detecting an effect of
              0.3 standard deviations. Round sample sizes up, never down, and add a margin for people who drop out.'''),
        SUMMARY(
            'An effect size, such as Cohen\'s d or the difference in natural units, says how big an effect is; a p-value does not.',
            'Power is the probability of detecting a real effect; it grows with the effect size and the sample size.',
            'Plan sample sizes for the smallest effect that would change your decision, usually at 80% power.',
            'Huge samples make trivial effects significant; small samples make important effects invisible.',
            'Only a narrow interval around zero supports the conclusion that an effect is negligible.',
        ),
    ])

LESSONS = [L4, L5, L6]

QUIZ = quiz('inf-m2-quiz', 'Module 2 quiz: Hypothesis testing', 'inf-m2', difficulty='Intermediate', minutes=12, questions=[
    Q('mcq', 'What is a p-value?',
      ['The probability that the null hypothesis is true', 'The probability, assuming the null hypothesis is true, of a result at least as extreme as the one observed',
       'The probability that the result is due to chance', 'The size of the effect'], 1,
      '''It is computed under H0. It is not a probability about H0 itself.''',
      ('asa-pvalues', 'Principles 1 and 2')),
    Q('scenario', '''A pilot study of 15 patients per group finds a promising improvement with p = 0.21. A manager writes
       "the treatment does not work". What is the best response?''',
      ['Agree; p is above 0.05', 'The study was likely underpowered; the result is inconclusive, and the confidence interval should guide the next step',
       'Lower alpha to 0.01', 'Switch to a one-sided test to get p = 0.105'],
      1, '''A non-significant result from a small study is compatible with both no effect and a useful one.''',
      ('asa-pvalues', 'Principle 5 and 6')),
    Q('true-false', 'True or false: when the null hypothesis is true and the test\'s assumptions hold, p-values are spread evenly between 0 and 1.',
      ['True', 'False'], 0,
      '''That uniformity is why a threshold of 0.05 gives a 5% false positive rate under H0.''',
      ('openintro-ims', 'Hypothesis testing')),
    Q('math', 'If 10 independent tests are run at alpha = 0.05 and no effects exist, what is the chance of at least one false positive?',
      ['about 0.40', 'about 0.05', 'about 0.50', 'about 0.10'], 0,
      '''1 - 0.95^10 = 1 - 0.599 = 0.401.''',
      ('openintro-ims', 'Multiple comparisons')),
    Q('mcq', 'Blood pressure is measured on the same 20 patients before and after treatment. Which test fits?',
      ['Welch two-sample t-test', 'Paired t-test', 'One-way ANOVA', 'F-test for variances'], 1,
      '''Each patient contributes two linked measurements, so the analysis must use the within-patient differences.''',
      ('scipy-ttest-rel', 'ttest_rel')),
    Q('code-output', 'Which statement about the two printed p-values is correct?',
      ['Both test the same hypothesis in the same way, so they must be equal', 'The first uses Student\'s pooled variance; the second is Welch\'s test, which does not assume equal variances',
       'The second is a paired test', 'The first is one-sided'], 1,
      '''ttest_ind pools variances by default; equal_var=False gives Welch's test.''',
      ('scipy-ttest-ind', 'equal_var parameter'),
      code='''
        from scipy import stats
        print(stats.ttest_ind(a, b).pvalue)
        print(stats.ttest_ind(a, b, equal_var=False).pvalue)
        '''),
    Q('scenario', '''An online experiment with 400,000 users finds a significant increase in time on page (p < 0.0001) of
       0.3 seconds on a mean of 95 seconds. What should the report emphasise?''',
      ['That the result is highly significant', 'The size of the effect and its interval, and whether 0.3 seconds matters to the business',
       'That the experiment should be repeated with fewer users', 'That the p-value proves causation'],
      1, '''With huge samples, tiny effects are significant. Practical importance is judged from the effect size.''',
      ('asa-pvalues', 'Principle 5')),
    Q('math', 'Two groups have means 52 and 48 and a pooled standard deviation of 8. What is Cohen\'s d?',
      ['0.5', '4', '0.25', '2'], 0,
      '''d = (52 - 48) / 8 = 0.5, a medium effect by Cohen's labels.''',
      ('openintro-ims', 'Effect size')),
    Q('mcq', 'Roughly how does the required sample size change if the effect to detect is halved, with alpha and power fixed?',
      ['It doubles', 'It roughly quadruples', 'It halves', 'It stays the same'], 1,
      '''n is proportional to 1 / d squared, so halving d multiplies n by about four.''',
      ('statsmodels-anova', 'Power and sample size')),
    Q('find-the-bug', 'What is wrong with this analysis plan?',
      ['Nothing', 'Checking repeatedly and stopping at the first p < 0.05 inflates the false positive rate well above 5%',
       'The test should be one-sided', 'Daily checks reduce power'],
      1, '''Optional stopping gives the noise many chances to cross the threshold. Fix the sample size in advance or use
       a sequential design built for interim looks.''',
      ('asa-pvalues', 'Principle 4: full reporting and transparency'),
      code='''
        for day in range(1, 31):
            collect_more_data()
            if ttest(control, variant).pvalue < 0.05:
                print("Ship it!"); break
        '''),
])
