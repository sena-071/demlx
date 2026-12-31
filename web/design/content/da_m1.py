"""Data Analysis and Visualization, module 1: numerical Python with NumPy."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, F, FIG, lesson, quiz

M = ('da-m1', 'Numerical Python with NumPy')

WEEKLY = '''
import numpy as np

markets = ["Nouakchott", "Rosso", "Kaedi", "Nema"]
weekly = np.array([
    [31, 31, 32, 32, 33, 35],
    [29, 29, 29, 30, 30, 31],
    [30, 31, 31, 33, 34, 34],
    [34, 35, 35, 36, 38, 39],
])
'''

L1 = lesson(
    'da-l1', 'Arrays, Vectorisation and Broadcasting', 'da-m1',
    objectives=[
        'Create NumPy arrays and describe them by dtype, shape and number of dimensions',
        'Select data with indexing, slicing and boolean masks, and aggregate along an axis',
        'Replace Python loops with vectorised expressions and apply the broadcasting rules correctly',
        'Avoid the classic traps: views that alias data, missing values and unseeded randomness',
    ],
    prerequisites=['Python Foundations', 'Writing Real Python: functions and lists'],
    references=[
        ('numpy-basics', 'Arrays, indexing and basic operations'),
        ('numpy-indexing', 'Basic slicing, views and boolean indexing'),
        ('numpy-random', 'The Random Generator'),
        ('numpy-broadcasting', 'Broadcasting'),
        ('mpl-quickstart', 'Used later in this course for charts'),
    ],
    blocks=[
        P('''Every tool in the data and machine-learning stack, pandas, scikit-learn, PyTorch, Matplotlib, is built on one
           idea: store numbers in compact, typed arrays and operate on whole arrays at once instead of looping over Python
           objects. NumPy is the library that provides those arrays. Learning it well pays off twice: code becomes shorter
           and much faster, and the behaviour of every library built on top of it, from pandas' groupby to a neural
           network's matrix multiplications, stops being mysterious.'''),
        P('''The examples use weekly retail prices of rice, in ouguiyas per kilogram, in four Mauritanian markets over six
           weeks. The figures are invented for teaching and are not real market data; they are shaped to show the kinds of
           questions analysts of food prices ask.'''),
        H('From lists to arrays'),
        P('''A Python list can hold anything, which makes it flexible and slow for numbers: each element is a separate Python
           object, and arithmetic needs an explicit loop. A NumPy array holds elements of one type in one contiguous block of
           memory, and arithmetic applies to every element at once.'''),
        CODE('python', '''
import numpy as np

prices_list = [31, 29, 34, 30, 33]
print([p * 1.1 for p in prices_list])

prices = np.array(prices_list)
print(prices * 1.1)
print(prices.dtype, prices.shape, prices.ndim)
''', result='''
            [34.1, 31.900000000000002, 37.400000000000006, 33.0, 36.300000000000004]
            [34.1 31.9 37.4 33.  36.3]
            int64 (5,) 1
            ''', run=True),
        P('''Multiplying the array by 1.1 multiplied every element, a 10 percent price rise, without a loop. NumPy prints
           floats compactly, while the list shows the full binary representation of each result; the values are the same,
           including the tiny representation errors that every floating-point number carries, a topic for the next lesson.
           Every array has a dtype, the type of its elements, here 64-bit integers; a shape, the length along each
           dimension; and ndim, the number of dimensions.'''),
        H('Two dimensions: rows and columns'),
        P('''A table of numbers is a two-dimensional array: here one row per market and one column per week. Indexing takes one
           position per dimension, row first. Slices select ranges, with the familiar start:stop rule, and a bare colon
           selects everything along a dimension.'''),
        CODE('python', WEEKLY + '''
print(weekly.shape)
print(weekly[2, 4], weekly[3], weekly[:, -1])
print(weekly[1:3, :2])
print(weekly.mean(axis=1))
print(weekly.max(axis=0))
''', result='''
            (4, 6)
            34 [34 35 35 36 38 39] [35 31 34 39]
            [[29 29]
             [30 31]]
            [32.33333333 29.66666667 32.16666667 36.16666667]
            [34 35 35 36 38 39]
            ''', run=True, chain=True),
        P('''weekly[2, 4] is Kaedi in week 5, counting from zero; weekly[3] is Nema's whole row; weekly[:, -1] is the last
           column, the latest price in every market. Aggregations take an axis argument that names the dimension to collapse.
           axis=1 collapses the columns, giving one mean per market; axis=0 collapses the rows, giving one maximum per week.
           A useful way to remember it: the axis you name is the one that disappears from the shape.'''),
        TABLE(['Expression', 'Result shape', 'Meaning'], [
            ['weekly.mean()', '()', 'one number: the mean of all 24 prices'],
            ['weekly.mean(axis=0)', '(6,)', 'the mean of each week across markets'],
            ['weekly.mean(axis=1)', '(4,)', 'the mean of each market across weeks'],
            ['weekly.mean(axis=1, keepdims=True)', '(4, 1)', 'the same, kept as a column for broadcasting'],
        ]),
        H('Boolean masks'),
        P('''Comparing an array with a value produces an array of booleans of the same shape, a mask. Masks can be counted,
           because True counts as 1, and used to select the elements where they are True. np.where chooses between two values
           element by element. Together these replace most if statements inside loops.'''),
        CODE('python', '''
expensive = weekly >= 34
print(expensive.sum(), expensive.sum(axis=1))
print(weekly[expensive])
print(np.where(weekly >= 34, "high", "ok")[3])
''', result='''
            9 [1 0 2 6]
            [35 34 34 34 35 35 36 38 39]
            ['high' 'high' 'high' 'high' 'high' 'high']
            ''', run=True, chain=True),
        P('''Nine of the 24 prices reached 34 ouguiyas or more: one in Nouakchott, none in Rosso, two in Kaedi and all six in
           Nema. Selecting with a mask returns a one-dimensional array of the matching values, because the selected
           positions do not form a rectangle. Combine conditions with & for and, | for or and ~ for not, with parentheses
           around each comparison: (weekly >= 30) & (weekly < 34). Python's and and or do not work on arrays. Masks read
           almost like the question being asked: which prices are high, and where.'''),
        H('Vectorised arithmetic'),
        P('''Arithmetic between arrays of the same shape works element by element. np.diff subtracts each element from the next
           along an axis, giving the week-to-week change; dividing by the previous week's price gives the percentage
           change. Each line replaces a nested loop over markets and weeks.'''),
        CODE('python', '''
change = np.diff(weekly, axis=1)
print(change)
pct = 100 * change / weekly[:, :-1]
print(np.round(pct, 1))
''', result='''
            [[0 1 0 1 2]
             [0 0 1 0 1]
             [1 0 2 1 0]
             [1 0 1 2 1]]
            [[0.  3.2 0.  3.1 6.1]
             [0.  0.  3.4 0.  3.3]
             [3.3 0.  6.5 3.  0. ]
             [2.9 0.  2.9 5.6 2.6]]
            ''', run=True, chain=True),
        P('''The change array has five columns, one fewer than the prices, because six weeks contain five intervals. The
           percentage divides each change by the price at the start of its interval, weekly[:, :-1], which has the same
           (4, 5) shape. Nouakchott's largest jump, 6.1 percent, came in the last week, and Kaedi's, 6.5 percent, in the
           middle of the period. Vectorised code is not only shorter: NumPy runs the loop in compiled code over contiguous
           memory, typically tens to hundreds of times faster than the equivalent Python loop. The exact factor depends on
           the machine and the operation, so measure it yourself with the timeit module when it matters.'''),
        H('Broadcasting'),
        P('''Operations between arrays of different shapes follow the broadcasting rules. NumPy compares the shapes from the
           right. Two dimensions are compatible when they are equal or when one of them is 1; a dimension of length 1 is
           stretched, without copying, to match the other. Missing dimensions on the left count as 1. A scalar therefore
           broadcasts to anything, a row of shape (6,) broadcasts down the rows of a (4, 6) array, and a column of shape
           (4, 1) broadcasts across its columns.'''),
        CODE('python', '''
centred = weekly - weekly.mean(axis=1, keepdims=True)
print(centred.shape, np.round(centred[0], 2))

index = 100 * weekly / weekly[:, :1]
print(np.round(index[:, -1], 1))
''', result='''
            (4, 6) [-1.33 -1.33 -0.33 -0.33  0.67  2.67]
            [112.9 106.9 113.3 114.7]
            ''', run=True, chain=True),
        P('''In the first line, the market means have shape (4, 1) thanks to keepdims=True, so each market's mean is subtracted
           from its own row: the centred prices show how far each week was from that market's average. In the second, each
           row is divided by its first week, weekly[:, :1], also shape (4, 1), giving a price index with week 1 equal to
           100. By week 6, prices had risen 12.9 percent in Nouakchott and 14.7 percent in Nema. Indexing to a common base
           is the standard way to compare growth across series that start at different levels, whether prices in
           markets, deposits in branches or users in regions, and it makes a later chart of the series immediately
           readable.'''),
        F(r'z_{ij} = \frac{x_{ij} - \bar{x}_j}{s_j}',
          (r'x_{ij}', 'the value in row i and column j'),
          (r'\bar{x}_j', 'the mean of column j'),
          (r's_j', 'the standard deviation of column j'),
          (r'z_{ij}', 'the standardised value: how many standard deviations x is from its column mean')),
        P('''Standardising columns, as in the formula above, is the same pattern with axis=0: the column means and standard
           deviations have shape (6,), which broadcasts down the rows. It is exactly what scikit-learn's StandardScaler does,
           and the second exercise asks you to write it. Writing it once by hand makes the library version transparent
           rather than magic, and the same code works for any table of numbers.'''),
        WARN('''Broadcasting can succeed when you meant it to fail. Subtracting a (4,) array of market means from the (4, 6)
           prices raises an error, because 4 and 6 are incompatible, which is good. But if the table had four weeks as well as
           four markets, the same code would silently subtract the means along the wrong axis. Use keepdims=True and check
           shapes with .shape whenever an axis is involved.'''),
        H('Views and copies'),
        P('''Slicing an array does not copy the data: it creates a view, a new array object that looks at the same memory.
           Changing the view changes the original. This makes slicing fast and is usually what you want, but it surprises
           everyone once. When an independent copy is needed, ask for it with .copy(). Boolean and integer-list indexing,
           by contrast, always return copies.'''),
        CODE('python', '''
first_two = weekly[:, :2]
first_two[0, 0] = 999
print(weekly[0, 0])

weekly[0, 0] = 31
safe = weekly[:, :2].copy()
safe[0, 0] = 999
print(weekly[0, 0])
''', result='''
            999
            31
            ''', run=True, chain=True),
        H('Random numbers, reproducibly'),
        P('''Simulation is a core analytical tool, and NumPy's random generator is fast and statistically sound. Create one
           generator with an explicit seed and draw everything from it; the same seed gives the same numbers on every run and
           every machine, which makes analyses reproducible and tests possible. The older np.random.seed and module-level
           functions still work but share global state, which makes code harder to reason about.'''),
        CODE('python', '''
rng = np.random.default_rng(7)
amounts = rng.lognormal(mean=7.5, sigma=1.0, size=10_000).round()
print(amounts[:5])
print(round(amounts.mean()), np.median(amounts), np.percentile(amounts, [90, 99]).round())
print((amounts > 10_000).mean())
''', result='''
            [1810. 2438. 1375.  742. 1147.]
            2933 1784.0 [ 6368. 17925.]
            0.0428
            ''', run=True, chain=True),
        P('''The 10,000 simulated mobile-money transaction amounts follow a lognormal distribution, a common shape for money:
           most amounts are moderate and a few are very large. The mean, 2,933 ouguiyas, is well above the median, 1,784,
           because the large amounts pull it up; the 99th percentile is ten times the median. The mean of a boolean mask is
           the proportion of True values: 4.28 percent of transactions exceed 10,000. These summaries will matter again in
           module 3, where long tails are mistaken for errors.'''),
        H('Missing values'),
        P('''NumPy represents a missing floating-point value as NaN, not a number. Any arithmetic involving NaN gives NaN, so
           one missing reading turns a mean into NaN. The nan-prefixed functions ignore missing values, and np.isnan finds
           them. Integer arrays cannot hold NaN at all, one of the reasons pandas adds its own missing-value handling on top
           of NumPy.'''),
        CODE('python', '''
rain = np.array([12.0, 0.0, np.nan, 31.5, 4.0, np.nan, 0.0])
print(rain.mean(), np.nanmean(rain), np.isnan(rain).sum(), np.nansum(rain))
''', result='''
            nan 9.5 2 47.5
            ''', run=True, chain=True),
        P('''Seven days of rainfall in millimetres, two of them unrecorded. The plain mean is NaN, which is honest: it refuses to
           pretend. nanmean returns 9.5 by averaging the five recorded days, which is reasonable only if the missing days are
           not systematically different, for example if the gauge failed during the heaviest storms. Deciding whether
           ignoring missing values is acceptable is an analytical judgement, not a function call; module 3 returns to it.'''),
        H('Common mistakes'),
        LIST(
            'Looping over array elements in Python instead of writing a vectorised expression.',
            'Aggregating along the wrong axis; remember that the named axis disappears.',
            'Combining masks with and or or instead of & and |, or forgetting the parentheses.',
            'Modifying a slice and unknowingly changing the original array.',
            'Using unseeded or global random state, so results cannot be reproduced.',
        ),
        EX('ex1', 'Largest weekly rise per market',
           'Combine np.diff, argmax and max along an axis.',
           '''The starter code creates markets and the weekly price array from this lesson. For each market, print the market
              name, the week number (counting weeks from 1) in which its largest week-on-week rise ended, and the size of that
              rise, separated by spaces. If a market's largest rise occurs more than once, report the first.''',
           solution=WEEKLY + '''
change = np.diff(weekly, axis=1)
week = change.argmax(axis=1) + 2
rise = change.max(axis=1)
for name, w, r in zip(markets, week, rise):
    print(name, int(w), int(r))
''',
           expected='''
            Nouakchott 6 2
            Rosso 4 1
            Kaedi 4 2
            Nema 5 2
            ''',
           hint='np.diff(weekly, axis=1) gives the rises; argmax(axis=1) gives the position of each row\'s largest.',
           hints=['Change column j is the rise from week j + 1 to week j + 2 when weeks are counted from 1.',
                  'argmax returns the first position of the maximum, which handles ties as required.'],
           checks=['np.diff(weekly, axis=1)', 'argmax(axis=1)', 'max(axis=1)'],
           starter=WEEKLY + '''
change = np.diff(weekly, axis=1)
''',
           explanation='''Six weeks give five changes. The change at position j ends in week j + 2 counting from 1, so the
              argmax is shifted by two. argmax returns the first maximum, so Rosso reports week 4, not week 6.'''),
        EX('ex2', 'Standardise the columns',
           'Use broadcasting along axis 0.',
           '''Standardise each week's prices across the four markets: subtract the column mean and divide by the column
              standard deviation, using weekly.mean(axis=0) and weekly.std(axis=0). Print the standardised values of the last
              week, rounded to two decimals with np.round.''',
           solution=WEEKLY + '''
z = (weekly - weekly.mean(axis=0)) / weekly.std(axis=0)
print(np.round(z[:, -1], 2))
''',
           expected='''
            [ 0.09 -1.31 -0.26  1.49]
            ''',
           hint='The column statistics have shape (6,), which broadcasts down the four rows.',
           hints=['The last week is z[:, -1].'],
           checks=['weekly.mean(axis=0)', 'weekly.std(axis=0)', 'z[:, -1]'],
           starter=WEEKLY,
           explanation='''Each week is now measured in standard deviations from that week's mean across markets: Nema was
              1.49 standard deviations above the average in week 6 and Rosso 1.31 below.'''),
        SUMMARY(
            'NumPy arrays hold one dtype in contiguous memory and support whole-array arithmetic.',
            'Index with one position per dimension; aggregations collapse the axis you name.',
            'Masks select and count elements; np.where chooses element by element.',
            'Broadcasting stretches dimensions of length 1; use keepdims=True and check shapes.',
            'Slices are views; seed one random generator; NaN propagates unless nan-functions are used.',
        ),
    ])

L2 = lesson(
    'da-l2', 'Numbers, Shapes and Simulation', 'da-m1',
    objectives=[
        'Choose dtypes deliberately and recognise integer overflow and floating-point error',
        'Reshape, stack, sort and bin arrays to prepare data for analysis',
        'Summarise distributions with percentiles, histograms and counts',
        'Answer a practical question by vectorised simulation over many scenarios',
    ],
    prerequisites=['Lesson 1 of this course'],
    references=[
        ('numpy-basics', 'Shape manipulation, sorting and statistics'),
        ('py-decimal', 'decimal: exact decimal arithmetic for money'),
        ('mpl-quickstart', 'Plotting the simulated paths'),
    ],
    blocks=[
        P('''The previous lesson treated arrays as convenient containers. This one looks at what the numbers inside them really
           are, how to rearrange them, and how to use them to answer a question that no dataset answers directly. The
           question for the end of the lesson comes from mobile-money operations: how much cash float should an agent start
           the month with so that they rarely run out? It is answered by simulating a thousand agents at once.'''),
        H('Dtypes are decisions'),
        P('''Every array has a fixed-size element type. Integers come in 8, 16, 32 and 64 bits, floats in 32 and 64 bits.
           Smaller types save memory, which matters for arrays of hundreds of millions of values, but each has a range, and
           NumPy array arithmetic does not check it: values that do not fit wrap around silently.'''),
        CODE('python', '''
import numpy as np

small = np.array([120, 125], dtype=np.int8)
print(small + 10)
print(np.iinfo(np.int8).min, np.iinfo(np.int8).max)

print(np.array([2_000_000_000], dtype=np.int32) * 2)
print(np.array([2_000_000_000]) * 2)

for dtype in [np.float64, np.float32, np.int32, np.int16]:
    print(np.dtype(dtype).name, np.zeros(1_000_000, dtype=dtype).nbytes)
''', result='''
            [-126 -121]
            -128 127
            [-294967296]
            [4000000000]
            float64 8000000
            float32 4000000
            int32 4000000
            int16 2000000
            ''', run=True, chain=True),
        P('''An int8 holds values from -128 to 127, so 120 + 10 wrapped round to -126, with no warning. The same happens to an
           int32 total that passes about 2.1 billion, a figure a national payment system reaches easily when amounts are
           summed in ouguiyas. The default int64 is safe for such totals. Memory scales with the type: a million float64
           values take 8 MB, float32 half that. Use the defaults unless memory is a measured problem, and when downcasting,
           check the data's range first with min and max. pandas makes the same choices under the hood, and its
           memory_usage method reports what each column costs.'''),
        H('Floating-point numbers'),
        P('''Floats store numbers in binary with about 16 significant decimal digits for float64 and about 7 for float32. Most
           decimal fractions, such as 0.1, have no exact binary representation, so tiny errors appear and accumulate. Never
           compare floats with ==; use np.isclose with a tolerance. For money, store amounts as integers in the smallest
           unit, which for the ouguiya is the khoums, one fifth of an ouguiya, or use Python's decimal module where exact
           decimal arithmetic is required.'''),
        CODE('python', '''
print(0.1 + 0.2 == 0.3, np.isclose(0.1 + 0.2, 0.3))

fees = np.full(1_000_000, 0.1)
print(fees.sum())
fees_in_tenths = np.full(1_000_000, 1)
print(fees_in_tenths.sum() / 10)

print(np.float32(16_777_217))
''', result='''
            False True
            100000.00000000003
            100000.0
            1.6777216e+07
            ''', run=True, chain=True),
        P('''A million fees of 0.1 should total exactly 100,000. As floats, the total is off in the eleventh decimal, harmless in
           a chart and unacceptable in an accounting reconciliation that compares totals exactly. Counting in integer tenths
           gives the exact answer. The last line shows float32's limit: it cannot represent 16,777,217 and rounds it to
           16,777,216. Identifiers and large counts should never be stored as float32.'''),
        H('Reshaping and combining'),
        P('''reshape gives an array a new shape with the same elements in the same order, as long as the total size is
           unchanged; one dimension may be given as -1 to let NumPy compute it. ravel flattens back to one dimension, and .T
           transposes rows and columns. vstack, column_stack and concatenate join arrays.'''),
        CODE('python', '''
daily = np.arange(1, 29)
weeks = daily.reshape(4, 7)
print(weeks)
print(weeks.sum(axis=1), weeks.T.shape, weeks.ravel()[:3])

a = np.array([1, 2, 3])
b = np.array([10, 20, 30])
print(np.vstack([a, b]))
print(np.column_stack([a, b]))
print(np.concatenate([a, b]))
''', result='''
            [[ 1  2  3  4  5  6  7]
             [ 8  9 10 11 12 13 14]
             [15 16 17 18 19 20 21]
             [22 23 24 25 26 27 28]]
            [ 28  77 126 175] (7, 4) [1 2 3]
            [[ 1  2  3]
             [10 20 30]]
            [[ 1 10]
             [ 2 20]
             [ 3 30]]
            [ 1  2  3 10 20 30]
            ''', run=True, chain=True),
        P('''Reshaping 28 daily values into four rows of seven turns a weekly total into a sum along axis 1. This only works
           because the data starts on the first day of a week and has no gaps; reshaping assumes a regular layout, and data
           with missing days needs the calendar techniques of the databases course or pandas' resampling, covered in the next
           module.'''),
        H('Sorting, ranking and binning'),
        P('''np.sort returns sorted values, while np.argsort returns the positions that would sort the array, which is what you
           need to reorder a parallel array such as market names. np.digitize assigns each value to a bin given by edges,
           and np.unique with return_counts counts each distinct value. The example bins the simulated transaction amounts
           of the previous lesson into bands, a typical step in preparing a report or a fee schedule.'''),
        CODE('python', '''
markets = np.array(["Nouakchott", "Rosso", "Kaedi", "Nema"])
latest = np.array([35, 31, 34, 39])
order = np.argsort(latest)
print(order, markets[order], markets[np.argsort(-latest)][:2])

rng = np.random.default_rng(7)
amounts = rng.lognormal(mean=7.5, sigma=1.0, size=10_000).round()
bands = np.digitize(amounts, [500, 2_000, 10_000])
labels = np.array(["under 500", "500-1,999", "2,000-9,999", "10,000+"])
values, counts = np.unique(bands, return_counts=True)
for value, count in zip(values, counts):
    print(f"{labels[value]:>12}: {count:5d} ({count / amounts.size:.1%})")
''', result='''
            [1 2 0 3] ['Rosso' 'Kaedi' 'Nouakchott' 'Nema'] ['Nema' 'Nouakchott']
               under 500:  1012 (10.1%)
               500-1,999:  4437 (44.4%)
             2,000-9,999:  4123 (41.2%)
                 10,000+:   428 (4.3%)
            ''', run=True, chain=True),
        P('''argsort(latest) lists the positions from cheapest to dearest; sorting the negated array gives the dearest first,
           so the two most expensive markets are Nema and Nouakchott. digitize returned 0 for amounts below 500, 1 for 500 to
           1,999, and so on, which index directly into the labels. Each bin includes its left edge: an amount of exactly
           2,000 falls in the third band. State bin boundaries explicitly in reports, because readers cannot guess them.'''),
        H('Distributions in numbers'),
        P('''Before any chart, a distribution can be summarised with percentiles and a histogram computed as numbers.
           np.histogram returns the count in each bin and the bin edges. For amounts spanning several orders of magnitude, a
           histogram of the logarithm is far more informative than one of the raw values, whose first bin would contain
           almost everything.'''),
        CODE('python', '''
counts, edges = np.histogram(np.log10(amounts), bins=6)
print(counts)
print(np.round(edges, 2))
print(round(10 ** edges[0]), round(10 ** edges[-1]))
''', result='''
            [  79 1323 4458 3480  637   23]
            [1.66 2.22 2.78 3.34 3.9  4.46 5.02]
            46 104989
            ''', run=True, chain=True),
        P('''On a log scale, the amounts form a single hump from about 46 to about 105,000 ouguiyas, centred between 10^2.78 and
           10^3.34, that is between roughly 600 and 2,200. Module 4 draws such histograms with Matplotlib and Seaborn; knowing
           what the numbers should look like first is how you check a chart.'''),
        H('Resampling: how sure is a median?'),
        P('''A median computed from a sample is itself uncertain: another sample would give a slightly different value. The
           bootstrap estimates that uncertainty by resampling the data with replacement many times and recomputing the
           statistic each time; the spread of the recomputed values approximates the sampling variability. With NumPy, all
           resamples can be drawn as one two-dimensional array and summarised along an axis. The Statistical Inference course
           explains the method's theory; here it is a showcase for vectorised thinking.'''),
        CODE('python', '''
sample = amounts[:2_000]
resamples = rng.choice(sample, size=(2_000, sample.size), replace=True)
medians = np.median(resamples, axis=1)
print(np.median(sample), np.percentile(medians, [2.5, 97.5]))
''', result='''
            1700.0 [1633.4875 1755.    ]
            ''', run=True, chain=True),
        P('''Each of the 2,000 rows is a resample of the first 2,000 amounts, and np.median along axis 1 computes all 2,000
           medians at once, from four million numbers, in a fraction of a second. The middle 95 percent of the bootstrap
           medians, from about 1,633 to 1,755 ouguiyas, gives a plausible range for the median of the population the sample
           came from, around the sample median of 1,700. The full set of 10,000 amounts had a median of 1,784, slightly
           above this range, a reminder that a 95 percent interval misses sometimes and that the first 2,000 amounts are
           just one sample. Reporting such a range alongside the point estimate is a habit that distinguishes careful
           analysis: a median of 1,700 known to within about 60 ouguiyas supports different decisions than one known to
           within 600.'''),
        H('Simulation: how much float does an agent need?'),
        P('''A mobile-money agent holds cash and electronic float. Customers depositing cash reduce the agent's electronic float;
           customers withdrawing cash increase it and reduce the cash. Running out of electronic float means turning
           depositors away. Suppose, for the sake of the exercise, that an agent sees on average 20 deposits and 21
           withdrawals a day, each of 1,500 ouguiyas, with the daily numbers varying randomly like Poisson counts. Starting
           with 50,000 ouguiyas of float, how likely is the agent to run out within 30 days? No dataset answers that, but a
           simulation of 1,000 agents does, in a few vectorised lines.'''),
        F(r'B_{a,t} = B_0 + \sum_{s=1}^{t} \left(D_{a,s} - W_{a,s}\right)',
          (r'B_{a,t}', "agent a's float balance at the end of day t"),
          (r'B_0', 'the starting float'),
          (r'D_{a,s}, W_{a,s}', "the value of agent a's float-consuming and float-replenishing transactions on day s")),
        CODE('python', '''
rng = np.random.default_rng(2026)
agents, days = 1_000, 30
deposits = rng.poisson(lam=20, size=(agents, days)) * 1_500
withdrawals = rng.poisson(lam=21, size=(agents, days)) * 1_500
net = deposits - withdrawals

for start in [50_000, 100_000, 150_000]:
    balance = start + np.cumsum(net, axis=1)
    ran_out = (balance < 0).any(axis=1)
    print(f"start {start:>7,}: {ran_out.mean():.1%} of agents run out within {days} days")

balance = 50_000 + np.cumsum(net, axis=1)
ran_out = (balance < 0).any(axis=1)
first_day = (balance < 0).argmax(axis=1) + 1
print("median day of running out:", np.median(first_day[ran_out]))
print("final balance percentiles 5/50/95:", np.percentile(balance[:, -1], [5, 50, 95]))
''', result='''
            start  50,000: 57.4% of agents run out within 30 days
            start 100,000: 18.1% of agents run out within 30 days
            start 150,000: 2.7% of agents run out within 30 days
            median day of running out: 15.0
            final balance percentiles 5/50/95: [-82075.   8000.  92000.]
            ''', run=True, chain=True),
        P('''Each row of deposits and withdrawals is one agent's month, so cumsum along axis 1 produces 1,000 balance paths at
           once. With 50,000 of starting float, more than half the agents run out within the month, typically around day 15;
           with 150,000, fewer than 3 percent do. The reason is in the assumptions: withdrawals slightly outnumber deposits,
           so balances drift down by about 1,500 a day on average, and randomness spreads the paths widely around that
           drift. The chart below shows forty of the simulated agents starting with 50,000.'''),
        CODE('python', '''
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(8, 4))
day_numbers = np.arange(1, days + 1)
for path, out in zip(balance[:40], ran_out[:40]):
    ax.plot(day_numbers, path / 1000, color="#D55E00" if out else "#0072B2", linewidth=1, alpha=0.6)
ax.axhline(0, color="#1F2937", linewidth=1)
ax.plot([], [], color="#D55E00", label="ran out at least once")
ax.plot([], [], color="#0072B2", label="never ran out")
ax.set_xlabel("day of the month")
ax.set_ylabel("float balance (thousand MRU)")
ax.set_title("Half the simulated agents starting with 50,000 MRU run out of float")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2)
ax.spines[["top", "right"]].set_visible(False)
''', result='''
            ''', run=True, chain=True, figure='da-float-paths'),
        FIG('da-float-paths', 'A line chart of 40 simulated float balances over 30 days, in thousands of ouguiyas, all starting at 50. Blue lines stay above zero; vermilion lines cross below the black zero line at least once. The paths fan out over the month, from about minus 90 to about plus 145 by day 30, with a slight downward drift overall; most vermilion paths cross zero after day 10. A legend below the chart names the two colours.',
            '''Forty simulated agents with 50,000 MRU of starting float, using the illustrative assumptions in the text.'''),
        P('''A simulation is only as good as its assumptions, and these are deliberately simple: fixed transaction sizes,
           independent days, no restocking. A real study would estimate the rates from transaction data, include the
           agent's ability to rebalance at a bank, and report the sensitivity of the answer to each assumption. What the
           vectorised approach gives is speed: trying a new assumption across a thousand agents takes milliseconds, so the
           analysis can explore many scenarios rather than one. The same pattern, one row per scenario and one column per
           step, serves for queues at a branch, stock levels in a shop or the spread of a rumour through a network, whenever
           the question is about what is likely rather than what was recorded.'''),
        TIP('''Simulations deserve the same discipline as experiments: fix the seed, record the assumptions next to the code,
           and check that the output responds sensibly to changes, for example that a larger starting float never increases
           the share of agents who run out. Here it falls from 57.4 to 2.7 percent, as it should.'''),
        H('Common mistakes'),
        LIST(
            'Downcasting to small integer types without checking the range, so values wrap silently.',
            'Comparing floats with == or storing money as floats where exact totals matter.',
            'Reshaping data that has gaps or does not start at a period boundary.',
            'Drawing histograms of heavy-tailed data on a linear scale, hiding the shape.',
            'Reporting a simulated answer without its assumptions and their sensitivity.',
        ),
        EX('ex1', 'Count amounts per band',
           'Bin values with np.digitize and count with np.bincount.',
           '''The starter creates the 10,000 simulated amounts with seed 7. Assign each amount to a band with np.digitize using
              the edges [500, 2_000, 10_000], then count the amounts in each band with np.bincount(bands, minlength=4) and
              print the counts.''',
           solution='''
import numpy as np

rng = np.random.default_rng(7)
amounts = rng.lognormal(mean=7.5, sigma=1.0, size=10_000).round()
bands = np.digitize(amounts, [500, 2_000, 10_000])
print(np.bincount(bands, minlength=4))
''',
           expected='''
            [1012 4437 4123  428]
            ''',
           hint='np.digitize(amounts, [500, 2_000, 10_000]) returns band numbers from 0 to 3.',
           hints=['np.bincount counts how many times each non-negative integer occurs; minlength=4 guarantees four counts.'],
           checks=['np.digitize(amounts, [500, 2_000, 10_000])', 'np.bincount(bands, minlength=4)'],
           starter='''
import numpy as np

rng = np.random.default_rng(7)
amounts = rng.lognormal(mean=7.5, sigma=1.0, size=10_000).round()
''',
           explanation='''bincount gives the same counts as np.unique with return_counts here, and also reports zero for a
              band that happens to be empty, which unique would omit.'''),
        EX('ex2', 'Probability of dipping below a threshold',
           'Run a vectorised simulation and summarise it.',
           '''Using the same simulated deposits and withdrawals as the lesson (seed 2026, 1,000 agents, 30 days, Poisson rates
              20 and 21, 1,500 MRU each), start every agent with 100,000 MRU and compute the share of agents whose balance
              falls below 20,000 at least once during the month. Print it formatted as a percentage with one decimal, for
              example 12.3%.''',
           solution='''
import numpy as np

rng = np.random.default_rng(2026)
agents, days = 1_000, 30
deposits = rng.poisson(lam=20, size=(agents, days)) * 1_500
withdrawals = rng.poisson(lam=21, size=(agents, days)) * 1_500
balance = 100_000 + np.cumsum(deposits - withdrawals, axis=1)
share = (balance < 20_000).any(axis=1).mean()
print(f"{share:.1%}")
''',
           expected='''
            31.9%
            ''',
           hint='np.cumsum(deposits - withdrawals, axis=1) gives each agent\'s running net flow.',
           hints=['(balance < 20_000).any(axis=1) is True for agents who dipped below the threshold at least once.',
                  'The mean of that boolean array is the share.'],
           checks=['np.cumsum(deposits - withdrawals, axis=1)', '(balance < 20_000).any(axis=1)'],
           starter='''
import numpy as np

rng = np.random.default_rng(2026)
agents, days = 1_000, 30
deposits = rng.poisson(lam=20, size=(agents, days)) * 1_500
withdrawals = rng.poisson(lam=21, size=(agents, days)) * 1_500
''',
           explanation='''Draw the random numbers in the same order as the lesson so that the seed reproduces the same
              months. A threshold of 20,000 above zero gives a safety margin, so more agents breach it, 31.9 percent, than
              reach zero, 18.1 percent in the lesson.'''),
        SUMMARY(
            'Choose dtypes deliberately: small integers wrap silently, float32 loses precision, int64 is the safe default.',
            'Compare floats with np.isclose and keep money in integer units when totals must be exact.',
            'reshape, transpose and stack rearrange data; reshaping assumes regular, gap-free layouts.',
            'argsort reorders parallel arrays; digitize and bincount bin and count; histograms of logs suit heavy tails.',
            'Vectorised simulation answers what-if questions quickly; always report its assumptions.',
        ),
    ])

LESSONS = [L1, L2]

QUIZ = quiz('da-m1-quiz', 'Module 1 quiz: Numerical Python with NumPy', 'da-m1', difficulty='Intermediate', minutes=10, questions=[
    Q('mcq', 'An array has shape (4, 6). What is the shape of arr.mean(axis=0)?',
      ['(4,)', '(6,)', '(4, 6)', '()'], 1,
      '''The named axis disappears: collapsing axis 0 leaves one value per column.''',
      ('numpy-basics', 'Basic operations')),
    Q('code-output', 'What does this print?',
      ['[11 12]', '[10 20]', '[[11 12] [21 22]]', 'An error'], 2,
      '''A (2, 1) column broadcasts against a (2,) row to give a (2, 2) result.''',
      ('numpy-broadcasting', 'General broadcasting rules'),
      code='''
        import numpy as np
        col = np.array([[10], [20]])
        row = np.array([1, 2])
        print(col + row)
        ''', lang='python'),
    Q('find-the-bug', 'This line should select prices between 30 and 34 but raises an error. Why?',
      ['Arrays cannot be compared', 'Python\'s and does not work element-wise; use (prices >= 30) & (prices < 34)', 'The comparison needs np.where', 'prices must be sorted'], 1,
      '''Combine masks with &, | and ~, with parentheses around each comparison.''',
      ('numpy-indexing', 'Boolean array indexing'),
      code='''
        selected = prices[prices >= 30 and prices < 34]
        ''', lang='python'),
    Q('true-false', 'True or false: changing an element of weekly[:, :2] can change weekly itself.',
      ['True', 'False'], 0,
      '''Basic slices are views of the same memory; use .copy() for independence.''',
      ('numpy-indexing', 'Views and copies')),
    Q('mcq', 'Why should random simulations use np.random.default_rng(seed)?',
      ['It is the only generator available', 'A seeded generator gives reproducible results without shared global state', 'It is cryptographically secure', 'It avoids floating-point error'], 1,
      '''Reproducibility makes analyses checkable and tests possible.''',
      ('numpy-random', 'Random Generator')),
    Q('code-output', 'What does np.nanmean([2.0, np.nan, 4.0]) return?',
      ['nan', '2.0', '3.0', '6.0'], 2,
      '''nanmean ignores the missing value and averages 2 and 4.''',
      ('numpy-basics', 'Missing values'),
      code='''
        import numpy as np
        print(np.nanmean([2.0, np.nan, 4.0]))
        ''', lang='python'),
    Q('scenario', 'A total of transaction amounts in an int32 array suddenly becomes negative. What happened?',
      ['A refund was recorded', 'The sum exceeded the int32 range and wrapped around silently', 'NaN values were present', 'The array was sorted'], 1,
      '''int32 holds about plus or minus 2.1 billion; use int64 for large totals.''',
      ('numpy-basics', 'Data types')),
    Q('mcq', 'Which is the safest way to store money amounts for exact reconciliation?',
      ['float32', 'float64', 'Integers in the smallest currency unit, or decimal', 'Strings'], 2,
      '''Binary floats cannot represent most decimal fractions exactly.''',
      ('py-decimal', 'decimal module')),
    Q('mcq', 'What does np.argsort(values) return?',
      ['The sorted values', 'The positions that would sort the array', 'The rank of the largest value', 'A boolean mask'], 1,
      '''Use the positions to reorder a parallel array, such as names.''',
      ('numpy-basics', 'Sorting')),
    Q('multiple-answer', '''Which statements about the float simulation in this module are true? (1) Each row was one
       agent's month (2) cumsum along axis 1 produced the balance paths (3) The results hold regardless of the assumptions
       (4) A larger starting float reduced the share of agents running out''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''Simulated answers depend on their assumptions, which must be reported.''',
      ('numpy-basics', 'Vectorised computation')),
])
