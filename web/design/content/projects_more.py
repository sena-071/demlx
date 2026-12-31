from projects_dsl import T, C, F, test, setup, project

# Three projects that complete the range: a Beginner ML project, an Advanced Data Engineering project
# and a Deep Learning project. Every number quoted below is printed by the reference code in _tests.

# ---------------------------------------------------------------- 13. Livestock Market Prices (synthetic)

GEN_LIVE = '''
    """Generate sales.csv: SYNTHETIC sheep sales at three livestock markets over two years.

    Prices rise with weight, differ by breed and market, and jump in the weeks before Tabaski (Eid al-Adha),
    when demand peaks. The formula is known, so you can check what a model recovers.
    """
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(21)
    n = 1500
    TABASKI = np.array(["2025-06-06", "2026-05-27", "2027-05-16"], dtype="datetime64[D]")   # approximate dates
    dates = np.datetime64("2025-01-01") + rng.integers(0, 730, n).astype("timedelta64[D]")
    weeks = (TABASKI[np.searchsorted(TABASKI, dates)] - dates).astype(int) // 7

    breed = rng.choice(["Touabire", "Peul", "Mixed"], n, p=[0.40, 0.35, 0.25])
    market = rng.choice(["Nouakchott", "Kaedi", "Kiffa"], n, p=[0.50, 0.25, 0.25])
    age = rng.integers(6, 36, n)
    weight = 18 + 0.8 * np.minimum(age, 24) + np.select([breed == "Touabire", breed == "Peul"], [6, 2], 0)
    weight = np.clip(weight + rng.normal(0, 4, n), 15, 80).round(1)

    price = (1200 + 95 * weight
             + np.select([breed == "Touabire", breed == "Peul"], [600, 250], 0)
             + np.select([market == "Nouakchott", market == "Kaedi"], [400, -150], -250))
    price = price * (1 + 0.30 * (weeks <= 3)) + rng.normal(0, 350, n)

    pd.DataFrame({"sale_date": dates, "market": market, "breed": breed, "age_months": age, "weight_kg": weight,
                  "weeks_to_tabaski": weeks, "price_mru": (price / 50).round() * 50}).sort_values("sale_date").to_csv(
        "sales.csv", index=False)
    print(f"wrote sales.csv: {n} sales, {int((weeks <= 3).sum())} in the four weeks before Tabaski")
'''

LIVE = '''
    """Sheep price model: a baseline, a linear model, and one feature from domain knowledge."""
    import numpy as np
    import pandas as pd
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error
    from sklearn.model_selection import train_test_split


    def design(df):
        """Numeric columns as they are, one column per category but one, and the Tabaski flag."""
        X = pd.get_dummies(df[["weight_kg", "age_months", "breed", "market"]], columns=["breed", "market"],
                           drop_first=True, dtype=float)
        X["tabaski_weeks"] = (df["weeks_to_tabaski"] <= 3).astype(float)
        return X


    if __name__ == "__main__":
        df = pd.read_csv("sales.csv", parse_dates=["sale_date"])
        print(f"{len(df)} sales, median price {df['price_mru'].median():,.0f} MRU")
        X, y = design(df), df["price_mru"]
        X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0)

        base = mean_absolute_error(y_te, np.full(len(y_te), y_tr.median()))
        print(f"baseline, the median price: MAE {base:,.0f} MRU")
        plain = LinearRegression().fit(X_tr.drop(columns="tabaski_weeks"), y_tr)
        mae = mean_absolute_error(y_te, plain.predict(X_te.drop(columns="tabaski_weeks")))
        print(f"linear model without the Tabaski flag: MAE {mae:,.0f} MRU")
        model = LinearRegression().fit(X_tr, y_tr)
        pred = model.predict(X_te)
        print(f"linear model with the Tabaski flag: MAE {mean_absolute_error(y_te, pred):,.0f} MRU")
        print("coefficients (MRU):", pd.Series(model.coef_, index=X.columns).round(0).to_dict())

        err = pd.Series(np.abs(pred - y_te.to_numpy()), index=X_te.index)
        print("MAE by breed:", err.groupby(df.loc[X_te.index, "breed"]).mean().round(0).to_dict())
        heavy = df.loc[X_te.index, "weight_kg"] >= 45
        tab = X_te["tabaski_weeks"] == 1
        print(f"MAE in Tabaski weeks: sheep under 45 kg {err[tab & ~heavy].mean():,.0f}, 45 kg and over {err[tab & heavy].mean():,.0f}")
'''

P13 = project(
    id='livestock-market-prices', title='Livestock Market Prices (synthetic data)', track='machine-learning',
    level='Beginner',
    summary=T('''Predict the sale price of a sheep at a Mauritanian livestock market, beat a simple baseline, add one
        feature from local knowledge, the weeks before Tabaski, and find where the model is still wrong.'''),
    estimate_hours=(5, 8),
    skills=['Train and test split', 'Baselines and MAE', 'Linear regression', 'One-hot encoding',
            'Feature engineering from domain knowledge'],
    technologies=['Python', 'pandas', 'scikit-learn'],
    courses=['core-ml-algorithms', 'statistics-for-ml', 'data-cleaning-pandas'],
    prerequisites=['Data Cleaning with pandas: loading and grouping', 'Core ML Algorithms: regression and its evaluation'],
    problem=[
        T('''A livestock cooperative sells sheep at three markets, in Nouakchott, Kaedi and Kiffa. Its members want a
        fair asking price for each animal, and they know from experience that prices jump in the weeks before Tabaski
        (Eid al-Adha), when almost every family buys a sheep. They have recorded 1,500 past sales.'''),
        T('''Your job is to build the simplest model that gives useful prices: start from a baseline, fit a linear
        regression, add the Tabaski effect as a feature, and report honestly how far off the prices still are and for
        which animals. The data is synthetic, generated from a known formula, so you can check what the model learned.
        Breed names are real Mauritanian breeds; the prices and the Tabaski dates are illustrative.'''),
    ],
    objectives=[
        'Measure a baseline error before fitting any model',
        'Turn text categories into columns a linear model can use',
        'Fit and evaluate a linear regression on rows it has not seen',
        'Add a feature from domain knowledge and measure what it gains',
        'Read the coefficients and find where the errors are largest',
    ],
    dataset={
        'name': 'Synthetic sheep sales (sales.csv)',
        'synthetic': True,
        'origin': 'Generated by make_data.py with a fixed seed; the price follows a known formula plus noise.',
        'description': T('''1,500 sales over two years with the market, breed, age, weight and the number of weeks to
            the next Tabaski. In the four weeks before Tabaski, prices are 30% higher than the same sheep would fetch
            at another time.'''),
        'columns': [
            ['sale_date', 'date', 'Day of the sale'],
            ['market', 'text', 'Nouakchott, Kaedi or Kiffa'],
            ['breed', 'text', 'Touabire, Peul or Mixed'],
            ['age_months, weight_kg', 'number', 'Age of the animal and its weight'],
            ['weeks_to_tabaski', 'integer', 'Whole weeks until the next Tabaski'],
            ['price_mru', 'number', 'Target: sale price in ouguiya, rounded to 50'],
        ],
        'generator': F('make_data.py', GEN_LIVE),
    },
    setup=setup('''
        scikit-learn==1.9.1
        pandas==3.0.2
    ''', extra=['Save make_data.py and run it: python make_data.py']),
    milestones=[
        dict(id='m1', title='Explore the sales', goal='Know the target before modelling it.',
             steps=['Print the number of sales and the median price.', 'Compare median prices by breed and by market.',
                    'Compare the median price in the four weeks before Tabaski with the rest of the year.'],
             done_when='You can describe in two sentences what seems to drive the price.'),
        dict(id='m2', title='Baseline and split', goal='Know the number any model must beat.',
             steps=['Split the rows into 75% training and 25% test with random_state=0.',
                    'Predict the median training price for every test sale and compute the MAE.'],
             done_when='Your README states the baseline MAE in ouguiya.'),
        dict(id='m3', title='A linear model', goal='Use weight, age, breed and market.',
             steps=['One-hot encode breed and market with pd.get_dummies(..., drop_first=True).',
                    'Fit LinearRegression on the training rows and compute the test MAE.'],
             done_when='The linear model beats the baseline, and you know by how much.'),
        dict(id='m4', title='The Tabaski feature', goal='Turn local knowledge into a column.',
             steps=['Add a column that is 1 when weeks_to_tabaski is 3 or less, else 0.',
                    'Refit and compare the test MAE with and without it.',
                    'Read the coefficients: what is one extra kilogram worth, and what is the Tabaski premium?'],
             done_when='You can explain what the new feature gained, in ouguiya.'),
        dict(id='m5', title='Where is it still wrong?', goal='Report the limits.',
             steps=['Compute the MAE by breed.', 'Compare the errors for light and heavy sheep in Tabaski weeks.',
                    'Write the report with the baseline, both models, the coefficients and the limits.'],
             done_when='The report names at least one group the model serves worse, and why.'),
    ],
    starter=[F('prices.py', '''
        """Sheep price model. Fill in the TODOs."""
        import numpy as np
        import pandas as pd
        from sklearn.linear_model import LinearRegression
        from sklearn.metrics import mean_absolute_error
        from sklearn.model_selection import train_test_split


        def design(df):
            """TODO: weight_kg and age_months as they are, one-hot columns for breed and market
            (drop_first=True), and a tabaski_weeks column that is 1.0 when weeks_to_tabaski <= 3."""


        if __name__ == "__main__":
            df = pd.read_csv("sales.csv", parse_dates=["sale_date"])
            print(df.groupby("breed")["price_mru"].median())
            # TODO: split with random_state=0, compute the baseline MAE, then fit and evaluate the model
    ''')],
    deliverables=['prices.py reproducing every number in the report',
                  'A README with the baseline, both models, the coefficients and where the model is weakest',
                  'A short note for the cooperative: how to use the predicted price, and when not to trust it'],
    validation=[
        'The baseline MAE is computed on the test rows, using the median of the training prices.',
        'The linear model with the Tabaski feature has a lower test MAE than the model without it, and both beat the baseline.',
        'The weight coefficient is close to 100 ouguiya per kilogram and the Tabaski coefficient is around 1,500.',
        'The report shows that errors in Tabaski weeks are larger for heavy sheep, and suggests why.',
    ],
    rubric=[
        dict(criterion='Evaluation', weight=30, strong='Baseline and models compared on the same untouched test rows.',
             developing='Training error reported, or no baseline.'),
        dict(criterion='Features', weight=25, strong='Categories one-hot encoded and the Tabaski flag justified from domain knowledge.',
             developing='Categories coded as arbitrary numbers, or the flag added without explanation.'),
        dict(criterion='Interpretation', weight=20, strong='Coefficients read correctly, in ouguiya, with the others held fixed.',
             developing='Coefficients listed without meaning.'),
        dict(criterion='Limits', weight=15, strong='Errors broken down by group, with a plausible cause for the largest.',
             developing='Only one overall MAE.'),
        dict(criterion='Communication', weight=10, strong='A note the cooperative could act on.', developing='Numbers without a conclusion.'),
    ],
    mistakes=[
        'Coding breed or market as 0, 1, 2, which tells the model that the categories have an order and equal spacing.',
        'Evaluating on the rows the model was trained on, which hides how it would price a new animal.',
        'Building the one-hot columns separately for training and test rows, so a category missing from one side shifts the columns.',
        'Quoting the MAE without the typical price, so nobody can tell whether 300 ouguiya is a small or large error.',
        'Reading the Tabaski coefficient as the premium for every sheep, when the real premium grows with the price.',
    ],
    hints=[
        T('''pd.get_dummies(df, columns=["breed", "market"], drop_first=True, dtype=float) creates one column per
            category except the first, which becomes the reference the coefficients are measured against.'''),
        T('''Build the feature table once for the whole file, then split it, so the training and test rows have
            exactly the same columns.'''),
        T('''If the errors in Tabaski weeks grow with weight, the premium is a percentage, not a fixed amount. Try
            predicting the logarithm of the price, or add the product of weight and the Tabaski flag as a feature.'''),
    ],
    solution={
        'overview': T('''The reference solution builds the features once, splits them, compares the median baseline with
            two linear models, prints the coefficients and breaks the errors down by breed and by weight in Tabaski
            weeks.'''),
        'files': [F('prices.py', LIVE)],
        'explanation': [
            T('''The median price misses by about 800 ouguiya; weight, age, breed and market cut that to about 360,
                and the Tabaski flag to about 290. The flag's coefficient, about 1,465, is close to 30% of a typical
                price, which is what the generator adds.'''),
            T('''The coefficients recover the formula: about 99 ouguiya per kilogram, Touabire about 570 above Mixed,
                and Nouakchott about 570 above Kaedi, the reference market. Age has almost no effect once weight is
                known, because age matters only through weight.'''),
            T('''In Tabaski weeks the error for sheep of 45 kg and over, about 730, is nearly twice the error for
                lighter sheep. The real premium is 30% of the price, so it is larger in ouguiya for heavier animals,
                and a single additive flag cannot express that. Modelling the log of the price would.'''),
        ],
    },
    reflection=[
        'What other local knowledge could become a feature: rainfall and pasture, school holidays, transport costs?',
        'Would a price that is right on average be fair to a seller with a very heavy animal? How would you show the uncertainty?',
        'What would change if the model were used by buyers rather than sellers?',
    ],
    portfolio=['Show the three MAE figures side by side: baseline, linear, linear with the Tabaski flag.',
               'Include the chart or table of errors by weight in Tabaski weeks, and what you would try next.'],
    references=[('sklearn-linear', 'Ordinary least squares and coef_'), ('sklearn-metrics', 'Mean absolute error'),
                ('pandas-reshaping', 'get_dummies'), ('isl', 'Linear regression, qualitative predictors')],
    _tests=[test('''
        import runpy
        runpy.run_path("make_data.py", run_name="__main__")
        runpy.run_path("prices.py", run_name="__main__")
    ''', '''
        wrote sales.csv: 1500 sales, 108 in the four weeks before Tabaski
        1500 sales, median price 5,075 MRU
        baseline, the median price: MAE 797 MRU
        linear model without the Tabaski flag: MAE 358 MRU
        linear model with the Tabaski flag: MAE 291 MRU
        coefficients (MRU): {'weight_kg': 99.0, 'age_months': -1.0, 'breed_Peul': 248.0, 'breed_Touabire': 571.0, 'market_Kiffa': -70.0, 'market_Nouakchott': 568.0, 'tabaski_weeks': 1465.0}
        MAE by breed: {'Mixed': 308.0, 'Peul': 279.0, 'Touabire': 291.0}
        MAE in Tabaski weeks: sheep under 45 kg 401, 45 kg and over 726
    ''', files={'make_data.py': GEN_LIVE, 'prices.py': LIVE})],
)

# ---------------------------------------------------------------- 14. Mobile Money Lakehouse (synthetic)

GEN_LAKE = '''
    """Generate landing/: five daily batch files of SYNTHETIC mobile-money transaction events.

    Each batch holds the day's new transactions plus the problems real feeds have: status updates for
    earlier transactions, events that arrive a day or two late, rows sent twice, a few invalid rows,
    and one whole file delivered a second time under another name.
    """
    import os
    import shutil

    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(31)
    REGIONS = ["Nouakchott", "Nouadhibou", "Rosso", "Kiffa"]
    KINDS = ["transfer", "cash_in", "cash_out", "bill"]
    os.makedirs("landing", exist_ok=True)
    pending, counter = [], 0
    for day in pd.date_range("2026-03-01", periods=5, freq="D"):
        rows = []
        for _ in range(int(rng.integers(220, 260))):
            counter += 1
            late = rng.random() < 0.06                                 # created earlier, delivered today
            created = day - pd.Timedelta(days=int(rng.integers(1, 3)) if late else 0) + pd.Timedelta(
                minutes=int(rng.integers(0, 1440)))
            status = rng.choice(["completed", "pending", "failed"], p=[0.80, 0.15, 0.05])
            row = {"txn_id": f"T{counter:05d}", "event_time": created, "updated_at": max(created, day),
                   "region": rng.choice(REGIONS, p=[0.55, 0.2, 0.15, 0.1]), "kind": rng.choice(KINDS),
                   "amount_mru": round(float(rng.lognormal(7, 0.9)), 2), "status": status}
            rows.append(row)
            if status == "pending":
                pending.append(row)
        for row in [pending.pop(0) for _ in range(min(len(pending), 25))]:      # yesterday's pending, resolved today
            rows.append({**row, "updated_at": day + pd.Timedelta(hours=int(rng.integers(1, 20))),
                         "status": rng.choice(["completed", "failed"], p=[0.9, 0.1])})
        batch = pd.DataFrame(rows)
        batch = pd.concat([batch, batch.sample(frac=0.03, random_state=int(day.day))])     # sent twice
        bad = batch.sample(2, random_state=100 + int(day.day)).index
        batch.loc[bad[:1], "amount_mru"] = -batch.loc[bad[:1], "amount_mru"]
        batch.loc[bad[1:], "status"] = "reversed?"
        for col in ("event_time", "updated_at"):
            batch[col] = batch[col].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        batch.to_csv(f"landing/batch_{day:%Y-%m-%d}.csv", index=False)
    shutil.copyfile("landing/batch_2026-03-03.csv", "landing/batch_2026-03-03_resent.csv")
    print("wrote", len(os.listdir("landing")), "files to landing/")
'''

LAKE = '''
    """A small lakehouse on local Parquet files: bronze keeps every delivery, silver holds one current row per
    transaction partitioned by event date, gold holds daily totals. Every step can be re-run safely."""
    import glob
    import hashlib
    import json
    import os

    import pandas as pd

    LAKE = "lake"
    STATUSES = {"pending", "completed", "failed"}


    def file_hash(path):
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()


    def write_atomic(df, path):
        """Write next to the target, then swap it in, so a reader never sees half a file."""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        df.to_parquet(path + ".tmp", index=False)
        os.replace(path + ".tmp", path)


    def ingest(path, registry):
        """Bronze: store a new file exactly as delivered; skip a file whose content was already stored."""
        digest = file_hash(path)
        if digest in registry:
            return None
        raw = pd.read_csv(path, dtype=str)
        raw["ingest_file"] = os.path.basename(path)
        write_atomic(raw, f"{LAKE}/bronze/{digest[:12]}.parquet")
        registry[digest] = os.path.basename(path)
        return raw


    def check(raw):
        """Split rows into valid ones and quarantined ones, each with a reason."""
        df = raw.copy()
        df["amount_mru"] = pd.to_numeric(df["amount_mru"], errors="coerce")
        reason = pd.Series("", index=df.index)
        reason[df["amount_mru"].isna() | (df["amount_mru"] < 0)] = "bad amount"
        reason[~df["status"].isin(STATUSES)] = "unknown status"
        return df[reason == ""].drop(columns="ingest_file"), df[reason != ""].assign(reason=reason[reason != ""])


    def merge_silver(valid):
        """Silver: rewrite only the event-date partitions that the new rows touch, keeping the latest
        version of each transaction. Returns the dates rewritten."""
        valid = valid.assign(event_date=valid["event_time"].str[:10])
        for date, rows in valid.groupby("event_date"):
            path = f"{LAKE}/silver/event_date={date}/part.parquet"
            old = pd.read_parquet(path) if os.path.exists(path) else rows.iloc[:0].drop(columns="event_date")
            both = pd.concat([old, rows.drop(columns="event_date")])
            current = both.sort_values(["txn_id", "updated_at"]).drop_duplicates("txn_id", keep="last")
            write_atomic(current.reset_index(drop=True), path)
        return sorted(valid["event_date"].unique())


    def silver():
        parts = sorted(glob.glob(f"{LAKE}/silver/event_date=*/part.parquet"))
        return pd.concat([pd.read_parquet(p).assign(event_date=p.split("=")[1][:10]) for p in parts])


    def build_gold():
        done = silver().query("status == 'completed'")
        gold = done.groupby(["event_date", "region"], as_index=False).agg(
            transactions=("txn_id", "size"), amount_mru=("amount_mru", "sum"))
        write_atomic(gold, f"{LAKE}/gold/daily_region.parquet")
        return gold


    def checksum():
        return hashlib.sha256(pd.util.hash_pandas_object(
            silver().sort_values("txn_id").reset_index(drop=True)).values.tobytes()).hexdigest()


    def run(landing="landing"):
        reg_path = f"{LAKE}/_registry.json"
        registry = json.load(open(reg_path)) if os.path.exists(reg_path) else {}
        new = skipped = quarantined = 0
        for path in sorted(glob.glob(f"{landing}/*.csv")):
            raw = ingest(path, registry)
            if raw is None:
                skipped += 1
                continue
            valid, bad = check(raw)
            if len(bad):
                write_atomic(bad, f"{LAKE}/quarantine/{os.path.basename(path)[:-4]}.parquet")
            dates = merge_silver(valid)
            batch_day = os.path.basename(path)[6:16]
            print(f"{os.path.basename(path)}: {len(raw)} rows, {len(bad)} quarantined, "
                  f"partitions rewritten {dates[0][5:]}..{dates[-1][5:]} ({sum(d < batch_day for d in dates)} earlier)")
            new += 1
            quarantined += len(bad)
        os.makedirs(LAKE, exist_ok=True)
        json.dump(registry, open(reg_path, "w"), indent=1)
        return new, skipped, quarantined


    if __name__ == "__main__":
        new, skipped, quarantined = run()
        gold = build_gold()
        s = silver()
        print(f"run 1: {new} files ingested, {skipped} skipped as already seen, {quarantined} rows quarantined")
        print(f"silver: {len(s)} transactions, {s['txn_id'].is_unique and 'one row each'}, "
              f"statuses {s['status'].value_counts().to_dict()}")
        before = checksum()
        new, skipped, _ = run()
        print(f"run 2: {new} files ingested, {skipped} skipped; silver unchanged: {checksum() == before}")
        completed = s.loc[s["status"] == "completed", "amount_mru"].sum()
        print(f"gold total equals silver completed total: {abs(gold['amount_mru'].sum() - completed) < 0.005}")
        print("completed MRU by region:", gold.groupby("region")["amount_mru"].sum().round(0).to_dict())
'''

P14 = project(
    id='mobile-money-lakehouse', title='Incremental Lakehouse for Mobile Money (synthetic data)',
    track='data-engineering', level='Advanced',
    summary=T('''Build bronze, silver and gold layers on local Parquet files for a mobile-money feed that sends
        duplicates, late events, status updates, invalid rows and a file delivered twice, and prove that every run
        is safe to repeat.'''),
    estimate_hours=(14, 20),
    skills=['Idempotent ingestion', 'Partition-level merges', 'Late-arriving data', 'Quarantine and data quality',
            'Reconciliation between layers'],
    technologies=['Python', 'pandas', 'Apache Parquet (pyarrow)'],
    courses=['data-platforms', 'production-pipelines', 'data-pipelines'],
    prerequisites=['Production Pipelines: idempotent loads and watermarks', 'Data Platforms: lakehouse storage and partitioning'],
    problem=[
        T('''A mobile-money operator sends a daily file of transaction events from its agents in Nouakchott,
        Nouadhibou, Rosso and Kiffa. The feed is honest but messy: a pending transfer is sent again when it completes
        or fails, some events arrive a day or two late, a few rows are repeated, a few are invalid, and once a whole
        file was delivered twice under a different name.'''),
        T('''Your job is to build a small lakehouse that keeps every delivery as it arrived (bronze), one current row
        per transaction (silver) and daily totals for the finance team (gold), on local Parquet files with no paid
        service. Each run must rewrite only what changed and leave the lake exactly as it was when nothing new
        arrived. The data is synthetic and contains no real customers.'''),
    ],
    objectives=[
        'Store raw deliveries append-only and skip a file whose content was already stored',
        'Quarantine invalid rows with a reason instead of dropping them silently',
        'Merge updates and late events by rewriting only the partitions they touch',
        'Publish each file atomically so readers never see half a write',
        'Prove idempotence and reconcile gold with silver',
    ],
    dataset={
        'name': 'Synthetic mobile-money batches (landing/batch_YYYY-MM-DD.csv)',
        'synthetic': True,
        'origin': 'Generated by make_batches.py with a fixed seed.',
        'description': T('''Five daily files of about 220 to 260 new transactions each, plus status updates for earlier
            pending transactions, about 6% late events, about 3% repeated rows, two or three invalid rows per file,
            and a second copy of the 3 March file under another name.'''),
        'columns': [
            ['txn_id', 'text', 'Transaction identifier, the key of silver'],
            ['event_time', 'UTC timestamp', 'When the transaction was created; decides its partition'],
            ['updated_at', 'UTC timestamp', 'When this version of the row was produced; the latest wins'],
            ['region, kind', 'text', 'Agent region, and transfer, cash_in, cash_out or bill'],
            ['amount_mru', 'number', 'Amount in ouguiya; negative values are invalid'],
            ['status', 'text', 'pending, completed or failed; anything else is invalid'],
        ],
        'generator': F('make_batches.py', GEN_LAKE),
    },
    setup=setup('''
        pandas==3.0.2
        pyarrow==27.0.0
    ''', extra=['Save make_batches.py and run it: python make_batches.py',
                'Delete the lake folder whenever you want to start again from nothing.']),
    milestones=[
        dict(id='m1', title='Bronze that never duplicates', goal='Keep every delivery exactly once.',
             steps=['Hash each landing file with SHA-256 and keep a registry of hashes already stored.',
                    'Write each new file to bronze as Parquet, with the file name as a column.',
                    'Run twice and confirm that the second run stores nothing.'],
             done_when='The resent copy of 3 March is skipped, and you can explain why the name is not used.'),
        dict(id='m2', title='Quality gate and quarantine', goal='Never lose a bad row silently.',
             steps=['Reject negative or unreadable amounts and unknown statuses.',
                    'Write rejected rows to a quarantine table with a reason column.'],
             done_when='Every quarantined row has a reason, and none reached silver.'),
        dict(id='m3', title='Silver by partition', goal='One current row per transaction.',
             steps=['Partition silver by the date of event_time.',
                    'For each partition a batch touches, combine the stored rows with the new ones and keep the latest updated_at per txn_id.',
                    'Write each partition to a temporary file and swap it in with os.replace.'],
             done_when='Late events land in earlier partitions and every txn_id appears once.'),
        dict(id='m4', title='Gold and reconciliation', goal='Totals the finance team can trust.',
             steps=['Build daily completed totals by region from silver.',
                    'Check that the gold total equals the sum of completed amounts in silver.'],
             done_when='The reconciliation check passes and is part of the run.'),
        dict(id='m5', title='Prove it is safe to repeat', goal='Idempotence you can show.',
             steps=['Compute a checksum of silver after the first run.', 'Run again with no new files and compare.',
                    'Write the README: layers, keys, partitioning, what each check guarantees and what it does not.'],
             done_when='The second run ingests nothing and silver is unchanged.'),
    ],
    starter=[F('lakehouse.py', '''
        """Bronze, silver and gold on local Parquet files. Fill in the TODOs."""
        import glob
        import hashlib
        import json
        import os

        import pandas as pd

        LAKE = "lake"
        STATUSES = {"pending", "completed", "failed"}


        def write_atomic(df, path):
            """TODO: write to path + '.tmp', then os.replace it onto path."""


        def ingest(path, registry):
            """TODO: skip the file if the SHA-256 of its bytes is in registry; else store it in bronze."""


        def check(raw):
            """TODO: return (valid rows, quarantined rows with a 'reason' column)."""


        def merge_silver(valid):
            """TODO: for each event date in valid, rewrite that partition keeping the latest updated_at per txn_id."""


        if __name__ == "__main__":
            for path in sorted(glob.glob("landing/*.csv")):
                print(path, len(pd.read_csv(path)))
    ''')],
    deliverables=['lakehouse.py that builds all three layers and runs its own checks',
                  'A README explaining the layers, the keys, the partitioning and the guarantees of each check',
                  'The output of two consecutive runs, showing that the second changes nothing'],
    validation=[
        'The resent copy of the 3 March file is skipped by content hash, whatever its name.',
        'Every txn_id appears exactly once in silver, with the status of its latest update.',
        'Rows that arrive late are written to the partition of their event date, not the delivery date.',
        'A second run with no new files ingests nothing and leaves the silver checksum unchanged.',
        'The gold total equals the sum of completed amounts in silver.',
    ],
    rubric=[
        dict(criterion='Idempotence', weight=25, strong='Content-hash registry, atomic writes, and a demonstrated unchanged second run.',
             developing='Re-running duplicates rows or depends on file names.'),
        dict(criterion='Correct merging', weight=25, strong='Latest version per key, late events in the right partition, only touched partitions rewritten.',
             developing='Whole tables rewritten every run, or the wrong version kept.'),
        dict(criterion='Data quality', weight=20, strong='Invalid rows quarantined with reasons and counted in the run output.',
             developing='Invalid rows dropped silently or loaded.'),
        dict(criterion='Checks', weight=15, strong='Reconciliation and checksum run as part of the pipeline.',
             developing='Checks done by hand once.'),
        dict(criterion='Documentation', weight=15, strong='README a new engineer could operate the lake from.',
             developing='Code without explanation of its guarantees.'),
    ],
    mistakes=[
        'Using the file name to decide whether a file is new, so the same content under another name is loaded twice.',
        'Partitioning by delivery date, so a late event and its later updates end up in different partitions.',
        'Keeping the first version of a transaction instead of the one with the latest updated_at.',
        'Writing directly onto the live file, so a crash in the middle leaves a broken partition.',
        'Dropping invalid rows without a trace, so nobody can ask the operator to fix them.',
    ],
    hints=[
        T('''Read the file's bytes, not its name, to decide whether it is new: hashlib.sha256(open(path, "rb").read())
            gives the same digest for the same content under any name.'''),
        T('''Sort by txn_id and updated_at, then drop_duplicates("txn_id", keep="last"). ISO 8601 timestamps in UTC
            sort correctly even as text.'''),
        T('''A partition is a folder such as silver/event_date=2026-03-02. Rewriting one partition means reading it,
            combining it with the new rows for that date, keeping the latest versions and swapping the file in.'''),
    ],
    solution={
        'overview': T('''The reference solution ingests each landing file into bronze by content hash, quarantines
            invalid rows, merges each batch into the silver partitions it touches, rebuilds gold, and then runs a
            second time to prove nothing changes.'''),
        'files': [F('lakehouse.py', LAKE)],
        'explanation': [
            T('''Each batch rewrites between three and four partitions, including two or three earlier dates: those are
                the late events and the status updates for transactions created on previous days. No other partition
                is read or written.'''),
            T('''The registry is keyed by the SHA-256 of the file's bytes, so the resent copy of 3 March is skipped in
                the first run, and all six files are skipped in the second. The silver checksum is identical before and
                after the second run.'''),
            T('''Eleven rows are quarantined across the five files. One repeated row was invalid in both copies, which
                is why one file reports three. Gold is rebuilt from silver and its total matches the sum of completed
                amounts exactly; at scale you would rebuild only the gold rows for the dates that changed.'''),
        ],
    },
    reflection=[
        'Which guarantees here depend on running one pipeline at a time? What would break with two running at once?',
        'How would you serve a reader who needs yesterday\'s silver exactly as it was, after it has been rewritten?',
        'What would you change to use a table format such as Delta Lake or Apache Iceberg instead of plain files?',
    ],
    portfolio=['Show the two runs side by side; a pipeline that proves its own idempotence stands out.',
               'Draw the three layers with the key and the partition column of each.'],
    references=[('parquet-docs', 'File format and partitioning'), ('lakehouse-paper', 'Lakehouse architecture'),
                ('delta-paper', 'Atomic table updates over object stores'), ('py-hashlib', 'hashlib.sha256'),
                ('dbt-incremental', 'Incremental models and unique keys')],
    _tests=[test('''
        import runpy
        runpy.run_path("make_batches.py", run_name="__main__")
        runpy.run_path("lakehouse.py", run_name="__main__")
    ''', '''
        wrote 6 files to landing/
        batch_2026-03-01.csv: 274 rows, 2 quarantined, partitions rewritten 02-27..03-01 (2 earlier)
        batch_2026-03-02.csv: 286 rows, 2 quarantined, partitions rewritten 02-28..03-02 (2 earlier)
        batch_2026-03-03.csv: 274 rows, 2 quarantined, partitions rewritten 03-01..03-03 (2 earlier)
        batch_2026-03-04.csv: 272 rows, 2 quarantined, partitions rewritten 03-01..03-04 (3 earlier)
        batch_2026-03-05.csv: 284 rows, 3 quarantined, partitions rewritten 03-02..03-05 (3 earlier)
        run 1: 5 files ingested, 1 skipped as already seen, 11 rows quarantined
        silver: 1217 transactions, one row each, statuses {'completed': 1036, 'pending': 93, 'failed': 88}
        run 2: 0 files ingested, 6 skipped; silver unchanged: True
        gold total equals silver completed total: True
        completed MRU by region: {'Kiffa': 138550.0, 'Nouadhibou': 306218.0, 'Nouakchott': 941670.0, 'Rosso': 256944.0}
    ''', files={'make_batches.py': GEN_LAKE, 'lakehouse.py': LAKE})],
)

# ---------------------------------------------------------------- 15. Handwritten Digits on Paper Forms (public data)

DIGITS = '''
    """Digits on paper forms: a logistic-regression baseline, a small CNN, and a reject option that sends
    uncertain images to a person. Data: the handwritten digits bundled with scikit-learn (CC BY 4.0)."""
    from collections import Counter

    import numpy as np
    import torch
    from sklearn.datasets import load_digits
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import train_test_split
    from torch import nn

    torch.manual_seed(0)
    torch.set_num_threads(1)


    class SmallCNN(nn.Module):
        def __init__(self):
            super().__init__()
            self.features = nn.Sequential(
                nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),     # 8x8 -> 4x4
                nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),    # 4x4 -> 2x2
            )
            self.head = nn.Sequential(nn.Flatten(), nn.Dropout(0.25), nn.Linear(32 * 2 * 2, 10))

        def forward(self, x):
            return self.head(self.features(x))


    def images(X):
        """Pixel values 0-16 scaled to 0-1, shaped (n, channels, height, width)."""
        return torch.tensor(X / 16.0, dtype=torch.float32).reshape(-1, 1, 8, 8)


    @torch.no_grad()
    def probabilities(model, X):
        model.eval()
        return torch.softmax(model(X), dim=1)


    def accuracy(model, X, y):
        return (probabilities(model, X).argmax(1) == y).float().mean().item()


    def train(model, X, y, X_val, y_val, epochs=40, lr=0.01, batch=64):
        """Adam on mini-batches; keep the weights from the epoch with the best validation accuracy."""
        opt = torch.optim.Adam(model.parameters(), lr=lr)
        loss_fn = nn.CrossEntropyLoss()
        order_gen = torch.Generator().manual_seed(0)
        best, best_state = -1.0, None
        for _ in range(epochs):
            model.train()
            order = torch.randperm(len(X), generator=order_gen)
            for i in range(0, len(X), batch):
                idx = order[i:i + batch]
                opt.zero_grad()
                loss_fn(model(X[idx]), y[idx]).backward()
                opt.step()
            acc = accuracy(model, X_val, y_val)
            if acc > best:
                best, best_state = acc, {k: v.clone() for k, v in model.state_dict().items()}
        model.load_state_dict(best_state)
        return best


    def choose_threshold(conf, correct, target=0.995):
        """The lowest confidence threshold whose accepted images reach the target accuracy."""
        for t in np.arange(0.50, 1.00, 0.01):
            keep = conf >= t
            if keep.any() and correct[keep].float().mean().item() >= target:
                return round(float(t), 2)
        return 1.0


    if __name__ == "__main__":
        X, y = load_digits(return_X_y=True)
        X_rest, X_te, y_rest, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=0)
        X_tr, X_va, y_tr, y_va = train_test_split(X_rest, y_rest, test_size=0.25, stratify=y_rest, random_state=0)
        print(f"images: train {len(X_tr)}, validation {len(X_va)}, test {len(X_te)}")

        base = LogisticRegression(max_iter=2000).fit(X_tr / 16, y_tr)
        print(f"baseline logistic regression: test accuracy {base.score(X_te / 16, y_te):.3f}")

        t_tr, t_va, t_te = torch.tensor(y_tr), torch.tensor(y_va), torch.tensor(y_te)
        model = SmallCNN()
        best = train(model, images(X_tr), t_tr, images(X_va), t_va)
        print(f"small CNN: best validation accuracy {best:.3f}, test accuracy {accuracy(model, images(X_te), t_te):.3f}")

        conf_va, pred_va = probabilities(model, images(X_va)).max(1)
        threshold = choose_threshold(conf_va, pred_va == t_va)
        conf_te, pred_te = probabilities(model, images(X_te)).max(1)
        keep = conf_te >= threshold
        acc_kept = (pred_te[keep] == t_te[keep]).float().mean().item()
        print(f"reject option at confidence {threshold:.2f}: {keep.float().mean().item():.1%} of test images accepted, "
              f"accuracy on them {acc_kept:.3f}, {int((~keep).sum())} sent to a person")
        wrong = Counter((int(a), int(b)) for a, b in zip(t_te, pred_te) if a != b)
        print("most common test mistakes (true, predicted):", wrong.most_common(3))
'''

P15 = project(
    id='form-digit-recognition', title='Reading Handwritten Digits on Paper Forms', track='machine-learning',
    level='Advanced',
    summary=T('''Train a small convolutional network in PyTorch to read handwritten digits, compare it with a
        logistic-regression baseline, and add a reject option that sends uncertain images to a person.'''),
    estimate_hours=(10, 16),
    skills=['Convolutional networks in PyTorch', 'Train, validation and test discipline', 'Early stopping by validation',
            'Confidence thresholds and reject options', 'Error analysis'],
    technologies=['Python', 'PyTorch', 'scikit-learn'],
    courses=['deep-learning', 'classification'],
    prerequisites=['Deep Learning: training loops and convolutional networks', 'Classification: thresholds and evaluation'],
    problem=[
        T('''A cooperative in Rosso still records deliveries on paper forms, and a clerk types the quantities into a
        spreadsheet every evening. The cooperative scans the forms and wants the handwritten digits read
        automatically, but a wrong quantity costs more than a slow one: every digit the system is unsure about must go
        to the clerk instead of being guessed.'''),
        T('''Your job is to build that reader on a public dataset of handwritten digits, compare a deep model with a
        simple baseline, and choose the confidence threshold that keeps the accepted digits almost always right while
        sending as few as possible to the clerk. The setting is illustrative; the images are real handwriting from the
        UCI digits dataset bundled with scikit-learn.'''),
    ],
    objectives=[
        'Split the images into stratified training, validation and test sets and keep the test set for the end',
        'Train a convolutional network with a seeded, reproducible loop and early stopping',
        'Compare it honestly with a logistic-regression baseline',
        'Choose a reject threshold on validation data to reach a target accuracy',
        'Analyse which digits the model confuses',
    ],
    dataset={
        'name': 'Optical Recognition of Handwritten Digits (load_digits in scikit-learn)',
        'synthetic': False,
        'origin': T('''Bundled with scikit-learn as load_digits: a copy of the test set of the UCI Optical Recognition
            of Handwritten Digits dataset, licensed CC BY 4.0. No download is needed.'''),
        'description': T('''1,797 images of handwritten digits, each an 8 x 8 grid of integers from 0 to 16, with the
            digit 0 to 9 as the label. The classes are close to balanced.'''),
        'columns': [
            ['data', '64 integers, 0-16', 'Pixel intensities of an 8 x 8 image, row by row'],
            ['target', 'integer 0-9', 'The digit written'],
        ],
    },
    setup=setup('''
        torch==2.16.0
        scikit-learn==1.10.0
        numpy==2.6.0
    ''', extra=['PyTorch runs on the CPU for this project; no graphics card is needed. If pip cannot find this torch version '
                'for your system, install the CPU build from the instructions on pytorch.org.']),
    milestones=[
        dict(id='m1', title='Look and split', goal='Know the data and lock the test set away.',
             steps=['Plot a few images of each digit and count the classes.',
                    'Split 20% for test, then 25% of the rest for validation, both stratified, with random_state=0.'],
             done_when='You have three sets of 1,077, 360 and 360 images, and the test set is untouched.'),
        dict(id='m2', title='Baseline', goal='The number the network must beat.',
             steps=['Scale the pixels to 0-1 and fit LogisticRegression(max_iter=2000) on the training images.',
                    'Record its test accuracy for the report, without tuning anything on it.'],
             done_when='The baseline accuracy is in your README.'),
        dict(id='m3', title='A small CNN', goal='Learn local patterns of strokes.',
             steps=['Build two Conv2d, ReLU and MaxPool2d stages, then a dropout and a linear layer to 10 classes.',
                    'Train with Adam and cross-entropy on mini-batches, seeding torch and the shuffling generator.',
                    'Keep the weights from the epoch with the best validation accuracy.'],
             done_when='Two runs give exactly the same numbers, and the CNN beats the baseline on validation.'),
        dict(id='m4', title='Reject option', goal='Send uncertain digits to the clerk.',
             steps=['Take the highest softmax probability as the confidence.',
                    'On validation, find the lowest threshold whose accepted images are at least 99.5% correct.',
                    'Apply it once to the test set: report the share accepted and the accuracy on them.'],
             done_when='You can state how many test images go to the clerk and how accurate the rest are.'),
        dict(id='m5', title='Errors and report', goal='Know what still goes wrong.',
             steps=['List the most frequent (true, predicted) mistakes on test and look at those images.',
                    'Write the report: baseline, CNN, threshold, coverage, mistakes, and the limits of 8 x 8 images.'],
             done_when="The report explains the trade-off between accuracy and the clerk's workload."),
    ],
    starter=[F('digits_cnn.py', '''
        """Digits on paper forms. Fill in the TODOs."""
        import torch
        from sklearn.datasets import load_digits
        from sklearn.model_selection import train_test_split
        from torch import nn

        torch.manual_seed(0)


        class SmallCNN(nn.Module):
            """TODO: Conv2d(1, 16, 3, padding=1), ReLU, MaxPool2d(2), Conv2d(16, 32, 3, padding=1), ReLU,
            MaxPool2d(2), then Flatten, Dropout(0.25) and Linear(32 * 2 * 2, 10)."""


        def images(X):
            """TODO: scale the 0-16 pixels to 0-1 and reshape to (n, 1, 8, 8) as float32."""


        def train(model, X, y, X_val, y_val, epochs=40):
            """TODO: Adam, cross-entropy, mini-batches of 64; keep the best weights by validation accuracy."""


        if __name__ == "__main__":
            X, y = load_digits(return_X_y=True)
            print(X.shape, y[:10])
    ''')],
    deliverables=['digits_cnn.py reproducing every number in the report',
                  'A README with the baseline, the CNN, the chosen threshold, the coverage and the error analysis',
                  'A recommendation for the cooperative: what share of digits the clerk would still read, and why'],
    validation=[
        'The test set is used once, after the model and the threshold have been chosen on validation data.',
        'Running the script twice gives identical numbers.',
        "The CNN's test accuracy is higher than the logistic-regression baseline's.",
        'At the chosen threshold, accepted test images are at least 99% correct, and the number sent to a person is reported.',
    ],
    rubric=[
        dict(criterion='Evaluation discipline', weight=25, strong='Stratified three-way split; test used once; baseline included.',
             developing='Threshold or epochs chosen on the test set, or no baseline.'),
        dict(criterion='Model and training', weight=25, strong='Correct shapes, seeded reproducible loop, early stopping by validation.',
             developing='Results change between runs, or the last epoch is kept regardless of validation.'),
        dict(criterion='Reject option', weight=20, strong='Threshold chosen on validation for a stated target, coverage reported on test.',
             developing='A threshold picked by eye, or coverage not reported.'),
        dict(criterion='Error analysis', weight=15, strong='Frequent confusions shown with the images and a plausible explanation.',
             developing='Only an overall accuracy.'),
        dict(criterion='Communication', weight=15, strong='A recommendation a non-specialist can act on.',
             developing='Metrics without a decision.'),
    ],
    mistakes=[
        'Forgetting model.eval() when evaluating, so dropout keeps switching neurons off and the scores vary.',
        'Feeding the 64 pixels as a flat vector to Conv2d instead of reshaping them to (n, 1, 8, 8).',
        'Choosing the epoch or the threshold on the test set, which makes the reported accuracy optimistic.',
        'Seeding torch but not the shuffling, so two runs train on different batch orders.',
        'Treating the softmax probability as a calibrated chance without checking it on validation data.',
    ],
    hints=[
        T('''Two max-pooling layers halve 8 x 8 to 4 x 4 and then to 2 x 2, so with 32 channels the flattened size
            entering the linear layer is 32 x 2 x 2 = 128.'''),
        T('''Pass a seeded torch.Generator to torch.randperm for the shuffling, and copy the state_dict whenever the
            validation accuracy improves; load it back after the last epoch.'''),
        T('''For the reject option, try thresholds from 0.50 to 0.99 on the validation set and keep the lowest one whose
            accepted images reach the target accuracy; a lower threshold sends fewer images to the clerk.'''),
    ],
    solution={
        'overview': T('''The reference solution makes a stratified three-way split, fits the logistic-regression
            baseline, trains the small CNN with early stopping on validation, chooses the reject threshold on
            validation, and evaluates everything once on the test set.'''),
        'files': [F('digits_cnn.py', DIGITS)],
        'explanation': [
            T('''Logistic regression on raw pixels already reaches 0.964 on test, a strong baseline for such small
                images. The CNN reaches 0.981, about half the errors, because its filters respond to local strokes
                wherever they appear.'''),
            T('''At a confidence threshold of 0.89, chosen on validation for 99.5% accuracy, 95.8% of the test images
                are accepted and 0.997 of those are right; 15 of 360 go to the clerk. Raising the target would send
                more to the clerk; lowering it would let more mistakes through. That trade-off is the cooperative's
                decision, not the model's.'''),
            T('''The remaining mistakes are pairs that look alike at 8 x 8: an 8 read as a 1, a 4 read as a 9. Real
                scanned forms are larger, noisier and written by different people, so this model would need
                retraining on the cooperative's own labelled forms before use; this project shows the method, not a
                finished product.'''),
        ],
    },
    reflection=[
        'How would you collect and label the cooperative\'s own forms, and how many would you need?',
        'What should happen when the clerk corrects a digit: should it become training data, and with what checks?',
        'How would you monitor the reader after deployment, when nobody checks the digits it accepts?',
    ],
    portfolio=['Show a grid of the images the model sends to the clerk; it explains the reject option at a glance.',
               'Report the baseline next to the CNN; a deep model that beats a strong baseline is more convincing.'],
    references=[('sklearn-toy', 'Optical recognition of handwritten digits dataset'), ('torch-conv2d', 'Conv2d'),
                ('torch-optimization', 'Training loop and optimiser'), ('torch-reproducibility', 'Seeds and determinism'),
                ('sklearn-calibration', 'Are predicted probabilities reliable?')],
    _tests=[{**test('''
        import runpy
        runpy.run_path("digits_cnn.py", run_name="__main__")
    ''', '''
        images: train 1077, validation 360, test 360
        baseline logistic regression: test accuracy 0.964
        small CNN: best validation accuracy 0.986, test accuracy 0.981
        reject option at confidence 0.89: 95.8% of test images accepted, accuracy on them 0.997, 15 sent to a person
        most common test mistakes (true, predicted): [((8, 1), 2), ((4, 9), 2), ((1, 8), 1)]
    ''', files={'digits_cnn.py': DIGITS}), 'env': 'dl'}],
)

PROJECTS = [P13, P14, P15]
