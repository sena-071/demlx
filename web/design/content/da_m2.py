"""Data Analysis and Visualization, module 2: grouping, reshaping and combining tables with pandas."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz

M = ('da-m2', 'Grouping, Reshaping and Combining Tables')

DATA = '''
import numpy as np
import pandas as pd

rng = np.random.default_rng(12)
agents = pd.DataFrame({
    "agent_id": range(1, 41),
    "district": np.repeat(["Ksar", "Arafat", "Riyad", "Teyarett"], 10),
    "opened": pd.Timestamp("2024-01-01") + pd.to_timedelta(rng.integers(0, 600, 40), unit="D"),
})
n = 3_000
txn = pd.DataFrame({
    "txn_id": range(1, n + 1),
    "agent_id": rng.integers(1, 41, n),
    "day": pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 90, n), unit="D"),
    "kind": rng.choice(["deposit", "withdrawal", "transfer"], n, p=[0.5, 0.35, 0.15]),
    "amount": rng.lognormal(7.5, 0.9, n).round(-1).astype(int),
})
txn = txn.merge(agents[["agent_id", "district"]], on="agent_id", how="left", validate="many_to_one")
'''

SMALL = '''
import pandas as pd

agents = pd.DataFrame({"agent_id": [1, 2, 3, 4], "district": ["Ksar", "Ksar", "Arafat", "Riyad"]})
txn = pd.DataFrame({"txn_id": range(1, 8), "agent_id": [1, 2, 2, 3, 5, 1, 3],
                    "amount": [500, 1200, 300, 800, 950, 400, 1500]})
'''

L3 = lesson(
    'da-l3', 'Grouping and Aggregation in pandas', 'da-m2',
    objectives=[
        'Split a table into groups and aggregate each group with groupby and named aggregation',
        'Add group-level features to individual rows with transform, and keep or drop whole groups with filter',
        'Summarise two dimensions at once with pivot tables and cross-tabulations',
        'Aggregate over time with resampling, calendars and rolling windows',
    ],
    prerequisites=['Data Cleaning with Pandas', 'Lessons 1 and 2 of this course'],
    references=[
        ('pandas-groupby', 'Group by: split-apply-combine'),
        ('pandas-reshaping', 'Pivot tables and cross-tabulations'),
        ('pandas-timeseries', 'Resampling and rolling windows'),
        ('pandas-categorical', 'Categorical data and observed groups'),
    ],
    blocks=[
        P('''Most analytical questions are questions about groups: total deposits per district, median transaction per agent,
           monthly volume per transaction type. pandas answers them with groupby, which follows a pattern named
           split-apply-combine: split the rows into groups by one or more keys, apply a computation to each group, and
           combine the results into a new table. The pattern is the same as GROUP BY in SQL, which the databases course
           covered, but pandas adds operations SQL makes awkward, such as attaching a group statistic to every row.'''),
        P('''The examples use 3,000 synthetic mobile-money transactions handled by 40 agents in four districts of Nouakchott
           during the first quarter of 2026. They are generated with a fixed seed, and the district of each agent is joined
           in from an agents table, a step the next lesson examines in detail.'''),
        CODE('python', DATA + '''
print(txn.head())
print(txn.dtypes)
print(txn.shape)
''', result='''
               txn_id  agent_id        day        kind  amount  district
            0       1        28 2026-02-04  withdrawal     860     Riyad
            1       2        27 2026-03-24  withdrawal     340     Riyad
            2       3        28 2026-03-24     deposit    2800     Riyad
            3       4        38 2026-02-20     deposit    2400  Teyarett
            4       5        17 2026-01-05    transfer    2270    Arafat
            txn_id               int64
            agent_id             int64
            day         datetime64[us]
            kind                   str
            amount               int64
            district               str
            dtype: object
            (3000, 6)
            ''', run=True, chain=True),
        P('''Each row is one transaction. The dtypes show what pandas 3 infers: integers, a datetime column with microsecond
           resolution, and the dedicated string dtype str for text columns. Checking dtypes before grouping catches a common
           problem early: amounts read from a file as text would be concatenated rather than summed.'''),
        H('groupby and aggregation'),
        P('''txn.groupby("kind") splits the rows by transaction type; selecting a column and calling agg applies one or more
           aggregation functions to each group. The result is a table indexed by the group keys.'''),
        CODE('python', '''
print(txn.groupby("kind")["amount"].agg(["count", "sum", "mean", "median"]).round(1))
''', result='''
                        count      sum    mean  median
            kind
            deposit      1463  4105370  2806.1  1830.0
            transfer      461  1290180  2798.7  1720.0
            withdrawal   1076  2975620  2765.4  1800.0
            ''', run=True, chain=True),
        P('''Deposits are the most frequent type, about half the transactions. In every group the mean is far above the median,
           the signature of the long-tailed amounts met in module 1; for typical values, report medians. The groups are
           sorted by key by default; pass sort=False to keep them in order of first appearance.'''),
        H('Named aggregation and several keys'),
        P('''Grouping by a list of columns creates one group per combination. Named aggregation, written as new_name=(column,
           function), states exactly which column each output comes from and gives the outputs clear names, which matters
           once a summary has more than one column. reset_index turns the group keys back into ordinary columns, ready for
           further processing or export.'''),
        CODE('python', '''
summary = (txn.groupby(["district", "kind"])
              .agg(n=("amount", "size"), total=("amount", "sum"), median=("amount", "median"))
              .reset_index())
print(summary.head(6))
''', result='''
              district        kind    n   total  median
            0   Arafat     deposit  350  939790  1695.0
            1   Arafat    transfer  124  302130  1525.0
            2   Arafat  withdrawal  263  720020  1890.0
            3     Ksar     deposit  358  990380  1770.0
            4     Ksar    transfer  113  335470  1620.0
            5     Ksar  withdrawal  262  725040  1820.0
            ''', run=True, chain=True),
        P('''size counts rows in each group, while count counts non-missing values of a column; they differ only when the column
           has missing values, which is a useful check in itself. The summary table has one row per district and type, a
           tidy shape that the reshaping tools of the next lesson can turn into whatever layout a report needs.'''),
        H('Custom aggregations'),
        P('''agg accepts any function that reduces a Series to one value, including lambdas and methods with arguments.
           Questions like "what share of each district's transactions exceed 10,000?" or "what is the 90th percentile?"
           become one more named output. Give such outputs explicit names: a column called lambda_0 in a report helps
           nobody.'''),
        CODE('python', '''
tails = txn.groupby("district")["amount"].agg(
    p90=lambda s: s.quantile(0.9),
    share_over_10k=lambda s: (s > 10_000).mean(),
)
print(tails.round(3))
''', result='''
                         p90  share_over_10k
            district                        
            Arafat    6104.0           0.027
            Ksar      5922.0           0.038
            Riyad     5951.0           0.037
            Teyarett  6363.0           0.031
            ''', run=True, chain=True),
        P('''The 90th percentile and the share of large transactions describe the tail of each district's distribution, which
           the median alone hides. Custom functions run in Python for each group, so they are slower than the built-in
           names such as "sum" and "median", which run in compiled code; on millions of rows, prefer built-ins and compute
           shares as the mean of a precomputed boolean column. Here Teyarett has the highest 90th percentile, 6,363
           ouguiyas, while Ksar has the largest share of transactions above 10,000, 3.8 percent: two views of the tail that
           need not agree.'''),
        H('Ranking and ordering within groups'),
        P('''Several common questions concern the order of rows inside each group: each agent's first transaction, the running
           total of an agent's deposits through the quarter, the rank of each transaction within its district. groupby
           offers rank, cumcount, cumsum and head, which work like the window functions of SQL: they keep every row and
           compute within its group.'''),
        CODE('python', '''
ordered = txn.sort_values(["agent_id", "day", "txn_id"])
ordered["nth_for_agent"] = ordered.groupby("agent_id").cumcount() + 1
ordered["running_total"] = ordered.groupby("agent_id")["amount"].cumsum()
print(ordered.loc[ordered["agent_id"] == 1, ["day", "amount", "nth_for_agent", "running_total"]].head(4))
first = ordered.groupby("agent_id").head(1)
print(first["day"].min().date(), first["day"].max().date())
''', result='''
                        day  amount  nth_for_agent  running_total
            294  2026-01-02    6910              1           6910
            1228 2026-01-04    4990              2          11900
            2204 2026-01-05    3840              3          15740
            173  2026-01-07     980              4          16720
            2026-01-01 2026-01-04
            ''', run=True, chain=True),
        P('''Sorting first matters: cumcount and cumsum follow the current row order, so without sort_values the "first"
           transaction would be whichever row happened to come first in the file. The transaction identifier breaks ties
           between transactions on the same day, making the order deterministic. head(1) per group returns each agent's
           earliest transaction; every agent had made a first transaction by 4 January, as the earliest and latest first
           dates show. Agent 1's running total passes 16,000 ouguiyas within the first week.'''),
        TABLE(['Question', 'pandas', 'SQL'], [
            ['total per group', 'groupby(k)[c].sum()', 'SELECT k, sum(c) ... GROUP BY k'],
            ['group statistic on each row', 'groupby(k)[c].transform("median")', 'median(c) OVER (PARTITION BY k)'],
            ['keep large groups', 'groupby(k).filter(lambda g: len(g) >= 80)', 'HAVING count(*) >= 80'],
            ['running total', 'groupby(k)[c].cumsum() after sorting', 'sum(c) OVER (PARTITION BY k ORDER BY t)'],
            ['first row per group', 'sort, then groupby(k).head(1)', 'row_number() ... = 1 in a CTE'],
        ]),
        H('transform: group statistics on every row'),
        P('''Aggregation reduces each group to one row. Sometimes the group statistic is needed on the original rows instead:
           each transaction compared with its agent's usual amount, each price compared with its market's average.
           transform computes the statistic per group and broadcasts it back to the rows of that group, so the result has
           the same length as the original table. This is how group-relative features are built for both analysis and
           machine learning.'''),
        CODE('python', '''
txn["agent_median"] = txn.groupby("agent_id")["amount"].transform("median")
txn["ratio"] = txn["amount"] / txn["agent_median"]
unusual = txn.loc[txn["ratio"] > 5, ["txn_id", "agent_id", "amount", "agent_median"]]
print(unusual.head())
print(len(unusual))
''', result='''
                 txn_id  agent_id  amount  agent_median
            33       34         1   12040        2140.0
            44       45        26   11520        2000.0
            46       47        37    8450        1520.0
            62       63        33   11650        1875.0
            132     133         8   10660        1790.0
            137
            ''', run=True, chain=True),
        P('''Each transaction now carries its agent's median amount, and 137 transactions are more than five times their agent's
           median. Comparing with the agent's own typical value, rather than a global threshold, adapts to agents with
           different customer bases: 8,450 ouguiyas is unremarkable overall but unusual for agent 37. Whether such
           transactions are errors, fraud or simply large is a question for module 3; transform makes them easy to find.'''),
        H('filter: keeping whole groups'),
        P('''filter keeps or drops entire groups according to a condition on the group, such as agents with at least 80
           transactions. It returns the original rows of the groups that pass. Before choosing a threshold, look at the
           distribution of group sizes.'''),
        CODE('python', '''
per_agent = txn.groupby("agent_id").size()
print(per_agent.describe().round(1))
busy = txn.groupby("agent_id").filter(lambda g: len(g) >= 80)
print(busy["agent_id"].nunique(), len(busy))
''', result='''
            count     40.0
            mean      75.0
            std        9.7
            min       49.0
            25%       68.0
            50%       75.5
            75%       81.2
            max      100.0
            dtype: float64
            14 1192
            ''', run=True, chain=True),
        P('''Agents handled between 49 and 100 transactions each in the quarter, 75 on average. Fourteen agents reached 80 or
           more, together accounting for 1,192 transactions. Filtering on group size is common before computing per-group
           statistics, because a median from a handful of transactions is too noisy to compare. The lambda receives each
           group as a small DataFrame; for simple conditions like this one, computing the sizes once and selecting with isin
           is faster on large tables.'''),
        H('Categories and empty groups'),
        P('''When the grouping column has a fixed set of possible values, storing it as a categorical makes the set explicit.
           With observed=False, groupby reports every category, including those with no rows, which is what a report usually
           needs: a transaction type with zero volume should show as zero, not vanish. Since pandas 3, observed=True is the
           default, so empty categories disappear unless requested.'''),
        CODE('python', '''
kinds = ["deposit", "withdrawal", "transfer", "bill payment"]
txn["kind_cat"] = pd.Categorical(txn["kind"], categories=kinds)
print(txn.groupby("kind_cat", observed=False)["amount"].sum())
''', result='''
            kind_cat
            deposit         4105370
            withdrawal      2975620
            transfer        1290180
            bill payment          0
            Name: amount, dtype: int64
            ''', run=True, chain=True),
        P('''Bill payments were planned but none occurred in the data, and the report says so. The result also follows the
           categories' declared order rather than alphabetical order, which keeps tables and charts in a meaningful
           sequence, such as the stages of a loan or the months of a season. Declaring ordered=True also allows comparisons
           on ordered categories such as risk levels, for example selecting every loan rated at least medium risk.'''),
        H('Pivot tables and cross-tabulations'),
        P('''A pivot table aggregates by two keys and lays one of them out as columns, the classic spreadsheet summary.
           margins=True adds row and column totals. pd.crosstab counts combinations of two columns, and normalize="index"
           turns the counts into proportions within each row.'''),
        CODE('python', '''
totals = txn.pivot_table(index="district", columns="kind", values="amount", aggfunc="sum",
                         margins=True, margins_name="all")
print(totals)
print(pd.crosstab(txn["district"], txn["kind"], normalize="index").round(3))
''', result='''
            kind      deposit  transfer  withdrawal      all
            district
            Arafat     939790    302130      720020  1961940
            Ksar       990380    335470      725040  2050890
            Riyad     1107080    313440      682400  2102920
            Teyarett  1068120    339140      848160  2255420
            all       4105370   1290180     2975620  8371170
            kind      deposit  transfer  withdrawal
            district
            Arafat      0.475     0.168       0.357
            Ksar        0.488     0.154       0.357
            Riyad       0.497     0.148       0.355
            Teyarett    0.490     0.145       0.365
            ''', run=True, chain=True),
        P('''Teyarett handled the largest volume, 2.26 million ouguiyas. The cross-tabulation shows that the mix of
           transaction types is almost identical across districts, between 47.5 and 49.7 percent deposits. That sameness is
           an artefact of how this synthetic data was generated, every district drawing from the same probabilities; real
           data would differ, and a table like this one is how an analyst would see it.'''),
        H('Grouping by time'),
        P('''Time is a grouping key with special needs: periods such as months must be computed from timestamps, and periods
           with no activity should appear as zeros. pd.Grouper(key="day", freq="MS") groups by calendar month, labelled by
           its first day. resample does the same on a datetime index and, unlike a plain groupby, creates every period in
           the range, including empty ones. rolling computes moving statistics over a window of rows.'''),
        CODE('python', '''
monthly = txn.groupby([pd.Grouper(key="day", freq="MS"), "kind"])["amount"].sum().unstack()
print(monthly)

daily = txn.set_index("day").resample("D")["amount"].sum()
print(len(daily))
print(daily.rolling(7).mean().round(0).iloc[5:9])
''', result='''
            kind        deposit  transfer  withdrawal
            day
            2026-01-01  1433640    409100      988980
            2026-02-01  1249680    407150     1080200
            2026-03-01  1422050    473930      906440
            90
            day
            2026-01-06         NaN
            2026-01-07    101034.0
            2026-01-08     98514.0
            2026-01-09     98727.0
            Freq: D, Name: amount, dtype: float64
            ''', run=True, chain=True),
        P('''The monthly table shows February's lower deposit volume, partly explained by its 28 days; comparing daily averages
           rather than monthly totals removes that effect. resample produced all 90 days of the quarter. The seven-day
           rolling mean is NaN for the first six days, because a full window is not yet available; min_periods can relax
           that, at the cost of early values computed from fewer days. Note that rolling(7) counts rows, which equals seven
           days only because resample guaranteed one row per day; for irregular data, rolling("7D") on a datetime index uses
           a time window instead.'''),
        WARN('''groupby(...).apply with an arbitrary function is flexible but slow, and its output shape depends on what the
           function returns, which has changed between pandas versions. Prefer agg, transform and filter, which are faster
           and predictable, and reach for apply only when no built-in fits.'''),
        H('Common mistakes'),
        LIST(
            'Reporting means of long-tailed amounts instead of medians.',
            'Using count where size was meant, or the reverse, and misreading missing values.',
            'Comparing group statistics computed from very different group sizes.',
            'Losing empty categories or periods, so zero activity disappears from a report.',
            'Comparing monthly totals across months of different lengths without normalising.',
        ),
        EX('ex1', 'Summarise districts with named aggregation',
           'Group by one key and produce several named outputs.',
           '''The starter code creates the transactions table of this lesson. For each district, compute the number of
              transactions as n, the number of distinct agents as agents (with "nunique" on agent_id), and the median amount
              as median, using named aggregation. Print the result.''',
           solution=DATA + '''
by_district = txn.groupby("district").agg(n=("txn_id", "size"), agents=("agent_id", "nunique"),
                                          median=("amount", "median"))
print(by_district)
''',
           expected='''
                        n  agents  median
            district                     
            Arafat    737      10  1770.0
            Ksar      733      10  1770.0
            Riyad     730      10  1890.0
            Teyarett  800      10  1810.0
            ''',
           hint='agg(n=("txn_id", "size"), agents=("agent_id", "nunique"), median=("amount", "median")).',
           hints=['Group by "district" first; the result is indexed by district.'],
           checks=['groupby("district")', '("agent_id", "nunique")', '("amount", "median")'],
           starter=DATA,
           explanation='''Named aggregation states the column and function for each output, so the summary is
              self-documenting.'''),
        EX('ex2', 'Share of the agent total',
           'Use transform to compare rows with their group.',
           '''Add a column share holding each transaction's amount divided by its agent's total amount, using
              groupby("agent_id")["amount"].transform("sum"). Print the largest share rounded to four decimals, and the
              agent_id of the transaction that has it.''',
           solution=DATA + '''
txn["share"] = txn["amount"] / txn.groupby("agent_id")["amount"].transform("sum")
top = txn.loc[txn["share"].idxmax()]
print(round(top["share"], 4), top["agent_id"])
''',
           expected='''
            0.1462 7
            ''',
           hint='transform("sum") returns each agent\'s total on every row of that agent.',
           hints=['idxmax returns the index label of the largest value; .loc then retrieves that row.'],
           checks=['transform("sum")', 'idxmax()'],
           starter=DATA,
           explanation='''The shares of each agent's transactions add up to 1; the largest share identifies a single
              transaction that dominates its agent's quarter.'''),
        SUMMARY(
            'groupby splits, applies and combines; agg with named aggregation gives clear, explicit summaries.',
            'transform attaches group statistics to every row; filter keeps or drops whole groups.',
            'Categoricals with observed=False keep empty categories; pandas 3 defaults to observed=True.',
            'pivot_table and crosstab summarise two dimensions, with margins and proportions.',
            'Group by time with Grouper or resample, which fills empty periods; rolling computes moving statistics.',
        ),
    ])

L4 = lesson(
    'da-l4', 'Reshaping and Joining Tables', 'da-m2',
    objectives=[
        'Convert between long and wide layouts with melt, pivot, stack and unstack',
        'Join tables with merge, choosing the join type deliberately and checking row counts',
        'Detect and prevent duplicated or lost rows with validate and indicator',
        'Combine tables by stacking with concat and by nearest time with merge_asof',
    ],
    prerequisites=['Lesson 3 of this course', 'Databases and Data Modeling: joins and keys'],
    references=[
        ('pandas-reshaping', 'melt, pivot, stack and unstack'),
        ('pandas-merging', 'merge, concat, merge_asof and validate'),
        ('pandas-dupes', 'Duplicate labels'),
    ],
    blocks=[
        P('''Data rarely arrives in the shape an analysis needs. A spreadsheet of market prices has one column per week; a
           plotting library wants one row per market and week. Transactions live in one table, agents in another, fee
           schedules in a third. This lesson covers the two families of operations that fix this: reshaping, which changes a
           table's layout without changing its information, and combining, which brings information from several tables
           together. Combining is where analyses most often go silently wrong, so the lesson spends as much time on checks as
           on the operations themselves.'''),
        H('Long and wide'),
        P('''A wide table has one row per entity and one column per measurement occasion: a market per row, a week per column.
           It is compact and easy to read. A long table has one row per observation: market, week and price. It is what
           groupby, plotting libraries and databases work with, because adding a week adds rows rather than a column.
           Hadley Wickham's notion of tidy data formalises the long layout: each variable a column, each observation a row.
           melt converts wide to long; pivot converts long to wide.'''),
        CODE('python', '''
import pandas as pd

wide = pd.DataFrame({
    "market": ["Nouakchott", "Rosso", "Kaedi", "Nema"],
    "wk1": [31, 29, 30, 34], "wk2": [31, 29, 31, 35], "wk3": [32, 29, 31, 35],
})
long = wide.melt(id_vars="market", var_name="week", value_name="price")
print(long.head(5))
print(long.shape)

long["week"] = long["week"].str.removeprefix("wk").astype(int)
print(long.groupby("market")["price"].mean().round(2))
print(long.pivot(index="market", columns="week", values="price"))
''', result='''
                   market week  price
            0  Nouakchott  wk1     31
            1       Rosso  wk1     29
            2       Kaedi  wk1     30
            3        Nema  wk1     34
            4  Nouakchott  wk2     31
            (12, 3)
            market
            Kaedi         30.67
            Nema          34.67
            Nouakchott    31.33
            Rosso         29.00
            Name: price, dtype: float64
            week         1   2   3
            market
            Kaedi       30  31  31
            Nema        34  35  35
            Nouakchott  31  31  32
            Rosso       29  29  29
            ''', run=True, chain=True),
        P('''melt kept market as an identifier and turned the three week columns into 12 rows of market, week and price. The
           week labels came from column names, so they are text like "wk1"; converting them to integers makes them sortable
           and usable in arithmetic. In long form, a per-market average is an ordinary groupby. pivot restores the wide
           layout, now with integer week columns.'''),
        P('''pivot requires each index and column combination to occur once. If the data contains a duplicate observation,
           pivot refuses with "Index contains duplicate entries, cannot reshape", which is a useful alarm: either the data
           has an error, or there really are several values per cell, in which case pivot_table with an explicit aggfunc
           states how to combine them.'''),
        CODE('python', '''
duplicated = pd.concat([long, long.iloc[[0]]])
try:
    duplicated.pivot(index="market", columns="week", values="price")
except ValueError as error:
    print("ValueError:", error)
''', result='''
            ValueError: Index contains duplicate entries, cannot reshape
            ''', run=True, chain=True),
        H('Stack and unstack'),
        P('''A Series or DataFrame with a MultiIndex, such as the result of a groupby on two keys, can be reshaped by moving an
           index level into the columns with unstack, or a column level into the index with stack. They are the index-based
           equivalents of pivot and melt, and they appear constantly after grouping: the monthly table in the previous lesson
           was a two-key groupby followed by unstack.'''),
        CODE('python', '''
prices = long.set_index(["market", "week"])["price"]
print(prices.head(3))
print(prices.unstack().iloc[:2])
''', result='''
            market      week
            Nouakchott  1       31
            Rosso       1       29
            Kaedi       1       30
            Name: price, dtype: int64
            week     1   2   3
            market
            Kaedi   30  31  31
            Nema    34  35  35
            ''', run=True, chain=True),
        H('Joining with merge'),
        P('''merge combines two tables on key columns, like a SQL join. The how argument chooses what happens to rows without a
           match: inner keeps only matched rows, left keeps every row of the left table, right every row of the right
           table, outer every row of both. Choosing the wrong one silently drops data, so the professional habit is to know
           in advance how many rows the result should have and to check. The indicator argument adds a column recording
           whether each row matched.'''),
        CODE('python', SMALL + '''
inner = txn.merge(agents, on="agent_id", how="inner")
left = txn.merge(agents, on="agent_id", how="left", indicator=True)
print(len(txn), len(inner), len(left))
print(left)
print(left["_merge"].value_counts())
''', result='''
            7 6 7
               txn_id  agent_id  amount district     _merge
            0       1         1     500     Ksar       both
            1       2         2    1200     Ksar       both
            2       3         2     300     Ksar       both
            3       4         3     800   Arafat       both
            4       5         5     950      NaN  left_only
            5       6         1     400     Ksar       both
            6       7         3    1500   Arafat       both
            _merge
            both          6
            left_only     1
            right_only    0
            Name: count, dtype: int64
            ''', run=True, chain=True),
        P('''Transaction 5 belongs to agent 5, who is missing from the agents table. The inner join dropped it without a word,
           losing 950 ouguiyas from any total computed afterwards; the left join kept it with a missing district, and the
           indicator labels it left_only. Which is right depends on the question, but the unmatched row is a finding either
           way: a transaction from an unknown agent is a data-quality issue to report, not to hide.'''),
        CODE('python', '''
outer = txn.merge(agents, on="agent_id", how="outer", indicator=True)
print(outer.loc[outer["_merge"] != "both", ["agent_id", "txn_id", "district", "_merge"]])
''', result='''
               agent_id  txn_id district      _merge
            6         4     NaN    Riyad  right_only
            7         5     5.0      NaN   left_only
            ''', run=True, chain=True),
        P('''An outer join with indicator is the quickest full reconciliation between two tables: agent 4 exists but has no
           transactions, and agent 5 has a transaction but no record. Note that txn_id became a float column, 5.0, because
           integer columns in NumPy cannot hold missing values; pandas' nullable Int64 dtype avoids that when it matters.'''),
        H('Duplicate keys and exploding joins'),
        P('''A join multiplies rows: each left row is paired with every matching right row. When the right table is supposed to
           have one row per key but secretly has two, every matching left row is duplicated, and totals inflate without any
           error. This is the pandas version of the fan-out problem from the databases course. The validate argument states
           the expected relationship, and merge raises an error when the data breaks it.'''),
        CODE('python', '''
agents_dup = pd.concat([agents, pd.DataFrame({"agent_id": [2], "district": ["Arafat"]})], ignore_index=True)
exploded = txn.merge(agents_dup, on="agent_id", how="left")
print(len(exploded), exploded["amount"].sum(), txn["amount"].sum())
try:
    txn.merge(agents_dup, on="agent_id", how="left", validate="many_to_one")
except pd.errors.MergeError as error:
    print("MergeError:", str(error).splitlines()[0])
print(agents_dup[agents_dup.duplicated("agent_id", keep=False)])
''', result='''
            9 7150 5650
            MergeError: Merge keys are not unique in right dataset; not a many-to-one merge
               agent_id district
            1         2     Ksar
            4         2   Arafat
            ''', run=True, chain=True),
        P('''Agent 2 appears twice in agents_dup, perhaps because they moved from Ksar to Arafat and someone appended the new
           district instead of updating the record. The plain join turned 7 transactions into 9 and inflated the total from
           5,650 to 7,150. With validate="many_to_one", the same join fails immediately with a clear message, and
           duplicated(keep=False) shows the offending rows. Whether the fix is to keep the latest record, to model the move
           with validity dates as in a slowly changing dimension, or to correct the source, is a decision about meaning;
           validate makes sure the decision is taken.'''),
        TABLE(['Check', 'How', 'Catches'], [
            ['expected row count', 'compare len() before and after', 'dropped or duplicated rows'],
            ['key uniqueness', 'df["key"].is_unique, duplicated(keep=False)', 'duplicate dimension records'],
            ['relationship', 'merge(..., validate="many_to_one")', 'unexpected many-to-many joins'],
            ['unmatched rows', 'merge(..., indicator=True)', 'missing reference data'],
            ['totals', 'compare sums of a measure before and after', 'inflation from fan-out'],
        ]),
        H('Several keys and overlapping columns'),
        P('''Joins often need more than one key: monthly targets are set per district and month, so matching them to actual
           volumes requires both. Pass a list to on. When both tables have a column with the same name that is not a key,
           merge keeps both and adds suffixes, _x and _y by default; naming them explicitly keeps the result readable.'''),
        CODE('python', '''
actual = pd.DataFrame({"district": ["Ksar", "Ksar", "Arafat", "Arafat"], "month": [1, 2, 1, 2],
                       "volume": [1_200, 1_050, 980, 1_010]})
target = pd.DataFrame({"district": ["Ksar", "Ksar", "Arafat", "Arafat"], "month": [1, 2, 1, 2],
                       "volume": [1_100, 1_100, 1_000, 1_000]})
check = actual.merge(target, on=["district", "month"], suffixes=("_actual", "_target"), validate="one_to_one")
check["gap"] = check["volume_actual"] - check["volume_target"]
print(check)
''', result='''
              district  month  volume_actual  volume_target  gap
            0     Ksar      1           1200           1100  100
            1     Ksar      2           1050           1100  -50
            2   Arafat      1            980           1000  -20
            3   Arafat      2           1010           1000   10
            ''', run=True, chain=True),
        P('''validate="one_to_one" asserts that each district and month appears once on each side. Matching on district alone
           would have paired every month with every month, four rows becoming eight, the explosion seen above in another
           form. The gap column shows Ksar above target in January and below in February, a comparison that only makes sense
           once the keys are right.'''),
        H('Lists inside cells'),
        P('''Data from APIs and documents often contains lists in a cell, such as the phone numbers of a customer, the same
           first-normal-form problem the databases course described. explode turns each list element into its own row,
           repeating the other columns, after which ordinary grouping and joining work.'''),
        CODE('python', '''
customers = pd.DataFrame({"client_id": [1, 2, 3],
                          "phones": [["22123456", "36123456"], ["46123456"], []]})
phones = customers.explode("phones")
print(phones)
print(phones.groupby("client_id")["phones"].count())
''', result='''
               client_id    phones
            0          1  22123456
            0          1  36123456
            1          2  46123456
            2          3       NaN
            client_id
            1    2
            2    1
            3    0
            Name: phones, dtype: int64
            ''', run=True, chain=True),
        P('''Client 3's empty list became one row with a missing value rather than disappearing, so count, which ignores missing
           values, correctly reports zero phones for that client. Exploding before a join is common; exploding after one
           multiplies rows twice, so explode as late as the analysis allows and check counts as usual. Note also that the
           exploded rows share their original index labels, 0, 0, 1 and 2; call reset_index(drop=True) before any
           operation that assumes unique labels.'''),
        H('Stacking tables with concat'),
        P('''concat places tables one after another, typically monthly extracts of the same data. Columns are aligned by name;
           a column present in only some tables is filled with missing values elsewhere, which reveals schema changes
           between files. The keys argument records which table each row came from; ignore_index renumbers the rows.'''),
        CODE('python', '''
jan = pd.DataFrame({"txn_id": [1, 2], "amount": [500, 700]})
feb = pd.DataFrame({"txn_id": [3, 4], "amount": [650, 900], "channel": ["app", "ussd"]})
print(pd.concat([jan, feb], keys=["2026-01", "2026-02"], names=["month", None]))
''', result='''
                       txn_id  amount channel
            month
            2026-01 0       1     500     NaN
                    1       2     700     NaN
            2026-02 0       3     650     app
                    1       4     900    ussd
            ''', run=True, chain=True),
        P('''February's extract gained a channel column. concat did not fail; it filled January's channel with NaN, which is
           correct, since the information was not collected then, but it should be noticed and documented rather than
           discovered later as a puzzling gap in a chart. A quick comparison of the column lists of each extract before
           concatenating catches renamed columns too.'''),
        H('Joining on the nearest time'),
        P('''Some joins match on time rather than equality: each transfer should be charged the fee in force on its date, where
           fees change on specific effective dates. merge_asof matches each left row with the last right row whose key is less
           than or equal to its own, so each transfer gets the latest fee schedule that had taken effect. Both tables must be
           sorted by their time keys.'''),
        CODE('python', '''
fees = pd.DataFrame({"effective": pd.to_datetime(["2026-01-01", "2026-02-15", "2026-03-10"]),
                     "fee_pct": [1.0, 0.8, 0.9]})
transfers = pd.DataFrame({"day": pd.to_datetime(["2026-01-20", "2026-02-15", "2026-02-28", "2026-03-09", "2026-03-31"]),
                          "amount": [5000, 8000, 3000, 12000, 7000]})
priced = pd.merge_asof(transfers.sort_values("day"), fees.sort_values("effective"),
                       left_on="day", right_on="effective")
priced["fee"] = priced["amount"] * priced["fee_pct"] / 100
print(priced)
''', result='''
                     day  amount  effective  fee_pct   fee
            0 2026-01-20    5000 2026-01-01      1.0  50.0
            1 2026-02-15    8000 2026-02-15      0.8  64.0
            2 2026-02-28    3000 2026-02-15      0.8  24.0
            3 2026-03-09   12000 2026-02-15      0.8  96.0
            4 2026-03-31    7000 2026-03-10      0.9  63.0
            ''', run=True, chain=True),
        P('''The transfer on 15 February gets the new 0.8 percent fee, because the match includes equal dates, and the one on
           9 March still gets 0.8 percent, since the 0.9 percent schedule starts the next day. Getting such boundaries right
           matters for money: the allow_exact_matches argument changes whether a change takes effect on its date or the day
           after, and the choice should follow the business rule, not the default. merge_asof also accepts by= to match
           within groups, such as per currency, and tolerance= to refuse matches that are too far apart.'''),
        H('Anti-joins: what has no match'),
        P('''Questions such as "which agents made no transactions?" ask for rows without a match, an anti-join. In pandas the
           simplest form is a negated isin; the indicator approach scales to multi-column keys.'''),
        CODE('python', '''
print(agents[~agents["agent_id"].isin(txn["agent_id"])])
''', result='''
               agent_id district
            3         4    Riyad
            ''', run=True, chain=True),
        H('A joining routine'),
        P('''The checks in this lesson combine into a routine worth following for every join in an analysis. Before joining,
           state the expected relationship and row count, and check that the key that should be unique is unique. Join with
           validate and indicator. After joining, compare the row count with the expectation, inspect unmatched rows on both
           sides, and compare the totals of an important measure before and after. Record the counts in the notebook or
           pipeline log. It takes a minute and prevents the most common way analyses report wrong numbers with complete
           confidence: a join that quietly lost or duplicated rows weeks earlier, before anyone thought to look.'''),
        H('Common mistakes'),
        LIST(
            'Using an inner join by default and silently dropping unmatched rows.',
            'Joining to a table whose key is not unique, inflating rows and totals.',
            'Never comparing row counts or totals before and after a merge.',
            'Concatenating files with changed columns without noticing the new missing values.',
            'Getting effective-date boundaries wrong in time-based joins.',
        ),
        EX('ex1', 'Melt and summarise',
           'Turn a wide table into a long one.',
           '''The starter creates a wide table of rainfall in millimetres for three stations and three months. Melt it to long
              form with columns station, month and rain_mm, then print the total rainfall per station, highest first.''',
           solution='''
import pandas as pd

wide = pd.DataFrame({"station": ["Kaedi", "Rosso", "Kiffa"],
                     "jul": [62, 41, 55], "aug": [148, 96, 131], "sep": [87, 52, 70]})
long = wide.melt(id_vars="station", var_name="month", value_name="rain_mm")
print(long.groupby("station")["rain_mm"].sum().sort_values(ascending=False))
''',
           expected='''
            station
            Kaedi    297
            Kiffa    256
            Rosso    189
            Name: rain_mm, dtype: int64
            ''',
           hint='wide.melt(id_vars="station", var_name="month", value_name="rain_mm").',
           hints=['Then group by station, sum rain_mm and sort_values(ascending=False).'],
           checks=['melt(id_vars="station"', 'value_name="rain_mm"', 'sort_values(ascending=False)'],
           starter='''
import pandas as pd

wide = pd.DataFrame({"station": ["Kaedi", "Rosso", "Kiffa"],
                     "jul": [62, 41, 55], "aug": [148, 96, 131], "sep": [87, 52, 70]})
''',
           explanation='''In long form every observation is a row, so totals per station are an ordinary groupby. The
              figures are illustrative, not station records.'''),
        EX('ex2', 'A checked join',
           'Merge with validate and indicator, then report unmatched rows.',
           '''Using the small agents and txn tables from this lesson, which the starter creates, left-join txn to agents on
              agent_id with validate="many_to_one" and indicator=True. Print the number of rows in the result, then the list
              of txn_id values whose agent was not found.''',
           solution=SMALL + '''
joined = txn.merge(agents, on="agent_id", how="left", validate="many_to_one", indicator=True)
print(len(joined))
print(joined.loc[joined["_merge"] == "left_only", "txn_id"].tolist())
''',
           expected='''
            7
            [5]
            ''',
           hint='merge(agents, on="agent_id", how="left", validate="many_to_one", indicator=True).',
           hints=['Rows without a match have _merge equal to "left_only".'],
           checks=['validate="many_to_one"', 'indicator=True', '"left_only"'],
           starter=SMALL,
           explanation='''The left join keeps all seven transactions, validate guarantees no duplication, and the indicator
              isolates transaction 5, whose agent is missing from the reference table.'''),
        SUMMARY(
            'Long layouts suit grouping and plotting; wide layouts suit reading; melt and pivot convert between them.',
            'stack and unstack reshape MultiIndex results; pivot refuses duplicates, pivot_table aggregates them.',
            'Choose the join type deliberately and check row counts, key uniqueness and totals.',
            'validate catches unexpected duplicates; indicator reveals unmatched rows on both sides.',
            'concat stacks tables and exposes schema changes; merge_asof joins on the latest earlier time.',
        ),
    ])

LESSONS = [L3, L4]

QUIZ = quiz('da-m2-quiz', 'Module 2 quiz: Grouping, reshaping and combining', 'da-m2', difficulty='Intermediate', minutes=10, questions=[
    Q('mcq', 'What does groupby("agent_id")["amount"].transform("median") return?',
      ['One median per agent', 'A Series as long as the table, each row holding its agent\'s median', 'The overall median', 'A filtered table'], 1,
      '''transform broadcasts the group statistic back to the original rows.''',
      ('pandas-groupby', 'Transformation')),
    Q('mcq', 'What is the difference between size and count in a groupby?',
      ['None', 'size counts rows; count counts non-missing values of a column', 'count includes missing values', 'size only works on numbers'], 1,
      '''They differ exactly when the column has missing values.''',
      ('pandas-groupby', 'Aggregation')),
    Q('scenario', 'A report must show every transaction type, including one with no transactions this month. What should you do?',
      ['Nothing; groupby always shows it', 'Make the column categorical with all types and group with observed=False', 'Use filter', 'Use merge_asof'], 1,
      '''pandas 3 defaults to observed=True, which hides empty categories.''',
      ('pandas-categorical', 'Grouping with categoricals')),
    Q('code-output', 'A left table has 7 rows; 6 match one row each in the right table and 1 matches nothing. How many rows does an inner join return?',
      ['7', '6', '13', '1'], 1,
      '''The unmatched row is dropped by an inner join; a left join would keep it.''',
      ('pandas-merging', 'Database-style joins'),
      code='''
        inner = txn.merge(agents, on="agent_id", how="inner")
        print(len(inner))
        ''', lang='python'),
    Q('find-the-bug', 'After this merge, total amounts are higher than before. What is the most likely cause?',
      ['The amounts are floats', 'agents has duplicate agent_id values, so some transactions were repeated', 'how="left" drops rows', 'merge sorts the data'], 1,
      '''Use validate="many_to_one" to make such duplication an error.''',
      ('pandas-merging', 'Checking for duplicate keys'),
      code='''
        joined = txn.merge(agents, on="agent_id", how="left")
        print(joined["amount"].sum() > txn["amount"].sum())   # True
        ''', lang='python'),
    Q('true-false', 'True or false: pivot raises an error when an index and column combination occurs more than once.',
      ['True', 'False'], 0,
      '''pivot_table with an aggfunc combines duplicates instead.''',
      ('pandas-reshaping', 'Pivot')),
    Q('mcq', 'Which operation turns columns wk1, wk2 and wk3 into rows of week and price?',
      ['pivot', 'melt', 'merge', 'resample'], 1,
      '''melt converts wide to long; pivot does the reverse.''',
      ('pandas-reshaping', 'melt')),
    Q('scenario', 'Each transfer must be charged the fee schedule in force on its date. Which tool fits?',
      ['concat', 'merge_asof on the dates, sorted', 'crosstab', 'an inner merge on the date'], 1,
      '''merge_asof matches the latest schedule on or before each transfer's date.''',
      ('pandas-merging', 'merge_asof')),
    Q('mcq', 'Why does resample("D") suit daily totals better than groupby on the date?',
      ['It is the only way to sum', 'It creates every day in the range, including days with no rows', 'It sorts the data', 'It removes outliers'], 1,
      '''Empty days then appear as zeros instead of vanishing.''',
      ('pandas-timeseries', 'Resampling')),
    Q('multiple-answer', '''Which checks catch silent errors when joining tables? (1) Compare row counts before and after
       (2) validate="many_to_one" (3) indicator=True (4) Sorting the result''',
      ['1, 2 and 3', '1 and 4', '2 and 4', 'All four'], 0,
      '''Sorting changes the order, not the correctness, of a join.''',
      ('pandas-merging', 'Merge validation')),
])
