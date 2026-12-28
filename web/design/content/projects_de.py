from projects_dsl import T, C, F, test, setup, project

# ---------------------------------------------------------------- 1. Python Data Cleaning

GEN_ORDERS = '''
    """Generate raw_orders.csv: a messy, synthetic export of shop orders. No real people or businesses."""
    import csv
    import random

    random.seed(7)
    CITIES = ["Nouakchott", " nouakchott", "NOUAKCHOTT ", "Nouadhibou", "nouadhibou", "Rosso", "rosso ", "Kiffa", "Atar"]
    PRODUCTS = ["Rice 25kg", "rice 25KG ", "Tea 1kg", " tea 1kg", "Sugar 5kg", "Cooking oil 5L", "cooking  oil 5l"]
    PRICES = {"rice 25kg": 1150, "tea 1kg": 420, "sugar 5kg": 260, "cooking oil 5l": 540}

    rows = []
    for i in range(1, 501):
        product = random.choice(PRODUCTS)
        price = PRICES[" ".join(product.lower().split())]
        day, month = random.randint(1, 28), random.randint(1, 6)
        date = f"2026-{month:02d}-{day:02d}" if random.random() < 0.7 else f"{day:02d}/{month:02d}/2026"
        if random.random() < 0.02:
            date = "not recorded"
        qty = str(random.randint(1, 12))
        r = random.random()
        if r < 0.03:
            qty = ""
        elif r < 0.05:
            qty = "-" + qty
        elif r < 0.08:
            qty = qty + " "
        price_text = random.choice([f"{price}", f"{price:,}", f"{price} MRU", f"{price:,} MRU"])
        if random.random() < 0.02:
            price_text = "n/a"
        rows.append({"order_id": f"O-{i:04d}", "customer_id": f"C-{random.randint(1, 120):03d}",
                     "order_date": date, "city": random.choice(CITIES), "product": product,
                     "quantity": qty, "unit_price": price_text})
    rows += random.sample(rows, 15)          # exact duplicates, as when an export is appended twice
    random.shuffle(rows)
    with open("raw_orders.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("wrote raw_orders.csv with", len(rows), "rows")
'''

CLEAN = '''
    """Clean raw_orders.csv into clean_orders.csv and rejected_orders.csv, and print a report."""
    import pandas as pd


    def standardise_text(series, title=False):
        """Trim, collapse inner spaces and fix case, so ' nouakchott' and 'NOUAKCHOTT ' match."""
        s = series.str.strip().str.split().str.join(" ").str.lower()
        return s.str.title() if title else s


    def parse_price(series):
        """'1,150 MRU' -> 1150.0; anything unreadable -> NaN (never a guess)."""
        cleaned = series.str.replace("MRU", "", regex=False).str.replace(",", "", regex=False).str.strip()
        return pd.to_numeric(cleaned, errors="coerce")


    def parse_date(series):
        """Accept the two formats the export uses; anything else becomes NaT."""
        iso = pd.to_datetime(series, format="%Y-%m-%d", errors="coerce")
        dmy = pd.to_datetime(series, format="%d/%m/%Y", errors="coerce")
        return iso.fillna(dmy)


    def clean(raw):
        report = {"raw rows": len(raw)}
        df = raw.drop_duplicates()
        report["exact duplicates removed"] = len(raw) - len(df)
        df = df.assign(
            city=standardise_text(df["city"], title=True),
            product=standardise_text(df["product"]),
            quantity=pd.to_numeric(df["quantity"].str.strip(), errors="coerce"),
            unit_price=parse_price(df["unit_price"]),
            order_date=parse_date(df["order_date"]),
        )
        reasons = pd.Series("", index=df.index)
        reasons[df["quantity"].isna()] += "missing quantity;"
        reasons[df["quantity"] <= 0] += "non-positive quantity;"
        reasons[df["unit_price"].isna()] += "unreadable price;"
        reasons[df["order_date"].isna()] += "unreadable date;"
        bad = reasons != ""
        rejected = df[bad].assign(reason=reasons[bad].str.rstrip(";"))
        good = df[~bad].copy()
        good["quantity"] = good["quantity"].astype(int)
        good["line_total"] = good["quantity"] * good["unit_price"]
        report["rejected rows"] = len(rejected)
        report["clean rows"] = len(good)
        return good.sort_values("order_id"), rejected.sort_values("order_id"), report


    if __name__ == "__main__":
        raw = pd.read_csv("raw_orders.csv", dtype=str, keep_default_na=False)
        good, rejected, report = clean(raw)
        good.to_csv("clean_orders.csv", index=False)
        rejected.to_csv("rejected_orders.csv", index=False)
        for key, value in report.items():
            print(f"{key}: {value}")
        print("cities:", ", ".join(sorted(good["city"].unique())))
        print("products:", ", ".join(sorted(good["product"].unique())))
        print("revenue (MRU):", f"{good['line_total'].sum():,.0f}")
'''

TEST_CLEAN = '''
    import pandas as pd
    from clean import clean, parse_price, standardise_text


    def test_prices_in_every_format():
        s = pd.Series(["1150", "1,150", "1150 MRU", "1,150 MRU", "n/a"])
        assert parse_price(s).tolist()[:4] == [1150.0] * 4
        assert parse_price(s).isna().tolist()[-1]


    def test_city_spellings_collapse():
        s = pd.Series([" nouakchott", "NOUAKCHOTT ", "Nouakchott"])
        assert standardise_text(s, title=True).nunique() == 1


    def test_no_row_is_lost():
        raw = pd.read_csv("raw_orders.csv", dtype=str, keep_default_na=False)
        good, rejected, report = clean(raw)
        assert len(good) + len(rejected) + report["exact duplicates removed"] == len(raw)
        assert rejected["reason"].str.len().gt(0).all()
'''

P1 = project(
    id='python-data-cleaning', title='Python Data Cleaning', track='data-engineering', level='Beginner',
    summary=T('''Turn a messy export of shop orders into a clean, validated table, without losing a single row
        silently: every rejected row keeps a reason.'''),
    estimate_hours=(5, 8),
    skills=['Profiling a raw file', 'Standardising text', 'Parsing numbers and dates', 'Rejecting rows with reasons', 'Testing cleaning code'],
    technologies=['Python', 'pandas', 'pytest'],
    courses=['python-foundations', 'data-cleaning-pandas'],
    prerequisites=['Python Foundations: functions, lists and dictionaries', 'Data Cleaning with pandas: missing values and types'],
    problem=[
        T('''A small chain of shops exports its orders every month from three different tills. The exports are
        merged by hand, and the result is a mess: the same city is spelt five ways, prices arrive as "1,150 MRU" or
        "1150", dates come in two formats, some quantities are blank or negative, and part of one export was pasted
        twice. The owner wants a clean table to calculate revenue per city and product, and wants to know exactly
        which rows could not be used and why.'''),
        T('''Your job is to write a cleaning script that anyone can rerun on next month's export. It must be
        repeatable, it must never invent values, and it must account for every input row: each one ends up either in
        the clean table or in a rejects file with a reason.'''),
    ],
    objectives=[
        'Profile a raw file and list every kind of problem with a count before changing anything',
        'Standardise inconsistent text and parse numbers and dates written in several formats',
        'Separate unusable rows into a rejects file with a reason instead of dropping them silently',
        'Remove exact duplicates and prove that no row was lost with a reconciliation check',
        'Package the cleaning as tested functions that can be rerun on new exports',
    ],
    dataset={
        'name': 'Synthetic shop orders (raw_orders.csv)',
        'synthetic': True,
        'origin': T('''Generated by make_data.py with a fixed random seed. It imitates common export problems but
            contains no real customers, shops or prices.'''),
        'description': T('''515 rows: 500 orders plus 15 rows duplicated as if an export had been pasted twice.
            Prices are in Mauritanian ouguiya (MRU), chosen only to look plausible.'''),
        'columns': [
            ['order_id', 'text', 'Order identifier, O-0001 to O-0500'],
            ['customer_id', 'text', 'Pseudonymous customer code, C-001 to C-120'],
            ['order_date', 'text', 'YYYY-MM-DD or DD/MM/YYYY, sometimes "not recorded"'],
            ['city', 'text', 'City name with inconsistent case and spaces'],
            ['product', 'text', 'Product name with inconsistent case and spaces'],
            ['quantity', 'text', 'Whole number as text; sometimes blank, negative or with a trailing space'],
            ['unit_price', 'text', 'Price per unit, e.g. 1150, 1,150, 1150 MRU, or n/a'],
        ],
        'generator': F('make_data.py', GEN_ORDERS),
    },
    setup=setup('''
        pandas==3.0.2
        pytest==9.1.1
    ''', extra=['Save make_data.py from the dataset section and run it: python make_data.py']),
    milestones=[
        dict(id='m1', title='Profile the raw file', goal='Know every problem before fixing any.',
             steps=['Load the file with dtype=str and keep_default_na=False so nothing is converted behind your back.',
                    'Count rows, exact duplicates and blank values per column.',
                    'List the distinct spellings of city and product with value_counts().',
                    'Try converting quantity, unit_price and order_date and count what fails.'],
             done_when='You have a written list of problem types, each with a count.'),
        dict(id='m2', title='Standardise text', goal='One spelling per city and per product.',
             steps=['Write standardise_text(series, title=False) that trims, collapses inner spaces and fixes case.',
                    'Apply it to city (title case) and product (lower case).',
                    'Check with value_counts() that each city and product now appears once.'],
             done_when='There are 5 distinct cities and 4 distinct products.'),
        dict(id='m3', title='Parse numbers and dates', goal='Real numeric and date columns, with failures marked.',
             steps=['Write parse_price that removes "MRU" and thousands separators and converts with errors="coerce".',
                    'Convert quantity with pd.to_numeric after stripping spaces.',
                    'Write parse_date that tries each known format and combines the results.'],
             done_when='Every value is either parsed or explicitly missing; none is guessed.'),
        dict(id='m4', title='Reject, deduplicate, reconcile', goal='Account for every input row.',
             steps=['Drop exact duplicates and record how many were removed.',
                    'Build a reason per row: missing quantity, non-positive quantity, unreadable price, unreadable date.',
                    'Split into clean rows and rejected rows with their reasons.',
                    'Check that clean + rejected + duplicates equals the raw row count.'],
             done_when='The reconciliation check passes and every rejected row has a reason.'),
        dict(id='m5', title='Export, report and test', goal='A rerunnable script with tests.',
             steps=['Write clean_orders.csv and rejected_orders.csv and print a short report.',
                    'Add line_total = quantity * unit_price and print revenue.',
                    'Write tests for parse_price, standardise_text and the reconciliation.',
                    'Run the script twice and confirm the outputs are identical.'],
             done_when='pytest passes and two runs produce identical files.'),
    ],
    starter=[
        F('clean.py', '''
            """Clean raw_orders.csv. Fill in each function; run with: python clean.py"""
            import pandas as pd


            def standardise_text(series, title=False):
                """Trim, collapse inner spaces and fix case."""
                raise NotImplementedError


            def parse_price(series):
                """'1,150 MRU' -> 1150.0; unreadable -> NaN."""
                raise NotImplementedError


            def parse_date(series):
                """Accept YYYY-MM-DD and DD/MM/YYYY; anything else -> NaT."""
                raise NotImplementedError


            def clean(raw):
                """Return (clean_rows, rejected_rows_with_reason, report_dict)."""
                raise NotImplementedError


            if __name__ == "__main__":
                raw = pd.read_csv("raw_orders.csv", dtype=str, keep_default_na=False)
                print(raw.head())
        ''', 'Function signatures only; the TODO is each body.'),
    ],
    deliverables=[
        'clean.py with standardise_text, parse_price, parse_date and clean',
        'clean_orders.csv and rejected_orders.csv produced by the script',
        'tests/test_clean.py with at least three tests',
        'A README with the profiling findings, the cleaning rules and the reconciliation result',
    ],
    validation=[
        'python make_data.py prints "wrote raw_orders.csv with 515 rows".',
        'python clean.py reports 15 exact duplicates removed, and clean rows + rejected rows + duplicates = 515.',
        'Every row in rejected_orders.csv has a non-empty reason.',
        'pytest -q passes.',
        'Running clean.py twice produces byte-identical output files.',
    ],
    rubric=[
        dict(criterion='Correct cleaning', weight=30, strong='All formats parsed; one spelling per city and product; numbers exact.', developing='Some formats or spellings missed, or values altered.'),
        dict(criterion='No silent data loss', weight=25, strong='Every row accounted for; rejects carry reasons; reconciliation checked in code.', developing='Rows dropped without a record, or counts do not add up.'),
        dict(criterion='Code structure', weight=15, strong='Small named functions, no repeated code, script reruns cleanly.', developing='One long block, or manual steps needed between runs.'),
        dict(criterion='Tests', weight=15, strong='Tests cover each parser and the reconciliation and pass.', developing='No tests, or tests that only check the script runs.'),
        dict(criterion='Report and README', weight=15, strong='Findings, rules and counts explained clearly.', developing='Little or no explanation of what was done and why.'),
    ],
    mistakes=[
        'Letting pandas convert columns on load, so "n/a" or blank values disappear before you can count them.',
        'Using dropna() on the whole table, which silently removes rows that only had one fixable problem.',
        'Filling a missing quantity with 1 or a missing price with the average, which invents data.',
        'Parsing all dates with one format, or with dayfirst guessing, so 03/05 is read as March 5 instead of 3 May.',
        'Removing duplicates by order_id before checking whether the rows are really identical.',
    ],
    hints=[
        T('''Start by reading everything as text: pd.read_csv("raw_orders.csv", dtype=str, keep_default_na=False).
            Then every problem is still visible.'''),
        T('''For text, chain .str.strip(), .str.split() and .str.join(" ") to collapse spaces, then .str.lower(). For
            numbers, pd.to_numeric(..., errors="coerce") turns anything unreadable into NaN.'''),
        T('''For dates, parse twice with explicit formats ("%Y-%m-%d" and "%d/%m/%Y", errors="coerce") and combine with
            fillna. For reasons, start with a Series of empty strings and append text under each mask.'''),
    ],
    solution={
        'overview': T('''The reference solution reads everything as text, removes exact duplicates first, converts
            each column with an explicit rule that returns missing values instead of guesses, and builds a reason
            string per row. Rows with any reason go to the rejects file; the rest get a line total. The report proves
            that no row was lost.'''),
        'files': [F('clean.py', CLEAN), F('tests/test_clean.py', TEST_CLEAN)],
        'explanation': [
            T('''Duplicates are removed before anything else, while rows are still byte-for-byte comparable. After
                standardisation two different raw rows could look identical, and removing them then would hide a
                real second order.'''),
            T('''Every converter uses errors="coerce", so failures become missing values that the reason step can
                see. Nothing is filled in: a missing quantity is a business question, not a cleaning decision.'''),
            T('''The reasons Series lets one row carry several problems, which is more useful to the person fixing
                the source than the first problem found.'''),
            T('''The reconciliation test, clean + rejected + duplicates = raw, is the single most important check
                in any cleaning job: it is the proof that the script did not lose data.'''),
        ],
    },
    reflection=[
        'Which problems could be fixed at the source, in the tills or the export, so that cleaning is not needed?',
        'Which rejected rows would you ask the shop about, and how would you present them?',
        'What would change if next month\'s export used a third date format?',
        'Why is filling missing quantities a business decision rather than a cleaning step?',
    ],
    portfolio=[
        'Show a before-and-after table of the distinct city spellings in the README; it explains the project in seconds.',
        'Include the reconciliation numbers in the README as evidence that no data was lost.',
    ],
    references=[('pandas-io', 'read_csv: dtype and keep_default_na'), ('pandas-missing', 'Working with missing data'),
                ('pandas-basics', 'Vectorised string methods'), ('pytest-start', 'Writing and running tests')],
    _tests=[test('''
        import runpy, sys, contextlib, io
        sys.path.insert(0, ".")
        runpy.run_path("make_data.py", run_name="__main__")
        runpy.run_path("clean.py", run_name="__main__")
        import pandas as pd
        rejected = pd.read_csv("rejected_orders.csv")
        print(rejected["reason"].value_counts().sort_index().to_dict())
        import pytest
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = pytest.main(["-q", "-p", "no:cacheprovider", "tests"])
        print("pytest exit code:", int(code))
    ''', '''
        wrote raw_orders.csv with 515 rows
        raw rows: 515
        exact duplicates removed: 15
        rejected rows: 44
        clean rows: 456
        cities: Atar, Kiffa, Nouadhibou, Nouakchott, Rosso
        products: cooking oil 5l, rice 25kg, sugar 5kg, tea 1kg
        revenue (MRU): 1,890,260
        {'missing quantity': 14, 'missing quantity;unreadable price': 1, 'non-positive quantity': 11, 'unreadable date': 7, 'unreadable price': 10, 'unreadable price;unreadable date': 1}
        pytest exit code: 0
    ''', files={'make_data.py': GEN_ORDERS, 'clean.py': CLEAN, 'tests/test_clean.py': TEST_CLEAN})],
)

# ---------------------------------------------------------------- 2. Mauritanian Fish Market Analysis (synthetic)

GEN_FISH = '''
    """Generate fish_market.csv: SYNTHETIC daily landings and prices for two Mauritanian ports.

    The numbers are invented to have realistic shapes (seasons, a weekly rhythm, a closed season,
    prices that fall when landings rise). They are not real market statistics and must not be
    presented as such.
    """
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(11)
    days = pd.date_range("2025-01-01", "2025-12-31", freq="D")
    month, weekday_no = days.month.to_numpy(), days.dayofweek.to_numpy()
    SPECIES = {  # base price (MRU per kg), base landings (kg per day), seasonal peak month
        "octopus": (420, 900, 11),
        "sardinella": (60, 9000, 1),
        "mullet": (150, 1500, 10),
        "sole": (380, 400, 3),
    }
    PORTS = {"Nouadhibou": 1.0, "Nouakchott": 0.6}
    CLOSED = ("2025-05-15", "2025-07-14")          # synthetic closed season for octopus

    rows = []
    for port, size in PORTS.items():
        for species, (price0, land0, peak) in SPECIES.items():
            season = 1 + 0.35 * np.cos(2 * np.pi * (month - peak) / 12)
            weekday = np.where(weekday_no == 4, 0.4, 1.0)          # Friday: fewer boats out
            landings = land0 * size * season * weekday * rng.lognormal(0, 0.25, len(days))
            if species == "octopus":
                landings[(days >= CLOSED[0]) & (days <= CLOSED[1])] = 0
            price = price0 * (land0 * size / np.maximum(landings, 1)) ** 0.3 * rng.lognormal(0, 0.05, len(days))
            price[landings == 0] = np.nan                               # no landings, no market price
            rows.append(pd.DataFrame({"date": days, "port": port, "species": species,
                                      "landings_kg": landings.round(0), "price_mru_per_kg": price.round(1)}))
    data = pd.concat(rows, ignore_index=True)
    data.to_csv("fish_market.csv", index=False)
    print("wrote fish_market.csv with", len(data), "rows")
'''

FISH = '''
    """Analyse fish_market.csv (synthetic) and write a short report with charts."""
    import numpy as np
    import pandas as pd


    def load(path="fish_market.csv"):
        df = pd.read_csv(path, parse_dates=["date"])
        df["revenue_mru"] = df["landings_kg"] * df["price_mru_per_kg"].fillna(0)
        return df


    def monthly(df):
        return (df.assign(month=df["date"].dt.to_period("M"))
                  .pivot_table(index="month", columns="species", values="landings_kg", aggfunc="sum"))


    def price_elasticity(df, species):
        """Slope of log(price) on log(landings): how much prices move when landings move."""
        d = df[(df["species"] == species) & (df["landings_kg"] > 0)]
        slope, _ = np.polyfit(np.log(d["landings_kg"]), np.log(d["price_mru_per_kg"]), 1)
        return slope


    def closed_periods(df, species, min_days=7):
        """Runs of at least min_days consecutive days with zero landings at every port."""
        daily = df[df["species"] == species].groupby("date")["landings_kg"].sum()
        zero = daily.eq(0)
        runs = (zero != zero.shift()).cumsum()
        out = []
        for _, run in daily[zero].groupby(runs[zero]):
            if len(run) >= min_days:
                out.append((run.index.min().date(), run.index.max().date(), len(run)))
        return out


    def weekday_profile(df):
        share = df.groupby(df["date"].dt.day_name())["landings_kg"].sum()
        return (share / share.mean()).round(2)


    if __name__ == "__main__":
        df = load()
        totals = df.groupby("species")[["landings_kg", "revenue_mru"]].sum()
        print("landings (tonnes) by species:", (totals["landings_kg"] / 1000).round(0).astype(int).to_dict())
        print("revenue share by species:", (totals["revenue_mru"] / totals["revenue_mru"].sum()).round(2).to_dict())
        print("busiest month for sardinella:", monthly(df)["sardinella"].idxmax())
        print("price elasticity, sardinella, both ports:", round(price_elasticity(df, "sardinella"), 2))
        for port, part in df.groupby("port"):
            print(f"  {port}:", round(price_elasticity(part, "sardinella"), 2))
        print("octopus closed periods:", closed_periods(df, "octopus"))
        print("Friday vs average day:", weekday_profile(df)["Friday"])
'''

P2 = project(
    id='fish-market-analysis', title='Mauritanian Fish Market Analysis (synthetic data)', track='data-engineering', level='Beginner',
    summary=T('''Analyse a year of synthetic daily landings and prices at two Mauritanian ports: seasons, a closed
        season, the weekly rhythm and how prices respond to supply.'''),
    estimate_hours=(6, 10),
    skills=['Grouping and pivoting', 'Time-based analysis', 'Finding runs in a series', 'Log-log relationships', 'Charts that answer a question'],
    technologies=['Python', 'pandas', 'NumPy', 'Matplotlib'],
    courses=['python-foundations', 'data-cleaning-pandas', 'statistics-for-ml'],
    prerequisites=['Python Foundations', 'Data Cleaning with pandas: groupby and dates', 'Basic statistics: correlation'],
    problem=[
        T('''Fishing is one of Mauritania's most important economic activities, and markets in ports such as
        Nouadhibou and Nouakchott depend on how much is landed each day. A cooperative wants to understand its own
        records better: which species bring in the most money, when each species is most plentiful, how prices react
        when a lot of fish arrives at once, and whether its records show the closed season correctly.'''),
        T('''Real landing and price records are not freely available, so this project uses a synthetic dataset built
        to have realistic shapes. It is clearly labelled as synthetic. The analysis methods transfer directly to real
        data; the numbers themselves describe nothing real and must never be quoted as facts about Mauritanian
        fisheries.'''),
    ],
    objectives=[
        'Summarise a daily dataset by species, port and month with groupby and pivot tables',
        'Detect a closed season as runs of consecutive zero-landing days',
        'Estimate how strongly prices respond to landings with a log-log fit',
        'Find a weekly rhythm and explain it carefully',
        'Write a short, honest report with three charts that each answer one question',
    ],
    dataset={
        'name': 'Synthetic fish landings and prices (fish_market.csv)',
        'synthetic': True,
        'origin': T('''Generated by make_data.py with a fixed seed. Species, ports and the existence of a closed
            season are inspired by the real context, but every number is invented.'''),
        'description': T('''2,920 rows: one row per day, port and species for 2025. Octopus has a synthetic closed
            season with zero landings and no price. Prices are in MRU per kg.'''),
        'columns': [
            ['date', 'date', 'Calendar day in 2025'],
            ['port', 'text', 'Nouadhibou or Nouakchott'],
            ['species', 'text', 'octopus, sardinella, mullet or sole'],
            ['landings_kg', 'number', 'Kilograms landed that day'],
            ['price_mru_per_kg', 'number', 'Average price that day; empty when nothing was landed'],
        ],
        'generator': F('make_data.py', GEN_FISH),
    },
    setup=setup('''
        pandas==3.0.2
        numpy==2.4.4
        matplotlib==3.10.8
    ''', extra=['Save make_data.py and run it: python make_data.py']),
    milestones=[
        dict(id='m1', title='Load and check', goal='Trust the file before analysing it.',
             steps=['Load with parse_dates=["date"] and check the row count, date range and the four species.',
                    'Count missing prices and confirm they only occur when landings are zero.',
                    'Add a revenue column: landings times price, with no revenue when nothing was landed.'],
             done_when='You can state the number of rows, the date range and why prices are sometimes missing.'),
        dict(id='m2', title='Totals and seasons', goal='Which species matter, and when.',
             steps=['Total landings and revenue by species and by port.',
                    'Build a month by species pivot table of landings.',
                    'Plot monthly landings per species and identify each peak month.'],
             done_when='You have a chart of monthly landings and the peak month of each species.'),
        dict(id='m3', title='The closed season', goal='Find it from the data alone.',
             steps=['Sum octopus landings across ports per day.',
                    'Find runs of consecutive zero days and keep those of at least a week.',
                    'Report the start, end and length of each run.'],
             done_when='Your code prints the closed period without you typing its dates.'),
        dict(id='m4', title='Prices and supply', goal='Measure how prices respond to landings.',
             steps=['For one species, plot log(price) against log(landings).',
                    'Fit a straight line with np.polyfit and read the slope.',
                    'Fit each port separately as well, and explain why the pooled slope is closer to zero.',
                    'Explain the slope in a sentence a fisher would understand.'],
             done_when='You can say by roughly what percentage price changes when landings double.'),
        dict(id='m5', title='Report', goal='Three charts, five findings, one limitation section.',
             steps=['Compare each weekday with the average day.',
                    'Write the report with a clear "synthetic data" notice at the top.',
                    'List what you would need to repeat the analysis on real data.'],
             done_when='A reader can understand every finding without running the code.'),
    ],
    starter=[
        F('analyse.py', '''
            """Analyse fish_market.csv (synthetic). Fill in each function."""
            import numpy as np
            import pandas as pd


            def load(path="fish_market.csv"):
                """Read the file with dates parsed and add revenue_mru."""
                raise NotImplementedError


            def monthly(df):
                """Month x species table of total landings."""
                raise NotImplementedError


            def price_elasticity(df, species):
                """Slope of log(price) against log(landings) for one species."""
                raise NotImplementedError


            def closed_periods(df, species, min_days=7):
                """List of (start, end, days) runs with zero landings at every port."""
                raise NotImplementedError


            if __name__ == "__main__":
                df = pd.read_csv("fish_market.csv", parse_dates=["date"])
                print(df.head())
        '''),
    ],
    deliverables=[
        'analyse.py with the four functions and a main block that prints the findings',
        'Three charts saved as PNG files: monthly landings, the price-landings relationship, the weekday profile',
        'report.md with a synthetic-data notice, findings, charts and limitations',
    ],
    validation=[
        'python make_data.py prints "wrote fish_market.csv with 2920 rows".',
        'Your closed-season detection finds exactly one octopus period of 61 days in May to July.',
        'Pooling both ports gives a sardinella elasticity of about -0.24; fitting each port separately gives about -0.3, the value built into the generator. Your report explains why.',
        'Each chart has a title, labelled axes with units and a note that the data is synthetic.',
    ],
    rubric=[
        dict(criterion='Correct analysis', weight=35, strong='Totals, seasons, closed period and elasticity all correct and computed in code.', developing='Some results wrong, typed by hand or missing.'),
        dict(criterion='Honesty about the data', weight=20, strong='Synthetic notice on the report and every chart; no claims about real markets.', developing='Synthetic numbers presented as if they were real.'),
        dict(criterion='Charts', weight=20, strong='Each chart answers one question, with titles, units and readable labels.', developing='Default charts without labels, or charts that answer nothing.'),
        dict(criterion='Code quality', weight=10, strong='Reusable functions; one command reproduces every result.', developing='Results depend on running notebook cells in a particular order.'),
        dict(criterion='Interpretation', weight=15, strong='Findings explained in plain words with their limits.', developing='Numbers listed without explanation.'),
    ],
    mistakes=[
        'Averaging prices on days with no landings, or treating missing prices as zero.',
        'Hard-coding the closed-season dates instead of detecting them from the data.',
        'Reading the elasticity slope as a percentage change per kilogram instead of per percentage change in landings.',
        'Explaining the Friday dip with a cause the data cannot show; describe it, and say what would confirm a cause.',
        'Forgetting the synthetic-data notice on charts that may be shared on their own.',
    ],
    hints=[
        T('''Revenue is landings times price, but price is missing when landings are zero: use
            price.fillna(0) only for the revenue calculation, never for price statistics.'''),
        T('''To find runs, compare the zero/non-zero series with its own shift(): every change starts a new run, and
            cumsum() gives each run a number you can group by.'''),
        T('''np.polyfit(np.log(landings), np.log(price), 1) returns the slope first. A slope of -0.3 means that when
            landings double, prices fall by roughly 19 percent, because 2 to the power -0.3 is about 0.81.'''),
    ],
    solution={
        'overview': T('''The reference analysis loads the file once, adds revenue, and answers each question with one
            small function, so every number in the report is produced by code that can be rerun.'''),
        'files': [F('analyse.py', FISH)],
        'explanation': [
            T('''closed_periods works on the sum across ports, because a closed season applies everywhere; a quiet day
                at one port is not a closure.'''),
            T('''price_elasticity excludes zero-landing days, where the logarithm is undefined and no price exists.
                Fitted per port, it recovers the -0.3 built into the generator, a useful sanity check: on synthetic
                data you know the right answer.'''),
            T('''Pooling both ports gives about -0.24. Nouakchott lands less and also has lower prices, so mixing
                the ports adds points where low landings go with low prices, which pulls the slope towards zero. This
                is a small example of a confounding variable: always ask whether a group variable should be
                separated before fitting one line through everything.'''),
            T('''weekday_profile divides by the average day, so 0.4 reads as "Fridays land 40 percent of a normal
                day", which is easier to explain than raw totals.'''),
        ],
    },
    reflection=[
        'Which of your findings would you trust on real data, and which depend on how the generator was written?',
        'What other data would you need to explain the Friday dip rather than only describe it?',
        'How would you present the price elasticity to a cooperative deciding when to sell?',
    ],
    portfolio=[
        'Put the synthetic-data notice in the first line of the README and of every chart.',
        'Lead the README with one chart and one sentence of insight, then the method.',
    ],
    references=[('pandas-timeseries', 'Time series: periods and date components'), ('mpl-pyplot', 'pyplot: plot, labels and savefig'),
                ('numpy-basics', 'Array operations and logarithms'), ('pandas-basics', 'groupby and pivot_table')],
    _tests=[test('''
        import runpy, sys
        sys.path.insert(0, ".")
        runpy.run_path("make_data.py", run_name="__main__")
        runpy.run_path("analyse.py", run_name="__main__")
    ''', '''
        wrote fish_market.csv with 2920 rows
        landings (tonnes) by species: {'mullet': 822, 'octopus': 437, 'sardinella': 4954, 'sole': 225}
        revenue share by species: {'mullet': 0.18, 'octopus': 0.26, 'sardinella': 0.43, 'sole': 0.12}
        busiest month for sardinella: 2025-12
        price elasticity, sardinella, both ports: -0.24
          Nouadhibou: -0.29
          Nouakchott: -0.31
        octopus closed periods: [(datetime.date(2025, 5, 15), datetime.date(2025, 7, 14), 61)]
        Friday vs average day: 0.45
    ''', files={'make_data.py': GEN_FISH, 'analyse.py': FISH})],
)

# ---------------------------------------------------------------- 3. SQL Business Analytics

GEN_SHOP = '''
    """Create shop.db: a SYNTHETIC online shop with customers, products, orders and order items."""
    import random
    import sqlite3
    from datetime import date, timedelta

    random.seed(21)
    con = sqlite3.connect("shop.db")
    con.executescript("""
    DROP TABLE IF EXISTS order_items; DROP TABLE IF EXISTS orders;
    DROP TABLE IF EXISTS products; DROP TABLE IF EXISTS customers;
    CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, city TEXT NOT NULL, signup_date TEXT NOT NULL);
    CREATE TABLE products (product_id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, price REAL NOT NULL);
    CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers,
                         order_date TEXT NOT NULL, status TEXT NOT NULL);
    CREATE TABLE order_items (order_id INTEGER NOT NULL REFERENCES orders, product_id INTEGER NOT NULL REFERENCES products,
                              quantity INTEGER NOT NULL, PRIMARY KEY (order_id, product_id));
    """)
    products = [("Rice 25kg", "grocery", 1150), ("Tea 1kg", "grocery", 420), ("Sugar 5kg", "grocery", 260),
                ("Phone charger", "electronics", 350), ("Headphones", "electronics", 900), ("Solar lamp", "electronics", 1400),
                ("School bag", "stationery", 600), ("Notebook pack", "stationery", 150)]
    con.executemany("INSERT INTO products (name, category, price) VALUES (?, ?, ?)", products)
    cities = ["Nouakchott", "Nouadhibou", "Rosso", "Kiffa", "Atar"]
    start = date(2026, 1, 1)
    signups = {}
    for c in range(1, 201):
        signups[c] = start + timedelta(days=random.randint(0, 150))
        city = random.choices(cities, weights=[50, 20, 10, 10, 10])[0]
        con.execute("INSERT INTO customers VALUES (?, ?, ?)", (c, city, signups[c].isoformat()))
    order_id = 0
    for c in range(1, 201):
        for _ in range(random.choice([0, 1, 1, 2, 3, 5])):
            order_id += 1
            day = signups[c] + timedelta(days=random.randint(0, 60))
            status = random.choices(["delivered", "cancelled"], weights=[92, 8])[0]
            con.execute("INSERT INTO orders VALUES (?, ?, ?, ?)", (order_id, c, day.isoformat(), status))
            for pid in random.sample(range(1, 9), random.randint(1, 3)):
                con.execute("INSERT INTO order_items VALUES (?, ?, ?)", (order_id, pid, random.randint(1, 4)))
    con.commit()
    print("created shop.db with", order_id, "orders")
'''

QUERIES = '''
    -- Q1 Revenue per month from delivered orders
    SELECT strftime('%Y-%m', o.order_date) AS month, ROUND(SUM(i.quantity * p.price)) AS revenue
    FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id)
    WHERE o.status = 'delivered'
    GROUP BY month ORDER BY month;

    -- Q2 Top three products by revenue
    SELECT p.name, ROUND(SUM(i.quantity * p.price)) AS revenue
    FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id)
    WHERE o.status = 'delivered'
    GROUP BY p.product_id ORDER BY revenue DESC LIMIT 3;

    -- Q3 Average order value by city
    WITH order_values AS (
        SELECT o.order_id, c.city, SUM(i.quantity * p.price) AS value
        FROM orders o JOIN customers c USING (customer_id)
        JOIN order_items i USING (order_id) JOIN products p USING (product_id)
        WHERE o.status = 'delivered'
        GROUP BY o.order_id
    )
    SELECT city, COUNT(*) AS orders, ROUND(AVG(value)) AS avg_order_value
    FROM order_values GROUP BY city ORDER BY avg_order_value DESC;

    -- Q4 Share of customers with at least one order who ordered twice or more
    WITH counts AS (SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id)
    SELECT ROUND(100.0 * SUM(n >= 2) / COUNT(*), 1) AS repeat_rate_pct FROM counts;

    -- Q5 Customers who signed up but never ordered
    SELECT COUNT(*) AS never_ordered
    FROM customers c LEFT JOIN orders o USING (customer_id)
    WHERE o.order_id IS NULL;

    -- Q6 Best-selling product in each category by units
    WITH units AS (
        SELECT p.category, p.name, SUM(i.quantity) AS units,
               RANK() OVER (PARTITION BY p.category ORDER BY SUM(i.quantity) DESC) AS rnk
        FROM order_items i JOIN products p USING (product_id) JOIN orders o USING (order_id)
        WHERE o.status = 'delivered'
        GROUP BY p.product_id
    )
    SELECT category, name, units FROM units WHERE rnk = 1 ORDER BY category;

    -- Q7 Running total of revenue by month
    WITH monthly AS (
        SELECT strftime('%Y-%m', o.order_date) AS month, SUM(i.quantity * p.price) AS revenue
        FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id)
        WHERE o.status = 'delivered' GROUP BY month
    )
    SELECT month, ROUND(revenue) AS revenue, ROUND(SUM(revenue) OVER (ORDER BY month)) AS running_total
    FROM monthly ORDER BY month;

    -- Q8 Cancellation rate by month
    SELECT strftime('%Y-%m', order_date) AS month, COUNT(*) AS orders,
           ROUND(100.0 * AVG(status = 'cancelled'), 1) AS cancelled_pct
    FROM orders GROUP BY month ORDER BY month;
'''

RUN_SQL = '''
    """Run every query in queries.sql against shop.db and print the results."""
    import sqlite3


    def split_queries(text):
        """Return (title, sql) pairs; each query starts with a '-- Qn' comment line."""
        out = []
        for block in text.split("-- Q")[1:]:
            title, _, sql = block.partition("\\n")
            out.append(("Q" + title.strip(), sql.strip()))
        return out


    def run(db="shop.db", path="queries.sql", only=None):
        con = sqlite3.connect(db)
        for title, sql in split_queries(open(path, encoding="utf-8").read()):
            if only and title.split()[0] not in only:
                continue
            cur = con.execute(sql)
            print(title)
            print("  ", [d[0] for d in cur.description])
            for row in cur.fetchall():
                print("  ", row)


    if __name__ == "__main__":
        run()
'''

P3 = project(
    id='sql-business-analytics', title='SQL Business Analytics', track='data-engineering', level='Beginner',
    summary=T('''Answer eight real business questions about a synthetic online shop with SQL: joins, aggregates,
        common table expressions and window functions, run from Python on SQLite.'''),
    estimate_hours=(6, 9),
    skills=['Joins across four tables', 'Aggregation and grouping', 'Common table expressions', 'Window functions', 'Checking query results'],
    technologies=['SQL', 'SQLite', 'Python'],
    courses=['sql-fundamentals', 'python-foundations'],
    prerequisites=['SQL Fundamentals: SELECT, JOIN, GROUP BY', 'Python Foundations: running a script'],
    problem=[
        T('''An online shop selling groceries, electronics and stationery in several Mauritanian cities has its data
        in four tables but no reports. The manager has eight questions: how revenue develops month by month, which
        products bring in the most, where orders are largest, how many customers come back, how many sign up and
        never buy, what sells best in each category, the running total for the year, and whether cancellations are
        rising.'''),
        T('''You will answer each question with one SQL query, run them all from a small Python script, and check
        every answer for plausibility. The database is synthetic and generated by a script, so everyone gets the same
        data and the same answers.'''),
    ],
    objectives=[
        'Join four related tables correctly and avoid double counting',
        'Aggregate with GROUP BY and filter on the right status before aggregating',
        'Structure longer queries with common table expressions',
        'Use RANK and running SUM window functions',
        'Sanity-check results against simple independent counts',
    ],
    dataset={
        'name': 'Synthetic shop database (shop.db)',
        'synthetic': True,
        'origin': 'Generated by make_db.py with a fixed seed; no real customers or businesses.',
        'description': T('''200 customers, 8 products in 3 categories, 407 orders from January to July 2026
            with 1 to 3 items each, and about 8 percent cancelled. Prices are in MRU.'''),
        'columns': [
            ['customers', 'table', 'customer_id, city, signup_date'],
            ['products', 'table', 'product_id, name, category, price'],
            ['orders', 'table', 'order_id, customer_id, order_date, status (delivered or cancelled)'],
            ['order_items', 'table', 'order_id, product_id, quantity'],
        ],
        'generator': F('make_db.py', GEN_SHOP),
    },
    setup=setup('# no packages needed: sqlite3 is part of the Python standard library\n',
                extra=['Save make_db.py and run it: python make_db.py',
                       'Optional: install the free DB Browser for SQLite to explore the tables visually.']),
    milestones=[
        dict(id='m1', title='Explore the schema', goal='Know the tables before querying them.',
             steps=['List the tables and their columns.', 'Count rows per table and orders per status.',
                    'Draw the relationships: which column joins which table.'],
             done_when='You can explain why order_items has a two-column primary key.'),
        dict(id='m2', title='Revenue questions', goal='Answer Q1, Q2 and Q7.',
             steps=['Join orders, order_items and products; filter delivered orders.',
                    'Group by month with strftime and by product.', 'Add a running total with SUM() OVER (ORDER BY month).'],
             done_when='The last running total equals the sum of all monthly revenue.'),
        dict(id='m3', title='Customer questions', goal='Answer Q3, Q4 and Q5.',
             steps=['Compute order values in a CTE before averaging by city.',
                    'Count orders per customer for the repeat rate.', 'Use a LEFT JOIN to find customers without orders.'],
             done_when='Customers with orders plus customers without orders equals 200.'),
        dict(id='m4', title='Ranking and quality', goal='Answer Q6 and Q8.',
             steps=['Rank products within each category with RANK() OVER (PARTITION BY category ...).',
                    'Compute the cancellation share per month.'],
             done_when='Each category shows exactly one best seller, or a clearly explained tie.'),
        dict(id='m5', title='Script and summary', goal='One command reproduces every answer.',
             steps=['Save all queries in queries.sql with a "-- Qn" title line each.',
                    'Write run_queries.py to execute and print them.', 'Write a one-page summary of the eight answers.'],
             done_when='python run_queries.py prints all eight results.'),
    ],
    starter=[
        F('queries.sql', '''
            -- Q1 Revenue per month from delivered orders
            -- TODO

            -- Q2 Top three products by revenue
            -- TODO
        ''', 'Add Q3 to Q8 in the same format.'),
        F('run_queries.py', RUN_SQL, 'Complete: runs whatever is in queries.sql.'),
    ],
    deliverables=['queries.sql with eight titled queries', 'run_queries.py that prints every result', 'summary.md answering the eight questions in plain words'],
    validation=[
        'python make_db.py prints the number of orders it created.',
        'The sum of Q1 monthly revenue equals the last running total in Q7.',
        'Q4 and Q5 are consistent: customers with orders plus customers who never ordered equals 200.',
        'Every query filters cancelled orders where revenue is concerned.',
    ],
    rubric=[
        dict(criterion='Correct results', weight=40, strong='All eight answers correct and consistent with each other.', developing='Some answers double count or include cancelled orders.'),
        dict(criterion='Query clarity', weight=20, strong='CTEs and aliases make each query readable; one purpose per query.', developing='Long nested queries that are hard to check.'),
        dict(criterion='Window functions', weight=15, strong='RANK and running SUM used correctly with the right PARTITION and ORDER.', developing='Window functions missing or giving wrong results.'),
        dict(criterion='Checks', weight=10, strong='Cross-checks between answers written down and passing.', developing='No evidence the answers were checked.'),
        dict(criterion='Summary', weight=15, strong='Plain-language answers a manager can act on.', developing='Raw query output without interpretation.'),
    ],
    mistakes=[
        'Joining order_items and then counting orders with COUNT(*), which counts items, not orders.',
        'Forgetting WHERE status = \'delivered\' in revenue queries.',
        'Averaging item values instead of order values for the average order value.',
        'Using an INNER JOIN to find customers without orders, which removes exactly the rows you need.',
        'Using ROW_NUMBER where ties should share a rank, or forgetting PARTITION BY.',
    ],
    hints=[
        T('''Revenue always needs the same three-table join: orders to order_items by order_id, order_items to
            products by product_id. Write it once in a CTE and reuse it.'''),
        T('''For the average order value, first compute one row per order with its total in a CTE, then average those
            totals by city.'''),
        T('''In SQLite, a comparison such as n >= 2 evaluates to 1 or 0, so SUM(n >= 2) counts matching rows and
            AVG(status = 'cancelled') gives a share directly.'''),
    ],
    solution={
        'overview': T('''The reference solution writes one query per question, uses CTEs wherever a value must be
            computed per order or per month before it is aggregated again, and runs everything from a small script.'''),
        'files': [F('queries.sql', QUERIES), F('run_queries.py', RUN_SQL)],
        'explanation': [
            T('''Q3 computes order values first. Averaging item lines directly would weight orders with many items
                more heavily, which is a classic source of wrong averages.'''),
            T('''Q4 counts every order, cancelled or not, because the question is about customers coming back, not
                about revenue. Deciding what each question includes is part of the analysis; write it down.'''),
            T('''Q6 uses RANK rather than ROW_NUMBER so that a tie would show both products instead of hiding one
                arbitrarily.'''),
        ],
    },
    reflection=[
        'Which question was hardest to translate into SQL, and why?',
        'Which answers would change if cancelled orders were included, and which should?',
        'What would you add to the database to answer "why do customers not come back"?',
    ],
    portfolio=['Include the schema diagram and two of the most interesting results in the README.',
               'Show one query with a CTE and a window function, explained line by line.'],
    references=[('sqlite-select', 'SELECT: joins, GROUP BY, window functions'), ('pg-queries', 'WITH queries (common table expressions)'),
                ('mysql-agg', 'Aggregate functions'), ('py-sqlite3', 'sqlite3: connect, execute, fetchall')],
    _tests=[test('''
        import runpy, sys
        sys.path.insert(0, ".")
        runpy.run_path("make_db.py", run_name="__main__")
        from run_queries import run
        run(only={"Q2", "Q4", "Q5", "Q6"})
    ''', '''
        created shop.db with 407 orders
        Q2 Top three products by revenue
           ['name', 'revenue']
           ('Solar lamp', 355600.0)
           ('Rice 25kg', 284050.0)
           ('Headphones', 207900.0)
        Q4 Share of customers with at least one order who ordered twice or more
           ['repeat_rate_pct']
           (59.5,)
        Q5 Customers who signed up but never ordered
           ['never_ordered']
           (27,)
        Q6 Best-selling product in each category by units
           ['category', 'name', 'units']
           ('electronics', 'Solar lamp', 254)
           ('grocery', 'Tea 1kg', 264)
           ('stationery', 'Notebook pack', 251)
    ''', files={'make_db.py': GEN_SHOP, 'queries.sql': QUERIES, 'run_queries.py': RUN_SQL})],
)

# ---------------------------------------------------------------- 4. End-to-End ETL Pipeline

GEN_EXPORTS = '''
    """Write SYNTHETIC daily order exports to exports/ and a product catalogue to products.json."""
    import csv
    import json
    import os
    import random
    import sys

    CATALOGUE = {"P1": ("Rice 25kg", 1150), "P2": ("Tea 1kg", 420), "P3": ("Sugar 5kg", 260), "P4": ("Solar lamp", 1400)}


    def write_day(day, n=40, seed=None):
        rng = random.Random(seed if seed is not None else day)
        os.makedirs("exports", exist_ok=True)
        path = f"exports/orders_{day}.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["order_id", "order_date", "product_id", "quantity"])
            for i in range(n):
                product = rng.choice(list(CATALOGUE) + ["P9"] if rng.random() < 0.05 else list(CATALOGUE))
                quantity = rng.randint(1, 6) if rng.random() > 0.05 else 0
                w.writerow([f"{day.replace('-', '')}-{i:03d}", day, product, quantity])
        return path


    if __name__ == "__main__":
        with open("products.json", "w", encoding="utf-8") as f:
            json.dump({k: {"name": n, "price": p} for k, (n, p) in CATALOGUE.items()}, f, indent=1)
        days = sys.argv[1:] or ["2026-03-01", "2026-03-02", "2026-03-03"]
        for day in days:
            print("wrote", write_day(day))
'''

ETL = '''
    """Incremental, idempotent ETL: exports/*.csv + products.json -> warehouse.db."""
    import glob
    import json
    import logging
    import os
    import sqlite3

    import pandas as pd

    log = logging.getLogger("etl")

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS dim_products (product_id TEXT PRIMARY KEY, name TEXT NOT NULL, price REAL NOT NULL);
    CREATE TABLE IF NOT EXISTS fact_orders (
        order_id TEXT PRIMARY KEY, order_date TEXT NOT NULL, product_id TEXT NOT NULL REFERENCES dim_products,
        quantity INTEGER NOT NULL CHECK (quantity > 0), revenue REAL NOT NULL, source_file TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS rejects (order_id TEXT, source_file TEXT, reason TEXT,
        PRIMARY KEY (order_id, source_file));
    CREATE TABLE IF NOT EXISTS watermark (pipeline TEXT PRIMARY KEY, last_day TEXT NOT NULL);
    """


    def extract(after_day):
        """Export files whose day is later than the watermark, oldest first."""
        files = sorted(glob.glob(os.path.join("exports", "orders_*.csv")))
        return [f for f in files if os.path.basename(f)[7:17] > (after_day or "")]


    def transform(path, products):
        df = pd.read_csv(path, dtype={"order_id": str, "product_id": str})
        df["source_file"] = os.path.basename(path)
        known = df["product_id"].isin(products.index)
        positive = df["quantity"] > 0
        rejects = pd.concat([
            df[~known].assign(reason="unknown product"),
            df[known & ~positive].assign(reason="non-positive quantity"),
        ])
        good = df[known & positive].copy()
        good["revenue"] = good["quantity"] * good["product_id"].map(products["price"])
        return good, rejects[["order_id", "source_file", "reason"]]


    def load(con, good, rejects):
        con.executemany(
            """INSERT INTO fact_orders VALUES (:order_id, :order_date, :product_id, :quantity, :revenue, :source_file)
               ON CONFLICT(order_id) DO UPDATE SET quantity = excluded.quantity, revenue = excluded.revenue,
               order_date = excluded.order_date, product_id = excluded.product_id, source_file = excluded.source_file""",
            good.to_dict("records"))
        con.executemany("INSERT OR REPLACE INTO rejects VALUES (:order_id, :source_file, :reason)", rejects.to_dict("records"))


    def run(db="warehouse.db", full=False):
        con = sqlite3.connect(db)
        con.executescript(SCHEMA)
        catalogue = json.load(open("products.json", encoding="utf-8"))
        products = pd.DataFrame.from_dict(catalogue, orient="index")
        con.executemany("INSERT OR REPLACE INTO dim_products VALUES (?, ?, ?)",
                        [(k, v["name"], v["price"]) for k, v in catalogue.items()])
        row = con.execute("SELECT last_day FROM watermark WHERE pipeline = 'orders'").fetchone()
        after = None if full or row is None else row[0]
        files = extract(after)
        for path in files:
            good, rejects = transform(path, products)
            with con:                                    # one transaction per file: all or nothing
                load(con, good, rejects)
                day = os.path.basename(path)[7:17]
                con.execute("INSERT INTO watermark VALUES ('orders', ?) ON CONFLICT(pipeline) DO UPDATE SET last_day = excluded.last_day "
                            "WHERE excluded.last_day > watermark.last_day", (day,))
            log.info("loaded %s: %d rows, %d rejected", path, len(good), len(rejects))
        counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("fact_orders", "rejects")}
        con.close()
        return {"files": len(files), **counts}


    if __name__ == "__main__":
        import sys
        logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
        print(run(full="--full" in sys.argv))
'''

TEST_ETL = '''
    import os, sqlite3, sys
    import pytest

    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import etl
    from make_exports import write_day


    @pytest.fixture
    def workdir(tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "products.json").write_text('{"P1": {"name": "Rice", "price": 100}}')
        return tmp_path


    def test_rerun_changes_nothing(workdir):
        write_day("2026-03-01", n=10, seed=1)
        first = etl.run()
        second = etl.run()
        assert second["files"] == 0
        assert second["fact_orders"] == first["fact_orders"]


    def test_full_rebuild_is_idempotent(workdir):
        write_day("2026-03-01", n=10, seed=1)
        a = etl.run()
        b = etl.run(full=True)
        assert (a["fact_orders"], a["rejects"]) == (b["fact_orders"], b["rejects"])


    def test_quantities_are_positive(workdir):
        write_day("2026-03-01", n=30, seed=2)
        etl.run()
        con = sqlite3.connect("warehouse.db")
        assert con.execute("SELECT MIN(quantity) FROM fact_orders").fetchone()[0] > 0
'''

P4 = project(
    id='etl-pipeline', title='End-to-End ETL Pipeline', track='data-engineering', level='Intermediate',
    summary=T('''Build an incremental, idempotent pipeline that loads daily CSV exports into a SQLite warehouse with
        validation, rejects, a watermark and tests: safe to rerun at any time.'''),
    estimate_hours=(10, 16),
    skills=['Extract, transform, load', 'Incremental loading with a watermark', 'Idempotent upserts', 'Transactions', 'Pipeline tests with pytest'],
    technologies=['Python', 'pandas', 'SQLite', 'pytest', 'logging'],
    courses=['data-pipelines', 'production-pipelines', 'sql-fundamentals'],
    prerequisites=['Data Pipelines course', 'SQL Fundamentals', 'Data Cleaning with pandas'],
    problem=[
        T('''A wholesaler receives one CSV file of orders per day from its sales system and a JSON catalogue of
        products. Today someone copies the files into a spreadsheet by hand. The company wants a small warehouse that
        is updated automatically each day, where every order appears exactly once, bad rows are recorded rather than
        lost, and the job can be rerun after any failure without creating duplicates.'''),
        T('''You will build that pipeline in Python with SQLite as the warehouse, so it runs anywhere for free. The
        same design, watermark, upsert, one transaction per batch, rejects table, transfers directly to PostgreSQL or
        a cloud warehouse later.'''),
    ],
    objectives=[
        'Separate extract, transform and load into testable functions',
        'Load only new files using a watermark that advances only after a successful load',
        'Make loads idempotent with primary keys and upserts, so reruns never duplicate data',
        'Record invalid rows with reasons in a rejects table',
        'Prove idempotency and incremental behaviour with automated tests',
    ],
    dataset={
        'name': 'Synthetic daily order exports (exports/orders_YYYY-MM-DD.csv) and products.json',
        'synthetic': True,
        'origin': 'Generated by make_exports.py; each day is seeded by its date, so files are reproducible.',
        'description': T('''40 orders per day file; about 5 percent reference an unknown product and about 5 percent
            have a quantity of 0, which the pipeline must reject. Run the generator again with new dates to simulate
            new days arriving.'''),
        'columns': [
            ['order_id', 'text', 'Unique per order, e.g. 20260301-007'],
            ['order_date', 'date', 'Day of the export'],
            ['product_id', 'text', 'P1 to P4, occasionally the unknown P9'],
            ['quantity', 'integer', 'Units ordered; 0 is invalid'],
        ],
        'generator': F('make_exports.py', GEN_EXPORTS),
    },
    setup=setup('''
        pandas==3.0.2
        pytest==9.1.1
    ''', extra=['Save make_exports.py and run it: python make_exports.py']),
    milestones=[
        dict(id='m1', title='Design the warehouse', goal='Tables that enforce the rules.',
             steps=['Create dim_products, fact_orders, rejects and watermark tables.',
                    'Give fact_orders a primary key on order_id and a CHECK that quantity is positive.',
                    'Write the schema as CREATE TABLE IF NOT EXISTS so it can run every time.'],
             done_when='Running the schema twice produces no error and no duplicate tables.'),
        dict(id='m2', title='Extract and transform', goal='Clean rows and rejects from one file.',
             steps=['List export files and keep those after the watermark day.',
                    'Read a file with explicit dtypes; split rows into valid and rejected with reasons.',
                    'Compute revenue from the catalogue price.'],
             done_when='transform returns two DataFrames whose lengths add up to the file length.'),
        dict(id='m3', title='Load idempotently', goal='Reruns never duplicate.',
             steps=['Insert with ON CONFLICT(order_id) DO UPDATE.', 'Wrap each file in a transaction with the watermark update.',
                    'Advance the watermark only inside the same transaction as the data.'],
             done_when='Running the pipeline twice leaves every count unchanged.'),
        dict(id='m4', title='Incremental runs and backfills', goal='Handle new days and full rebuilds.',
             steps=['Generate a new day and rerun: only that file is loaded.', 'Add a --full option that reprocesses every file.',
                    'Confirm a full rebuild gives the same totals as incremental runs.'],
             done_when='Incremental and full runs agree.'),
        dict(id='m5', title='Logging and tests', goal='Observable and protected.',
             steps=['Log files, row counts and rejects per run.', 'Write pytest tests for reruns, full rebuilds and the quantity rule.',
                    'Run the tests in a temporary folder with tmp_path and monkeypatch.chdir.'],
             done_when='pytest passes and logs explain each run.'),
    ],
    starter=[
        F('etl.py', '''
            """Incremental, idempotent ETL. Fill in the TODOs."""
            import sqlite3
            import pandas as pd

            SCHEMA = """
            -- TODO: dim_products, fact_orders (PRIMARY KEY order_id, CHECK quantity > 0), rejects, watermark
            """


            def extract(after_day):
                """TODO: export files later than after_day, oldest first."""


            def transform(path, products):
                """TODO: return (valid_rows_with_revenue, rejects_with_reason)."""


            def load(con, good, rejects):
                """TODO: upsert valid rows; record rejects."""


            def run(db="warehouse.db", full=False):
                """TODO: schema, catalogue, watermark, then one transaction per file."""
        '''),
    ],
    deliverables=['etl.py with extract, transform, load and run', 'tests/test_etl.py proving reruns and rebuilds are safe',
                  'A README with the table design, the watermark rule and how to backfill'],
    validation=[
        'python make_exports.py then python etl.py loads 3 files; running python etl.py again loads 0 files and the counts do not change.',
        'python make_exports.py 2026-03-04 then python etl.py loads exactly 1 file.',
        'python etl.py --full reports the same fact_orders and rejects counts as the incremental runs.',
        'pytest -q passes.',
    ],
    rubric=[
        dict(criterion='Idempotency', weight=30, strong='Reruns and full rebuilds never change counts; proven by tests.', developing='Reruns duplicate rows or fail on conflicts.'),
        dict(criterion='Incremental logic', weight=20, strong='Watermark advances only with a successful load, in the same transaction.', developing='Watermark updated separately, so a failure can skip a file.'),
        dict(criterion='Validation and rejects', weight=20, strong='Every invalid row recorded with a reason; constraints enforced in the database too.', developing='Invalid rows dropped silently or loaded.'),
        dict(criterion='Tests', weight=15, strong='Tests run in isolation and cover reruns, rebuilds and rules.', developing='Tests depend on files in the project folder or on order.'),
        dict(criterion='Documentation', weight=15, strong='README explains the design and how to recover from failures.', developing='No explanation of how to rerun or backfill.'),
    ],
    mistakes=[
        'Plain INSERT without a primary key, so every rerun duplicates the day.',
        'Updating the watermark before the data load commits, so a crash skips a file forever.',
        'Comparing file names as dates without a fixed format, so 2026-3-10 sorts before 2026-3-9.',
        'Letting pandas guess the order_id type, which strips leading zeros.',
        'Tests that write warehouse.db in the project folder and depend on each other.',
    ],
    hints=[
        T('''Think of each file as a unit of work: read, validate, load and move the watermark together, inside one
            "with con:" block, which commits on success and rolls back on an exception.'''),
        T('''SQLite supports upserts: INSERT ... ON CONFLICT(order_id) DO UPDATE SET column = excluded.column.
            excluded refers to the row you tried to insert.'''),
        T('''File names with ISO dates sort correctly as text, so the watermark can be the last day loaded, stored as
            "YYYY-MM-DD", and compared with plain string comparison.'''),
    ],
    solution={
        'overview': T('''The reference pipeline keeps extract, transform and load as separate functions, uses
            primary keys and upserts so reruns are harmless, writes each file and its watermark in one transaction,
            and records rejects with reasons.'''),
        'files': [F('etl.py', ETL), F('tests/test_etl.py', TEST_ETL)],
        'explanation': [
            T('''The watermark update uses WHERE excluded.last_day > watermark.last_day, so a full rebuild that
                replays old files never moves it backwards.'''),
            T('''Constraints live in the database as well as in Python: the CHECK on quantity means that even a bug in
                transform cannot load an invalid row.'''),
            T('''The tests use tmp_path and monkeypatch.chdir, so each test gets an empty folder and a fresh
                warehouse, and tests never depend on each other.'''),
        ],
    },
    reflection=[
        'What happens if the sales system re-sends a corrected file for a day already loaded? How does your design handle it?',
        'Which part of this design would change when moving to PostgreSQL, and which would not?',
        'How would you alert someone when the rejects table grows unusually fast?',
    ],
    portfolio=['Include a diagram of the flow from exports to warehouse with the watermark step marked.',
               'Show the rerun test in the README: it demonstrates the most important property of the pipeline.'],
    references=[('dbt-incremental', 'Incremental models and unique keys'), ('py-sqlite3', 'sqlite3: transactions with the connection context manager'),
                ('pytest-fixtures', 'tmp_path and monkeypatch fixtures'), ('py-logging', 'Logging HOWTO'),
                ('airflow-dagrun', 'Data intervals and backfills')],
    _tests=[test('''
        import contextlib, io, runpy, subprocess, sys
        sys.path.insert(0, ".")
        sys.argv = ["make_exports.py"]
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path("make_exports.py", run_name="__main__")
        import etl
        print("first run:", etl.run())
        print("rerun:    ", etl.run())
        from make_exports import write_day
        write_day("2026-03-04")
        print("new day:  ", etl.run())
        print("full:     ", etl.run(full=True))
        import pytest
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = pytest.main(["-q", "-p", "no:cacheprovider", "tests"])
        print("pytest exit code:", int(code))
    ''', '''
        first run: {'files': 3, 'fact_orders': 116, 'rejects': 4}
        rerun:     {'files': 0, 'fact_orders': 116, 'rejects': 4}
        new day:   {'files': 1, 'fact_orders': 154, 'rejects': 6}
        full:      {'files': 4, 'fact_orders': 154, 'rejects': 6}
        pytest exit code: 0
    ''', files={'make_exports.py': GEN_EXPORTS, 'etl.py': ETL, 'tests/test_etl.py': TEST_ETL})],
)

# ---------------------------------------------------------------- 5. Shipping & Logistics Pipeline (server: pipeline-audit)

GEN_EVENTS = '''
    """Write SYNTHETIC shipment events as JSON lines, partitioned by the day they were received.

    Realistic faults are injected on purpose: duplicate events (at-least-once delivery), events that
    arrive a day late, and shipments still in transit at the end.
    """
    import json
    import os
    import random
    from datetime import datetime, timedelta

    random.seed(5)
    ROUTES = {  # route: promised transit days
        "Nouakchott-Nouadhibou": 2, "Nouakchott-Rosso": 1, "Nouadhibou-Zouerate": 3, "Nouakchott-Kiffa": 3,
    }
    start = datetime(2026, 4, 1, 6)
    events = []
    for n in range(1, 301):
        route = random.choice(list(ROUTES))
        created = start + timedelta(hours=random.randint(0, 24 * 10))
        steps = [("created", created)]
        departed = created + timedelta(hours=random.randint(2, 20))
        steps.append(("departed", departed))
        transit = ROUTES[route] * 24 * random.uniform(0.6, 1.6)
        arrived = departed + timedelta(hours=transit)
        if arrived < start + timedelta(days=12):
            steps.append(("arrived", arrived))
            delivered = arrived + timedelta(hours=random.randint(1, 30))
            if delivered < start + timedelta(days=12):
                steps.append(("delivered", delivered))
        for kind, at in steps:
            events.append({"event_id": f"S{n:04d}-{kind}", "shipment_id": f"S-{n:04d}", "route": route,
                           "promised_days": ROUTES[route], "event": kind, "event_time": at.isoformat()})

    batches = {}
    for e in events:
        received = datetime.fromisoformat(e["event_time"]).date()
        if random.random() < 0.06:
            received += timedelta(days=1)                       # late arrival
        copies = 2 if random.random() < 0.04 else 1             # duplicate delivery
        for _ in range(copies):
            batches.setdefault(received.isoformat(), []).append(e)
    for day, rows in sorted(batches.items()):
        os.makedirs(f"events/received={day}", exist_ok=True)
        with open(f"events/received={day}/part-0.jsonl", "w", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row) + "\\n")
    print("wrote", sum(len(r) for r in batches.values()), "events in", len(batches), "partitions")
'''

SHIP = '''
    """Replay-safe loading of shipment events, shipment status, KPIs and reconciliation."""
    import glob
    import json
    import sqlite3

    import pandas as pd

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS events (
        event_id TEXT PRIMARY KEY, shipment_id TEXT NOT NULL, route TEXT NOT NULL, promised_days INTEGER NOT NULL,
        event TEXT NOT NULL, event_time TEXT NOT NULL, partition TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS loads (partition TEXT PRIMARY KEY, received INTEGER, inserted INTEGER);
    """


    def load_partition(con, path):
        """Insert a partition's events; duplicates by event_id are ignored, so replays are safe."""
        partition = path.split("received=")[1].split("/")[0].split("\\\\")[0]
        rows = [json.loads(line) for line in open(path, encoding="utf-8")]
        with con:
            before = con.total_changes
            con.executemany("""INSERT OR IGNORE INTO events VALUES
                (:event_id, :shipment_id, :route, :promised_days, :event, :event_time, :partition)""",
                [{**r, "partition": partition} for r in rows])
            inserted = con.total_changes - before
            con.execute("INSERT OR REPLACE INTO loads VALUES (?, ?, ?)", (partition, len(rows), inserted))
        return len(rows), inserted


    def shipment_status(con):
        """Latest event per shipment by event time, not by arrival order."""
        return pd.read_sql("""
            WITH ranked AS (
                SELECT *, ROW_NUMBER() OVER (PARTITION BY shipment_id ORDER BY event_time DESC) AS rn FROM events)
            SELECT shipment_id, route, promised_days, event AS status, event_time FROM ranked WHERE rn = 1""", con)


    def on_time(con):
        """Share of delivered shipments that arrived within the promised days, by route."""
        df = pd.read_sql("""
            SELECT c.route, c.promised_days, c.event_time AS created, d.event_time AS delivered
            FROM events c JOIN events d ON d.shipment_id = c.shipment_id AND d.event = 'delivered'
            WHERE c.event = 'created'""", con, parse_dates=["created", "delivered"])
        days = (df["delivered"] - df["created"]).dt.total_seconds() / 86400
        df["on_time"] = days <= df["promised_days"] + 1          # one day allowed for collection and delivery
        return df.groupby("route")["on_time"].mean().round(2)


    def reconcile(con):
        """Every shipment must have a created event; delivered implies arrived and departed."""
        counts = pd.read_sql("SELECT event, COUNT(DISTINCT shipment_id) AS n FROM events GROUP BY event", con)
        n = dict(zip(counts["event"], counts["n"]))
        orphans = con.execute("""SELECT COUNT(DISTINCT shipment_id) FROM events
            WHERE shipment_id NOT IN (SELECT shipment_id FROM events WHERE event = 'created')""").fetchone()[0]
        ok = orphans == 0 and n.get("delivered", 0) <= n.get("arrived", 0) <= n.get("departed", 0) <= n.get("created", 0)
        return {"created": n.get("created", 0), "delivered": n.get("delivered", 0), "orphans": orphans, "consistent": ok}


    def run(db="logistics.db"):
        con = sqlite3.connect(db)
        con.executescript(SCHEMA)
        received = inserted = 0
        for path in sorted(glob.glob("events/received=*/part-0.jsonl")):
            r, i = load_partition(con, path.replace("\\\\", "/"))
            received, inserted = received + r, inserted + i
        return con, received, inserted


    if __name__ == "__main__":
        con, received, inserted = run()
        print(f"received {received} events, inserted {inserted}, ignored {received - inserted} duplicates")
        status = shipment_status(con)["status"].value_counts().sort_index().to_dict()
        print("shipments by status:", status)
        print("on-time share by route:", on_time(con).to_dict())
        print("reconciliation:", reconcile(con))
'''

P5 = project(
    id='shipping-logistics-pipeline', title='Shipping & Logistics Pipeline', track='data-engineering', level='Intermediate',
    server_id='pipeline-audit',
    summary=T('''Load shipment events that arrive late and twice into a replay-safe store, rebuild each shipment's
        status by event time, compute on-time delivery by route, and write a recovery audit.'''),
    estimate_hours=(12, 18),
    skills=['Partitioned event data', 'Deduplication by event id', 'Late-arriving data', 'Window functions', 'Reconciliation and recovery'],
    technologies=['Python', 'SQLite', 'pandas', 'JSON lines'],
    courses=['production-pipelines', 'data-pipelines', 'sql-fundamentals'],
    prerequisites=['Production Pipelines: idempotency, late data and backfills', 'SQL window functions'],
    problem=[
        T('''A freight company moves goods between Nouakchott, Nouadhibou, Rosso, Kiffa and Zouerate. Every
        shipment produces events: created, departed, arrived, delivered. The tracking system delivers events at least
        once, so some arrive twice, and a few reach the data platform a day after they happened. Management wants an
        accurate status for every shipment and the on-time delivery rate per route, and the operations team wants to
        be sure the pipeline can be replayed after a failure without corrupting anything.'''),
        T('''You will build the pipeline and then write a recovery audit: what happens when a partition is replayed,
        when a load fails halfway, when duplicates or late events arrive, and how anyone can verify the data is
        complete. On DEMLX the audit is the text you save in this project's workspace.'''),
    ],
    objectives=[
        'Load partitioned JSON-lines events so that replaying any partition changes nothing',
        'Derive each shipment\'s current status from event time, not arrival order',
        'Compute on-time delivery by route with an explicit, documented definition',
        'Write reconciliation queries that prove the data is internally consistent',
        'Document recovery procedures in a written audit',
    ],
    dataset={
        'name': 'Synthetic shipment events (events/received=YYYY-MM-DD/part-0.jsonl)',
        'synthetic': True,
        'origin': 'Generated by make_events.py with a fixed seed. Routes and promised times are invented.',
        'description': T('''About 1,000 events for 300 shipments over 12 days, partitioned by the day they were
            received. About 4 percent of events are duplicated and 6 percent arrive a day late; some shipments are
            still in transit at the end.'''),
        'columns': [
            ['event_id', 'text', 'Unique per real event; duplicates share it'],
            ['shipment_id', 'text', 'S-0001 to S-0300'],
            ['route', 'text', 'Origin-destination pair'],
            ['promised_days', 'integer', 'Transit time promised for the route'],
            ['event', 'text', 'created, departed, arrived or delivered'],
            ['event_time', 'timestamp', 'When the event happened (not when it was received)'],
        ],
        'generator': F('make_events.py', GEN_EVENTS),
    },
    setup=setup('pandas==3.0.2\n', extra=['Save make_events.py and run it: python make_events.py']),
    milestones=[
        dict(id='m1', title='Understand the faults', goal='Measure duplicates and late events before designing.',
             steps=['Count events per partition and distinct event_id values.', 'Find events whose event_time date differs from their partition.',
                    'Write down what "correct" means for each fault.'],
             done_when='You can state how many duplicates and late events the data contains.'),
        dict(id='m2', title='Replay-safe load', goal='Loading any partition twice changes nothing.',
             steps=['Create an events table with event_id as primary key.', 'Insert with INSERT OR IGNORE, one transaction per partition.',
                    'Record received and inserted counts per partition in a loads table.'],
             done_when='Running the load twice gives zero new inserts the second time.'),
        dict(id='m3', title='Status by event time', goal='Late events cannot make a status go backwards.',
             steps=['Use ROW_NUMBER() OVER (PARTITION BY shipment_id ORDER BY event_time DESC).', 'Count shipments per status.'],
             done_when='No delivered shipment shows as departed because its delivered event arrived late.'),
        dict(id='m4', title='KPIs and reconciliation', goal='Trustworthy numbers.',
             steps=['Define on-time precisely and compute it per route.', 'Check every shipment has a created event.',
                    'Check delivered <= arrived <= departed <= created in distinct shipments.'],
             done_when='Reconciliation reports consistent and zero orphans.'),
        dict(id='m5', title='Recovery audit', goal='A document operations can follow.',
             steps=['Simulate a failure halfway through a partition and replay it.', 'Describe how to backfill a missed day.',
                    'Write the audit: replay safety, partition keys, duplicates, partial failure, reconciliation, rollback.'],
             done_when='Someone else could recover the pipeline using only your audit.'),
    ],
    starter=[
        F('ship.py', '''
            """Shipment events pipeline. Fill in the TODOs."""
            import glob, json, sqlite3
            import pandas as pd

            SCHEMA = """
            -- TODO: events (event_id PRIMARY KEY, ...), loads (partition PRIMARY KEY, received, inserted)
            """


            def load_partition(con, path):
                """TODO: insert events, ignoring duplicates; return (received, inserted)."""


            def shipment_status(con):
                """TODO: latest event per shipment by event_time."""


            def on_time(con):
                """TODO: share delivered within promised_days (+1 day) per route."""


            def reconcile(con):
                """TODO: counts and consistency checks."""
        '''),
        F('AUDIT.md', '''
            # Recovery audit: shipment events pipeline

            ## Replay safety
            ## Partition keys
            ## Duplicate detection
            ## Partial failure
            ## Reconciliation queries
            ## Rollback rehearsal
        ''', 'The written audit you save in the workspace.'),
    ],
    deliverables=['ship.py with load, status, KPI and reconciliation functions',
                  'AUDIT.md: the recovery audit (saved in the DEMLX workspace for this project)',
                  'A short results note with the on-time rate per route and its definition'],
    validation=[
        'python make_events.py prints the number of events and partitions.',
        'python ship.py reports inserted events equal to received minus duplicates, and running it again inserts 0.',
        'Reconciliation reports zero orphans and consistent counts.',
        'Your audit explains how you verified each claim, with the query or command used.',
    ],
    rubric=[
        dict(criterion='Replay safety', weight=25, strong='Any partition can be replayed with zero changes; shown by counts.', developing='Replays duplicate events or fail.'),
        dict(criterion='Correct status', weight=20, strong='Status derived by event time; late events handled.', developing='Status follows arrival order.'),
        dict(criterion='KPIs and reconciliation', weight=20, strong='Clear on-time definition; reconciliation queries pass and are explained.', developing='KPI undefined or reconciliation missing.'),
        dict(criterion='Recovery audit', weight=25, strong='Covers replay, partitions, duplicates, partial failure, reconciliation and rollback with evidence.', developing='General statements without evidence.'),
        dict(criterion='Code quality', weight=10, strong='Small functions, one transaction per partition, readable SQL.', developing='Logic tangled or partly manual.'),
    ],
    mistakes=[
        'Deduplicating on the whole row instead of the event id, which fails when a resent event has a new ingestion field.',
        'Taking the last event received as the status, so late events make shipments go backwards.',
        'Computing on-time rates over all shipments, including those not yet delivered.',
        'Writing a partition outside a transaction, so a crash leaves it half loaded.',
        'Claiming the pipeline is safe without a replay test and reconciliation numbers to show it.',
    ],
    hints=[
        T('''The event_id identifies a real-world event. Make it the primary key and every duplicate, however it
            arrives, is ignored by INSERT OR IGNORE.'''),
        T('''connection.total_changes before and after executemany tells you how many rows were actually inserted, which
            is exactly the evidence the audit needs.'''),
        T('''For the status, rank events per shipment by event_time descending and keep rank 1. Partition by
            shipment_id, never by the received day.'''),
    ],
    solution={
        'overview': T('''The reference pipeline uses event_id as the primary key with INSERT OR IGNORE, loads each
            partition in one transaction while recording received and inserted counts, derives status with a window
            function over event time, and reconciles counts across event types.'''),
        'files': [F('ship.py', SHIP)],
        'explanation': [
            T('''The loads table is the audit trail: for every partition it shows how many events arrived and how many
                were new, so a replay is visibly harmless.'''),
            T('''on_time joins each shipment's created and delivered events, so undelivered shipments are excluded by
                construction, and the one-day allowance is written in the code where reviewers can see it.'''),
            T('''reconcile checks invariants that must always hold. If one fails, something upstream is wrong, and the
                pipeline should alert rather than publish numbers.'''),
        ],
    },
    reflection=[
        'Which faults would your pipeline not detect, and how could you find them?',
        'How would the design change if events could also be corrected, not only duplicated?',
        'What should happen to the KPI dashboard while a backfill is running?',
    ],
    portfolio=['Show the loads table after a replay in the README: it is concrete evidence of idempotency.',
               'Publish the audit as a separate document; it shows operational thinking that many portfolios lack.'],
    references=[('pg-isolation', 'Transactions'), ('sqlite-select', 'Window functions'), ('airflow-dagrun', 'Re-running and backfills'),
                ('dbt-tests', 'Data tests: unique and not null'), ('py-sqlite3', 'Connection.total_changes')],
    _tests=[test('''
        import runpy, sys
        sys.path.insert(0, ".")
        runpy.run_path("make_events.py", run_name="__main__")
        runpy.run_path("ship.py", run_name="__main__")
        import ship
        con, received, inserted = ship.run()
        print("replay inserted:", inserted)
    ''', '''
        wrote 1173 events in 13 partitions
        received 1173 events, inserted 1127, ignored 46 duplicates
        shipments by status: {'arrived': 17, 'delivered': 255, 'departed': 28}
        on-time share by route: {'Nouadhibou-Zouerate': 0.48, 'Nouakchott-Kiffa': 0.34, 'Nouakchott-Nouadhibou': 0.38, 'Nouakchott-Rosso': 0.39}
        reconciliation: {'created': 300, 'delivered': 255, 'orphans': 0, 'consistent': True}
        replay inserted: 0
    ''', files={'make_events.py': GEN_EVENTS, 'ship.py': SHIP})],
)

PROJECTS = [P1, P2, P3, P4, P5]
