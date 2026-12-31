"""Data Analysis and Visualization, module 3: outliers and data quality."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, F, FIG, lesson, quiz

M = ('da-m3', 'Outliers and Data Quality')

AMOUNTS = '''
import numpy as np
import pandas as pd

rng = np.random.default_rng(31)
n = 1_000
amount = rng.lognormal(7.4, 0.8, n).round(-1)
amount[[17, 402]] = amount[[17, 402]] * 100     # two entries with extra zeros
amount[88] = -amount[88]                         # a sign error
amount[[250, 251, 252]] = 1                      # three test transactions
txn = pd.DataFrame({"txn_id": range(1, n + 1), "amount": amount})
'''

REGISTER = '''
import pandas as pd

register = pd.DataFrame({
    "agent_id": [101, 102, 103, 104, 105, 105, 107, 108, 109, 110],
    "name": ["Mariem Ba", "Sidi Ahmed", "vatma ely", "Oumar Kane", "Khadi Sow", "Khadi Sow", "Ely Cheikh", None,
             "Binta Diop", "Yacoub Ba"],
    "phone": ["22123456", "4612345", "36 12 34 56", "22987654", "46111222", "46111222", None, "22333444",
              "+22236555666", "36777888"],
    "district": ["Ksar", "Arafat", "Teyarett", "Riyad", "ksar", "ksar", "Sebkha", "Toujounine", "El Mina", "Arafat"],
    "opened": pd.to_datetime(["2024-03-01", "2024-05-12", "2025-01-20", "2026-11-02", "2024-07-15", "2024-07-15",
                              "2025-02-10", "2023-12-01", "2024-09-30", "2025-06-01"]),
    "last_active": pd.to_datetime(["2026-03-28", "2026-03-30", "2024-12-31", "2026-03-29", "2026-03-30", "2026-03-30",
                                   "2026-01-15", None, "2026-03-27", "2026-03-31"]),
    "float_limit": [200_000, 150_000, 100_000, 250_000, -50_000, -50_000, 150_000, 100_000, 120_000, 2_000_000],
})
DISTRICTS = {"Ksar", "Arafat", "Teyarett", "Riyad", "Sebkha", "Toujounine", "El Mina", "Tevragh Zeina", "Dar Naim"}
REPORT_DATE = pd.Timestamp("2026-03-31")
'''

L5 = lesson(
    'da-l5', 'Outliers: Detecting Them and Deciding What to Do', 'da-m3',
    objectives=[
        'Distinguish errors, rare but genuine extremes, and contextual outliers',
        'Detect outliers with domain rules, z-scores, robust z-scores and the IQR rule, and know when each fails',
        'Measure how outliers affect means, medians and trimmed means',
        'Choose and document a treatment: correct, remove, cap, transform, flag or analyse separately',
    ],
    prerequisites=['Lessons 1 to 4 of this course', 'Statistical Inference and Testing: mean, median and spread'],
    references=[
        ('nist-outliers', 'Detection of outliers'),
        ('nist-eda', 'Exploratory data analysis'),
        ('scipy-stats', 'trim_mean and robust statistics'),
        ('pandas-basics', 'Descriptive statistics and clip'),
    ],
    blocks=[
        P('''An outlier is an observation that differs markedly from the others. The definition is deliberately vague, because
           outliers are not one thing. Some are errors: an amount typed with two extra zeros, a test transaction left in
           production data, a temperature sensor reporting 999 when disconnected. Some are genuine: the trader who really did
           transfer 30,000 ouguiyas, the rainfall of a storm that happens once a decade. Some are unusual only in context: 33
           degrees is ordinary in Nouakchott at three in the afternoon and remarkable at three in the morning. Deleting all of
           them is as wrong as keeping all of them. This lesson is about finding them and then deciding, with a reason, what
           each deserves.'''),
        P('''The main example is 1,000 synthetic mobile-money transaction amounts drawn from a lognormal distribution, into which
           six errors have been planted on purpose: two amounts with extra zeros, one sign error and three test transactions
           of 1 ouguiya. Knowing the truth lets us judge each detection method honestly.'''),
        CODE('python', AMOUNTS + '''
print(txn["amount"].describe().round(1))
''', result='''
            count      1000.0
            mean       2499.8
            std        5055.1
            min       -2260.0
            25%         940.0
            50%        1730.0
            75%        2897.5
            max      107000.0
            Name: amount, dtype: float64
            ''', run=True, chain=True),
        P('''describe already raises two alarms: a negative minimum, impossible for a transaction amount, and a maximum 60 times
           the median. The standard deviation, larger than the mean, signals a heavy right tail, errors or not. Always start
           with such a summary; it costs one line.'''),
        H('Domain rules first'),
        P('''The most reliable detector is knowledge of the domain. Transaction amounts are positive; the operator's minimum is
           10 ouguiyas; this account tier is limited to 200,000 per transaction. Rules like these identify impossible values
           with certainty, and they need no statistics. Write them down explicitly, in code, where they can be reviewed.'''),
        CODE('python', '''
impossible = txn["amount"].lt(10) | txn["amount"].gt(200_000)
print(txn.loc[impossible])
''', result='''
                 txn_id  amount
            88       89 -2260.0
            250     251     1.0
            251     252     1.0
            252     253     1.0
            ''', run=True, chain=True),
        P('''The rules caught the sign error and the three test transactions, four of the six planted errors. They missed the two
           amounts with extra zeros, 102,000 and 107,000, because those are within the tier's limit. Domain rules catch the
           impossible, not the implausible; for that, statistics are needed.'''),
        H('The z-score and why it fails here'),
        F(r'z_i = \frac{x_i - \bar{x}}{s}',
          (r'x_i', 'an observation'),
          (r'\bar{x}', 'the sample mean'),
          (r's', 'the sample standard deviation'),
          (r'z_i', 'how many standard deviations the observation lies from the mean')),
        P('''The z-score measures distance from the mean in standard deviations, and a common rule flags values with |z| above 3.
           The rule comes from the normal distribution, where such values occur about 3 times in 1,000. It has two weaknesses.
           First, the outliers themselves inflate the mean and especially the standard deviation, which can hide them, an
           effect called masking. Second, for skewed data such as amounts, the normal reference is wrong.'''),
        CODE('python', '''
valid = txn.loc[~impossible, "amount"]
z = (valid - valid.mean()) / valid.std()
print(round(valid.mean(), 1), round(valid.std(), 1))
print(valid[z.abs() > 3].sort_values().tolist())
''', result='''
            2512.1 5061.1
            [27850.0, 102000.0, 107000.0]
            ''', run=True, chain=True),
        P('''After removing the impossible values, the z-score rule flags three amounts: the two planted errors and a genuine
           transfer of 27,850. It looks successful, but only because the planted errors are enormous. The standard deviation,
           5,061, is inflated by them; an error of 20,000 instead of 102,000 would have stayed below the threshold. And the
           genuine 27,850, flagged alongside the errors, is not an error at all.'''),
        H('Robust alternatives: median, MAD and the IQR rule'),
        P('''Robust statistics are barely affected by a few extreme values. The median replaces the mean, and the median absolute
           deviation, MAD, replaces the standard deviation. The robust z-score below scales the MAD so that, for normal data,
           it matches the ordinary z-score; Iglewicz and Hoaglin recommend flagging values above 3.5. The interquartile range
           rule, proposed by John Tukey, flags values more than 1.5 interquartile ranges beyond the quartiles; it is the rule
           behind the whiskers of a box plot.'''),
        F(r'M_i = \frac{0.6745\,(x_i - \tilde{x})}{\operatorname{MAD}}, \qquad \operatorname{MAD} = \operatorname{median}\left(|x_i - \tilde{x}|\right)',
          (r'\tilde{x}', 'the median'),
          (r'\operatorname{MAD}', 'the median absolute deviation from the median'),
          (r'M_i', 'the robust (modified) z-score of observation i')),
        F(r'\text{fences} = \left[\,Q_1 - 1.5\,\mathrm{IQR},\; Q_3 + 1.5\,\mathrm{IQR}\,\right], \qquad \mathrm{IQR} = Q_3 - Q_1',
          (r'Q_1, Q_3', 'the first and third quartiles'),
          (r'\mathrm{IQR}', 'the interquartile range')),
        CODE('python', '''
median = valid.median()
mad = (valid - median).abs().median()
robust_z = 0.6745 * (valid - median) / mad
print(median, mad, (robust_z.abs() > 3.5).sum())

q1, q3 = valid.quantile([0.25, 0.75])
iqr = q3 - q1
print(q1, q3, q3 + 1.5 * iqr, (valid > q3 + 1.5 * iqr).sum())
''', result='''
            1735.0 895.0 46
            957.5 2920.0 5863.75 61
            ''', run=True, chain=True),
        P('''Both robust methods now flag far too much: 46 and 61 amounts, almost all of them genuine. They are not wrong in
           their arithmetic; they assume a roughly symmetric distribution, and money amounts are strongly right-skewed. The
           upper IQR fence, 5,864 ouguiyas, sits inside the natural tail of the data, where thousands of real transactions
           live in a full dataset. Applying such a rule blindly and deleting the flagged values would discard the largest
           genuine transactions, biasing every total downwards.'''),
        H('Use the right scale'),
        P('''For data that is multiplicative by nature, such as amounts, incomes and populations, the logarithm is the natural
           scale: a distribution that is skewed in ouguiyas is close to symmetric in log ouguiyas. Applying the IQR rule or
           the robust z-score to the logarithm respects that shape.'''),
        CODE('python', '''
log_amount = np.log10(valid)
lq1, lq3 = log_amount.quantile([0.25, 0.75])
liqr = lq3 - lq1
low, high = 10 ** (lq1 - 1.5 * liqr), 10 ** (lq3 + 1.5 * liqr)
print(round(low), round(high))
print(valid[(valid < low) | (valid > high)].sort_values().tolist())

log_median = log_amount.median()
log_mad = (log_amount - log_median).abs().median()
log_robust_z = 0.6745 * (log_amount - log_median) / log_mad
print(valid[log_robust_z.abs() > 3.5].sort_values().tolist())
''', result='''
            180 15551
            [90.0, 160.0, 16090.0, 27850.0, 102000.0, 107000.0]
            [90.0, 102000.0, 107000.0]
            ''', run=True, chain=True),
        P('''On the log scale, the IQR fences run from 180 to 15,551 ouguiyas and flag six values: the two planted errors and
           four genuine but unusual amounts. The robust z-score on logs is stricter and flags three: both errors and one very
           small genuine amount of 90. No method separates errors from rare genuine values perfectly, because statistics
           cannot know intent; what a good method does is produce a short list worth a human look, rather than 61 false
           alarms.'''),
        CODE('python', '''
import matplotlib.pyplot as plt

fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.6))
left.hist(valid[valid < 20_000], bins=40, color="#0072B2")
left.axvline(q3 + 1.5 * iqr, color="#D55E00", linestyle="--", linewidth=1.5)
left.set_title("Raw scale: the fence cuts into the tail")
left.set_xlabel("amount (MRU), shown up to 20,000")
right.hist(log_amount, bins=40, color="#0072B2")
for edge in (lq1 - 1.5 * liqr, lq3 + 1.5 * liqr):
    right.axvline(edge, color="#D55E00", linestyle="--", linewidth=1.5)
right.set_title("Log scale: fences frame the bulk")
right.set_xlabel("log10 of amount")
for ax in (left, right):
    ax.set_ylabel("transactions")
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
''', result='''
            ''', run=True, chain=True, figure='da-outlier-scale'),
        FIG('da-outlier-scale', 'Two histograms side by side. Left: transaction amounts on a raw scale up to 20,000 ouguiyas, a tall peak near 1,000 to 2,000 with a long right tail; a dashed vermilion line at about 5,900 cuts through the tail, leaving many bars to its right. Right: the logarithm of the amounts, a roughly symmetric hump centred near 3.2, with dashed vermilion fences at about 2.3 and 4.2 enclosing almost all the data.',
            '''The same IQR rule on two scales. On the raw scale the fence flags the natural tail; on the log scale it frames the bulk of the distribution.'''),
        H('Contextual outliers'),
        P('''Some values are unusual only for their context: for their group, their time or their neighbours. The way to find them
           is to compare each value with what is normal for its context, then apply a robust rule to the differences. The
           example is four days of hourly temperature readings from a hypothetical sensor in Nouakchott, with one faulty
           reading of 33.5 degrees at three in the morning.'''),
        CODE('python', '''
hours = pd.date_range("2026-05-01", periods=96, freq="h")
noise = np.random.default_rng(5).normal(0, 0.6, 96)
temp = pd.Series(30 + 6 * np.sin((hours.hour - 9) * 2 * np.pi / 24) + noise, index=hours).round(1)
temp.iloc[51] = 33.5

z_global = (temp - temp.mean()) / temp.std()
print("largest global |z|:", round(z_global.abs().max(), 2))

typical = temp.groupby(temp.index.hour).transform("median")
residual = temp - typical
robust = 0.6745 * (residual - residual.median()) / (residual - residual.median()).abs().median()
print(robust.abs().sort_values(ascending=False).head(3).round(1))
''', result='''
            largest global |z|: 1.57
            2026-05-03 03:00:00    21.2
            2026-05-02 13:00:00     2.8
            2026-05-03 10:00:00     2.8
            dtype: float64
            ''', run=True, chain=True),
        P('''Against the whole series, no reading looks unusual: 33.5 degrees is well within the daily range of about 24 to 36,
           and the largest global z-score is only 1.57. Against the typical reading for the same hour of day, computed with
           transform as in module 2, the faulty value stands out with a robust score of 21, while the next largest is 2.8.
           The same approach compares a transaction with its agent's usual amounts, or a price with the same market's recent
           prices.'''),
        H('Outliers in several dimensions'),
        P('''A record can be ordinary on every variable separately and unusual in combination: a withdrawal of 3,000 ouguiyas
           is common, and so is a transaction at 2 a.m., but a run of 3,000-ouguiya withdrawals at 2 a.m. from one agent may be
           neither. Single-variable rules cannot see such patterns. Practical approaches compare each record with its context,
           as above, by grouping on the other variables; plot pairs of variables against each other, as module 4 shows; or use
           multivariate methods such as the Mahalanobis distance, or isolation forests and other anomaly-detection models,
           which the machine-learning courses introduce. Whatever flags a record, the same rule applies afterwards: a flag
           opens an investigation, it does not close one.'''),
        H('How much do outliers matter?'),
        P('''Before treating outliers, measure their effect on the statistics that matter. The mean is sensitive; the median is
           robust; a trimmed mean, which discards a fixed share of the smallest and largest values, sits between. Capping,
           also called winsorising, replaces values beyond a percentile with the percentile itself.'''),
        CODE('python', '''
from scipy import stats

for label, series in [("all rows", txn["amount"]), ("rules applied", valid)]:
    print(f"{label:13} mean {series.mean():7.1f}  median {series.median():6.1f}  "
          f"5% trimmed {stats.trim_mean(series, 0.05):7.1f}")
capped = valid.clip(upper=valid.quantile(0.99))
print("capped at p99: mean", round(capped.mean(), 1))
''', result='''
            all rows      mean  2499.8  median 1730.0  5% trimmed  2047.3
            rules applied mean  2512.1  median 1735.0  5% trimmed  2057.7
            capped at p99: mean 2295.5
            ''', run=True, chain=True),
        P('''The median barely moved when the impossible values were removed, and neither did the trimmed mean. The mean rose
           slightly, because removing the negative amount and the test transactions removed small values. Capping the top 1
           percent lowered the mean by about 200 ouguiyas, a 9 percent change, while removing just the two planted errors
           would lower it by about 200 as well: two typing errors are worth as much to the mean as the whole top percentile.
           For a report of typical transaction size, the median is the honest summary; for total value moved, every genuine
           transaction counts, and only errors should be excluded.'''),
        H('Deciding what to do'),
        TABLE(['Situation', 'Treatment', 'Example'], [
            ['error with a known correction', 'correct it, keeping the original', 'amount with extra zeros confirmed by the receipt'],
            ['impossible value, no correction', 'remove, and count removals', 'negative amount with no source record'],
            ['not real activity', 'exclude by rule', 'test transactions of 1 ouguiya'],
            ['genuine but extreme', 'keep; use robust summaries', 'a trader\'s 27,850 transfer'],
            ['extremes distort a model', 'cap or transform for the model only', 'log amounts as a feature'],
            ['uncertain', 'flag and report with and without', 'unusual amounts awaiting review'],
            ['contextual anomaly', 'investigate the context', 'a night-time temperature spike from a faulty sensor'],
        ]),
        P('''Whatever the decision, document it: the rule, the number of rows affected and the effect on the key results. Keep the
           raw data untouched and apply treatments in code, so the analysis can be rerun with a different decision. An analysis
           whose conclusion changes when two rows are removed should say so; one that does not change can say that too, and
           is stronger for it.'''),
        WARN('''Never remove outliers just because they spoil a chart or weaken a model's score. Extreme values are often the most
           important observations in the data: fraud, crises, the customers who matter most. Removing them makes results look
           cleaner and makes them wrong.'''),
        H('Common mistakes'),
        LIST(
            'Applying z-score or IQR rules to skewed data on its raw scale and flagging the natural tail.',
            'Deleting every flagged value instead of investigating and deciding case by case.',
            'Computing thresholds from data that still contains gross errors, which masks them.',
            'Ignoring context, so faults that are normal-looking overall go unnoticed.',
            'Treating outliers without recording what was done and how results changed.',
        ),
        EX('ex1', 'IQR fences on the log scale',
           'Compute Tukey fences on log amounts and count the flagged values.',
           '''The starter creates the transactions with the planted errors. Keep amounts between 10 and 200,000 inclusive,
              compute the quartiles of their base-10 logarithm, and print how many amounts fall outside the fences at 1.5
              interquartile ranges, followed by the upper fence converted back to ouguiyas and rounded to the nearest
              integer.''',
           solution=AMOUNTS + '''
valid = txn.loc[txn["amount"].between(10, 200_000), "amount"]
log_amount = np.log10(valid)
q1, q3 = log_amount.quantile([0.25, 0.75])
iqr = q3 - q1
outside = (log_amount < q1 - 1.5 * iqr) | (log_amount > q3 + 1.5 * iqr)
print(outside.sum(), round(10 ** (q3 + 1.5 * iqr)))
''',
           expected='''
            6 15551
            ''',
           hint='between(10, 200_000) is inclusive at both ends by default.',
           hints=['Compute the fences on np.log10(valid), then raise 10 to the upper fence to convert it back.'],
           checks=['np.log10(valid)', 'quantile([0.25, 0.75])', '1.5 * iqr'],
           starter=AMOUNTS,
           explanation='''Six values lie outside the log-scale fences, including both planted errors; the upper fence
              corresponds to about 15,551 ouguiyas.'''),
        EX('ex2', 'Robust z-scores',
           'Flag values with the modified z-score.',
           '''Using the same valid amounts on the log scale, compute the modified z-score 0.6745 * (x - median) / MAD, where MAD
              is the median absolute deviation from the median. Print the transaction ids of the amounts with an absolute score
              above 3.5, as a list.''',
           solution=AMOUNTS + '''
valid = txn.loc[txn["amount"].between(10, 200_000)]
log_amount = np.log10(valid["amount"])
median = log_amount.median()
mad = (log_amount - median).abs().median()
score = 0.6745 * (log_amount - median) / mad
print(valid.loc[score.abs() > 3.5, "txn_id"].tolist())
''',
           expected='''
            [18, 403, 424]
            ''',
           hint='mad = (log_amount - median).abs().median().',
           hints=['Select txn_id where score.abs() > 3.5 and convert with tolist().'],
           checks=['0.6745', '.abs().median()', '> 3.5'],
           starter=AMOUNTS,
           explanation='''Transactions 18 and 403 are the planted errors with extra zeros; 424 is a genuine but very small
              amount of 90 ouguiyas, a reminder that flags call for review, not automatic deletion.'''),
        SUMMARY(
            'Outliers may be errors, rare genuine values or contextual anomalies; each deserves a different response.',
            'Domain rules catch impossible values with certainty; statistics catch the implausible.',
            'z-scores suffer from masking; robust z-scores and IQR fences are better, on the right scale.',
            'Use logarithms for multiplicative data, and compare with context to find contextual outliers.',
            'Measure effects on key statistics, choose treatments deliberately and document them.',
        ),
    ])

L6 = lesson(
    'da-l6', 'Validating Data Quality', 'da-m3',
    objectives=[
        'Describe data quality along completeness, validity, uniqueness, consistency, timeliness and accuracy',
        'Write explicit, testable validation rules in pandas and produce a validation report',
        'Investigate missing values by pattern and explain why the mechanism matters',
        'Standardise, deduplicate and quarantine records without silently losing data',
    ],
    prerequisites=['Lesson 5 of this course', 'Data Cleaning with Pandas'],
    references=[
        ('pandas-missing', 'Working with missing data'),
        ('pandas-text', 'String methods and regular expressions'),
        ('pandas-dupes', 'Duplicate labels and duplicated rows'),
        ('nist-eda', 'Exploratory data analysis: assumptions and checks'),
    ],
    blocks=[
        P('''Every analysis rests on an unstated claim: the data means what we think it means. Data quality work makes that claim
           explicit and testable. Instead of "the data looks fine", a quality check says "agent identifiers are unique, phone
           numbers have eight digits, every district is a known district, no account was active before it was opened", and
           counts the rows that break each rule. The checks become part of the analysis or pipeline, run every time, and fail
           loudly when the data changes. This lesson builds such checks for a small but realistically messy register of
           mobile-money agents.'''),
        H('Dimensions of quality'),
        TABLE(['Dimension', 'Question', 'Example rule'], [
            ['completeness', 'are required values present?', 'every agent has a name'],
            ['validity', 'do values have the right form and range?', 'phone numbers are eight digits starting with 2, 3 or 4'],
            ['uniqueness', 'is each real thing recorded once?', 'agent_id is unique'],
            ['consistency', 'do related values agree?', 'last activity is not before the opening date'],
            ['timeliness', 'is the data recent enough?', 'the latest activity is within two days of the report date'],
            ['accuracy', 'does the data match reality?', 'a sample of records agrees with agents\' contracts'],
        ]),
        P('''The first five can be checked by code against the data itself. Accuracy cannot: a phone number can be perfectly
           valid and belong to someone else. Accuracy needs comparison with an independent source, such as a sample checked
           by field staff, and it is the dimension most often assumed and least often verified.'''),
        H('The register'),
        CODE('python', REGISTER + '''
print(register.isna().sum())
print(register.dtypes)
''', result='''
            agent_id       0
            name           1
            phone          1
            district       0
            opened         0
            last_active    1
            float_limit    0
            dtype: int64
            agent_id                int64
            name                      str
            phone                     str
            district                  str
            opened         datetime64[us]
            last_active    datetime64[us]
            float_limit             int64
            dtype: object
            ''', run=True, chain=True),
        P('''The register has ten rows of invented agents. Missing values are few, one name, one phone and one last-activity date,
           and the dtypes are right: dates were parsed as dates, limits are integers. Counting missing values is the start of
           quality work, not the end: most problems in this table are values that are present and wrong. Phone numbers are
           stored as text, as they should be: they are identifiers, not quantities, and storing them as integers would drop
           leading zeros in countries that use them and invite meaningless arithmetic.'''),
        H('Rules as code'),
        P('''Each rule is a boolean Series that is True for the rows that fail it. Keeping the rules in a dictionary gives them
           names, lets a report be generated from them, and makes adding a rule a one-line change. Regular expressions express
           format rules precisely: str.fullmatch requires the whole value to match, unlike str.contains.'''),
        CODE('python', '''
rules = {
    "agent_id unique": register["agent_id"].duplicated(keep=False),
    "name present": register["name"].isna(),
    "phone is 8 digits": ~register["phone"].fillna("").str.fullmatch(r"[234][0-9]{7}"),
    "district known": ~register["district"].isin(DISTRICTS),
    "opened not in future": register["opened"] > REPORT_DATE,
    "active after opening": register["last_active"] < register["opened"],
    "float limit in range": ~register["float_limit"].between(0, 500_000),
}
report = pd.DataFrame({
    "failures": {rule: int(mask.sum()) for rule, mask in rules.items()},
    "agent_ids": {rule: register.loc[mask, "agent_id"].tolist() for rule, mask in rules.items()},
})
print(report)
failing = pd.concat(rules, axis=1).any(axis=1)
print(failing.sum(), "of", len(register), "rows fail at least one rule")
''', result='''
                                  failures             agent_ids
            agent_id unique              2            [105, 105]
            name present                 1                 [108]
            phone is 8 digits            4  [102, 103, 107, 109]
            district known               2            [105, 105]
            opened not in future         1                 [104]
            active after opening         2            [103, 104]
            float limit in range         3       [105, 105, 110]
            9 of 10 rows fail at least one rule
            ''', run=True, chain=True),
        P('''The report lists each rule, how many rows fail it and which agents. Only agent 101 passes everything, which is
           typical of small hand-maintained registers and not a reason for despair: most failures have simple causes. Agent
           105 appears twice, with a lower-case district and a negative limit, probably a duplicated row with a sign error.
           Agent 104 was opened in November 2026, after the report date, and is active before opening, most likely a typing
           error in the year. Agent 103's last activity predates opening, another date to check against the contract. Agent
           110's limit of 2,000,000 is ten times the usual values, perhaps an extra zero. Each finding becomes a question for
           the people who own the data.'''),
        TIP('''fillna("") before the phone check makes missing phones fail the format rule rather than producing missing results.
           Decide deliberately whether a missing value should fail a validity rule or be counted only by the completeness
           rule; here it fails both, which reports agent 107 twice, under two clear names.'''),
        H('Standardise before you compare'),
        P('''Some failures are differences of form rather than content: "ksar" and "Ksar", "36 12 34 56" and "36123456", a
           phone stored with the country code +222. Standardising formats with string methods fixes them without guessing.
           Fixes should be written as code, applied to a copy, and followed by re-running the rules.'''),
        CODE('python', '''
fixed = register.copy()
fixed["district"] = fixed["district"].str.strip().str.title()
fixed["phone"] = fixed["phone"].str.replace(r"[^0-9]", "", regex=True).str.removeprefix("222")
print(fixed[["agent_id", "district", "phone"]].iloc[[2, 4, 8]])
print((~fixed["phone"].fillna("").str.fullmatch(r"[234][0-9]{7}")).sum(), "phone failures remain")
print(fixed.duplicated().sum(), "exact duplicate row")
''', result='''
               agent_id  district     phone
            2       103  Teyarett  36123456
            4       105      Ksar  46111222
            8       109   El Mina  36555666
            2 phone failures remain
            1 exact duplicate row
            ''', run=True, chain=True),
        P('''Title-casing fixed the district, and removing non-digits and the country code fixed two phone numbers. The remaining
           two failures are a seven-digit number and a missing one, which no formatting can repair: they need the source.
           After standardising, the two rows of agent 105 are exact duplicates, which duplicated now detects. Standardising
           first matters for deduplication in general: names that differ only by case or spacing are invisible duplicates
           until normalised.'''),
        WARN('''removeprefix("222") is safe here only because valid local numbers are eight digits and start with 2, 3 or 4, so a
           twelve-digit number starting with 222 must carry the country code. Rules like this encode assumptions; write them
           in a comment next to the code and test them on real examples, including numbers that should not change.'''),
        H('Missing values: how they are missing matters'),
        P('''A missing value raises a question that no function answers: why is it missing? Statisticians distinguish three
           mechanisms. Missing completely at random, MCAR: missingness is unrelated to anything, as when a survey page is lost.
           Missing at random, MAR: missingness depends on other recorded variables, as when one district's enumerator skips a
           question more often. Missing not at random, MNAR: missingness depends on the missing value itself, as when people
           with high incomes decline to report them. Only under MCAR does ignoring missing rows leave averages unbiased.
           MNAR cannot be detected from the data alone; MAR can at least be seen by comparing missingness across groups.'''),
        CODE('python', '''
import numpy as np

rng = np.random.default_rng(8)
survey = pd.DataFrame({"district": rng.choice(["Ksar", "Arafat", "Riyad"], 600)})
chance = survey["district"].map({"Ksar": 0.02, "Arafat": 0.03, "Riyad": 0.25})
survey["income"] = np.where(rng.random(600) < chance, np.nan, rng.normal(9000, 2500, 600).round(-2))
print(round(survey["income"].isna().mean(), 3))
print(survey["income"].isna().groupby(survey["district"]).mean().round(3))
''', result='''
            0.103
            district
            Arafat    0.025
            Ksar      0.036
            Riyad     0.244
            Name: income, dtype: float64
            ''', run=True, chain=True),
        P('''Overall, 10.3 percent of incomes are missing, a figure that sounds manageable. Broken down by district, nearly a
           quarter are missing in Riyad against 3 percent elsewhere. Any average that silently drops missing rows
           under-represents Riyad, and if Riyad's incomes differ from the others, the average is biased. The right response
           depends on the purpose: report results by district, weight the analysis, or impute missing values using district
           and other variables, always with an indicator column recording which values were imputed. What is never right is
           to fill missing values with the overall mean without saying so.'''),
        H('Timeliness'),
        P('''Data can be valid and still stale. A dashboard that reports yesterday's activity is misleading if the latest records
           are a week old because an extract failed. Timeliness checks compare the most recent timestamp with the expected
           date, overall and per entity: an agent whose last activity was weeks ago may have stopped working, or their records
           may have stopped arriving.'''),
        CODE('python', '''
latest = register["last_active"].max()
print("latest activity:", latest.date(), "| days behind report date:", (REPORT_DATE - latest).days)
idle = REPORT_DATE - register["last_active"]
print(register.loc[idle > pd.Timedelta(days=30), ["agent_id", "last_active"]])
''', result='''
            latest activity: 2026-03-31 | days behind report date: 0
               agent_id last_active
            2       103  2024-12-31
            6       107  2026-01-15
            ''', run=True, chain=True),
        P('''The newest record is from the report date itself, so the extract is current. Two agents have been idle for more
           than 30 days: 103, whose dates were already suspicious, and 107, last active in mid-January. The missing
           last-activity date of agent 108 does not appear, because comparisons with a missing value are False; the
           completeness rule must catch it instead. Freshness rules belong in every scheduled pipeline, where a stale input is
           far more common than a malformed one. A typical rule fails the run when the newest record is more than a day or
           two older than expected, before any report is published from it.'''),
        H('Relationships between tables'),
        P('''Quality also spans tables. Every transaction should refer to an agent in the register; every agent's district should
           exist in the districts reference table. These are the foreign keys of the databases course, checked in pandas with
           isin or a merge with indicator, as in module 2. Run them in both directions: transactions without a registered agent
           are orphans that totals by district will silently omit, and registered agents without any transactions may be
           inactive or may point to a broken feed. Both counts belong in the validation report, right beside the
           single-table rules.'''),
        H('Quarantine, do not delete'),
        P('''Records that fail rules should not simply disappear. The quarantine pattern, met in Writing Real Python, splits the
           data into rows that pass and rows that fail, keeps the failures with the reasons, and reports the counts. The
           analysis proceeds on the clean rows while the failures go back to the data owners. Nothing is lost, and the share
           of quarantined rows becomes a quality metric that can be tracked over time: a register whose quarantine rate
           falls from 80 percent to 5 percent over a quarter shows that the fixes reached the source.'''),
        CODE('python', '''
rules_fixed = {
    "agent_id unique": fixed["agent_id"].duplicated(keep="first"),
    "name present": fixed["name"].isna(),
    "phone is 8 digits": ~fixed["phone"].fillna("").str.fullmatch(r"[234][0-9]{7}"),
    "district known": ~fixed["district"].isin(DISTRICTS),
    "dates consistent": (fixed["opened"] > REPORT_DATE) | (fixed["last_active"] < fixed["opened"]),
    "float limit in range": ~fixed["float_limit"].between(0, 500_000),
}
checks = pd.DataFrame(rules_fixed)
reasons = checks.apply(lambda row: ", ".join(row.index[row]), axis=1)
clean = fixed[reasons == ""]
quarantine = fixed[reasons != ""].assign(reasons=reasons[reasons != ""])
print(len(clean), "clean,", len(quarantine), "quarantined")
print(quarantine[["agent_id", "reasons"]].to_string(index=False))
''', result='''
            2 clean, 8 quarantined
             agent_id                               reasons
                  102                     phone is 8 digits
                  103                      dates consistent
                  104                      dates consistent
                  105                  float limit in range
                  105 agent_id unique, float limit in range
                  107                     phone is 8 digits
                  108                          name present
                  110                  float limit in range
            ''', run=True, chain=True),
        P('''After standardisation, keep="first" treats the second copy of agent 105 as the duplicate, so the first copy is judged
           on its other rules, where its negative limit still fails. Two agents pass: 101, and 109, whose phone number was
           repaired by standardisation. The quarantine table states for each rejected agent
           exactly why, in words the data owner can act on. In a pipeline, the same code writes the quarantined rows to a
           separate table and raises an alert when their share passes a threshold.'''),
        H('From scripts to tools'),
        P('''The rules in this lesson are plain pandas, which keeps them transparent and dependency-free. Dedicated libraries
           package the same ideas with schemas, reusable checks and reports: pandera declares the expected columns, types and
           checks of a DataFrame; Great Expectations builds suites of expectations and documentation; dbt tests check
           uniqueness, non-null values, accepted values and relationships inside a warehouse, as the Data Platforms course
           shows. The thinking is identical, and a team that writes good rules in pandas will write good rules in any of
           them.'''),
        H('Common mistakes'),
        LIST(
            'Counting missing values and calling the data clean, while present values are wrong.',
            'Deduplicating before standardising, so near-duplicates survive.',
            'Filling missing values silently, especially with an overall mean when missingness varies by group.',
            'Deleting failing rows instead of quarantining them with reasons.',
            'Assuming accuracy because the data passes format checks.',
        ),
        EX('ex1', 'A format rule with fullmatch',
           'Validate phone numbers with a regular expression.',
           '''The starter creates the agent register. Count the phone numbers that are missing or do not consist of exactly
              eight digits starting with 2, 3 or 4, using str.fullmatch with the pattern [234][0-9]{7}, and print the count
              followed by the list of failing agent_id values.''',
           solution=REGISTER + '''
bad_phone = ~register["phone"].fillna("").str.fullmatch(r"[234][0-9]{7}")
print(bad_phone.sum(), register.loc[bad_phone, "agent_id"].tolist())
''',
           expected='''
            4 [102, 103, 107, 109]
            ''',
           hint='fillna("") turns missing phones into empty strings, which fail the pattern.',
           hints=['str.fullmatch returns True only when the whole value matches; negate it with ~ to find failures.'],
           checks=['str.fullmatch(', '[234][0-9]{7}', 'fillna("")'],
           starter=REGISTER,
           explanation='''102 has seven digits, 103 contains spaces, 107 is missing and 109 includes the country code. The
              last two kinds can be fixed by standardising; the others need the source.'''),
        EX('ex2', 'Missingness by group',
           'Compare the share of missing values across groups.',
           '''The starter creates the survey of this lesson. Print the share of missing incomes in each district, rounded to three
              decimals, using isna() and a groupby on district, then print the name of the district with the highest share.''',
           solution='''
import numpy as np
import pandas as pd

rng = np.random.default_rng(8)
survey = pd.DataFrame({"district": rng.choice(["Ksar", "Arafat", "Riyad"], 600)})
chance = survey["district"].map({"Ksar": 0.02, "Arafat": 0.03, "Riyad": 0.25})
survey["income"] = np.where(rng.random(600) < chance, np.nan, rng.normal(9000, 2500, 600).round(-2))
share = survey["income"].isna().groupby(survey["district"]).mean().round(3)
print(share)
print(share.idxmax())
''',
           expected='''
            district
            Arafat    0.025
            Ksar      0.036
            Riyad     0.244
            Name: income, dtype: float64
            Riyad
            ''',
           hint='survey["income"].isna() is a boolean Series; its mean per group is the share missing.',
           hints=['idxmax returns the index label of the largest value.'],
           checks=['isna().groupby(', 'idxmax()'],
           starter='''
import numpy as np
import pandas as pd

rng = np.random.default_rng(8)
survey = pd.DataFrame({"district": rng.choice(["Ksar", "Arafat", "Riyad"], 600)})
chance = survey["district"].map({"Ksar": 0.02, "Arafat": 0.03, "Riyad": 0.25})
survey["income"] = np.where(rng.random(600) < chance, np.nan, rng.normal(9000, 2500, 600).round(-2))
''',
           explanation='''Missingness that varies by group is at least missing at random, not completely at random, so
              analyses that drop missing rows must account for the district.'''),
        SUMMARY(
            'Quality has dimensions: completeness, validity, uniqueness, consistency, timeliness and accuracy.',
            'Write each rule as a named boolean mask and generate a report of failures from them.',
            'Standardise formats before comparing or deduplicating; record the assumptions behind each fix.',
            'Investigate how values are missing; group-dependent missingness biases naive averages.',
            'Quarantine failing rows with reasons instead of deleting them, and track the quarantine rate.',
        ),
    ])

LESSONS = [L5, L6]

QUIZ = quiz('da-m3-quiz', 'Module 3 quiz: Outliers and data quality', 'da-m3', difficulty='Intermediate', minutes=10, questions=[
    Q('mcq', 'Why can the ordinary z-score fail to flag large errors?',
      ['It ignores negative values', 'The errors inflate the mean and standard deviation, masking themselves', 'It only works on integers', 'It requires sorted data'], 1,
      '''Robust statistics such as the median and MAD resist masking.''',
      ('nist-outliers', 'Masking')),
    Q('scenario', 'IQR fences on raw transaction amounts flag 61 of 1,000 values, almost all genuine. What is the best next step?',
      ['Delete all 61', 'Apply the rule to the logarithm of the amounts, which suits their skewed shape', 'Lower the multiplier to 1.0', 'Use the mean instead'], 1,
      '''Multiplicative data is roughly symmetric on the log scale.''',
      ('nist-eda', 'Transformations')),
    Q('code-output', 'Quartiles are Q1 = 10 and Q3 = 20. What is the upper Tukey fence?',
      ['25', '30', '35', '40'], 2,
      '''IQR = 10, so the fence is 20 + 1.5 × 10 = 35.''',
      ('nist-outliers', 'Box plot fences'),
      code='''
        q1, q3 = 10, 20
        print(q3 + 1.5 * (q3 - q1))
        ''', lang='python'),
    Q('mcq', 'A reading of 33.5 °C at 3 a.m. is normal for the day overall but abnormal for that hour. What kind of outlier is it?',
      ['A global outlier', 'A contextual outlier', 'A duplicate', 'A missing value'], 1,
      '''Compare each value with what is typical for its context, here the hour of day.''',
      ('nist-eda', 'Context and residuals')),
    Q('true-false', 'True or false: outliers should be removed whenever they lower a model\'s score.',
      ['True', 'False'], 1,
      '''Remove errors with a documented reason; genuine extremes are often the most important data.''',
      ('nist-outliers', 'Treatment of outliers')),
    Q('mcq', 'Which quality dimension can code not verify from the data alone?',
      ['Completeness', 'Validity', 'Uniqueness', 'Accuracy'], 3,
      '''Accuracy needs comparison with an independent source of truth.''',
      ('nist-eda', 'Data quality')),
    Q('find-the-bug', 'This rule should flag invalid phone numbers but accepts "22123456 ext 3". Why?',
      ['The pattern is wrong', 'str.contains matches part of the value; use str.fullmatch', 'Phone numbers must be integers', 'fillna is missing'], 1,
      '''fullmatch requires the whole string to match the pattern.''',
      ('pandas-text', 'Matching patterns'),
      code='''
        bad = ~register["phone"].str.contains(r"[234][0-9]{7}")
        ''', lang='python'),
    Q('scenario', 'Incomes are missing for 24% of respondents in one district and 3% elsewhere. What does this suggest?',
      ['The data is missing completely at random', 'Missingness depends on district, so dropping missing rows biases overall averages', 'Nothing; 10% overall is acceptable', 'Incomes should be filled with the mean'], 1,
      '''Group-dependent missingness rules out MCAR.''',
      ('pandas-missing', 'Missing data')),
    Q('mcq', 'Why standardise names and phone formats before deduplicating?',
      ['It speeds up pandas', 'Records that differ only in format are otherwise not recognised as duplicates', 'It removes missing values', 'It sorts the data'], 1,
      '''"ksar" and "Ksar" are equal only after normalisation.''',
      ('pandas-dupes', 'Duplicated rows')),
    Q('multiple-answer', '''Which are good practices for records that fail validation? (1) Keep them in a quarantine table
       with reasons (2) Report how many were quarantined (3) Delete them silently to keep the data clean (4) Send them back to
       the data owner''',
      ['1, 2 and 4', '1 and 3', '3 and 4', 'All four'], 0,
      '''Silent deletion hides problems and biases results.''',
      ('pandas-missing', 'Handling invalid data')),
])
