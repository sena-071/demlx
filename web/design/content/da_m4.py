"""Data Analysis and Visualization, module 4: charts, statistical graphics and exploratory analysis."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, FIG, lesson, quiz

M = ('da-m4', 'Visualisation and Exploratory Analysis')

TXN = '''
import numpy as np
import pandas as pd

rng = np.random.default_rng(12)
agents = pd.DataFrame({"agent_id": range(1, 41), "district": np.repeat(["Ksar", "Arafat", "Riyad", "Teyarett"], 10)})
n = 3_000
txn = pd.DataFrame({
    "agent_id": rng.integers(1, 41, n),
    "day": pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 90, n), unit="D"),
    "kind": rng.choice(["deposit", "withdrawal", "transfer"], n, p=[0.5, 0.35, 0.15]),
    "amount": rng.lognormal(7.5, 0.9, n).round(-1).astype(int),
}).merge(agents, on="agent_id", validate="many_to_one")
'''

PLOTS = '''
import numpy as np
import pandas as pd

rng = np.random.default_rng(2025)
n = 600
season = rng.choice(["wet", "dry"], n, p=[0.55, 0.45])
pump_share = np.where(season == "dry", 0.75, 0.35)
irrigation = np.where(rng.random(n) < pump_share, "pump", "gravity")
wilaya = rng.choice(["Trarza", "Gorgol", "Brakna", "Guidimakha"], n, p=[0.4, 0.25, 0.2, 0.15])
fertiliser = rng.uniform(0, 300, n).round()
wilaya_effect = pd.Series(wilaya).map({"Trarza": 0.3, "Gorgol": 0.0, "Brakna": -0.1, "Guidimakha": -0.3}).to_numpy()
yield_t = (3.0 + 1.2 * (season == "dry") + 0.4 * (irrigation == "pump") + 2.0 * (1 - np.exp(-fertiliser / 60))
           + wilaya_effect + rng.normal(0, 0.7, n))
plots = pd.DataFrame({
    "plot_id": range(1, n + 1), "wilaya": wilaya, "season": season, "irrigation": irrigation,
    "area_ha": rng.lognormal(0, 0.6, n).round(2), "fertiliser_kg_ha": fertiliser, "yield_t_ha": yield_t.round(2),
})
missing = rng.random(n) < np.where(plots["wilaya"] == "Guidimakha", 0.20, 0.03)
plots.loc[missing, "fertiliser_kg_ha"] = np.nan
plots.loc[137, "yield_t_ha"] = plots.loc[137, "yield_t_ha"] * 10   # a decimal-point error
'''

L7 = lesson(
    'da-l7', 'Charts with Matplotlib', 'da-m4',
    objectives=[
        'Build charts with Matplotlib\'s figure and axes interface and control every element',
        'Choose line, bar, scatter and histogram charts according to the question',
        'Make charts honest: zero baselines for bars, consistent scales, no dual axes',
        'Write titles that state the finding and use small multiples to compare groups',
    ],
    prerequisites=['Lessons 1 to 6 of this course'],
    references=[
        ('mpl-quickstart', 'Figures, axes and the object-oriented interface'),
        ('mpl-pyplot', 'Pyplot basics'),
        ('nist-eda', 'Graphical techniques'),
    ],
    blocks=[
        P('''A good chart lets a reader see in seconds what a table would take minutes to reveal: a trend, a gap, an outlier, a
           change. A bad chart misleads just as quickly. Matplotlib is the foundation of plotting in Python: pandas and
           Seaborn draw with it, and every element of a Matplotlib chart can be controlled. This lesson builds the most useful
           chart types with its object-oriented interface and, just as importantly, the habits that keep charts honest.'''),
        H('Figures and axes'),
        P('''A Matplotlib chart is a Figure, the whole canvas, containing one or more Axes, each a plotting area with its own x
           and y axes. plt.subplots creates both and returns them; every drawing command is then a method of an Axes: ax.plot,
           ax.bar, ax.set_title. pyplot also offers shortcut functions such as plt.plot that act on an implicit current Axes,
           convenient at the console and confusing as soon as a figure has two panels. Use the explicit form in any code that
           will be read again.'''),
        TABLE(['Element', 'Set with', 'Purpose'], [
            ['title', 'ax.set_title', 'state the finding, not just the topic'],
            ['axis labels', 'ax.set_xlabel, ax.set_ylabel', 'name the quantity and its unit'],
            ['limits', 'ax.set_xlim, ax.set_ylim', 'control the range; bars start at zero'],
            ['legend', 'ax.legend', 'identify series when direct labels do not fit'],
            ['spines', 'ax.spines[...].set_visible', 'remove the top and right frame lines'],
            ['annotation', 'ax.annotate', 'point at the feature the reader should notice'],
        ]),
        H('Line charts for change over time'),
        P('''A line chart shows how a quantity changes along an ordered axis, usually time. The example plots the rice price index
           of module 1, each market's prices divided by its first week, so that markets starting at different levels can be
           compared by growth. The colours come from the Okabe-Ito palette, chosen to remain distinguishable for readers with
           the common forms of colour-vision deficiency; markers add a second cue beyond colour.'''),
        CODE('python', '''
import matplotlib.pyplot as plt
import numpy as np

weeks = np.arange(1, 7)
weekly = {
    "Nouakchott": [31, 31, 32, 32, 33, 35],
    "Rosso": [29, 29, 29, 30, 30, 31],
    "Kaedi": [30, 31, 31, 33, 34, 34],
    "Nema": [34, 35, 35, 36, 38, 39],
}
styles = {"Nouakchott": ("#0072B2", "o"), "Rosso": ("#E69F00", "s"), "Kaedi": ("#009E73", "^"), "Nema": ("#D55E00", "D")}

fig, ax = plt.subplots(figsize=(8, 4))
for market, prices in weekly.items():
    index = 100 * np.array(prices) / prices[0]
    color, marker = styles[market]
    ax.plot(weeks, index, color=color, marker=marker, markersize=5, linewidth=2, label=f"{market} ({index[-1]:.0f})")
ax.set_xlabel("week")
ax.set_ylabel("price index (week 1 = 100)")
ax.set_title("Rice prices rose 7 to 15 percent in six weeks in all four markets")
ax.legend(frameon=False, title="market (week 6 index)", loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#E5E7EB")
''', result='''
            ''', run=True, chain=True, figure='da-price-lines'),
        FIG('da-price-lines', 'A line chart of four rice price indices over weeks 1 to 6, all starting at 100. Nema rises most, to about 115, Kaedi and Nouakchott reach about 113, and Rosso rises least, to about 107. Each market has its own colour and marker shape, and a legend at the upper left lists the markets with their week 6 values.',
            '''Indexed prices put four markets on a common base. Data invented for teaching.'''),
        P('''The title states the finding, "prices rose 7 to 15 percent in all four markets", rather than the topic, "rice prices
           by market". A reader who looks only at the title still learns something. The y axis does not start at zero, which
           is acceptable for a line chart, whose message is the change between points rather than the length of a mark.
           The legend carries each market's final value, so the precise numbers are available without cluttering the lines.
           The light horizontal grid helps read values without dominating the data.'''),
        H('Bar charts and the zero baseline'),
        P('''A bar chart compares quantities across categories, and its reader judges the bars by their length. That makes the
           zero baseline essential: a bar that starts at 1.9 instead of 0 exaggerates every difference. The two panels below
           show the same four district totals.'''),
        CODE('python', '''
totals = {"Teyarett": 2.26, "Riyad": 2.10, "Ksar": 2.05, "Arafat": 1.96}
names = list(totals)
values = list(totals.values())

fig, (wrong, right) = plt.subplots(1, 2, figsize=(9, 3.4))
wrong.bar(names, values, color="#9CA3AF")
wrong.set_ylim(1.9, 2.3)
wrong.set_title("Truncated axis: Teyarett looks 4x Arafat")
right.bar(names, values, color="#0072B2")
right.set_ylim(0, 2.5)
right.set_title("Zero baseline: within 15 percent")
for ax in (wrong, right):
    ax.set_ylabel("volume (million MRU)")
    ax.spines[["top", "right"]].set_visible(False)
for x, v in zip(names, values):
    right.annotate(f"{v:.2f}", xy=(x, v), xytext=(0, 3), textcoords="offset points", ha="center", color="#1F2937")
fig.tight_layout()
''', result='''
            ''', run=True, chain=True, figure='da-bar-axis'),
        FIG('da-bar-axis', 'Two bar charts of the same four district volumes in millions of ouguiyas. Left, in grey with a y axis from 1.9 to 2.3: the Teyarett bar looks about four times as tall as the Arafat bar. Right, in blue with a y axis from 0: the bars are nearly equal, labelled 2.26, 2.10, 2.05 and 1.96.',
            '''The same data with a truncated and a zero baseline. Bar lengths only mean something when they start at zero.'''),
        P('''On the left, Teyarett's bar is about four times as tall as Arafat's; on the right, the honest picture: Teyarett's
           volume is 15 percent higher. The bars on the right are already sorted from largest to smallest, which makes ranking
           effortless; sort bars by value unless the categories have a natural order, such as months. When labels are long,
           horizontal bars, drawn with ax.barh, keep them readable.'''),
        WARN('''Avoid charts with two y axes for different quantities. The relationship the reader sees between the two lines
           depends entirely on how each axis was scaled, which the chart's author chose; any apparent crossing or parallel
           movement can be manufactured. Show two quantities in two aligned panels, or index both to a common base.'''),
        H('Small multiples'),
        P('''When several groups must be compared, putting all their lines in one chart quickly becomes unreadable. Small multiples,
           a term popularised by Edward Tufte, repeat the same chart for each group in a grid with shared axes, so the eye
           compares shapes across panels. plt.subplots with sharex and sharey creates them; sharing the y axis is what makes
           the panels comparable.'''),
        CODE('python', TXN + '''
monthly = (txn.groupby(["district", pd.Grouper(key="day", freq="MS"), "kind"])["amount"].sum()
              .div(1_000_000).unstack("kind"))
kinds = {"deposit": "#0072B2", "withdrawal": "#E69F00", "transfer": "#009E73"}

fig, axes = plt.subplots(2, 2, figsize=(9, 5.5), sharex=True, sharey=True)
for ax, district in zip(axes.flat, ["Arafat", "Ksar", "Riyad", "Teyarett"]):
    table = monthly.loc[district]
    for kind, color in kinds.items():
        ax.plot(table.index.month, table[kind], color=color, marker="o", linewidth=2, label=kind)
    ax.set_title(district)
    ax.set_xticks([1, 2, 3], ["Jan", "Feb", "Mar"])
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#E5E7EB")
axes[0, 0].set_ylim(0, None)
fig.supylabel("monthly volume (million MRU)")
fig.suptitle("Deposits lead in almost every district and month; transfers stay lowest")
handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False)
fig.tight_layout(rect=(0, 0.05, 1, 1))
print(monthly.round(2).head(3))
''', result='''
            kind                 deposit  transfer  withdrawal
            district day                                      
            Arafat   2026-01-01     0.37      0.10        0.23
                     2026-02-01     0.32      0.09        0.17
                     2026-03-01     0.33      0.14        0.28
            ''', run=True, chain=True, figure='da-small-multiples'),
        FIG('da-small-multiples', 'A two-by-two grid of line charts, one per district (Arafat, Ksar, Riyad, Teyarett), sharing axes from January to March and from zero. In each panel, three lines show monthly volume in millions of ouguiyas: deposits highest, between about 0.27 and 0.40, withdrawals between about 0.17 and 0.28, and transfers lowest, around 0.1. Deposits and withdrawals meet only in Ksar in March. A single legend sits below the panels.',
            '''Small multiples with shared axes. The synthetic transactions of module 2, by district, month and type.'''),
        P('''Because every panel shares the same scales, starting at zero, differences between districts can be read directly:
           there are few, as expected from data generated with the same probabilities everywhere. The month-to-month wiggles,
           such as Riyad's February dip, are the noise of about 250 transactions a month per district, a reminder not to read a
           story into every movement. The legend appears once, below the panels, since the colours mean the same thing in all
           of them. fig.supylabel and fig.suptitle label the
           whole figure rather than one panel.'''),
        H('Saving figures'),
        P('''fig.savefig writes the figure to a file, choosing the format from the extension. SVG and PDF are vector formats that
           stay sharp at any size and suit reports and web pages; PNG suits slides and chat messages, with dpi=200 or more for
           sharp text. bbox_inches="tight" trims surrounding white space. Saving from code rather than copying screenshots means
           every chart can be regenerated when the data changes.'''),
        CODE('python', '''
# Save the current figure next to your notebook or script (run locally).
fig.savefig("district_volumes.svg", bbox_inches="tight")
fig.savefig("district_volumes.png", dpi=200, bbox_inches="tight")
'''),
        H('Plotting straight from pandas'),
        P('''DataFrame.plot and Series.plot draw with Matplotlib and return the Axes they drew on, so a quick chart can be made in
           one line and then refined with the methods of this lesson. The index becomes the x axis and each column a series.
           It is the fastest way to look at data while exploring; for charts that others will read, the explicit
           interface gives the control needed to make them clear.'''),
        CODE('python', '''
import pandas as pd

prices = pd.DataFrame(weekly, index=pd.Index(weeks, name="week"))
ax = prices.plot(figsize=(6, 3), title="Raw prices (MRU per kg)")
ax.spines[["top", "right"]].set_visible(False)
print(type(ax).__name__, len(ax.get_lines()))
''', result='''
            Axes 4
            ''', run=True, chain=True),
        P('''Two lines produced a usable chart of all four markets, with a legend built from the column names. The raw prices show
           Nema as the most expensive market throughout, a fact the indexed chart above deliberately hid: choose the
           transformation that answers the question, levels or growth. Both charts are true; they simply answer
           different questions.'''),
        H('Histograms and bin width'),
        P('''A histogram's shape depends on the number of bins. Too few, and a two-humped distribution looks like one hump; too
           many, and random noise looks like structure, with gaps and spikes that mean nothing. There is no single right
           number. Rules such as Freedman-Diaconis, used by bins="auto" in NumPy and Matplotlib, give a sensible starting
           point; trying a few values and checking that the conclusion does not depend on the choice is the honest
           practice.'''),
        CODE('python', '''
amounts = np.random.default_rng(31).lognormal(7.4, 0.8, 1_000)
for bins in (5, 30, 200):
    counts, edges = np.histogram(np.log10(amounts), bins=bins)
    print(f"{bins:3} bins: tallest bar {counts.max():3} values, empty bins {(counts == 0).sum():2}")
counts, edges = np.histogram(np.log10(amounts), bins="auto")
print("auto chose", len(counts), "bins")
''', result='''
              5 bins: tallest bar 514 values, empty bins  0
             30 bins: tallest bar  96 values, empty bins  2
            200 bins: tallest bar  20 values, empty bins 53
            auto chose 26 bins
            ''', run=True, chain=True),
        P('''With five bins, a single bar holds a large share of the data and the shape is barely visible; with 200, dozens of bins
           are empty and the outline is jagged noise. The automatic rule lands in between. For skewed data, choose the bins on
           the log scale, as here, rather than on the raw values, where nearly every observation would fall in the first few
           bins.'''),
        H('Annotate what matters'),
        P('''A chart usually has one feature the reader should notice: the week prices jumped, the district that fell behind, the
           point that is an error. ax.annotate places text at a data coordinate, optionally with an arrow, and
           ax.axvline or ax.axhline draw a reference line such as a target or a policy change. One or two annotations guide
           the eye; labelling every point turns the chart back into a table. Direct labels at the end of lines can replace a
           legend entirely when there are few series, saving the reader the trip between legend and data.'''),
        H('Charts that everyone can read'),
        P('''About one man in twelve and one woman in two hundred have some form of colour-vision deficiency, most often
           difficulty separating red from green. The Okabe-Ito colours used in this course remain distinguishable for the
           common forms, and adding markers, line styles or direct labels means colour is never the only cue. Text should be
           large enough to read when the chart is shrunk into a slide or a phone screen. On the web, every chart needs a text
           alternative that states what it shows, as the figures in these lessons have, and for data that readers may need
           exactly, a table alongside the chart.'''),
        H('Choosing a chart'),
        TABLE(['Question', 'Chart', 'Watch out for'], [
            ['how does it change over time?', 'line chart', 'irregular time steps plotted as regular'],
            ['how do categories compare?', 'bar chart, sorted', 'non-zero baselines'],
            ['how is it distributed?', 'histogram, box plot', 'bin width; skewed data needs a log scale'],
            ['how are two quantities related?', 'scatter plot', 'overplotting; use transparency or hexbins'],
            ['how does it differ across many groups?', 'small multiples', 'unshared axes that hide differences'],
            ['one important number', 'a large, labelled number', 'a chart where a sentence would do'],
        ]),
        P('''Pie charts, 3-D effects and decorative backgrounds are absent from the table on purpose: people judge angles and
           volumes poorly, and decoration competes with data. The goal of every choice is that the reader sees the comparison
           the chart was made for, quickly and correctly.'''),
        H('Common mistakes'),
        LIST(
            'Titles that name the topic instead of stating what the chart shows.',
            'Bar charts with truncated axes, exaggerating differences.',
            'Two y axes for different quantities in one chart.',
            'Too many series in one chart, where small multiples would be clearer.',
            'Colour as the only way to tell series apart, and palettes that colour-blind readers cannot separate.',
        ),
        EX('ex1', 'A bar chart with a zero baseline',
           'Build a chart and verify its properties.',
           '''Create a figure with fig, ax = plt.subplots(), draw a bar chart of the four district totals in the starter with
              ax.bar, and set the y limits so that the axis starts at zero, with ax.set_ylim(0, 2.5). Then print the number of
              bars, len(ax.patches), and the lower y limit, ax.get_ylim()[0].''',
           solution='''
import matplotlib.pyplot as plt

totals = {"Teyarett": 2.26, "Riyad": 2.10, "Ksar": 2.05, "Arafat": 1.96}
fig, ax = plt.subplots()
ax.bar(list(totals), list(totals.values()), color="#0072B2")
ax.set_ylim(0, 2.5)
print(len(ax.patches), ax.get_ylim()[0])
''',
           expected='''
            4 0.0
            ''',
           hint='ax.bar(list(totals), list(totals.values())) draws one bar per district.',
           hints=['Each bar is a patch, so len(ax.patches) counts the bars.'],
           checks=['ax.bar(', 'ax.set_ylim(0', 'len(ax.patches)'],
           starter='''
import matplotlib.pyplot as plt

totals = {"Teyarett": 2.26, "Riyad": 2.10, "Ksar": 2.05, "Arafat": 1.96}
''',
           explanation='''Checking chart properties in code is how chart-producing functions are tested: the test confirms
              that the baseline is zero, whatever the data.'''),
        EX('ex2', 'Small multiples with a shared axis',
           'Create a grid of panels that share their y axis.',
           '''Create a figure of one row and three columns with plt.subplots(1, 3, sharey=True). Plot the values [1, 2, 3] in the
              first panel and [10, 20, 30] in the third. Print the number of axes in the figure and whether the first and third
              panels share their y axis, using axes[0].get_shared_y_axes().joined(axes[0], axes[2]).''',
           solution='''
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, sharey=True)
axes[0].plot([1, 2, 3])
axes[2].plot([10, 20, 30])
print(len(fig.axes), axes[0].get_shared_y_axes().joined(axes[0], axes[2]))
''',
           expected='''
            3 True
            ''',
           hint='plt.subplots(1, 3, sharey=True) returns a figure and an array of three axes.',
           hints=['get_shared_y_axes() returns a grouper whose joined method tests whether two axes are linked.'],
           checks=['sharey=True', 'joined(axes[0], axes[2])'],
           starter='''
import matplotlib.pyplot as plt
''',
           explanation='''With a shared y axis, the first panel's line is drawn on the same scale as the third, so its small
              values look small, as they should.'''),
        SUMMARY(
            'Use the explicit figure and axes interface; every element is a method of an Axes.',
            'Line charts show change, bar charts compare categories, histograms show distributions, scatters show relationships.',
            'Bars start at zero; avoid dual axes; sort bars unless the categories have a natural order.',
            'Titles state the finding; colours are colour-blind safe and backed by markers or labels.',
            'Small multiples with shared axes compare many groups; save figures from code as SVG or PNG.',
        ),
    ])

L8 = lesson(
    'da-l8', 'Statistical Graphics with Seaborn', 'da-m4',
    objectives=[
        'Draw distributions with histograms, density curves and box plots, on the right scale',
        'Compare groups with box, violin and strip plots, and show relationships with scatter and regression plots',
        'Summarise many relationships at once with a correlation heatmap, and read it critically',
        'Build faceted figures from long-format data in one call',
    ],
    prerequisites=['Lesson 7 of this course'],
    references=[
        ('seaborn-distributions', 'Visualizing distributions of data'),
        ('seaborn-categorical', 'Visualizing categorical data'),
        ('mpl-quickstart', 'Axes that Seaborn draws on'),
    ],
    blocks=[
        P('''Seaborn is a statistical plotting library built on Matplotlib. It takes a DataFrame in long format and column names,
           and handles grouping, colouring, legends and statistical summaries itself. Charts that would take twenty lines of
           Matplotlib take one, and because Seaborn draws on ordinary Matplotlib axes, everything learned in the previous
           lesson still applies for fine-tuning. This lesson uses the synthetic transactions of module 2 and focuses on the
           charts analysts reach for most: distributions, group comparisons, relationships and correlation overviews.'''),
        TIP('''With Seaborn 0.13.2 and Matplotlib 3.10, box plots print a PendingDeprecationWarning about a vert argument. It
           comes from inside Seaborn, is harmless, and disappears with newer Seaborn releases; it does not affect the
           chart.'''),
        H('Seaborn wants long data'),
        P('''Seaborn maps columns to visual roles: x, y, hue for colour, col and row for panels. That works directly only when
           each variable is one column, the long format of module 2. A wide table with one column per transaction type cannot
           be coloured by type, because type is not a column; melt turns it into one. When a Seaborn call seems impossible
           to write, the data is usually in the wrong shape.'''),
        CODE('python', TXN + '''
wide = txn.pivot_table(index="agent_id", columns="kind", values="amount", aggfunc="median")
long = wide.reset_index().melt(id_vars="agent_id", var_name="kind", value_name="median_amount")
print(wide.shape, long.shape)
print(long.head(3))
''', result='''
            (40, 3) (120, 3)
               agent_id     kind  median_amount
            0         1  deposit         1810.0
            1         2  deposit         1930.0
            2         3  deposit         1515.0
            ''', run=True, chain=True),
        P('''The wide table has one row per agent and one column per transaction type; the long table has one row per agent and
           type, 120 in all, with the type as an ordinary column that hue, col or x can use. pivot_table and melt move between
           the two, and most plotting code begins with one of them.'''),
        H('Distributions'),
        P('''histplot draws a histogram; with hue it overlays one per group, and log_scale=True puts the x axis on a logarithmic
           scale, which module 3 showed is the right scale for money amounts. element="step" draws outlines instead of filled
           bars, so overlapping groups stay visible. kdeplot draws a smoothed density curve, which is easier to compare across
           groups but can suggest values where there are none, such as negative amounts, so prefer histograms when in
           doubt.'''),
        CODE('python', '''
import matplotlib.pyplot as plt
import seaborn as sns

palette = {"deposit": "#0072B2", "withdrawal": "#E69F00", "transfer": "#009E73"}
fig, ax = plt.subplots(figsize=(8, 3.8))
sns.histplot(data=txn, x="amount", hue="kind", log_scale=True, element="step", fill=False,
             palette=palette, linewidth=1.8, ax=ax)
ax.set_xlabel("amount (MRU, log scale)")
ax.set_ylabel("transactions")
ax.set_title("All three transaction types share one shape, centred near 1,800 MRU")
ax.spines[["top", "right"]].set_visible(False)
print(txn.groupby("kind")["amount"].median())
''', result='''
            kind
            deposit       1820.0
            transfer      1720.0
            withdrawal    1800.0
            Name: amount, dtype: float64
            ''', run=True, chain=True, figure='da-sns-hist'),
        FIG('da-sns-hist', 'Three step histograms on a logarithmic x axis from about 100 to 30,000 ouguiyas. Deposits, in blue, form the tallest hump; withdrawals, in orange, a lower one; transfers, in green, the lowest. All three peak near 2,000 ouguiyas and have the same symmetric shape on the log scale.',
            '''Step histograms on a log scale let three groups overlap without hiding each other.'''),
        P('''On the log scale, each type forms a symmetric hump, and the humps differ in height because the types differ in
           frequency, not in typical size: the medians are within about 100 ouguiyas of each other. With stat="density" and
           common_norm=False, each histogram would be normalised separately, which compares shapes regardless of group size;
           which view is right depends on whether the question is about counts or about shapes.'''),
        H('Counting categories'),
        P('''countplot draws one bar per category with its number of rows, the chart version of value_counts. Ordering the bars
           by frequency, and drawing them horizontally when labels are long, follows the bar-chart advice of the previous
           lesson. Because counts start at zero by construction, the baseline is honest automatically.'''),
        CODE('python', '''
fig, ax = plt.subplots(figsize=(6, 2.6))
sns.countplot(data=txn, y="kind", order=txn["kind"].value_counts().index, color="#0072B2", ax=ax)
ax.set_xlabel("transactions")
ax.set_ylabel("")
ax.spines[["top", "right"]].set_visible(False)
print(txn["kind"].value_counts())
''', result='''
            kind
            deposit       1461
            withdrawal    1080
            transfer       459
            Name: count, dtype: int64
            ''', run=True, chain=True),
        P('''Deposits make up nearly half of all transactions and transfers about 15 percent, matching the probabilities used to
           generate the data. A count chart is the right first look at any categorical column: rare categories, misspelt
           duplicates such as "Deposit" next to "deposit", and unexpected missing values show up at once.'''),
        H('Comparing groups'),
        P('''A box plot summarises a distribution in five numbers: the box spans the quartiles, the line inside is the median, and
           the whiskers reach the most extreme points within 1.5 interquartile ranges, with points beyond drawn individually,
           Tukey's rule from module 3. Box plots compare many groups compactly, but they hide the shape and the number of
           observations. Overlaying a strip plot of the individual points, or using a violin plot, restores that
           information.'''),
        CODE('python', '''
fig, ax = plt.subplots(figsize=(8, 4))
sns.boxplot(data=txn, x="district", y="amount", hue="kind", log_scale=True, palette=palette,
            order=["Arafat", "Ksar", "Riyad", "Teyarett"],
            fliersize=2, linewidth=1, ax=ax)
ax.set_xlabel("")
ax.set_ylabel("amount (MRU, log scale)")
ax.set_title("Typical amounts are similar across districts and transaction types")
ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.08))
ax.spines[["top", "right"]].set_visible(False)
''', result='''
            ''', run=True, chain=True, figure='da-sns-box'),
        FIG('da-sns-box', 'Box plots on a log scale for each of four districts, with three boxes per district for deposits, withdrawals and transfers. The twelve medians lie between about 1,300 and 2,000 ouguiyas, with similar spreads, with a few individual points beyond the whiskers above about 20,000 and below about 200. A legend below names the colours.',
            '''Box plots by district and type. On the log scale, Tukey's whiskers frame the bulk and the few extremes stand out.'''),
        P('''Twelve groups fit in one readable chart. On the log scale, the whiskers enclose almost everything and the individual
           points beyond them are the genuinely unusual amounts; on a raw scale, the boxes would be squashed at the bottom and
           dozens of ordinary large amounts would be drawn as outliers. The legend sits below the plot, where it covers no
           data.'''),
        H('Showing every point'),
        P('''When groups are small, a few dozen observations each, the summary of a box plot can hide more than it shows: two
           groups with identical boxes may have very different numbers of points or very different shapes. stripplot draws
           every observation, jittered sideways so that points do not overlap, and swarmplot arranges them without overlap
           at all. A strip plot drawn over a light box plot combines the summary with the evidence. violinplot replaces the
           box with a mirrored density curve, which shows two-humped distributions that a box would flatten into one; like
           every density curve, it should be read with the number of observations in mind, and trimmed with cut=0 so it does
           not extend beyond the data.'''),
        H('Relationships'),
        P('''scatterplot shows how two numerical variables vary together, with hue, size or style encoding further variables.
           regplot adds a fitted regression line with a confidence band. With thousands of points, overplotting hides density;
           transparency, smaller markers or a two-dimensional histogram help. The example aggregates the transactions to one
           row per agent and asks whether agents with more transactions also have larger typical amounts.'''),
        CODE('python', '''
per_agent = txn.groupby(["agent_id", "district"]).agg(
    transactions=("amount", "size"), median_amount=("amount", "median"),
    withdrawal_share=("kind", lambda k: (k == "withdrawal").mean())).reset_index()

fig, ax = plt.subplots(figsize=(6.5, 4))
sns.regplot(data=per_agent, x="transactions", y="median_amount", ax=ax,
            scatter_kws={"color": "#0072B2", "s": 30}, line_kws={"color": "#D55E00"})
ax.set_xlabel("transactions in the quarter")
ax.set_ylabel("median amount (MRU)")
ax.set_title("Busier agents do not handle larger transactions")
ax.spines[["top", "right"]].set_visible(False)
print(per_agent[["transactions", "median_amount", "withdrawal_share"]].corr().round(2))
''', result='''
                              transactions  median_amount  withdrawal_share
            transactions              1.00          -0.12              0.09
            median_amount            -0.12           1.00              0.03
            withdrawal_share          0.09           0.03              1.00
            ''', run=True, chain=True, figure='da-sns-reg'),
        FIG('da-sns-reg', 'A scatter plot of 40 agents: transactions in the quarter, from about 50 to 100, against median amount, from about 1,400 to 2,500 ouguiyas. The points form a shapeless cloud. A gently falling vermilion regression line runs through it inside a wide shaded confidence band that would also contain a rising line.',
            '''One point per agent. A gentle slope inside a wide band: no evidence of a relationship.'''),
        P('''The cloud has no shape and the fitted line slopes gently downwards, with a confidence band wide enough to contain a line
           sloping either way: in this data, an agent's activity says nothing about their typical amount. That is a finding,
           not a failure; reporting the absence of a relationship prevents someone from inventing one. Note the unit of
           analysis: aggregating to agents gives 40 points, the right number for a question about agents, rather than 3,000
           transaction points that would overstate the evidence.'''),
        H('What the band around a regression line means'),
        P('''The shaded band that regplot draws is a confidence interval for the fitted line, by default at 95 percent and
           computed by bootstrap resampling. It describes uncertainty about where the average relationship lies, not where
           individual points fall: most agents lie outside it, and that is expected. A band that contains both rising and
           falling lines means the data cannot tell the direction of the relationship. For relationships that are not
           straight, regplot accepts lowess=True for a smooth local curve, and order=2 for a quadratic fit; for a yes-or-no
           outcome, logistic=True fits the S-shaped curve of the classification course.'''),
        H('Correlation heatmaps'),
        P('''A heatmap of the correlation matrix shows every pairwise linear correlation at once. A diverging palette centred on
           zero, with annotations, makes it readable: one colour for positive, another for negative, white for none. Read it
           critically: correlation measures only linear association, a single extreme point can create or hide it, and with
           many variables some sizeable correlations appear by chance alone.'''),
        CODE('python', '''
features = per_agent[["transactions", "median_amount", "withdrawal_share"]].rename(
    columns={"median_amount": "median amount", "withdrawal_share": "withdrawal share"})
fig, ax = plt.subplots(figsize=(5, 4))
sns.heatmap(features.corr(), annot=True, fmt=".2f", vmin=-1, vmax=1, center=0, cmap="RdBu_r",
            square=True, cbar_kws={"shrink": 0.8}, ax=ax)
ax.set_title("Correlations between agent measures are weak")
''', result='''
            ''', run=True, chain=True, figure='da-sns-heatmap'),
        FIG('da-sns-heatmap', 'A three-by-three correlation heatmap of transactions, median amount and withdrawal share. The diagonal cells are dark red with 1.00. All off-diagonal cells are pale, close to white, with small annotated values between minus 0.12 and plus 0.09.',
            '''A correlation heatmap with a diverging palette fixed from -1 to 1. Pale cells mean weak linear association.'''),
        P('''Fixing vmin and vmax at -1 and 1 matters: left to defaults, the palette would stretch to the observed range and make
           correlations of 0.2 look as dark as 0.9. With 40 agents, correlations of this size are well within what chance
           produces; the Statistical Inference course shows how to test them. A heatmap is a map for where to look next, not
           evidence in itself.'''),
        H('Faceting'),
        P('''Seaborn's figure-level functions, relplot for relationships, displot for distributions and catplot for categories,
           create small multiples directly from long data: col and row name the columns whose values define the panels. They
           return a FacetGrid object whose axes can still be customised. Faceting by a variable is often clearer than
           colouring by it, especially when the groups overlap.'''),
        CODE('python', '''
grid = sns.displot(data=txn, x="amount", col="district", col_wrap=2, log_scale=True,
                   col_order=["Arafat", "Ksar", "Riyad", "Teyarett"],
                   height=2.4, aspect=1.6, color="#0072B2", bins=30)
grid.set_axis_labels("amount (MRU, log scale)", "transactions")
grid.set_titles("{col_name}")
grid.figure.suptitle("The amount distribution is the same in every district", y=1.03)
print(len(grid.axes.flat))
''', result='''
            4
            ''', run=True, chain=True, figure='da-sns-facets'),
        FIG('da-sns-facets', 'Four histograms arranged two by two, one per district (Arafat, Ksar, Riyad and Teyarett), each on the same logarithmic x axis and the same y axis, each a symmetric hump peaking near 2,000 ouguiyas with about 60 to 70 transactions in the tallest bins.',
            '''One histogram per district with shared axes, from a single displot call.'''),
        H('Consistent styling'),
        P('''sns.set_theme sets fonts, grid style and default colours for every following chart, and its context argument
           scales text and lines for a notebook, a paper, a talk or a poster. It changes global Matplotlib settings, so call it
           once at the top of a notebook or script rather than in the middle, where it would restyle only the charts after it.
           For a report or a set of slides, consistent styling matters more than any individual choice: readers learn the
           visual language of the first chart and apply it to the rest. Pass explicit palettes, as in this lesson, so that each
           category keeps its colour across every chart, whatever order the categories appear in.'''),
        P('''Every panel shows the same symmetric hump on the log scale, centred in the same place: by district, the amounts are
           indistinguishable, as the box plots suggested. When faceted panels look identical, the variable used to facet them
           does not matter for this measure, a useful negative result. When they differ, shared axes guarantee that the
           difference is in the data rather than in the scales.'''),
        H('Common mistakes'),
        LIST(
            'Plotting skewed amounts on a linear scale, flattening the distribution.',
            'Box plots without any indication of how many observations each box summarises.',
            'Scatter plots at the wrong unit of analysis, such as transactions when the question is about agents.',
            'Heatmaps whose colour scale stretches to the data instead of the fixed range from -1 to 1.',
            'Reading correlations from a heatmap as causal effects.',
        ),
        EX('ex1', 'The strongest correlation',
           'Find the strongest pairwise correlation in a table.',
           '''The starter creates a small table of four numeric columns. Compute the correlation matrix with corr(), keep only
              the pairs above the diagonal, and print the pair of column names with the largest absolute correlation and the
              value rounded to two decimals.''',
           solution='''
import numpy as np
import pandas as pd

rng = np.random.default_rng(4)
x = rng.normal(size=200)
table = pd.DataFrame({"a": x, "b": 2 * x + rng.normal(size=200), "c": rng.normal(size=200),
                      "d": -x + rng.normal(scale=2, size=200)})
corr = table.corr()
pairs = corr.where(np.triu(np.ones(corr.shape, dtype=bool), k=1)).stack()
best = pairs.abs().idxmax()
print(best, round(pairs[best], 2))
''',
           expected='''
            ('a', 'b') 0.89
            ''',
           hint='np.triu(np.ones(corr.shape, dtype=bool), k=1) is True above the diagonal.',
           hints=['corr.where(mask).stack() turns the upper triangle into a Series indexed by column pairs.',
                  'idxmax on the absolute values finds the strongest pair, whatever its sign.'],
           checks=['corr()', 'np.triu(', 'idxmax()'],
           starter='''
import numpy as np
import pandas as pd

rng = np.random.default_rng(4)
x = rng.normal(size=200)
table = pd.DataFrame({"a": x, "b": 2 * x + rng.normal(size=200), "c": rng.normal(size=200),
                      "d": -x + rng.normal(scale=2, size=200)})
''',
           explanation='''Keeping only the upper triangle avoids the diagonal of ones and the duplicate lower half. Using the
              absolute value treats strong negative correlations as strong too.'''),
        EX('ex2', 'A log-scale box plot',
           'Draw a Seaborn box plot on a logarithmic axis and verify it.',
           '''Using the transactions in the starter, draw a box plot of amount by kind with sns.boxplot(data=txn, x="kind",
              y="amount", log_scale=True, ax=ax) on a new figure. Print the y-axis scale with ax.get_yscale() and the number of
              tick labels on the x axis, len(ax.get_xticklabels()).''',
           solution=TXN + '''
import matplotlib.pyplot as plt
import seaborn as sns

fig, ax = plt.subplots()
sns.boxplot(data=txn, x="kind", y="amount", log_scale=True, ax=ax)
print(ax.get_yscale(), len(ax.get_xticklabels()))
''',
           expected='''
            log 3
            ''',
           hint='log_scale=True sets the value axis, here y, to a logarithmic scale.',
           hints=['There is one x tick label per transaction type.'],
           checks=['sns.boxplot(', 'log_scale=True', 'get_yscale()'],
           starter=TXN + '''
import matplotlib.pyplot as plt
import seaborn as sns
''',
           explanation='''The scale check confirms the chart uses the scale the data needs; three tick labels confirm one box
              per transaction type.'''),
        SUMMARY(
            'Seaborn draws statistical charts from long DataFrames and column names, on ordinary Matplotlib axes.',
            'Use histograms on log scales for amounts; step outlines keep overlapping groups visible.',
            'Box plots compare many groups compactly; add points or violins to show shape and counts.',
            'Choose the unit of analysis before plotting relationships; a flat line is a finding.',
            'Fix heatmap scales from -1 to 1 and treat correlations as leads, not conclusions; facet with col and row.',
        ),
    ])

L9 = lesson(
    'da-l9', 'Exploratory Data Analysis from Question to Conclusion', 'da-m4',
    objectives=[
        'Run an exploratory analysis as a sequence: question, profile, quality, distributions, relationships, conclusions',
        'Recognise confounding, where a third variable creates or inflates an apparent relationship',
        'Describe non-linear relationships with binned summaries and charts',
        'Write conclusions that state what the data shows, how strongly, and what it cannot show',
    ],
    prerequisites=['Lessons 1 to 8 of this course'],
    references=[
        ('nist-eda', 'Exploratory data analysis: philosophy and techniques'),
        ('pandas-groupby', 'Grouped summaries'),
        ('seaborn-distributions', 'Distributions'),
    ],
    blocks=[
        P('''Exploratory data analysis, EDA, is the work of getting to know a dataset well enough to answer questions about it
           honestly. John Tukey, who named it, contrasted it with confirmatory analysis: exploration finds patterns and
           suggests hypotheses; confirmation tests them, ideally on new data. Exploration is not aimless browsing. It starts
           from a question, proceeds in steps, checks the data's quality before trusting it, and ends with conclusions that are
           exactly as strong as the evidence. This lesson runs a complete EDA on one dataset, using everything in this
           course.'''),
        H('The question and the data'),
        P('''The question: what is associated with higher rice yields on irrigated plots in the Senegal River valley, and in
           particular, do plots irrigated by pump achieve higher yields than plots irrigated by gravity? The data describes
           600 plots over the wet and dry seasons. It is synthetic, generated for this lesson with realistic structure and
           deliberate problems, because a teaching dataset whose truth is known lets us check whether the analysis finds it.
           Real agronomic data would come from cooperatives or research institutes, with their own documentation.'''),
        TABLE(['Column', 'Meaning', 'Unit'], [
            ['plot_id', 'plot identifier', ''],
            ['wilaya', 'region: Trarza, Gorgol, Brakna or Guidimakha', ''],
            ['season', 'wet (hivernage) or dry (contre-saison)', ''],
            ['irrigation', 'pump or gravity', ''],
            ['area_ha', 'plot area', 'hectares'],
            ['fertiliser_kg_ha', 'nitrogen fertiliser applied', 'kg per hectare'],
            ['yield_t_ha', 'paddy rice harvested', 'tonnes per hectare'],
        ]),
        H('Step 1: profile'),
        CODE('python', PLOTS + '''
print(plots.shape)
print(plots.head(3))
print(plots.isna().sum()[lambda s: s > 0])
print(plots[["area_ha", "fertiliser_kg_ha", "yield_t_ha"]].describe().round(2))
''', result='''
            (600, 7)
               plot_id      wilaya season irrigation  area_ha  fertiliser_kg_ha  yield_t_ha
            0        1  Guidimakha    dry       pump     0.49             249.0        5.93
            1        2      Brakna    wet       pump     0.84             112.0        4.20
            2        3      Trarza    dry    gravity     1.79             284.0        4.83
            fertiliser_kg_ha    33
            dtype: int64
                   area_ha  fertiliser_kg_ha  yield_t_ha
            count   600.00            567.00      600.00
            mean      1.20            153.93        5.52
            std       0.72             85.19        2.45
            min       0.13              0.00        1.69
            25%       0.70             82.00        4.62
            50%       1.04            159.00        5.44
            75%       1.52            223.50        6.29
            max       6.10            299.00       58.30
            ''', run=True, chain=True),
        P('''The profile gives the size, the columns, the missing values and the ranges. Two things stand out. Fertiliser is
           missing for some plots. And the maximum yield is far beyond the 75th percentile: irrigated rice in the valley yields
           a few tonnes per hectare, and the maximum of 58.3 tonnes is not agronomically possible. The mean and standard
           deviation of yield are both inflated by that single value, which is why the quality step comes before any
           summary is reported.'''),
        H('Step 2: quality'),
        CODE('python', '''
print(plots.loc[plots["yield_t_ha"] > 15, ["plot_id", "season", "irrigation", "yield_t_ha"]])
print(plots["fertiliser_kg_ha"].isna().groupby(plots["wilaya"]).mean().round(3))
clean = plots[plots["yield_t_ha"] <= 15].copy()
print(len(plots) - len(clean), "plot excluded;", len(clean), "remain")
''', result='''
                 plot_id season irrigation  yield_t_ha
            137      138    dry       pump        58.3
            wilaya
            Brakna        0.038
            Gorgol        0.032
            Guidimakha    0.176
            Trarza        0.023
            Name: fertiliser_kg_ha, dtype: float64
            1 plot excluded; 599 remain
            ''', run=True, chain=True),
        P('''One plot reports a yield ten times the typical value, consistent with a misplaced decimal point. With no source to
           check, it is excluded by an explicit, documented rule, and the count of exclusions is reported. Missing fertiliser
           values are concentrated in Guidimakha, about 18 percent of plots against 2 to 4 percent elsewhere, so any analysis
           of fertiliser that drops missing rows under-represents Guidimakha; the conclusions will say so. Yields themselves
           are complete.'''),
        H('Step 3: the distribution of the outcome'),
        CODE('python', '''
print(clean["yield_t_ha"].describe().round(2))
print(clean.groupby("season")["yield_t_ha"].median())
''', result='''
            count    599.00
            mean       5.43
            std        1.17
            min        1.69
            25%        4.62
            50%        5.44
            75%        6.29
            max        9.18
            Name: yield_t_ha, dtype: float64
            season
            dry    6.275
            wet    4.820
            Name: yield_t_ha, dtype: float64
            ''', run=True, chain=True),
        P('''Once the error is removed, yields are roughly symmetric around their median, between about 1.7 and 9.2 tonnes,
           so means and medians tell similar stories and the mean is a reasonable summary. Dry-season plots yield clearly more
           than wet-season plots, 6.3 against 4.8 tonnes per hectare at the median, a difference that will matter in the
           next step.'''),
        H('Step 4: the headline comparison, and why it misleads'),
        CODE('python', '''
print(clean.groupby("irrigation")["yield_t_ha"].mean().round(2))
print(pd.crosstab(clean["season"], clean["irrigation"], normalize="index").round(2))
by_season = clean.pivot_table(index="season", columns="irrigation", values="yield_t_ha", aggfunc="mean")
by_season["difference"] = by_season["pump"] - by_season["gravity"]
print(by_season.round(2))
''', result='''
            irrigation
            gravity    4.88
            pump       5.89
            Name: yield_t_ha, dtype: float64
            irrigation  gravity  pump
            season                   
            dry            0.23  0.77
            wet            0.64  0.36
            irrigation  gravity  pump  difference
            season                               
            dry            5.83  6.31        0.47
            wet            4.61  5.16        0.55
            ''', run=True, chain=True),
        P('''Pump-irrigated plots yield 1.0 tonne per hectare more on average than gravity-irrigated plots, a headline that
           would justify investing in pumps. But the cross-tabulation shows that 77 percent of dry-season plots use pumps
           against 36 percent in the wet season, and the dry season itself has higher yields. Comparing pump and gravity plots
           within each season, the difference shrinks to 0.47 in the dry season and 0.55 in the wet season. Season is a
           confounder: it is associated with both the choice of irrigation and the yield, and it inflates the raw comparison.
           The within-season difference is the better estimate of what is associated with irrigation itself, and even that is
           only an association, because farmers who choose pumps may differ in other ways too.'''),
        CODE('python', '''
import matplotlib.pyplot as plt

overall = clean.groupby("irrigation")["yield_t_ha"].mean()
within = clean.groupby(["season", "irrigation"])["yield_t_ha"].mean().unstack()
fig, ax = plt.subplots(figsize=(7.5, 3.8))
groups = ["all plots", "wet season", "dry season"]
gravity = [overall["gravity"], within.loc["wet", "gravity"], within.loc["dry", "gravity"]]
pump = [overall["pump"], within.loc["wet", "pump"], within.loc["dry", "pump"]]
x = np.arange(len(groups))
ax.bar(x - 0.2, gravity, width=0.38, color="#9CA3AF", label="gravity")
ax.bar(x + 0.2, pump, width=0.38, color="#0072B2", label="pump")
for xi, g, p in zip(x, gravity, pump):
    ax.annotate(f"+{p - g:.2f}", xy=(xi + 0.2, p), xytext=(0, 3), textcoords="offset points", ha="center", color="#1F2937")
ax.set_xticks(x, groups)
ax.set_ylim(0, 7)
ax.set_ylabel("mean yield (t/ha)")
ax.set_title("The pump advantage shrinks once plots are compared within a season")
ax.legend(frameon=False, loc="upper left", ncol=2)
ax.spines[["top", "right"]].set_visible(False)
''', result='''
            ''', run=True, chain=True, figure='da-eda-confounding'),
        FIG('da-eda-confounding', 'Grouped bar chart of mean yield in tonnes per hectare for gravity (grey) and pump (blue) plots, in three groups: all plots, wet season and dry season, with a y axis from 0 to 7. Labels above the pump bars give the pump minus gravity difference: plus 1.01 for all plots, and about plus 0.5 in each season separately. Dry-season bars are taller than wet-season bars.',
            '''Comparing within seasons removes most of the apparent pump advantage. Synthetic data generated for teaching.'''),
        P('''The chart makes the argument at a glance: the gap between grey and blue bars is wide for all plots together and
           narrower within each season, while the seasons themselves differ far more than irrigation methods do. A table of
           the same six numbers contains identical information, but the chart is what a decision-maker will remember, which
           is why its title states the finding and its bars start at zero.'''),
        H('Step 5: a non-linear relationship'),
        P('''Fertiliser is a continuous variable, and its relationship with yield need not be a straight line: agronomy expects
           diminishing returns, each additional kilogram adding less than the last. Binning fertiliser into ranges and averaging
           yield within each bin shows the shape without assuming one; a scatter plot coloured by season shows the spread
           around it.'''),
        CODE('python', '''
with_fert = clean.dropna(subset=["fertiliser_kg_ha"]).copy()
with_fert["band"] = pd.cut(with_fert["fertiliser_kg_ha"], bins=[0, 50, 100, 150, 200, 250, 300], include_lowest=True)
print(with_fert.groupby(["band", "season"], observed=True)["yield_t_ha"].mean().unstack().round(2))

fig, ax = plt.subplots(figsize=(7.5, 4))
for season, color in [("wet", "#E69F00"), ("dry", "#0072B2")]:
    part = with_fert[with_fert["season"] == season]
    ax.scatter(part["fertiliser_kg_ha"], part["yield_t_ha"], s=10, alpha=0.4, color=color, label=f"{season} season")
    means = part.groupby("band", observed=True).agg(x=("fertiliser_kg_ha", "mean"), y=("yield_t_ha", "mean"))
    ax.plot(means["x"], means["y"], color=color, linewidth=2.5, marker="o")
ax.set_xlabel("fertiliser (kg N per ha)")
ax.set_ylabel("yield (t/ha)")
ax.set_title("Yield rises with fertiliser, with diminishing returns, in both seasons")
ax.legend(frameon=False, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
''', result='''
            season           dry   wet
            band                      
            (-0.001, 50.0]  5.14  3.77
            (50.0, 100.0]   6.03  4.55
            (100.0, 150.0]  6.27  4.92
            (150.0, 200.0]  6.55  5.00
            (200.0, 250.0]  6.44  5.20
            (250.0, 300.0]  6.85  5.18
            ''', run=True, chain=True, figure='da-eda-fertiliser'),
        FIG('da-eda-fertiliser', 'Scatter plot of yield in tonnes per hectare against fertiliser from 0 to 300 kg per hectare, with wet-season plots in orange and dry-season plots in blue. Thick lines through binned means rise steeply from 0 to about 100 kg and much more slowly beyond, the blue dry-season line about 1.2 to 1.7 tonnes above the orange wet-season line throughout. Points scatter about plus or minus 1.5 tonnes around the lines.',
            '''Binned means reveal diminishing returns that a single straight line would hide.'''),
        P('''Yields rise steeply over the first 100 kilograms, by 0.9 tonnes in the dry season and 0.8 in the wet season, and
           much more slowly beyond 150, in both seasons, with the dry-season curve consistently higher. A straight-line fit would overstate the benefit of high doses and understate the benefit
           of moderate ones. The scatter shows how much plots vary around the curves: fertiliser is associated with yield, but
           it explains only part of the variation.'''),
        H('Variables that turn out not to matter'),
        P('''Part of exploring is checking the variables that might matter and reporting when they do not. Plot size is an obvious
           candidate: larger plots might be managed differently. Splitting plots into four equal-sized groups by area with
           qcut and comparing mean yields answers the question in two lines; the same comparison by wilaya shows regional
           differences that a report should mention.'''),
        CODE('python', '''
clean["size_band"] = pd.qcut(clean["area_ha"], 4, labels=["smallest", "small", "large", "largest"])
print(clean.groupby("size_band", observed=True)["yield_t_ha"].agg(["count", "mean"]).round(2))
print(clean.groupby("wilaya")["yield_t_ha"].mean().round(2).sort_values(ascending=False))
''', result='''
                       count  mean
            size_band             
            smallest     154  5.45
            small        146  5.44
            large        153  5.48
            largest      146  5.37
            wilaya
            Trarza        5.73
            Brakna        5.37
            Gorgol        5.24
            Guidimakha    5.20
            Name: yield_t_ha, dtype: float64
            ''', run=True, chain=True),
        P('''Mean yields are almost identical across the four size groups, from 5.37 to 5.48 tonnes per hectare: plot size is not
           associated with yield in this data, and a report can say so in one sentence. Trarza leads the wilayas at 5.73,
           about 0.4 above the others, which are close together. Before attributing that difference to the region itself, the
           same confounding check applies: are Trarza plots more often in the dry season, or more heavily fertilised? A
           grouped table by wilaya and season answers it in one line.'''),
        H('Step 6: conclusions'),
        P('''An EDA ends with conclusions written for the people who asked the question, each with its strength and its limits.
           For this dataset, they would read as follows. Dry-season plots yield about 1.5 tonnes per hectare more than
           wet-season plots at the median. Pump-irrigated plots yield 1.0 tonne more than gravity plots overall, but about
           half of that difference reflects the fact that pumps are used mainly in the dry season; within a season the
           difference is about 0.5 tonnes per hectare. Yield increases with fertiliser, steeply up to about 100 kilograms
           per hectare and slowly beyond. Trarza plots yield about 0.4 tonnes more than those of the other wilayas; plot size
           shows no association with yield. One implausible yield was excluded; fertiliser data is missing for 18 percent of
           Guidimakha plots, so fertiliser conclusions apply mainly to the other wilayas. All findings are associations in observational data: they suggest where trials or
           closer study would be worthwhile, and do not establish that buying a pump or adding fertiliser would cause the
           differences seen.'''),
        P('''Because this data was synthetic, we can check the analysis against the truth used to generate it: a dry-season effect
           of 1.2, a pump effect of 0.4 and a saturating fertiliser curve. The within-season comparison estimated the pump effect
           at about 0.5, close to the truth, while the naive comparison, 1.0, was two and a half times too large. The
           dry-season difference of about 1.5 is itself slightly inflated, because dry-season plots more often have pumps:
           confounding runs in both directions, and a full analysis would estimate both effects together with the regression
           models of the Regression in Depth course. On real data there is no answer key, which is exactly why
           the habits practised here, checking quality, looking for confounders and stating limits, matter.'''),
        TABLE(['Step', 'Question to ask', 'Tools'], [
            ['question', 'what decision will this inform?', 'a written question'],
            ['profile', 'what is in the data?', 'shape, dtypes, describe, isna'],
            ['quality', 'what can be trusted?', 'domain rules, validation, missingness by group'],
            ['distributions', 'what is typical and how variable?', 'histograms, box plots, medians'],
            ['relationships', 'what goes with what, and through what?', 'grouped tables, crosstabs, scatter plots, binning'],
            ['conclusions', 'what does this show, how strongly, and what not?', 'plain sentences with numbers and caveats'],
        ]),
        H('Making the analysis reproducible and shareable'),
        P('''An exploratory analysis is only as useful as others' ability to check it. Run the notebook from top to bottom before
           sharing it, so that no result depends on cells run out of order. Load the raw data in code rather than pasting it,
           record the random seeds and library versions, and keep every exclusion and transformation as code with a comment
           giving the reason. Put the conclusions at the top, written for readers who will read nothing else, followed by the
           charts that support them, each with a title stating its finding, and leave the exploration that led nowhere in an
           appendix rather than deleting it: knowing what was checked and found unimportant saves the next analyst from
           repeating it. Finally, keep the question visible. Exploration produces many interesting side observations; the
           report answers the question that was asked and lists the others as leads.'''),
        H('Common mistakes'),
        LIST(
            'Exploring without a question, and reporting whatever pattern appears.',
            'Trusting the data before checking its quality.',
            'Reporting raw group differences without checking for confounders.',
            'Forcing straight lines onto curved relationships.',
            'Writing conclusions that claim causation from observational data, or omit the limitations.',
        ),
        EX('ex1', 'Compare within groups',
           'Estimate a difference within strata of a confounder.',
           '''The starter recreates the plots dataset and removes the implausible yield. Compute the mean yield of pump minus
              gravity plots within each season with a pivot table, and print the two differences rounded to two decimals, wet
              season first, then their simple average rounded to two decimals.''',
           solution=PLOTS + '''
clean = plots[plots["yield_t_ha"] <= 15]
table = clean.pivot_table(index="season", columns="irrigation", values="yield_t_ha", aggfunc="mean")
diff = (table["pump"] - table["gravity"]).round(2)
print(diff["wet"], diff["dry"], round((diff["wet"] + diff["dry"]) / 2, 2))
''',
           expected='''
            0.55 0.47 0.51
            ''',
           hint='pivot_table(index="season", columns="irrigation", values="yield_t_ha", aggfunc="mean").',
           hints=['Subtract the gravity column from the pump column; select "wet" and "dry" by label.'],
           checks=['pivot_table(', 'table["pump"] - table["gravity"]'],
           starter=PLOTS + '''
clean = plots[plots["yield_t_ha"] <= 15]
''',
           explanation='''Within each season, the comparison is no longer distorted by the uneven use of pumps across
              seasons; both differences are close to the 0.4 used to generate the data.'''),
        EX('ex2', 'Binned means',
           'Describe a non-linear relationship with bins.',
           '''Using the clean plots with known fertiliser, cut fertiliser_kg_ha into the bins [0, 100, 200, 300] with
              include_lowest=True, and print the mean yield per bin rounded to two decimals, using observed=True in the
              groupby.''',
           solution=PLOTS + '''
clean = plots[plots["yield_t_ha"] <= 15].dropna(subset=["fertiliser_kg_ha"])
bands = pd.cut(clean["fertiliser_kg_ha"], bins=[0, 100, 200, 300], include_lowest=True)
print(clean.groupby(bands, observed=True)["yield_t_ha"].mean().round(2))
''',
           expected='''
            fertiliser_kg_ha
            (-0.001, 100.0]    4.82
            (100.0, 200.0]     5.64
            (200.0, 300.0]     5.81
            Name: yield_t_ha, dtype: float64
            ''',
           hint='pd.cut(clean["fertiliser_kg_ha"], bins=[0, 100, 200, 300], include_lowest=True).',
           hints=['Group the yields by the resulting bands with observed=True.'],
           checks=['pd.cut(', 'bins=[0, 100, 200, 300]', 'observed=True'],
           starter=PLOTS + '''
clean = plots[plots["yield_t_ha"] <= 15].dropna(subset=["fertiliser_kg_ha"])
''',
           explanation='''The step from the first to the second band is much larger than from the second to the third: the
              signature of diminishing returns.'''),
        SUMMARY(
            'EDA proceeds from a question through profiling, quality checks, distributions and relationships to conclusions.',
            'Check and document quality problems before analysing; report exclusions and missingness patterns.',
            'A third variable associated with both factor and outcome can create or inflate a difference; compare within strata.',
            'Binned means and scatter plots reveal non-linear relationships that a straight line hides.',
            'Conclusions state effects with numbers, strength and limitations, and never claim causation from observation alone.',
        ),
    ])

LESSONS = [L7, L8, L9]

QUIZ = quiz('da-m4-quiz', 'Module 4 quiz: Visualisation and exploratory analysis', 'da-m4', difficulty='Intermediate', minutes=10, questions=[
    Q('mcq', 'Why must a bar chart\'s value axis start at zero?',
      ['Matplotlib requires it', 'Readers compare bar lengths, which only mean something from zero', 'It makes the chart smaller', 'It hides outliers'], 1,
      '''A truncated axis exaggerates differences between bars.''',
      ('mpl-quickstart', 'Axis limits')),
    Q('scenario', 'Monthly volumes for twelve districts are drawn as twelve overlapping lines. What is a clearer alternative?',
      ['A pie chart', 'Small multiples with shared axes', 'A dual-axis chart', 'A 3-D chart'], 1,
      '''Shared axes make shapes comparable across panels.''',
      ('mpl-quickstart', 'Multiple axes')),
    Q('mcq', 'Which title best follows the advice of this module?',
      ['Rice prices', 'Rice prices by market, weeks 1 to 6', 'Rice prices rose 7 to 15 percent in all four markets', 'Figure 1'], 2,
      '''Titles that state the finding inform even readers who only glance.''',
      ('nist-eda', 'Graphical presentation')),
    Q('true-false', 'True or false: a chart with two y axes for different quantities can make unrelated series look related.',
      ['True', 'False'], 0,
      '''The apparent relationship depends on axis scaling chosen by the author.''',
      ('mpl-quickstart', 'Twin axes')),
    Q('mcq', 'What do the whiskers of a standard box plot show?',
      ['The minimum and maximum', 'The most extreme points within 1.5 interquartile ranges of the quartiles', 'The mean plus or minus one standard deviation', 'A confidence interval'], 1,
      '''Points beyond the whiskers are drawn individually: Tukey's rule.''',
      ('seaborn-categorical', 'Box plots')),
    Q('find-the-bug', 'This heatmap makes weak correlations look strong. What should change?',
      ['Use annot=False', 'Fix vmin=-1, vmax=1 and center=0', 'Use a pie chart', 'Sort the columns'], 1,
      '''Without fixed limits, the colour scale stretches to the observed range.''',
      ('seaborn-distributions', 'Colour scales'),
      code='''
        sns.heatmap(features.corr(), annot=True, cmap="RdBu_r")
        ''', lang='python'),
    Q('scenario', 'Pump plots yield 0.8 t/ha more overall, but pumps are used mostly in the high-yield dry season. What is season here?',
      ['An outlier', 'A confounder', 'A missing value', 'A unit of analysis'], 1,
      '''Season is associated with both irrigation choice and yield; compare within seasons.''',
      ('nist-eda', 'Confounding')),
    Q('mcq', 'Why aggregate transactions to one row per agent before asking whether busier agents handle larger amounts?',
      ['It is faster', 'The question is about agents, so agents are the unit of analysis', 'Seaborn needs fewer rows', 'It removes outliers'], 1,
      '''3,000 transaction points would overstate the evidence about 40 agents.''',
      ('seaborn-distributions', 'Choosing the data')),
    Q('mcq', 'What do binned means reveal that a single straight-line fit can hide?',
      ['Missing values', 'Non-linear shapes such as diminishing returns', 'Duplicates', 'Data types'], 1,
      '''Averaging within bins shows the shape without assuming one.''',
      ('pandas-groupby', 'Binning with cut')),
    Q('multiple-answer', '''Which belong in the conclusions of an exploratory analysis? (1) Effect sizes with units (2)
       Data-quality exclusions and missingness (3) Claims that a factor causes the outcome (4) What the data cannot show''',
      ['1, 2 and 4', '1 and 3', '3 and 4', 'All four'], 0,
      '''Exploratory, observational findings are associations, not causal effects.''',
      ('nist-eda', 'Conclusions')),
])

FINAL = quiz('da-final', 'Final quiz: Data Analysis and Visualization', 'da-m4', difficulty='Intermediate', minutes=25, questions=[
    Q('mcq', 'An array has shape (4, 6). What shape does arr - arr.mean(axis=1, keepdims=True) have?',
      ['(4,)', '(6,)', '(4, 6)', '(4, 1)'], 2,
      '''The (4, 1) means broadcast across the six columns.''',
      ('numpy-broadcasting', 'Broadcasting rules')),
    Q('scenario', 'np.array([120], dtype=np.int8) + 10 prints [-126]. Why?',
      ['A NumPy bug', 'int8 holds -128 to 127, and array arithmetic wraps silently on overflow', 'Floating-point error', 'The array was a view'], 1,
      '''Choose dtypes with enough range; int64 is the safe default.''',
      ('numpy-basics', 'Data types')),
    Q('mcq', 'Why compare floats with np.isclose rather than ==?',
      ['== is slower', 'Most decimal fractions are not exactly representable in binary, so tiny errors appear', 'isclose rounds to integers', '== does not work on arrays'], 1,
      '''0.1 + 0.2 == 0.3 is False in floating point.''',
      ('numpy-basics', 'Floating point')),
    Q('code-output', 'What does this simulation-style expression compute?',
      ['The number of agents', 'The share of agents whose balance ever fell below zero', 'The average balance', 'The first negative day'], 1,
      '''any along axis 1 asks "ever, during the month"; the mean of booleans is a share.''',
      ('numpy-basics', 'Aggregation'),
      code='''
        share = (balance < 0).any(axis=1).mean()
        ''', lang='python'),
    Q('mcq', 'Which pandas operation adds each agent\'s median amount to every one of that agent\'s rows?',
      ['groupby(...).agg("median")', 'groupby(...)["amount"].transform("median")', 'groupby(...).filter(...)', 'pivot_table'], 1,
      '''transform returns a result aligned with the original rows.''',
      ('pandas-groupby', 'Transformation')),
    Q('find-the-bug', 'After merging transactions with agents, the total amount increased. What check would have caught this?',
      ['Sorting the result', 'validate="many_to_one" in the merge', 'Using concat', 'Resetting the index'], 1,
      '''Duplicate keys in the agents table duplicated transactions.''',
      ('pandas-merging', 'Merge validation'),
      code='''
        joined = txn.merge(agents, on="agent_id", how="left")
        ''', lang='python'),
    Q('mcq', 'Which layout suits groupby and plotting libraries best?',
      ['Wide: one column per week', 'Long: one row per observation', 'A pivot table with margins', 'A crosstab'], 1,
      '''melt converts wide tables to long ones.''',
      ('pandas-reshaping', 'Long and wide formats')),
    Q('scenario', 'Each transfer must use the fee schedule in force on its date. Which function matches rows on the latest earlier date?',
      ['merge', 'merge_asof', 'concat', 'crosstab'], 1,
      '''merge_asof requires both tables sorted by their time keys.''',
      ('pandas-merging', 'merge_asof')),
    Q('mcq', 'Why do IQR fences on raw money amounts flag many genuine transactions?',
      ['The amounts are integers', 'The distribution is right-skewed, so the rule cuts into its natural tail', 'There are too few rows', 'The quartiles are wrong'], 1,
      '''Apply the rule on the log scale for multiplicative data.''',
      ('nist-outliers', 'Skewed data')),
    Q('mcq', 'What is the modified z-score built from?',
      ['Mean and standard deviation', 'Median and median absolute deviation', 'Minimum and maximum', 'Quartiles only'], 1,
      '''Robust statistics resist masking by extreme values.''',
      ('nist-outliers', 'Modified z-score')),
    Q('true-false', 'True or false: a valid phone number format guarantees the number is accurate.',
      ['True', 'False'], 1,
      '''Accuracy needs comparison with an independent source.''',
      ('nist-eda', 'Data quality')),
    Q('scenario', 'Income is missing far more often in one district. What is wrong with averaging the non-missing values?',
      ['Nothing', 'That district is under-represented, biasing the average if its incomes differ', 'Averages ignore missing values anyway, so it is exact', 'Missing values become zeros'], 1,
      '''Group-dependent missingness is not missing completely at random.''',
      ('pandas-missing', 'Missing data')),
    Q('mcq', 'What should happen to records that fail validation rules?',
      ['Silent deletion', 'Quarantine with reasons, with counts reported', 'Replacement with averages', 'Nothing'], 1,
      '''Quarantine keeps data and makes problems visible.''',
      ('pandas-missing', 'Handling invalid data')),
    Q('mcq', 'Which chart answers "how is this quantity distributed?"',
      ['A line chart', 'A histogram or box plot', 'A pie chart', 'A dual-axis chart'], 1,
      '''For skewed quantities, use a log scale.''',
      ('seaborn-distributions', 'Histograms')),
    Q('scenario', 'Pump plots yield more overall, but the difference shrinks within each season. What should the report say?',
      ['Pumps cause higher yields', 'Most of the raw difference reflects season; the within-season association is smaller and not proof of causation', 'Season does not matter', 'The data is wrong'], 1,
      '''Compare within strata of the confounder and state that associations are not causal effects.''',
      ('nist-eda', 'Confounding')),
    Q('multiple-answer', '''Which habits make charts honest? (1) Bars start at zero (2) Titles state the finding (3) Dual y
       axes for different quantities (4) Colour-blind-safe palettes with a second cue''',
      ['1, 2 and 4', '1 and 3', '3 and 4', 'All four'], 0,
      '''Dual axes let the author manufacture apparent relationships.''',
      ('mpl-quickstart', 'Good practice')),
])
