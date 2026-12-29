"""Statistical Inference and Testing, module 3: Comparing groups, association, and bias and variance."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('inf-m3', 'Comparing Groups and Measuring Association')

L7 = lesson(
    'inf-l7', 'The F-Test and One-Way ANOVA', 'inf-m3',
    objectives=[
        'Explain ANOVA as a comparison of variation between groups with variation within groups',
        'Compute the F statistic by hand and with scipy.stats.f_oneway and statsmodels',
        'Follow a significant ANOVA with Tukey\'s honestly significant difference test',
        'Use the F-test for two variances, check ANOVA\'s assumptions, and know the rank-based alternative',
    ],
    prerequisites=[
        'Module 2 of this course: hypothesis tests and t-tests',
        'pandas groupby',
    ],
    references=[
        ('nist-anova', '7.4.3 Are the means equal?'),
        ('nist-ftest', '1.3.5.9 F-test for equality of two variances'),
        ('scipy-f-oneway', 'f_oneway'),
        ('statsmodels-anova', 'ANOVA with anova_lm'),
        ('openintro-ims', 'Chapter 22, Inference for comparing many means'),
    ],
    blocks=[
        P('''An agricultural cooperative in the Senegal River valley tests three treatments on rice plots: no
           fertiliser, an organic compost and a mineral fertiliser, eight plots each. Are the mean yields different?
           Running a t-test for every pair is tempting, but with three groups that is three tests, with five groups
           ten, and lesson 4 showed what many tests do to the false positive rate. Analysis of variance, ANOVA,
           answers the overall question with one test. Its idea, due to Ronald Fisher in the 1920s, is to compare
           two estimates of variation. The data in this lesson are synthetic.'''),
        H('Why not a t-test for every pair?'),
        P('''With k groups there are k (k - 1) / 2 pairs: 3 for three groups, 10 for five, 45 for ten. Testing each pair
           at alpha = 0.05 inflates the chance of at least one false positive. With five groups and no real
           differences, ten independent tests would give 1 - 0.95 to the power 10, about 40%; the pairwise tests are not
           fully independent, but the inflation is of that order. ANOVA asks the overall question once, at the
           stated alpha, and post-hoc tests then compare pairs with a correction built in.'''),
        H('The idea: two kinds of variation'),
        P('''If the treatments made no difference, the three group means would differ only by sampling noise, and the
           spread between group means would be about what the spread within each group predicts. If the treatments
           do matter, the group means will be further apart than within-group noise can explain. ANOVA measures both
           kinds of variation and takes their ratio.'''),
        F(r'\mathrm{SSB} = \sum_{j=1}^{k} n_j(\bar{x}_j - \bar{x})^2, \qquad \mathrm{SSW} = \sum_{j=1}^{k}\sum_{i=1}^{n_j}(x_{ij} - \bar{x}_j)^2',
          ('SSB', 'the between-group sum of squares: how far the group means lie from the overall mean'),
          ('SSW', 'the within-group sum of squares: how far observations lie from their own group mean'),
          (r'\bar{x}_j, \bar{x}', 'the mean of group j and the overall mean'),
          (r'k, n_j', 'the number of groups and the size of group j')),
        F(r'F = \frac{\mathrm{SSB} / (k-1)}{\mathrm{SSW} / (N-k)}',
          ('F', 'the ratio of the between-group mean square to the within-group mean square'),
          ('k - 1, N - k', 'the degrees of freedom of the numerator and the denominator; N is the total number of observations')),
        P('''Under the null hypothesis that all group means are equal, F follows an F distribution and is typically
           around 1. A large F means the group means are further apart than noise explains. The p-value is the share
           of that F distribution beyond the observed value.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from scipy import stats

            rng = np.random.default_rng(40)
            yields = pd.DataFrame({
                "fertiliser": np.repeat(["none", "organic", "mineral"], 8),
                "tonnes_per_ha": np.concatenate([rng.normal(4.0, 0.5, 8), rng.normal(4.6, 0.5, 8),
                                                 rng.normal(5.1, 0.5, 8)]).round(2),
            })
            summary = yields.groupby("fertiliser", sort=False)["tonnes_per_ha"].agg(["mean", "std", "count"])
            print(summary.round(3).reset_index().to_string(index=False))

            names = ["none", "organic", "mineral"]
            groups = [yields.loc[yields.fertiliser == n, "tonnes_per_ha"].to_numpy() for n in names]
            grand = yields["tonnes_per_ha"].mean()
            ssb = sum(len(g) * (g.mean() - grand) ** 2 for g in groups)
            ssw = sum(((g - g.mean()) ** 2).sum() for g in groups)
            k, N = len(groups), len(yields)
            F = (ssb / (k - 1)) / (ssw / (N - k))
            print(f"SSB {ssb:.3f}  SSW {ssw:.3f}  F {F:.2f}  p {stats.f.sf(F, k - 1, N - k):.2e}")
            r = stats.f_oneway(*groups)
            print(f"f_oneway F {r.statistic:.2f} p {r.pvalue:.2e}")
            ''', result='''
            fertiliser  mean   std  count
                  none 3.795 0.479      8
               organic 4.365 0.316      8
               mineral 5.272 0.246      8
            SSB 8.884  SSW 2.725  F 34.23  p 2.46e-07
            f_oneway F 34.23 p 2.46e-07
            ''', run=True, chain=True),
        P('''The between-group mean square is 8.884 / 2 = 4.44 tonnes squared; the within-group mean square is
           2.725 / 21 = 0.13. Their ratio, 34.2, is enormous for an F distribution with 2 and 21 degrees of freedom,
           and p = 2.5 × 10^-7. The fertiliser treatments do not all give the same mean yield. The manual
           calculation and SciPy agree exactly.'''),
        H('The ANOVA table'),
        P('''Statistical software usually reports ANOVA as a table with one row for the factor and one for the
           residual (within-group) variation. statsmodels builds it from a linear model, which is a reminder that
           ANOVA is a special case of linear regression with a categorical predictor.'''),
        CODE('python', '''
            import statsmodels.formula.api as smf
            from statsmodels.stats.anova import anova_lm

            fit = smf.ols("tonnes_per_ha ~ C(fertiliser)", data=yields).fit()
            print(anova_lm(fit).round(4).to_string())
            ''', result='''
                             df  sum_sq  mean_sq        F  PR(>F)
            C(fertiliser)   2.0  8.8839   4.4419  34.2297     0.0
            Residual       21.0  2.7251   0.1298      NaN     NaN
            ''', run=True, chain=True),
        P('''The columns are the ones you computed by hand: degrees of freedom, sums of squares, mean squares (sum of
           squares divided by degrees of freedom), F and its p-value, which rounds to 0.0 at four decimals. A useful
           effect size comes straight from the table: eta squared, SSB divided by the total sum of squares, is
           8.88 / 11.61 = 0.77, so the treatment accounts for about three quarters of the variation in yield between
           these plots.'''),
        H('Effect sizes for ANOVA'),
        P('''Eta squared is easy to compute but biased upwards in small samples, because even pure noise produces some
           between-group variation. Omega squared corrects for this and is the better choice for reporting:
           (SSB - (k - 1) × MSW) / (SST + MSW), where MSW is the within-group mean square and SST the total sum of
           squares. For the fertiliser trial it gives (8.884 - 2 × 0.130) / (11.609 + 0.130), about 0.73, slightly
           below eta squared's 0.77. Either way, the size of the effect should be reported next to F and p, ideally
           with the group means and their differences in tonnes per hectare, which are what a farmer can act on.'''),
        H('Which groups differ? Tukey\'s HSD'),
        P('''A significant F says that not all means are equal; it does not say which differ. Post-hoc tests answer
           that while controlling the family-wise error rate across all pairs. Tukey's honestly significant difference
           test is the standard choice when every pair is of interest.'''),
        CODE('python', '''
            tukey = stats.tukey_hsd(*groups)
            ci = tukey.confidence_interval(0.95)
            for i in range(3):
                for j in range(i + 1, 3):
                    print(f"{names[j]} - {names[i]}: difference {tukey.statistic[j, i]:.3f}, "
                          f"95% CI [{ci.low[j, i]:.3f}, {ci.high[j, i]:.3f}], p {tukey.pvalue[j, i]:.4f}")
            ''', result='''
            organic - none: difference 0.570, 95% CI [0.116, 1.024], p 0.0124
            mineral - none: difference 1.478, 95% CI [1.024, 1.931], p 0.0000
            mineral - organic: difference 0.907, 95% CI [0.454, 1.361], p 0.0002
            ''', run=True, chain=True),
        P('''All three pairs differ. Organic compost adds about 0.57 tonnes per hectare over no fertiliser, with an
           interval from 0.12 to 1.02, and mineral fertiliser adds about 0.91 over compost. These intervals are
           adjusted for making three comparisons, so they are wider than three separate t intervals would be. For a
           decision, the cooperative would weigh these gains against the cost of each fertiliser and its effect on the
           soil over several seasons, which a single trial cannot show.'''),
        H('Assumptions and alternatives'),
        LIST(
            'Independent observations within and between groups; plots must not share treatments or influence each other.',
            'Roughly normal residuals within each group, less important with larger groups.',
            'Similar variances across groups. Levene\'s test checks this; Welch\'s ANOVA (available in several libraries) relaxes it.',
        ),
        CODE('python', '''
            print(f"Levene p {stats.levene(*groups).pvalue:.3f}")
            print(f"Kruskal-Wallis p {stats.kruskal(*groups).pvalue:.4f}")
            ''', result='''
            Levene p 0.536
            Kruskal-Wallis p 0.0002
            ''', run=True, chain=True),
        P('''Levene's test finds no evidence of unequal variances (p = 0.54), although with eight plots per group it
           has little power, so the sample standard deviations themselves, from 0.25 to 0.48, are worth a look. The
           Kruskal-Wallis test is the rank-based alternative to one-way ANOVA, the many-group analogue of the
           Mann-Whitney test, and it agrees that the groups differ. When the two agree, report ANOVA with its effect
           sizes; when they disagree, investigate outliers and skew before trusting either.'''),
        H('The F-test for two variances'),
        P('''The F distribution also compares two variances directly. A factory has two filling machines with the same
           average fill; is one less consistent than the other? The statistic is the ratio of the two sample
           variances.'''),
        F(r'F = \frac{s_B^2}{s_A^2}, \qquad \mathrm{df} = (n_B - 1,\; n_A - 1)',
          (r's_A^2, s_B^2', 'the sample variances of the two machines'),
          ('df', 'the numerator and denominator degrees of freedom')),
        CODE('python', '''
            rng = np.random.default_rng(41)
            machine_a = rng.normal(250, 2.0, 20).round(2)        # fill in millilitres
            machine_b = rng.normal(250, 3.5, 20).round(2)
            F2 = machine_b.var(ddof=1) / machine_a.var(ddof=1)
            p2 = 2 * min(stats.f.sf(F2, 19, 19), stats.f.cdf(F2, 19, 19))
            print(f"sd A {machine_a.std(ddof=1):.3f} sd B {machine_b.std(ddof=1):.3f} F {F2:.3f} two-sided p {p2:.4f}")
            ''', result='''
            sd A 1.952 sd B 3.262 F 2.793 two-sided p 0.0305
            ''', run=True, chain=True),
        P('''Machine B's variance is 2.8 times machine A's, and p = 0.03 says a ratio this far from 1 would be unusual if
           the machines were equally consistent. The two-sided p-value doubles the smaller tail, because a ratio far
           below 1 would also be evidence. The F-test for variances is very sensitive to non-normal data, much more
           than the t-test is, so for skewed measurements prefer Levene's test, which is robust to that.'''),
        WARN('''ANOVA on observational groups has the same limitation as a t-test: it detects differences in means, not
                their causes. The fertiliser trial can claim causation only because treatments were assigned to
                plots at random, which spreads soil quality and water access evenly across the groups.'''),
        H('Designing a fair trial'),
        P('''ANOVA can only be as good as the design that produced the data. Three principles, also due to Fisher,
           make a comparison trustworthy. Randomisation: assign treatments to plots by a random draw, so that
           differences in soil, water and slope are spread evenly and cannot masquerade as treatment effects.
           Replication: use several plots per treatment, because a single plot per group gives no estimate of
           within-group variation and therefore no F. Blocking: if the field has a known gradient, such as distance
           from the river, divide it into blocks of similar plots and randomise the treatments within each block; the
           analysis then removes the block-to-block variation, which makes treatment differences easier to see.'''),
        H('Reporting an ANOVA'),
        P('''A complete report names the test, the degrees of freedom, F, p and an effect size, then the follow-up
           comparisons with their intervals: "Mean yield differed between treatments (one-way ANOVA,
           F(2, 21) = 34.2, p < 0.001, omega squared = 0.73). Tukey comparisons: organic compost +0.57 t/ha over no
           fertiliser (95% CI 0.12 to 1.02), mineral fertiliser +0.91 t/ha over compost (0.45 to 1.36)." Include the
           group means and standard deviations in a table, and say how plots were assigned to treatments and
           whether any plots were lost during the season, and why.'''),
        H('Beyond one factor'),
        P('''Real trials often vary more than one thing: fertiliser and irrigation, or treatment and region. Two-way
           ANOVA handles two factors at once and can test their interaction, whether the effect of fertiliser depends
           on irrigation. In statsmodels it is the same model with another term, for example
           "tonnes_per_ha ~ C(fertiliser) * C(irrigation)". Interactions need balanced designs and enough plots in
           every combination; plan them before planting, not after harvest.'''),
        H('Common mistakes'),
        LIST(
            'Running every pairwise t-test instead of ANOVA followed by a post-hoc test.',
            'Concluding from a significant F that every group differs from every other.',
            'Using the F-test for variances on skewed data.',
            'Ignoring unequal group variances in a design with unequal group sizes, where ANOVA is most sensitive to them.',
            'Treating an observational comparison of groups as a controlled experiment.',
            'Reporting F and p without the group means, their differences and an effect size.',
        ),
        EX('ex1', 'ANOVA by hand',
           'Compute the sums of squares and F, then check with SciPy.',
           '''g holds three groups of five measurements. Compute the overall mean, SSB, SSW and
              F = (SSB / (k - 1)) / (SSW / (N - k)). Print SSB, SSW and F, then the statistic and p-value from
              stats.f_oneway(*g), in the format shown.''',
           solution='''
            import numpy as np
            from scipy import stats

            g = [np.array([23.0, 25.0, 21.0, 24.0, 22.0]),
                 np.array([27.0, 29.0, 26.0, 30.0, 28.0]),
                 np.array([24.0, 26.0, 25.0, 23.0, 27.0])]
            allv = np.concatenate(g)
            grand = allv.mean()
            k, N = len(g), len(allv)
            ssb = sum(len(x) * (x.mean() - grand) ** 2 for x in g)
            ssw = sum(((x - x.mean()) ** 2).sum() for x in g)
            F = (ssb / (k - 1)) / (ssw / (N - k))
            print(f"SSB {ssb:.2f}, SSW {ssw:.2f}, F {F:.3f}")
            r = stats.f_oneway(*g)
            print(f"f_oneway F {r.statistic:.3f}, p {r.pvalue:.4f}")
            ''',
           expected='''
            SSB 63.33, SSW 30.00, F 12.667
            f_oneway F 12.667, p 0.0011
            ''',
           hint='The group means are 23, 28 and 25, and the overall mean is 25.33.',
           hints=['SSB weights each squared deviation of a group mean by the group size.',
                  'With 3 groups and 15 values, the degrees of freedom are 2 and 12.'],
           checks=['len(x) * (x.mean() - grand) ** 2', '((x - x.mean()) ** 2).sum()', 'stats.f_oneway(*g)'],
           starter='''
            import numpy as np
            from scipy import stats

            g = [np.array([23.0, 25.0, 21.0, 24.0, 22.0]),
                 np.array([27.0, 29.0, 26.0, 30.0, 28.0]),
                 np.array([24.0, 26.0, 25.0, 23.0, 27.0])]
            ''',
           explanation='''Each group has a within-group sum of squares of 10, so SSW is 30. The group means sit 2.33,
              2.67 and 0.33 from the overall mean, giving SSB of 63.3. F = 31.67 / 2.5 = 12.7, p = 0.001.'''),
        EX('ex2', 'Are two machines equally consistent?',
           'Run an F-test for two variances.',
           '''a and b hold fill volumes from two machines. Compute F = variance of b / variance of a (ddof=1) and the
              two-sided p-value 2 * min(stats.f.sf(F, dfn, dfd), stats.f.cdf(F, dfn, dfd)), with dfn = len(b) - 1 and
              dfd = len(a) - 1. Print F with two decimals and p with four.''',
           solution='''
            import numpy as np
            from scipy import stats

            a = np.array([10.02, 9.98, 10.01, 9.99, 10.03, 9.97, 10.00, 10.02])
            b = np.array([10.05, 9.94, 10.08, 9.93, 10.06, 9.96, 10.02, 9.95])
            F = b.var(ddof=1) / a.var(ddof=1)
            dfn, dfd = len(b) - 1, len(a) - 1
            p = 2 * min(stats.f.sf(F, dfn, dfd), stats.f.cdf(F, dfn, dfd))
            print(f"F {F:.2f}, two-sided p {p:.4f}")
            ''',
           expected='''
            F 8.09, two-sided p 0.0132
            ''',
           hint='stats.f.sf gives the upper tail and stats.f.cdf the lower tail.',
           hints=['Doubling the smaller tail gives a two-sided p-value.'],
           checks=['b.var(ddof=1) / a.var(ddof=1)', 'stats.f.sf(F, dfn, dfd)', 'stats.f.cdf(F, dfn, dfd)'],
           starter='''
            import numpy as np
            from scipy import stats

            a = np.array([10.02, 9.98, 10.01, 9.99, 10.03, 9.97, 10.00, 10.02])
            b = np.array([10.05, 9.94, 10.08, 9.93, 10.06, 9.96, 10.02, 9.95])
            ''',
           explanation='''Machine b's variance is about eight times machine a's, and p = 0.013 makes equal consistency
              implausible. Both machines average close to 10.0, so a test of means would miss the problem entirely.'''),
        SUMMARY(
            'ANOVA compares variation between group means with variation within groups; their ratio is F.',
            'A significant F says not all means are equal; Tukey\'s HSD then finds which pairs differ, with adjusted intervals.',
            'Eta squared, SSB divided by the total sum of squares, measures how much variation the factor explains.',
            'Check independence and variances; Kruskal-Wallis is the rank-based alternative.',
            'The F-test for two variances is sensitive to non-normality; Levene\'s test is more robust.',
        ),
    ])

L8 = lesson(
    'inf-l8', 'Covariance, Correlation and Testing Association', 'inf-m3',
    objectives=[
        'Compute covariance and Pearson\'s correlation by hand and explain what each measures',
        'Test a correlation and give a confidence interval for it',
        'Choose Spearman\'s rank correlation for monotonic or outlier-prone relationships',
        'Recognise how outliers, non-linearity and confounders make correlations mislead, and why correlation is not causation',
    ],
    prerequisites=[
        'Lessons 4 to 7 of this course',
        'Statistics for ML: correlation versus causation (an introduction)',
    ],
    references=[
        ('scipy-pearsonr', 'pearsonr, including its confidence_interval method'),
        ('scipy-stats', 'spearmanr'),
        ('openintro-ims', 'Chapter 7, Linear regression with a single predictor: correlation'),
        ('seaborn-relational', 'Visualizing statistical relationships'),
    ],
    blocks=[
        P('''Do students who study more score higher? Do districts with more clinics have lower infant mortality? Does a
           feature move with the target? Questions about association between two numeric variables are everywhere in
           data work, and so are the ways of answering them wrongly. This lesson builds covariance and correlation
           from their definitions, tests them, and then spends most of its time on the three ways a correlation
           misleads: outliers, curves and hidden third variables.'''),
        H('Covariance: moving together'),
        P('''For each observation, multiply how far x is from its mean by how far y is from its mean. When both are
           above or both below their means, the product is positive; when one is above and the other below, negative.
           The covariance averages these products.'''),
        F(r'\mathrm{cov}(x, y) = \frac{1}{n-1}\sum_{i=1}^{n}(x_i - \bar{x})(y_i - \bar{y})',
          (r'\bar{x}, \bar{y}', 'the means of x and y'),
          ('n - 1', 'the same correction as for the sample variance; the covariance of x with itself is its variance')),
        P('''The sign of the covariance says whether the variables tend to move together or in opposite directions.
           Its size is hard to read, because it depends on the units: measure study time in minutes instead of hours
           and the covariance becomes sixty times larger, while the relationship is unchanged.'''),
        H('Correlation: covariance without units'),
        F(r'r = \frac{\mathrm{cov}(x, y)}{s_x\, s_y}',
          ('r', 'Pearson\'s correlation coefficient, between -1 and 1'),
          (r's_x, s_y', 'the sample standard deviations of x and y')),
        P('''Dividing by both standard deviations removes the units. r = 1 means the points lie exactly on a rising
           straight line, r = -1 on a falling one, and r = 0 means no linear relationship. r squared is the share of
           the variance of y that a straight line in x explains, which links correlation to the regression course.
           The data below are synthetic: weekly study hours and exam scores for 60 students.'''),
        CODE('python', '''
            import numpy as np
            from scipy import stats

            rng = np.random.default_rng(50)
            hours = rng.uniform(0, 10, 60).round(1)
            score = (45 + 4.2 * hours + rng.normal(0, 8, 60)).round(1)

            cov = np.cov(hours, score, ddof=1)[0, 1]
            r_manual = cov / (hours.std(ddof=1) * score.std(ddof=1))
            pr = stats.pearsonr(hours, score)
            print(f"cov {cov:.2f}  r by hand {r_manual:.3f}  pearsonr {pr.statistic:.3f} p {pr.pvalue:.1e}")
            ci = pr.confidence_interval(0.95)
            print(f"95% CI [{ci.low:.3f}, {ci.high:.3f}]")
            ''', result='''
            cov 30.28  r by hand 0.825  pearsonr 0.825 p 5.0e-16
            95% CI [0.723, 0.892]
            ''', run=True, chain=True),
        P('''A correlation of 0.83 is strong: study hours explain about 0.83 squared, 68%, of the variation in scores in
           this simulated class. pearsonr tests the null hypothesis that the population correlation is zero, which
           this sample rejects overwhelmingly. The confidence interval, from 0.72 to 0.89, is more informative: it
           shows how strong the relationship plausibly is. With small samples, correlation intervals are
           surprisingly wide; with 10 points, an observed r of 0.6 is compatible with anything from a weak to a very
           strong relationship.'''),
        H('Testing a correlation'),
        P('''The p-value that pearsonr reports comes from a t statistic. Under the null hypothesis of zero population
           correlation, and for roughly normal data, the statistic below follows a t distribution with n - 2 degrees
           of freedom. Two degrees of freedom are used because a straight line has two parameters.'''),
        F(r't = \frac{r\sqrt{n-2}}{\sqrt{1-r^2}}',
          ('r', 'the sample correlation'),
          ('n - 2', 'the degrees of freedom')),
        P('''The formula shows why sample size matters so much. With n = 10, r must exceed about 0.63 to be significant
           at 0.05; with n = 100, about 0.20; with n = 10,000, about 0.02. In a large dataset, almost every pair of
           variables is "significantly" correlated, and the size of r, not its p-value, is what deserves attention.'''),
        H('Spearman\'s rank correlation'),
        P('''Spearman's coefficient is simply Pearson's correlation applied to the ranks of the data: replace each
           value by its position in sorted order, then correlate the positions. It equals 1 whenever y always increases
           with x, however curved the relationship, and it is barely affected by a single extreme value, because an
           extreme value is just the largest rank. It suits ordinal data such as survey ratings, and skewed variables
           such as incomes. The price is that it ignores the size of the differences, so for clean, linear data
           Pearson's r is slightly more powerful.'''),
        H('Three ways a correlation misleads'),
        P('''The next code block builds three small datasets. In the first, y is an exact function of x, but a
           curved one. In the second, x and y are unrelated, apart from one extreme point. In the third, two
           quantities both depend on a third.'''),
        CODE('python', '''
            x_curve = np.linspace(-3, 3, 61)
            y_curve = x_curve ** 2
            print(f"y = x^2: pearson {stats.pearsonr(x_curve, y_curve).statistic:.3f}")
            x_exp = np.linspace(0, 5, 50)
            print(f"y = exp(x): pearson {stats.pearsonr(x_exp, np.exp(x_exp)).statistic:.3f}, "
                  f"spearman {stats.spearmanr(x_exp, np.exp(x_exp)).statistic:.3f}")

            rng = np.random.default_rng(51)
            a = rng.normal(0, 1, 30)
            b = rng.normal(0, 1, 30)
            print(f"no relation: r {stats.pearsonr(a, b).statistic:.3f}")
            a_out, b_out = np.append(a, 12), np.append(b, 12)
            print(f"plus one outlier: r {stats.pearsonr(a_out, b_out).statistic:.3f}, "
                  f"spearman {stats.spearmanr(a_out, b_out).statistic:.3f}")
            ''', result='''
            y = x^2: pearson 0.000
            y = exp(x): pearson 0.854, spearman 1.000
            no relation: r -0.237
            plus one outlier: r 0.767, spearman -0.158
            ''', run=True, chain=True),
        LIST(
            'A perfect but curved relationship, y = x squared, has a Pearson correlation of exactly zero, because the rising and falling halves cancel. r measures linear association only.',
            'For y = exp(x), which always increases, Pearson gives 0.85 while Spearman\'s rank correlation gives exactly 1. Spearman correlates the ranks, so it measures any monotonic relationship.',
            'Thirty unrelated points have r = -0.24, and adding one extreme point at (12, 12) drags r up to 0.77. Spearman, based on ranks, barely moves (-0.16).',
        ),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fig, axes = plt.subplots(1, 3, figsize=(9, 2.9))
            axes[0].scatter(hours, score, s=14)
            axes[0].set_title("linear, r = 0.83")
            axes[1].scatter(x_curve, y_curve, s=14)
            axes[1].set_title("curved, r = 0.00")
            axes[2].scatter(a_out, b_out, s=14)
            axes[2].set_title("one outlier, r = 0.77")
            fig.tight_layout()
            ''', result='', run=True, chain=True, figure='inf-correlation'),
        FIG('inf-correlation', 'Three scatter plots. Left: points rising along a clear straight band, titled linear, r = 0.83. Middle: points on a perfect U-shaped parabola, titled curved, r = 0.00. Right: a shapeless cloud of points near the origin and one isolated point far to the upper right, titled one outlier, r = 0.77.',
            '''The correlation coefficient alone can mislead. A perfect curved relationship has r = 0, and a single
               extreme point can manufacture a strong correlation from unrelated data. Always plot before you
               compute.'''),
        WARN('''Plot the data before reporting a correlation. A scatter plot takes seconds and catches curves, outliers,
                clusters and floor effects that a single number hides.'''),
        H('Correlation is not causation'),
        P('''The third trap is the most important. Ice cream sales and drownings both rise in hot weather. In the
           simulation below, neither has any effect on the other; both depend on temperature.'''),
        CODE('python', '''
            rng = np.random.default_rng(52)
            temp = rng.uniform(18, 42, 365)
            ice = 20 + 3 * temp + rng.normal(0, 10, 365)
            drown = 0.1 * temp + rng.normal(0, 0.8, 365)
            print(f"ice cream vs drownings r {stats.pearsonr(ice, drown).statistic:.3f}")
            res_ice = ice - np.polyval(np.polyfit(temp, ice, 1), temp)       # what temperature does not explain
            res_dr = drown - np.polyval(np.polyfit(temp, drown, 1), temp)
            print(f"after removing temperature r {stats.pearsonr(res_ice, res_dr).statistic:.3f}")
            ''', result='''
            ice cream vs drownings r 0.622
            after removing temperature r -0.042
            ''', run=True, chain=True),
        P('''The raw correlation is 0.62. After removing the part of each variable that temperature explains, by
           taking the residuals of a straight-line fit on temperature, the correlation vanishes (-0.04). This is a
           partial correlation, and temperature is a confounder: a common cause of both variables. In real data you
           rarely know every confounder, which is why observational correlations cannot establish causes on their
           own. Randomised experiments, which break the link between the treatment and every possible confounder,
           can. When experiments are impossible, careful designs and causal models can help, but they rest on
           assumptions that must be stated.'''),
        TABLE(['Pattern', 'Example', 'What else could explain the correlation'], [
            ['Confounding', 'Clinics and infant mortality across districts', 'Wealth affects both'],
            ['Reverse causation', 'Hospital visits and illness', 'Illness causes visits, not the reverse'],
            ['Selection', 'Among admitted students, test scores and grades appear unrelated', 'Admission selected on both'],
            ['Chance', 'One of 200 tested feature pairs has r = 0.3', 'Multiple testing (lesson 4)'],
        ]),
        H('Simpson\'s paradox and restricted ranges'),
        P('''Grouping can reverse a correlation. Across all hospitals, a treatment may appear associated with higher
           mortality, while within each hospital it is associated with lower mortality, because the hospitals that use
           it most also receive the sickest patients. The overall correlation mixes the treatment effect with the
           difference between hospitals. This reversal is Simpson's paradox, and the only protection is to think
           about which groupings matter and to look at the data within them as well as overall.'''),
        P('''Restricting the range of a variable weakens correlations too. Among admitted students, entrance-test
           scores often correlate only weakly with later grades, not because the test is useless but because
           admission removed everyone with low scores, so the remaining range is narrow. The same happens when a
           model is evaluated only on approved loans: the features look less predictive than they are over the full
           population of applicants.'''),
        H('Association between categories'),
        P('''Correlation is for numeric variables. For two categorical variables, such as region and whether a loan
           was repaid, association is examined with a contingency table of counts and the chi-square test of
           independence, scipy.stats.chi2_contingency. It compares the observed counts with those expected if the two
           variables were unrelated, where each expected count is the row total times the column total divided by the
           grand total. A large chi-square statistic means the pattern of counts is unlikely under independence. The
           same cautions apply as for correlation: large samples make small associations significant, so report an
           effect size such as Cramér's V or, more usefully, the actual rates in each group, and remember that an
           association between region and repayment says nothing yet about why it exists.'''),
        H('Correlation matrices'),
        P('''A correlation heatmap of all numeric columns is a common first step in exploratory analysis. Read it with
           this lesson in mind. Each cell is one of many tests, so a few moderate correlations will appear by chance.
           Each cell is linear, so curved relationships show as weak. And each cell ignores every other variable, so
           two features may both correlate with the target only because both reflect a third. Use the heatmap to
           decide which scatter plots to draw, not as a conclusion.'''),
        H('Correlation in machine learning'),
        P('''Correlations appear in ML as feature screening, collinearity checks and exploratory heatmaps. Three
           cautions follow from this lesson. A feature with near-zero correlation with the target can still be very
           predictive through a curve or an interaction, which trees and neural networks can use. Two highly correlated
           features carry overlapping information, which makes linear coefficients unstable and permutation importances
           misleading. And a strong correlation between a feature and the target in historical data says nothing about
           what will happen if you intervene on that feature: a model of who repays loans is not a model of how to make
           people repay.'''),
        H('Common mistakes'),
        LIST(
            'Reporting r without a scatter plot.',
            'Reading r = 0 as "no relationship" when the relationship may be curved.',
            'Letting one or two extreme points determine a correlation; check Spearman as well.',
            'Treating a correlation in observational data as evidence of cause and effect.',
            'Comparing covariances measured in different units.',
            'Trusting an overall correlation without checking it within important groups (Simpson\'s paradox).',
            'Reading a weak correlation in a selected sample, such as admitted students, as a weak relationship in the population.',
            'Applying Pearson\'s r to categories coded as numbers instead of using a contingency table.',
        ),
        EX('ex1', 'Pearson\'s r from the definition',
           'Compute the correlation without a library function.',
           '''For the arrays x and y, compute r as the sum of the products of deviations from the means, divided by the
              square root of the product of the two sums of squared deviations. Print it with four decimals next to
              np.corrcoef(x, y)[0, 1].''',
           solution='''
            import numpy as np

            x = np.array([2.0, 4.0, 5.0, 7.0, 9.0, 10.0])
            y = np.array([1.5, 3.1, 3.9, 6.2, 7.8, 9.4])
            r = np.sum((x - x.mean()) * (y - y.mean())) / np.sqrt(
                np.sum((x - x.mean()) ** 2) * np.sum((y - y.mean()) ** 2))
            print(f"r by hand {r:.4f}, np.corrcoef {np.corrcoef(x, y)[0, 1]:.4f}")
            ''',
           expected='''
            r by hand 0.9961, np.corrcoef 0.9961
            ''',
           hint='The n - 1 factors in the covariance and the two standard deviations cancel, so sums are enough.',
           hints=['np.corrcoef returns a 2 by 2 matrix; the correlation between x and y is at position [0, 1].'],
           checks=['(x - x.mean()) * (y - y.mean())', 'np.corrcoef(x, y)[0, 1]'],
           starter='''
            import numpy as np

            x = np.array([2.0, 4.0, 5.0, 7.0, 9.0, 10.0])
            y = np.array([1.5, 3.1, 3.9, 6.2, 7.8, 9.4])
            ''',
           explanation='''The points lie almost on a straight line, so r is very close to 1. Writing the formula with
              sums shows why r has no units: the same units appear in the numerator and the denominator.'''),
        EX('ex2', 'Pearson or Spearman?',
           'See how one extreme value affects each.',
           '''y increases steadily with x except that its last value is 40 instead of about 5.4. Print Pearson's and
              Spearman's correlations with three decimals, in the format shown.''',
           solution='''
            import numpy as np
            from scipy import stats

            x = np.arange(1, 11, dtype=float)
            y = np.array([1.0, 1.5, 2.1, 2.4, 3.0, 3.3, 3.9, 4.2, 4.8, 40.0])
            print(f"pearson {stats.pearsonr(x, y).statistic:.3f}, spearman {stats.spearmanr(x, y).statistic:.3f}")
            ''',
           expected='''
            pearson 0.606, spearman 1.000
            ''',
           hint='Both functions return an object whose statistic attribute is the correlation.',
           hints=['Spearman ranks both variables first; the ranks of y still rise perfectly with x.'],
           checks=['stats.pearsonr(x, y)', 'stats.spearmanr(x, y)'],
           starter='''
            import numpy as np
            from scipy import stats

            x = np.arange(1, 11, dtype=float)
            y = np.array([1.0, 1.5, 2.1, 2.4, 3.0, 3.3, 3.9, 4.2, 4.8, 40.0])
            ''',
           explanation='''The relationship is perfectly monotonic, so Spearman is exactly 1. One extreme value bends
              Pearson's least-squares line so much that r drops to 0.61. If the 40 is a typing error for 5.4, fix it;
              if it is real, Spearman describes the ordering better.'''),
        SUMMARY(
            'Covariance measures whether two variables move together, in their units; correlation removes the units.',
            'Pearson\'s r measures linear association; r squared is the share of variance a straight line explains.',
            'Spearman\'s rank correlation captures monotonic relationships and resists outliers.',
            'Curves, outliers and confounders all make r mislead: plot the data and think about common causes.',
            'Observational correlation does not establish causation; randomised experiments can.',
        ),
    ])

L9 = lesson(
    'inf-l9', 'Bias and Variance in Machine Learning', 'inf-m3',
    objectives=[
        'State the bias-variance decomposition of a model\'s expected prediction error and the role of irreducible noise',
        'Estimate bias and variance of a model by simulating many training sets',
        'Explain how model flexibility, data size and regularisation move bias and variance',
        'Use the decomposition to diagnose a model from its training and validation errors',
    ],
    prerequisites=[
        'Lesson 2 of this course: bias, variance and mean squared error of an estimator',
        'Training Your First Model: underfitting, overfitting and learning curves',
    ],
    references=[
        ('esl', 'Section 7.3, The bias-variance decomposition'),
        ('isl', 'Section 2.2.2, The bias-variance trade-off'),
        ('sklearn-neighbors', '1.6 Nearest neighbors regression'),
        ('sklearn-learning-curve', '3.5 Validation curves'),
    ],
    blocks=[
        P('''Lesson 2 judged estimators of a single number by their bias and variance. A machine learning model is an
           estimator too: it estimates a whole function, the relationship between inputs and target, from one
           training set. Train it on a different sample and you get a different function. This lesson applies the
           decomposition from lesson 2 to a model's predictions, measures each part by simulation, and turns the
           result into a practical diagnostic. Training Your First Model introduced the formula; here you will compute
           every term.'''),
        H('The decomposition for predictions'),
        P('''Fix a point x. The target there is the true function plus noise. A model trained on a random training set
           predicts some value; over many possible training sets, its prediction has an average and a spread. The
           expected squared error at x splits into three parts.'''),
        F(r'\mathbb{E}\big[(y - \hat f(x))^2\big] = \underbrace{\big(\mathbb{E}[\hat f(x)] - f(x)\big)^2}_{\text{bias}^2} + \underbrace{\mathrm{Var}\big(\hat f(x)\big)}_{\text{variance}} + \underbrace{\sigma^2}_{\text{noise}}',
          ('f(x)', 'the true function at x'),
          (r'\hat f(x)', 'the prediction of a model trained on one random training set'),
          (r'\mathbb{E}', 'the average over training sets and over the noise in the new y'),
          (r'\sigma^2', 'the variance of the noise: the error no model can remove')),
        P('''Bias is systematic error: a straight line fitted to a curve misses in the same way whatever the training
           set. Variance is instability: a model so flexible that it follows every noisy point changes a lot from one
           training set to the next. Noise is the part of y that the inputs cannot explain; it sets a floor under the
           error of every model.'''),
        H('Measuring each term'),
        P('''With synthetic data, all three can be measured directly. The true function below is a sine wave, the noise
           has standard deviation 0.3 (variance 0.09), and each training set has 40 points. The model is k-nearest
           neighbours regression, whose flexibility is controlled by k: k = 1 copies the nearest training point,
           while k = 40 averages all of them. For each k, 300 independent training sets give 300 predictions at each
           of 50 test points.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.neighbors import KNeighborsRegressor

            rng = np.random.default_rng(60)
            f = lambda x: np.sin(2 * np.pi * x)
            sigma = 0.3
            x_test = np.linspace(0.05, 0.95, 50)
            n_sets, n = 300, 40
            print(f"{'k':<3}{'bias^2':>9}{'variance':>10}{'noise':>8}{'total':>8}{'simulated':>11}")
            for k in [1, 3, 9, 20, 40]:
                preds = np.empty((n_sets, len(x_test)))
                for s in range(n_sets):
                    x = rng.uniform(0, 1, n)
                    y = f(x) + rng.normal(0, sigma, n)
                    preds[s] = KNeighborsRegressor(n_neighbors=k).fit(x[:, None], y).predict(x_test[:, None])
                bias2 = np.mean((preds.mean(axis=0) - f(x_test)) ** 2)
                var = np.mean(preds.var(axis=0))
                y_new = f(x_test) + rng.normal(0, sigma, (n_sets, len(x_test)))
                simulated = np.mean((y_new - preds) ** 2)
                print(f"{k:<3}{bias2:>9.4f}{var:>10.4f}{sigma**2:>8.3f}{bias2 + var + sigma**2:>8.4f}{simulated:>11.4f}")
            ''', result='''
            k     bias^2  variance   noise   total  simulated
            1     0.0002    0.0932   0.090  0.1835     0.1835
            3     0.0005    0.0366   0.090  0.1271     0.1283
            9     0.0102    0.0206   0.090  0.1208     0.1215
            20    0.0707    0.0245   0.090  0.1852     0.1832
            40    0.5427    0.0149   0.090  0.6476     0.6464
            ''', run=True, chain=True),
        P('''Read the table from top to bottom. With k = 1, bias is almost zero but variance is as large as the noise
           itself: the model reproduces whichever noisy points it happened to see. As k grows, variance falls, because
           each prediction averages more points, and bias rises, because the averages blur the peaks and troughs of
           the sine wave. With k = 40 the model predicts nearly the same constant everywhere: tiny variance, huge bias.
           The total is smallest around k = 9. In every row, bias squared plus variance plus noise matches the error
           measured directly on fresh data, to within simulation noise, which confirms the decomposition.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            rng = np.random.default_rng(61)
            ks = [1, 2, 3, 5, 7, 9, 12, 15, 20, 25, 30, 40]
            bias2s, variances = [], []
            for k in ks:
                preds = np.empty((200, len(x_test)))
                for s in range(200):
                    x = rng.uniform(0, 1, n)
                    y = f(x) + rng.normal(0, sigma, n)
                    preds[s] = KNeighborsRegressor(n_neighbors=k).fit(x[:, None], y).predict(x_test[:, None])
                bias2s.append(np.mean((preds.mean(axis=0) - f(x_test)) ** 2))
                variances.append(np.mean(preds.var(axis=0)))
            bias2s, variances = np.array(bias2s), np.array(variances)

            fig, ax = plt.subplots()
            ax.plot(ks, bias2s, label="bias squared")
            ax.plot(ks, variances, label="variance")
            ax.plot(ks, bias2s + variances + sigma**2, label="expected error")
            ax.axhline(sigma**2, color="#9CA3AF", linestyle="--", linewidth=1.5)
            ax.text(40, sigma**2 + 0.015, "noise", ha="right", color="#4B5563")
            ax.set_xlabel("k, the number of neighbours (more neighbours = simpler model)")
            ax.set_ylabel("squared error")
            ax.set_ylim(0, 0.7)
            ax.legend(frameon=False, loc="upper center")
            ''', result='', run=True, chain=True, figure='inf-bias-variance'),
        FIG('inf-bias-variance', 'Line chart against k from 1 to 40. Variance starts high at k = 1 and falls quickly. Bias squared starts near zero and rises steeply after k of about 15. Expected error, their sum plus noise, is U-shaped with its lowest values between about k = 5 and k = 9, and never falls below a dashed line marking the noise level of 0.09.',
            '''Bias squared, variance and expected error of k-nearest neighbours regression as the number of neighbours
               grows. Simple models (large k) are biased; flexible ones (small k) are unstable. The noise floor is the
               same for every model.'''),
        H('What moves bias and what moves variance'),
        TABLE(['Change', 'Bias', 'Variance'], [
            ['More flexible model: deeper trees, smaller k, higher polynomial degree', 'Down', 'Up'],
            ['Stronger regularisation: larger ridge alpha, more dropout', 'Up', 'Down'],
            ['More training data', 'Unchanged', 'Down'],
            ['Better features that capture the true structure', 'Down', 'Often unchanged'],
            ['Averaging many models: bagging, random forests', 'Unchanged', 'Down'],
            ['Boosting: adding models that correct each other\'s errors', 'Down', 'Up, controlled by the learning rate'],
        ]),
        P('''Two rows deserve attention. More data reduces variance but not bias: a straight line fitted to a million
           points from a curve is still a straight line. That is why collecting more data does not rescue an
           underfitting model. And averaging reduces variance without adding bias, which is the whole idea behind
           random forests: many deep, unstable trees, each with low bias, averaged into one stable prediction. The
           advanced ML course builds on exactly this.'''),
        H('Regularisation as a dial'),
        P('''Regularisation strength is the most direct control over the trade-off. In ridge regression, alpha = 0
           gives ordinary least squares, unbiased but high-variance when features are many or correlated; increasing
           alpha shrinks the coefficients towards zero, adding bias and removing variance, exactly like the shrinkage
           factor c in lesson 2. Somewhere between the extremes lies the alpha with the lowest validation error, and
           cross-validation is how you find it. The same dial appears as max_depth and min_samples_leaf in trees, the
           number of neighbours in k-NN, dropout and weight decay in neural networks, and the learning rate and number
           of rounds in boosting.'''),
        H('Classifiers have bias and variance too'),
        P('''The clean additive decomposition holds for squared error. For classification with 0-1 loss there is no
           equally simple formula, but the ideas carry over. A classifier with high bias draws boundaries that are
           too simple to separate the classes, whatever the training set; one with high variance draws boundaries that
           change shape from one training set to the next. Working with predicted probabilities and a proper scoring
           rule such as log loss or the Brier score, which is a squared error on probabilities, restores much of the
           decomposition and is one more reason to evaluate classifiers on probabilities as well as on labels.'''),
        H('Cross-validation has bias and variance too'),
        P('''The estimate of a model's error is itself an estimator, with its own bias and variance. With 2-fold
           cross-validation each model trains on half the data, so the estimate is biased pessimistically: the final
           model, trained on all the data, will do better. Leave-one-out cross-validation trains on almost everything,
           so its bias is small, but its estimates are strongly correlated with each other and can have high variance.
           Five or ten folds are a practical compromise, and repeating cross-validation with different random splits
           averages away some of the variance of the estimate.'''),
        H('Diagnosing a model'),
        P('''You cannot simulate thousands of training sets for real data, but training and validation errors give
           the same information indirectly. Training error estimates how well the model can fit; the gap to
           validation error estimates how much it depends on the particular training set.'''),
        TABLE(['Symptom', 'Diagnosis', 'Typical remedies'], [
            ['High training error, validation error close to it', 'High bias (underfitting)', 'More flexible model, better features, less regularisation'],
            ['Low training error, much higher validation error', 'High variance (overfitting)', 'More data, regularisation, simpler model, averaging'],
            ['Both errors close to the noise level you expect', 'Near the floor', 'Better data or new inputs; model changes will not help much'],
            ['Validation error falls steadily as training data grows', 'Variance still dominant', 'Collect more data'],
        ]),
        P('''The noise row is easy to forget. If the target depends on things the inputs do not contain, such as a
           customer's mood on the day, no model can predict that part, and the right next step is new data sources,
           not a bigger model. Estimating the noise level, for example from repeated measurements of the same cases
           or from the agreement between human labellers, tells you how much improvement is still possible.'''),
        H('Learning curves put numbers on the diagnosis'),
        P('''A learning curve plots training and validation error against the size of the training set, and it
           separates bias from variance more clearly than a single pair of numbers. If the two curves converge quickly
           to a high error and stay flat, more data will not help: the model is biased, and the remedy is more
           flexibility or better features. If a large gap remains and the validation curve is still falling at the
           largest training size, variance dominates and more data is likely to help; the slope of the validation
           curve even suggests how much. scikit-learn's learning_curve function computes the curves with
           cross-validation, and Training Your First Model showed how to plot them. Draw one before deciding whether
           to spend money on labelling more data.'''),
        H('A note on modern deep learning'),
        P('''Very large neural networks sometimes keep improving on validation data long after they fit the training
           data perfectly, a phenomenon called double descent. It does not contradict the decomposition, which always
           holds, but it shows that the number of parameters is a poor measure of effective flexibility for such
           models: training procedures, implicit regularisation and the architecture all shape the variance. For the
           tabular models in this course, the classic U-shaped picture is a reliable guide.'''),
        H('Common mistakes'),
        LIST(
            'Collecting more data to fix a model that underfits.',
            'Adding complexity to a model whose validation error is already near the noise floor.',
            'Judging bias and variance from training error alone.',
            'Forgetting that regularisation strength trades one for the other and must be tuned on validation data.',
            'Using 2-fold cross-validation on a small dataset and reading its pessimistic estimate as the final model\'s error.',
            'Buying more labelled data without first drawing a learning curve to see whether variance is the problem.',
            'Assuming the classic U-shaped curve describes every very large neural network.',
        ),
        EX('ex1', 'Bias and variance from a prediction matrix',
           'Compute both terms for predictions from three training sets.',
           '''truth holds the true function at four points; each row of preds holds one model's predictions at those
              points, trained on a different training set. Compute bias squared as the mean over points of
              (mean prediction - truth) squared, and variance as the mean over points of the variance of the
              predictions across rows (np.var with its default ddof=0). Print both with four decimals.''',
           solution='''
            import numpy as np

            truth = np.array([1.0, 2.0, 3.0, 4.0])
            preds = np.array([[1.2, 2.5, 2.6, 4.4],
                              [0.8, 1.9, 3.5, 3.9],
                              [1.3, 2.3, 2.9, 4.6]])
            mean_pred = preds.mean(axis=0)
            bias2 = np.mean((mean_pred - truth) ** 2)
            var = np.mean(preds.var(axis=0))
            print(f"bias^2 {bias2:.4f}, variance {var:.4f}")
            ''',
           expected='''
            bias^2 0.0386, variance 0.0839
            ''',
           hint='preds.mean(axis=0) averages down the columns, giving one mean prediction per point.',
           hints=['preds.var(axis=0) gives the variance across training sets at each point; average those four values.'],
           checks=['preds.mean(axis=0)', 'preds.var(axis=0)', '(mean_pred - truth) ** 2'],
           starter='''
            import numpy as np

            truth = np.array([1.0, 2.0, 3.0, 4.0])
            preds = np.array([[1.2, 2.5, 2.6, 4.4],
                              [0.8, 1.9, 3.5, 3.9],
                              [1.3, 2.3, 2.9, 4.6]])
            ''',
           explanation='''Variance is about twice the squared bias here: the three models disagree with each other more
              than their average disagrees with the truth. With only three training sets these are rough estimates;
              the lesson used hundreds.'''),
        EX('ex2', 'Variance at a single point',
           'Simulate how k changes the stability of k-NN predictions.',
           '''The true function is f(x) = 2x and the noise standard deviation is 0.5. With rng = np.random.default_rng(9),
              for k in [1, 25], train 500 models, each on 50 points with x = rng.uniform(0, 1, 50) and
              y = f(x) + rng.normal(0, 0.5, 50), and predict at x = 0.5. Print bias squared and variance of the 500
              predictions for each k, in the format shown.''',
           solution='''
            import numpy as np
            from sklearn.neighbors import KNeighborsRegressor

            rng = np.random.default_rng(9)
            f = lambda x: 2 * x
            x0 = np.array([[0.5]])
            for k in [1, 25]:
                preds = []
                for _ in range(500):
                    x = rng.uniform(0, 1, 50)
                    y = f(x) + rng.normal(0, 0.5, 50)
                    preds.append(KNeighborsRegressor(n_neighbors=k).fit(x[:, None], y).predict(x0)[0])
                preds = np.array(preds)
                print(f"k={k:<2} bias^2 {(preds.mean() - f(0.5)) ** 2:.4f}, variance {preds.var():.4f}")
            ''',
           expected='''
            k=1  bias^2 0.0012, variance 0.2616
            k=25 bias^2 0.0000, variance 0.0135
            ''',
           hint='Draw x and y inside the inner loop, in that order, so every model sees a fresh training set.',
           hints=['predict needs a 2D input: x0 = np.array([[0.5]]).', 'f"{k:<2}" pads k to two characters.'],
           checks=['KNeighborsRegressor(n_neighbors=k)', 'preds.var()', 'np.random.default_rng(9)'],
           starter='''
            import numpy as np
            from sklearn.neighbors import KNeighborsRegressor

            rng = np.random.default_rng(9)
            f = lambda x: 2 * x
            x0 = np.array([[0.5]])
            ''',
           explanation='''With k = 1 the prediction is a single noisy point, so its variance is close to the noise
              variance of 0.25. Averaging 25 neighbours cuts the variance about twentyfold. The bias stays near zero
              for k = 25 only because the true function is a straight line and x = 0.5 is in the middle, so the
              neighbours on each side balance; on a curve or at the edge of the data, large k would be biased.'''),
        SUMMARY(
            'A model\'s expected squared error at a point is bias squared plus variance plus irreducible noise.',
            'Flexible models have low bias and high variance; simple or heavily regularised models the reverse.',
            'More data lowers variance but not bias; averaging models lowers variance without adding bias.',
            'Training error and the gap to validation error diagnose bias and variance on real data.',
            'Noise sets a floor: when validation error approaches it, improve the data, not the model.',
        ),
    ])

LESSONS = [L7, L8, L9]

QUIZ = quiz('inf-m3-quiz', 'Module 3 quiz: Comparing groups and measuring association', 'inf-m3', difficulty='Intermediate', minutes=12, questions=[
    Q('mcq', 'What does the F statistic in one-way ANOVA compare?',
      ['Two variances from two machines', 'Variation between group means with variation within groups', 'The largest and smallest group means', 'The medians of the groups'],
      1, '''F is the between-group mean square divided by the within-group mean square.''',
      ('nist-anova', '7.4.3 Are the means equal?')),
    Q('scenario', 'A one-way ANOVA of five teaching methods gives p = 0.002. What can you conclude?',
      ['All five methods differ from each other', 'At least one method\'s mean differs from the others; a post-hoc test is needed to say which',
       'Method 1 is the best', 'The methods cause the differences, whatever the design'],
      1, '''ANOVA tests whether all means are equal. Tukey's HSD or a similar test identifies which pairs differ.''',
      ('openintro-ims', 'Chapter 22, Inference for comparing many means')),
    Q('math', 'An ANOVA has SSB = 30 with 3 groups and SSW = 60 with 33 observations in total. What is F?',
      ['7.5', '0.5', '15', '2.0'], 0,
      '''F = (30 / 2) / (60 / 30) = 15 / 2 = 7.5.''',
      ('nist-anova', 'The ANOVA table')),
    Q('mcq', 'Which test is the rank-based alternative to one-way ANOVA?',
      ['Kruskal-Wallis', 'Levene', 'Welch t-test', 'Shapiro-Wilk'], 0,
      '''Kruskal-Wallis compares several groups using ranks.''',
      ('scipy-stats', 'kruskal')),
    Q('true-false', 'True or false: a Pearson correlation of 0 means there is no relationship between the two variables.',
      ['True', 'False'], 1,
      '''It means no linear relationship. y = x squared on a symmetric range has r = 0 and a perfect relationship.''',
      ('scipy-pearsonr', 'pearsonr')),
    Q('code-output', 'Roughly what will these two lines print for data that rise perfectly except for one extreme final value?',
      ['pearson about 0.6, spearman 1.0', 'pearson 1.0, spearman about 0.6', 'both about 0.6', 'both 1.0'], 0,
      '''Spearman uses ranks, which still rise perfectly; Pearson is pulled by the extreme value.''',
      ('scipy-stats', 'spearmanr'),
      code='''
        x = np.arange(1, 11)
        y = np.array([1.0, 1.5, 2.1, 2.4, 3.0, 3.3, 3.9, 4.2, 4.8, 40.0])
        print(stats.pearsonr(x, y).statistic, stats.spearmanr(x, y).statistic)
        '''),
    Q('scenario', '''Across districts, the number of clinics correlates negatively with infant mortality (r = -0.6). A
       planner concludes that building clinics will reduce mortality by a predictable amount. What is the main
       weakness?''',
      ['The correlation is too weak', 'Confounding: wealthier districts may have both more clinics and lower mortality, so the correlation need not reflect the effect of clinics',
       'Correlation cannot be negative', 'The sample is too large'],
      1, '''Observational correlations can reflect common causes. The effect of clinics needs a design that controls
       for confounders.''',
      ('openintro-ims', 'Observational studies and confounding')),
    Q('mcq', 'In the bias-variance decomposition, which term cannot be reduced by any model?',
      ['Bias squared', 'Variance', 'The irreducible noise', 'All can be reduced with enough data'], 2,
      '''Noise in y that the inputs do not explain sets a floor under the error of every model.''',
      ('esl', 'Section 7.3')),
    Q('scenario', 'A model has training error 0.30 and validation error 0.31, while similar problems reach 0.10. What is the most likely issue and remedy?',
      ['High variance; collect more data', 'High bias; use a more flexible model or better features', 'Data leakage', 'The noise floor has been reached'],
      1, '''Both errors are high and close together: the model cannot fit the structure. More data will not help an
       underfitting model.''',
      ('isl', 'Section 2.2.2, The bias-variance trade-off')),
    Q('multiple-answer', '''Which changes typically reduce a model\'s variance? (1) More training data. (2) Stronger
       regularisation. (3) Averaging many bootstrapped trees. (4) Allowing deeper trees.''',
      ['1, 2 and 3', '1 and 4', '2 and 4', 'All four'], 0,
      '''Deeper trees increase flexibility and variance. The other three reduce it.''',
      ('esl', 'Section 7.3 and Chapter 15, Random forests')),
])

FINAL = quiz('inf-final', 'Final quiz: Statistical Inference and Testing', 'inf-m3', difficulty='Intermediate', minutes=25, questions=[
    Q('mcq', 'Which quantity shrinks as the sample size grows?',
      ['The population standard deviation', 'The standard error of the mean', 'The skewness of the population', 'The true mean'], 1,
      '''SE = sigma / sqrt(n) falls with n; the population's properties do not change.''',
      ('openintro-ims', 'Standard error')),
    Q('scenario', 'Waiting times are strongly right-skewed. Why might a t interval from 12 patients cover the true mean less than 95% of the time?',
      ['t intervals are always exact', 'With small skewed samples the sampling distribution of the mean is still skewed, while the interval is symmetric',
       'Because the median is smaller than the mean', 'Because n - 1 is used'],
      1, '''The central limit theorem needs larger samples for skewed populations; simulation shows the shortfall.''',
      ('openintro-ims', 'Conditions for the t distribution')),
    Q('math', 'An estimator has bias -0.2 and variance 0.05. What is its MSE?',
      ['0.09', '0.25', '0.05', '-0.15'], 0,
      '''MSE = 0.04 + 0.05 = 0.09.''',
      ('esl', 'Section 7.3')),
    Q('true-false', 'True or false: the unbiased estimator always has the smallest mean squared error.',
      ['True', 'False'], 1,
      '''A biased estimator with smaller variance can have a lower MSE, as the divide-by-n variance and shrinkage show.''',
      ('isl', 'The bias-variance trade-off')),
    Q('mcq', 'What does the bootstrap resample?',
      ['The population', 'The observed sample, with replacement', 'The sample without replacement', 'The model parameters'], 1,
      '''It treats the sample as a stand-in for the population and resamples it with replacement.''',
      ('scipy-bootstrap', 'scipy.stats.bootstrap')),
    Q('mcq', 'A test gives p = 0.03. Which statement is correct?',
      ['There is a 3% chance the null hypothesis is true', 'If the null hypothesis were true, a result at least this extreme would occur about 3% of the time',
       'The effect is large', 'There is a 97% chance the alternative is true'], 1,
      '''A p-value is computed assuming H0; it is not a probability about H0.''',
      ('asa-pvalues', 'Principle 2')),
    Q('scenario', 'An analyst tests 40 customer segments for a difference in churn and reports the two with p < 0.05. What is the problem?',
      ['Nothing', 'With 40 tests, about two false positives are expected even with no real differences; a multiple-testing correction is needed',
       'The p-values should be one-sided', 'Churn cannot be tested'],
      1, '''40 × 0.05 = 2 expected false positives under the null. Correct with Bonferroni, Holm or Benjamini-Hochberg.''',
      ('openintro-ims', 'Multiple comparisons')),
    Q('mcq', 'Which test fits exam scores from two different schools with clearly different spreads?',
      ['Paired t-test', 'Student\'s pooled t-test', 'Welch\'s t-test', 'F-test for variances'], 2,
      '''Independent groups with unequal variances call for Welch's test.''',
      ('scipy-ttest-ind', 'equal_var=False')),
    Q('scenario', 'Twelve patients are measured before and after a treatment. The unpaired test gives p = 0.51 and the paired test p = 0.004. Which should be reported, and why?',
      ['The unpaired, because it is more conservative', 'The paired, because each after-measurement belongs to a before-measurement of the same patient',
       'Neither; use ANOVA', 'Whichever is smaller'], 1,
      '''The design is paired, which removes variation between patients. The choice follows the design, not the p-value.''',
      ('scipy-ttest-rel', 'ttest_rel')),
    Q('math', 'Two groups differ by 6 points with a pooled standard deviation of 12. What is Cohen\'s d?',
      ['0.5', '2', '6', '0.25'], 0,
      '''d = 6 / 12 = 0.5.''',
      ('openintro-ims', 'Effect size')),
    Q('mcq', 'What is statistical power?',
      ['The probability of rejecting H0 when it is true', 'The probability of rejecting H0 when a specified alternative is true',
       'The size of the effect', 'One minus the p-value'], 1,
      '''Power = 1 - beta, the chance of detecting a real effect of a given size.''',
      ('openintro-ims', 'Power')),
    Q('scenario', 'Among many small studies of an effect, only the significant ones are published. What happens to the published effect sizes?',
      ['They are unbiased', 'They overestimate the true effect, because small studies reach significance only when they observe large effects',
       'They underestimate it', 'They become more precise'], 1,
      '''Selection on significance in underpowered studies exaggerates effects.''',
      ('asa-pvalues', 'Principle 4')),
    Q('mcq', 'A one-way ANOVA on four groups is significant. What is the right next step to find which groups differ?',
      ['Six unadjusted t-tests', 'Tukey\'s HSD', 'A second ANOVA', 'A correlation matrix'], 1,
      '''Tukey's test compares every pair while controlling the family-wise error rate.''',
      ('nist-anova', 'Multiple comparisons')),
    Q('code-output', 'What does this print?',
      ['0.0', '1.0', '-1.0', 'nan'], 0,
      '''y = x squared on a range symmetric around zero has no linear trend, so Pearson's r is 0 (it may print as
       0.0 or -0.0 depending on rounding).''',
      ('scipy-pearsonr', 'pearsonr'),
      code='''
        import numpy as np
        x = np.linspace(-3, 3, 61)
        print(round(float(np.corrcoef(x, x ** 2)[0, 1]), 1) + 0.0)
        '''),
    Q('mcq', 'Removing the effect of temperature from both ice cream sales and drownings makes their correlation vanish. What is temperature?',
      ['A mediator', 'A confounder', 'An outlier', 'A collider'], 1,
      '''Temperature causes both variables, which produces the raw correlation.''',
      ('openintro-ims', 'Confounding')),
    Q('scenario', 'Adding much more training data barely changes a model\'s validation error, and training error is similar to it. What does this suggest?',
      ['High variance', 'High bias or the noise floor; a more flexible model or better features are needed, or the data cannot support better predictions',
       'Leakage', 'The test set is too small'], 1,
      '''More data reduces variance; if nothing changes, variance was not the problem.''',
      ('esl', 'Section 7.3')),
    Q('multiple-answer', '''Which are true of F-tests? (1) One-way ANOVA uses an F statistic. (2) The F-test for two variances
       is robust to non-normal data. (3) F follows a distribution with two degrees-of-freedom parameters. (4) A large F
       in ANOVA means group means differ more than within-group noise explains.''',
      ['1, 3 and 4', '1 and 2', '2 and 4', 'All four'], 0,
      '''The variance-ratio F-test is sensitive to non-normality; Levene's test is the robust alternative.''',
      ('nist-ftest', '1.3.5.9 F-test for equality of two variances')),
])
