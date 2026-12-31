from projects_dsl import T, C, F, test, setup, project

# ---------------------------------------------------------------- 6. House Price Prediction (public data)

HOUSE = '''
    """House price prediction on the California housing data (public, loaded through scikit-learn)."""
    import numpy as np
    import pandas as pd
    from sklearn.datasets import fetch_california_housing
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error
    from sklearn.model_selection import cross_val_score, train_test_split
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    TARGET = "MedHouseVal"            # median house value of a block group, in units of $100,000


    def load():
        return fetch_california_housing(as_frame=True).frame


    def split(df):
        X, y = df.drop(columns=TARGET), df[TARGET]
        return train_test_split(X, y, test_size=0.2, random_state=42)


    def evaluate(models, X_tr, X_te, y_tr, y_te):
        scores = {}
        for name, model in models.items():
            model.fit(X_tr, y_tr)
            scores[name] = mean_absolute_error(y_te, model.predict(X_te))
        return scores


    if __name__ == "__main__":
        df = load()
        print("rows:", len(df), "| targets at the 5.0 cap:", int((df[TARGET] >= 5.0).sum()))
        X_tr, X_te, y_tr, y_te = split(df)
        baseline = mean_absolute_error(y_te, np.full(len(y_te), y_tr.mean()))
        models = {"linear": make_pipeline(StandardScaler(), LinearRegression()),
                  "gradient boosting": HistGradientBoostingRegressor(random_state=0)}
        scores = evaluate(models, X_tr, X_te, y_tr, y_te)
        print(f"test MAE: baseline {baseline:.3f}, " + ", ".join(f"{k} {v:.3f}" for k, v in scores.items()))
        cv = -cross_val_score(HistGradientBoostingRegressor(random_state=0), X_tr, y_tr, cv=5,
                              scoring="neg_mean_absolute_error")
        print(f"gradient boosting 5-fold CV MAE: {cv.mean():.3f} (std {cv.std():.3f})")
        errors = pd.Series(np.abs(models["gradient boosting"].predict(X_te) - y_te.to_numpy()), index=X_te.index)
        band = pd.qcut(X_te["MedInc"], 4, labels=["lowest", "low", "high", "highest"])
        print("MAE by income quartile:", errors.groupby(band, observed=True).mean().round(3).to_dict())
'''

P6 = project(
    id='house-price-prediction', title='House Price Prediction', track='machine-learning', level='Intermediate',
    summary=T('''Predict median house values on the public California housing dataset: baselines, a linear model,
        gradient boosting, cross-validation and an honest look at where the model is weakest.'''),
    estimate_hours=(10, 14),
    skills=['Regression baselines', 'Train-test splitting', 'Cross-validation', 'Gradient boosting', 'Error analysis by segment'],
    technologies=['Python', 'scikit-learn', 'pandas', 'Matplotlib'],
    courses=['training-first-model', 'core-ml-algorithms', 'statistics-for-ml', 'regression'],
    prerequisites=['Training Your First Model', 'Core ML Algorithms: linear models and trees', 'Statistics for ML: error measures'],
    problem=[
        T('''A housing research group wants a first, transparent model that estimates the median house value of a
        neighbourhood from census information: income, house age, rooms, population and location. They do not need
        the most accurate model possible; they need one whose accuracy is measured honestly, compared with simple
        alternatives, and whose weak spots are known.'''),
        T('''You will use the California housing dataset, a public dataset that scikit-learn downloads for you. It
        comes from the 1990 United States census, so it describes neighbourhoods, not individual houses, and its
        prices are decades old. That is fine for learning the method, and saying so is part of the project.'''),
    ],
    objectives=[
        'Explore a regression dataset and identify a capped target and skewed features',
        'Compare models against a mean baseline with a fixed, documented split',
        'Estimate performance and its variation with k-fold cross-validation',
        'Analyse errors by segment, such as income band, instead of reporting one number',
        'Explain the dataset\'s limits: age, aggregation, capping and spatial correlation',
    ],
    dataset={
        'name': 'California housing (scikit-learn fetch_california_housing)',
        'synthetic': False,
        'origin': T('''Public dataset derived from the 1990 United States census, distributed through StatLib and
            downloaded by scikit-learn on first use (about 20,640 rows). See the scikit-learn dataset
            documentation in the references.'''),
        'description': T('''One row per census block group. The target MedHouseVal is the median house value in
            units of $100,000 and is capped at about 5.0, so the most expensive areas all share the same value.'''),
        'columns': [
            ['MedInc', 'number', 'Median income in the block group, in tens of thousands of dollars'],
            ['HouseAge', 'number', 'Median house age'],
            ['AveRooms, AveBedrms', 'number', 'Average rooms and bedrooms per household'],
            ['Population, AveOccup', 'number', 'Population and average household size'],
            ['Latitude, Longitude', 'number', 'Location of the block group'],
            ['MedHouseVal', 'number', 'Target: median house value, $100,000s, capped near 5.0'],
        ],
    },
    setup=setup('''
        scikit-learn==1.9.1
        pandas==3.0.2
        matplotlib==3.10.8
    ''', extra=['Run python -c "from sklearn.datasets import fetch_california_housing as f; f()" once to download and cache the data.']),
    milestones=[
        dict(id='m1', title='Explore', goal='Know the data and its quirks.',
             steps=['Load the frame and describe every column.', 'Plot the target distribution and find the cap.',
                    'Plot house value against median income and against location.'],
             done_when='You can name three properties of the data that will affect modelling.'),
        dict(id='m2', title='Split and baseline', goal='A fair yardstick before any model.',
             steps=['Split 80/20 with a fixed random_state and keep the test set untouched.', 'Compute the MAE of predicting the training mean.'],
             done_when='The baseline MAE is recorded in your README.'),
        dict(id='m3', title='Two models', goal='A simple and a flexible model, compared fairly.',
             steps=['Fit a scaled linear regression pipeline.', 'Fit a HistGradientBoostingRegressor.', 'Compare test MAE with the baseline.'],
             done_when='You have a table of three MAE values on the same test set.'),
        dict(id='m4', title='Cross-validation', goal='Know how stable the result is.',
             steps=['Run 5-fold cross-validation on the training set.', 'Report the mean and standard deviation of MAE.'],
             done_when='You can say whether the gap between models is larger than the variation between folds.'),
        dict(id='m5', title='Errors and limits', goal='Where is the model weakest, and why.',
             steps=['Compute MAE by income quartile.', 'Look at errors for capped targets.',
                    'Write a limitations section: 1990 data, block groups, the cap, neighbouring areas in both train and test.'],
             done_when='Your README states where the model should not be trusted.'),
    ],
    starter=[F('house.py', '''
        """House price prediction. Fill in the TODOs."""
        import numpy as np
        from sklearn.datasets import fetch_california_housing
        from sklearn.metrics import mean_absolute_error
        from sklearn.model_selection import train_test_split

        TARGET = "MedHouseVal"


        def load():
            return fetch_california_housing(as_frame=True).frame


        def split(df):
            """TODO: 80/20 split with random_state=42; return X_tr, X_te, y_tr, y_te."""


        if __name__ == "__main__":
            df = load()
            print(df.describe().T)
            # TODO: baseline, two models, cross-validation, errors by income band
    ''')],
    deliverables=['house.py producing every number in the README', 'Three charts: target distribution, value against income, errors by income band',
                  'A README with the results table, cross-validation and a limitations section'],
    validation=[
        'Gradient boosting beats the linear model, and both beat the mean baseline, on the same test set.',
        'Your cross-validation MAE is close to your test MAE; if not, you can explain why.',
        'Errors are reported for at least one segmentation, such as income quartiles.',
        'Running house.py twice prints identical numbers.',
    ],
    rubric=[
        dict(criterion='Sound evaluation', weight=30, strong='Fixed split, baseline, untouched test set, cross-validation with spread.', developing='No baseline, or test set used for tuning.'),
        dict(criterion='Modelling', weight=20, strong='Pipelines with preprocessing inside; two model families compared.', developing='Scaling fitted on all data, or one model only.'),
        dict(criterion='Error analysis', weight=20, strong='Errors by segment explained with plausible reasons.', developing='Only a single overall score.'),
        dict(criterion='Honesty about limits', weight=15, strong='Cap, data age, aggregation and spatial leakage discussed.', developing='Model presented as a current house price estimator.'),
        dict(criterion='Reproducibility', weight=15, strong='One command reproduces every number; seeds fixed.', developing='Results depend on manual steps.'),
    ],
    mistakes=[
        'Fitting the scaler on the whole dataset before splitting, which leaks test information.',
        'Tuning on the test set and then reporting it as unbiased.',
        'Ignoring the 5.0 cap, so the model looks worst exactly where the target is not real.',
        'Presenting 1990 neighbourhood medians as predictions of today\'s house prices.',
        'Reporting a single MAE without a baseline or any sense of variation.',
    ],
    hints=[
        T('''Put StandardScaler and LinearRegression in one make_pipeline, so the scaler only ever sees training
            folds. Tree-based models like HistGradientBoostingRegressor do not need scaling.'''),
        T('''cross_val_score returns negative MAE with scoring="neg_mean_absolute_error"; flip the sign before
            reporting, and report the standard deviation too.'''),
        T('''pd.qcut(X_te["MedInc"], 4) splits the test rows into income quartiles; group the absolute errors by it.
            For a harder question, look up GroupKFold and think about what nearby block groups in both train and
            test do to your score.'''),
    ],
    solution={
        'overview': T('''The reference solution compares a mean baseline, a scaled linear regression and gradient
            boosting on one fixed split, checks stability with 5-fold cross-validation, and breaks the errors down
            by income quartile.'''),
        'files': [F('house.py', HOUSE)],
        'explanation': [
            T('''Gradient boosting cuts the linear model's error by about 40 percent, because house values depend on
                location and income in non-linear ways that trees capture directly. Its cross-validation MAE is close
                to the test MAE with a small spread across folds, so the comparison is stable.'''),
            T('''Errors grow with income. The highest quartile contains most capped targets and the widest real price
                range, so the model has the least reliable information exactly where values are largest.'''),
            T('''A random split puts neighbouring block groups in both train and test. Neighbours have similar prices,
                so the score is somewhat optimistic for genuinely new areas. Grouping by region would be a stricter
                test; the README should say which question the chosen split answers.'''),
        ],
    },
    reflection=[
        'Which result surprised you most, and what did it teach you about the data?',
        'How would you split the data if the model were meant for a region it has never seen?',
        'What would you need to turn this into a tool for today\'s prices, and what risks would it carry?',
    ],
    portfolio=['Lead with the results table including the baseline, then the error-by-income chart.',
               'Keep the limitations section prominent; it shows judgement, not weakness.'],
    references=[('sklearn-california', 'California Housing dataset description'), ('sklearn-hgb', 'HistGradientBoostingRegressor'),
                ('sklearn-cv', 'cross_val_score and k-fold'), ('sklearn-pitfalls', 'Data leakage during preprocessing'),
                ('sklearn-metrics', 'Regression metrics: mean absolute error')],
    _tests=[test('''
        import runpy
        runpy.run_path("house.py", run_name="__main__")
    ''', '''
        rows: 20640 | targets at the 5.0 cap: 992
        test MAE: baseline 0.906, linear 0.533, gradient boosting 0.310
        gradient boosting 5-fold CV MAE: 0.315 (std 0.004)
        MAE by income quartile: {'lowest': 0.249, 'low': 0.295, 'high': 0.326, 'highest': 0.368}
    ''', files={'house.py': HOUSE})],
)

# ---------------------------------------------------------------- 7. Customer Churn Prediction (synthetic)

GEN_CHURN = '''
    """Generate customers.csv: SYNTHETIC subscription customers with a churn label.

    retention_offer_sent is a deliberate trap: offers are sent after a customer asks to cancel,
    so the column is only known once the outcome is (almost) known. Using it is leakage.
    """
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(3)
    n = 6000
    region = rng.choice(["north", "south", "east", "west"], n, p=[0.4, 0.25, 0.2, 0.15])
    plan = rng.choice(["basic", "standard", "premium"], n, p=[0.5, 0.35, 0.15])
    tenure = rng.integers(1, 72, n)
    spend = np.round(np.select([plan == "basic", plan == "standard"], [15.0, 30.0], 55.0) + rng.normal(0, 4, n), 2)
    calls = rng.poisson(1.2, n)
    late = rng.poisson(0.4, n)
    logit = -1.0 - 0.05 * tenure + 0.45 * calls + 0.7 * late + 0.3 * (plan == "basic") + 0.5 * (region == "south")
    churned = rng.random(n) < 1 / (1 + np.exp(-logit))
    offer = np.where(churned, rng.random(n) < 0.8, rng.random(n) < 0.03)
    pd.DataFrame({
        "customer_id": [f"C{i:05d}" for i in range(n)], "region": region, "plan": plan,
        "tenure_months": tenure, "monthly_spend": spend, "support_calls_90d": calls,
        "late_payments_12m": late, "retention_offer_sent": offer.astype(int), "churned": churned.astype(int),
    }).to_csv("customers.csv", index=False)
    print("wrote customers.csv:", n, "customers,", f"{churned.mean():.1%}", "churned")
'''

CHURN = '''
    """Churn model: leakage check, two models, a cost-based threshold and recall per region."""
    import numpy as np
    import pandas as pd
    from sklearn.compose import ColumnTransformer
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import recall_score, roc_auc_score
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler

    NUMERIC = ["tenure_months", "monthly_spend", "support_calls_90d", "late_payments_12m"]
    CATEGORICAL = ["region", "plan"]
    COST_MISSED, COST_OFFER = 500, 50          # MRU: a lost customer versus a retention offer


    def model(estimator, numeric):
        prep = ColumnTransformer([("num", StandardScaler(), numeric),
                                  ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)])
        return Pipeline([("prep", prep), ("clf", estimator)])


    def cost(y, flagged):
        missed = ((y == 1) & ~flagged).sum()
        return int(missed * COST_MISSED + flagged.sum() * COST_OFFER)


    def best_threshold(y, scores):
        grid = np.round(np.arange(0.05, 0.96, 0.05), 2)
        costs = [cost(y, scores >= t) for t in grid]
        return float(grid[int(np.argmin(costs))])


    if __name__ == "__main__":
        df = pd.read_csv("customers.csv")
        train, rest = train_test_split(df, test_size=0.4, random_state=0, stratify=df["churned"])
        valid, test = train_test_split(rest, test_size=0.5, random_state=0, stratify=rest["churned"])
        cols = NUMERIC + CATEGORICAL

        leaky = model(LogisticRegression(max_iter=1000), NUMERIC + ["retention_offer_sent"])
        leaky.fit(train[cols + ["retention_offer_sent"]], train["churned"])
        auc_leaky = roc_auc_score(valid["churned"], leaky.predict_proba(valid[cols + ["retention_offer_sent"]])[:, 1])
        print(f"validation AUC with the leaking column: {auc_leaky:.3f}  <- too good to be true")

        candidates = {"logistic": model(LogisticRegression(max_iter=1000), NUMERIC),
                      "gradient boosting": model(HistGradientBoostingClassifier(random_state=0), NUMERIC)}
        aucs = {}
        for name, m in candidates.items():
            m.fit(train[cols], train["churned"])
            aucs[name] = roc_auc_score(valid["churned"], m.predict_proba(valid[cols])[:, 1])
        print("validation AUC without it:", {k: round(v, 3) for k, v in aucs.items()})

        chosen = candidates[max(aucs, key=aucs.get)]
        threshold = best_threshold(valid["churned"].to_numpy(), chosen.predict_proba(valid[cols])[:, 1])
        scores = chosen.predict_proba(test[cols])[:, 1]
        flagged = scores >= threshold
        y = test["churned"].to_numpy()
        print("threshold chosen on validation by cost:", threshold)
        print(f"test: AUC {roc_auc_score(y, scores):.3f}, recall {recall_score(y, flagged):.2f}, "
              f"flagged {flagged.mean():.0%}, cost {cost(y, flagged):,} vs {cost(y, np.zeros_like(flagged)):,} doing nothing")
        by_region = {r: round(recall_score(y[test["region"] == r], flagged[(test["region"] == r).to_numpy()]), 2)
                     for r in sorted(test["region"].unique())}
        print("recall by region:", by_region)
'''

P7 = project(
    id='customer-churn', title='Customer Churn Prediction', track='machine-learning', level='Intermediate',
    summary=T('''Predict which subscribers will leave, catch a leaking column before it fools you, choose a
        decision threshold from real costs, and check that the model works across regions.'''),
    estimate_hours=(10, 15),
    skills=['Detecting leakage', 'Classification pipelines', 'ROC AUC and recall', 'Cost-based thresholds', 'Per-group evaluation'],
    technologies=['Python', 'scikit-learn', 'pandas'],
    courses=['models-in-production', 'core-ml-algorithms', 'training-first-model', 'classification'],
    prerequisites=['Models in Production: leakage and thresholds', 'Core ML Algorithms: logistic regression and trees'],
    problem=[
        T('''A subscription service loses customers every month and wants to send retention offers to the people most
        likely to leave. An offer costs 50 MRU; a lost customer costs about 500 MRU of future revenue. The marketing
        team has a customer table with a column that looks extremely predictive, and they are excited about it.'''),
        T('''Your job is to build a churn model that would actually work when used: no leaking columns, a threshold
        chosen from the costs rather than the default 0.5, and evidence that it serves every region acceptably. The
        dataset is synthetic, so you can know the truth about the leaking column.'''),
    ],
    objectives=[
        'Recognise a leaking feature from its timing and from results that are too good',
        'Build preprocessing and model as one pipeline with stratified train, validation and test sets',
        'Compare models with ROC AUC on validation data',
        'Choose a decision threshold that minimises expected cost',
        'Report recall per region and discuss any gap',
    ],
    dataset={
        'name': 'Synthetic subscription customers (customers.csv)',
        'synthetic': True,
        'origin': 'Generated by make_data.py with a fixed seed; churn follows a known formula plus randomness.',
        'description': T('''6,000 customers with region, plan, tenure, spend, support calls, late payments and a churn
            label. retention_offer_sent is recorded after customers ask to cancel, which makes it leak the label.'''),
        'columns': [
            ['region, plan', 'text', 'Customer region and subscription plan'],
            ['tenure_months', 'integer', 'Months as a customer'],
            ['monthly_spend', 'number', 'Average monthly bill, MRU'],
            ['support_calls_90d, late_payments_12m', 'integer', 'Recent support calls and late payments'],
            ['retention_offer_sent', '0 or 1', 'Trap: decided after the customer asked to cancel'],
            ['churned', '0 or 1', 'Target: left within the following month'],
        ],
        'generator': F('make_data.py', GEN_CHURN),
    },
    setup=setup('''
        scikit-learn==1.9.1
        pandas==3.0.2
    ''', extra=['Save make_data.py and run it: python make_data.py']),
    milestones=[
        dict(id='m1', title='Explore and question every column', goal='Know when each value becomes known.',
             steps=['Compute the churn rate overall and by region and plan.', 'For each column, write down when it is known relative to the churn decision.',
                    'Compare the churn rate for customers with and without a retention offer.'],
             done_when='You can explain which column must not be used, and why.'),
        dict(id='m2', title='Prove the leak', goal='See leakage in the numbers.',
             steps=['Train a model with the suspicious column and note the validation AUC.', 'Train without it and compare.'],
             done_when='Your README shows both AUCs and explains the difference.'),
        dict(id='m3', title='Two honest models', goal='Pick a model on validation data.',
             steps=['Build one pipeline per model with scaling and one-hot encoding inside.', 'Compare logistic regression and gradient boosting by validation AUC.'],
             done_when='You have chosen a model and kept the test set untouched.'),
        dict(id='m4', title='Threshold from costs', goal='Decide who gets an offer.',
             steps=['Write cost(y, flagged) with 500 per missed churner and 50 per offer.', 'Pick the threshold with the lowest validation cost.',
                    'Report cost on test, compared with sending no offers.'],
             done_when='You can state the saving the model would bring on the test customers.'),
        dict(id='m5', title='Fairness check and report', goal='Does it work for everyone?',
             steps=['Compute recall per region on test.', 'Discuss gaps and what could cause them.', 'Write the report with the costs, the threshold and the limits.'],
             done_when='The report includes per-region recall and a recommendation.'),
    ],
    starter=[F('churn.py', '''
        """Churn model. Fill in the TODOs."""
        import numpy as np
        import pandas as pd
        from sklearn.model_selection import train_test_split

        COST_MISSED, COST_OFFER = 500, 50


        def cost(y, flagged):
            """TODO: 500 per churner not flagged + 50 per customer flagged."""


        def best_threshold(y, scores):
            """TODO: the threshold in 0.05, 0.10, ..., 0.95 with the lowest cost."""


        if __name__ == "__main__":
            df = pd.read_csv("customers.csv")
            print(df.groupby("retention_offer_sent")["churned"].mean())
    ''')],
    deliverables=['churn.py reproducing every result', 'A README with the leakage evidence, model comparison, threshold, costs and per-region recall',
                  'A short recommendation for the marketing team in plain words'],
    validation=[
        'With retention_offer_sent, validation AUC is far higher than without it; your final model does not use it.',
        'The threshold is chosen on validation data and evaluated once on test data.',
        'The model\'s test cost is lower than the cost of sending no offers.',
        'Recall is reported for all four regions.',
    ],
    rubric=[
        dict(criterion='Leakage handling', weight=25, strong='Leak identified by timing, demonstrated with numbers and excluded.', developing='Leaking column used, or removed without explanation.'),
        dict(criterion='Evaluation design', weight=20, strong='Stratified train, validation and test; test used once.', developing='Threshold or model chosen on test data.'),
        dict(criterion='Cost-based decision', weight=20, strong='Threshold from costs, savings reported against doing nothing.', developing='Default 0.5 threshold with no business reasoning.'),
        dict(criterion='Per-group results', weight=20, strong='Recall per region with a thoughtful discussion of gaps.', developing='Only overall metrics.'),
        dict(criterion='Communication', weight=15, strong='Recommendation a non-specialist can act on.', developing='Metrics without interpretation.'),
    ],
    mistakes=[
        'Keeping a column because it improves the score, without asking when its value becomes known.',
        'Reporting accuracy on an imbalanced target, where predicting "stays" for everyone looks good.',
        'Choosing the threshold on the test set, then reporting the test cost as if it were unbiased.',
        'Forgetting stratify, so validation and test have different churn rates.',
        'Reporting one overall recall that hides a region where most churners are missed.',
    ],
    hints=[
        T('''Ask of every column: would I know this value at the moment I need to decide whether to send an offer?
            A column filled in after the customer asks to cancel fails that test.'''),
        T('''roc_auc_score needs probabilities, predict_proba(X)[:, 1]. A validation AUC near 0.95 on a problem like
            churn is a warning sign, not a success.'''),
        T('''Cost of a threshold = 500 x (churners not flagged) + 50 x (customers flagged). Try every threshold on a
            grid and keep the cheapest; with these costs the best threshold is well below 0.5.'''),
    ],
    solution={
        'overview': T('''The reference solution demonstrates the leak, compares two leak-free pipelines on validation
            data, chooses a threshold by cost on validation, and reports test AUC, recall, cost and per-region recall.'''),
        'files': [F('churn.py', CHURN)],
        'explanation': [
            T('''The leaking model scores an AUC that no honest churn model reaches, because the offer flag is set
                after customers have effectively announced their decision. At prediction time it would not exist.'''),
            T('''Because a missed churner costs ten times an offer, the cheapest threshold is low: it is worth sending
                offers to many customers to catch most churners. The default 0.5 would leave money on the table.'''),
            T('''Recall is similar across regions here, between 0.90 and 0.95, which is the reassuring answer, but it
                had to be checked to be known. The south has a higher churn rate in this data, so more of its customers
                receive offers. Test groups of a few hundred customers make per-region numbers noisy; report the group
                sizes alongside the rates, and decide per-region thresholds as a documented business and fairness
                choice, not a technical default.'''),
        ],
    },
    reflection=[
        'How would you have caught the leak if the dataset had not been synthetic?',
        'Which costs did the model ignore, for example customers annoyed by too many offers?',
        'Would you use different thresholds per region? What would you need to know first?',
    ],
    portfolio=['Show the leakage comparison prominently; catching a leak is a strong signal of experience.',
               'Include the cost table: threshold, offers sent, churners caught, total cost.'],
    references=[('sklearn-pitfalls', 'Data leakage'), ('sklearn-metrics', 'ROC AUC and recall'),
                ('sklearn-compose', 'ColumnTransformer in a Pipeline'), ('fairlearn-assess', 'Disaggregated metrics')],
    _tests=[test('''
        import runpy
        runpy.run_path("make_data.py", run_name="__main__")
        runpy.run_path("churn.py", run_name="__main__")
    ''', '''
        wrote customers.csv: 6000 customers, 22.1% churned
        validation AUC with the leaking column: 0.948  <- too good to be true
        validation AUC without it: {'logistic': 0.803, 'gradient boosting': 0.783}
        threshold chosen on validation by cost: 0.1
        test: AUC 0.800, recall 0.93, flagged 67%, cost 49,450 vs 132,000 doing nothing
        recall by region: {'east': 0.95, 'north': 0.92, 'south': 0.95, 'west': 0.9}
    ''', files={'make_data.py': GEN_CHURN, 'churn.py': CHURN})],
)

# ---------------------------------------------------------------- 8. Solar Energy Prediction (synthetic)

GEN_SOLAR = '''
    """Generate solar.csv: SYNTHETIC hourly output of a 100 kW solar installation for one year.

    Output follows the sun's daily and seasonal path, reduced by clouds and by multi-day dust episodes.
    A noisy cloud forecast is included, because at prediction time you only have a forecast.
    """
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(8)
    hours = pd.date_range("2025-01-01", "2025-12-31 23:00", freq="h")
    n = len(hours)
    hour = hours.hour.to_numpy()
    doy = hours.dayofyear.to_numpy()
    day_length = 12 + 1.2 * np.sin(2 * np.pi * (doy - 80) / 365)          # hours of daylight
    sunrise = 12 - day_length / 2
    phase = (hour + 0.5 - sunrise) / day_length
    clear_sky = np.where((phase > 0) & (phase < 1), np.sin(np.pi * np.clip(phase, 0, 1)), 0.0)

    cloud = np.zeros(n)
    for i in range(1, n):                                                  # persistent cloud cover, 0 to 1
        cloud[i] = np.clip(0.97 * cloud[i - 1] + rng.normal(0.006, 0.05), 0, 1)
    dust = np.zeros(n)
    for start in rng.choice(n - 96, 10, replace=False):                     # ten dust episodes of 2 to 4 days
        dust[start:start + rng.integers(48, 96)] = rng.uniform(0.2, 0.45)
    temperature = 24 + 7 * np.sin(2 * np.pi * (doy - 110) / 365) + 6 * clear_sky + rng.normal(0, 1.5, n)

    output = 100 * clear_sky * (1 - 0.75 * cloud) * (1 - dust) * (1 - 0.004 * np.maximum(temperature - 25, 0))
    output = np.clip(output + rng.normal(0, 1.5, n) * (clear_sky > 0), 0, None)
    pd.DataFrame({
        "time": hours, "cloud_forecast": np.clip(cloud + rng.normal(0, 0.08, n), 0, 1).round(2),
        "temperature_forecast_c": (temperature + rng.normal(0, 1.0, n)).round(1), "output_kw": output.round(2),
    }).to_csv("solar.csv", index=False)
    print("wrote solar.csv with", n, "hours")
'''

SOLAR = '''
    """Hour-ahead-of-day solar forecasting: features without leakage, persistence baseline, time-based validation."""
    import numpy as np
    import pandas as pd
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.metrics import mean_absolute_error
    from sklearn.model_selection import TimeSeriesSplit


    def features(df):
        """Only information available the day before: calendar, forecast, and yesterday's output."""
        out = pd.DataFrame(index=df.index)
        out["hour"] = df["time"].dt.hour
        doy = df["time"].dt.dayofyear
        out["season_sin"] = np.sin(2 * np.pi * doy / 365)
        out["season_cos"] = np.cos(2 * np.pi * doy / 365)
        out["cloud_forecast"] = df["cloud_forecast"]
        out["temperature_forecast_c"] = df["temperature_forecast_c"]
        out["output_yesterday"] = df["output_kw"].shift(24)
        out["output_yesterday_mean"] = df["output_kw"].shift(24).rolling(24).mean()
        return out


    if __name__ == "__main__":
        df = pd.read_csv("solar.csv", parse_dates=["time"])
        X = features(df)
        keep = X.notna().all(axis=1)
        X, y = X[keep], df.loc[keep, "output_kw"]
        holdout = X.index >= X.index[-24 * 61]                   # the last two months, never shuffled

        baseline = mean_absolute_error(y[holdout], X.loc[holdout, "output_yesterday"])
        model = HistGradientBoostingRegressor(random_state=0).fit(X[~holdout], y[~holdout])
        mae = mean_absolute_error(y[holdout], model.predict(X[holdout]).clip(0))
        print(f"holdout MAE (kW): same hour yesterday {baseline:.2f}, model {mae:.2f}")

        folds = []
        for tr, va in TimeSeriesSplit(n_splits=4).split(X[~holdout]):
            m = HistGradientBoostingRegressor(random_state=0).fit(X[~holdout].iloc[tr], y[~holdout].iloc[tr])
            folds.append(mean_absolute_error(y[~holdout].iloc[va], m.predict(X[~holdout].iloc[va]).clip(0)))
        print("time-series CV MAE by fold:", [round(f, 2) for f in folds])

        daylight = X.loc[holdout, "hour"].between(8, 17)
        err = np.abs(model.predict(X[holdout]).clip(0) - y[holdout])
        print(f"holdout MAE in daylight hours 08-17: {err[daylight].mean():.2f}")
'''

P8 = project(
    id='solar-energy-prediction', title='Solar Energy Prediction', track='machine-learning', level='Intermediate',
    summary=T('''Forecast the hourly output of a synthetic solar installation one day ahead: features that respect
        time, a persistence baseline, time-series validation and an honest error breakdown.'''),
    estimate_hours=(10, 16),
    skills=['Time-series features', 'Avoiding look-ahead leakage', 'Persistence baselines', 'TimeSeriesSplit', 'Seasonal analysis'],
    technologies=['Python', 'pandas', 'NumPy', 'scikit-learn'],
    courses=['models-in-production', 'training-first-model', 'statistics-for-ml', 'advanced-ml'],
    prerequisites=['Models in Production: splitting data that has time in it', 'Training Your First Model'],
    problem=[
        T('''Solar power is a natural fit for sunny regions such as Mauritania, but its output changes with the hour,
        the season, clouds and dust. A small grid operator needs a forecast of tomorrow's hourly output from a 100 kW
        installation to plan other sources. The forecast can only use what is known the day before: the calendar,
        a weather forecast, and the output observed so far.'''),
        T('''You will build that forecast on a synthetic year of hourly data that imitates these effects, including
        multi-day dust episodes. The central challenge is discipline about time: every feature must be available at
        forecast time, and every evaluation must test on the future, never on shuffled hours.'''),
    ],
    objectives=[
        'Build features that are available at forecast time, including lagged values',
        'Beat a persistence baseline, the same hour yesterday, and say by how much',
        'Validate with TimeSeriesSplit and a final untouched holdout period',
        'Break errors down by time of day and explain where the model struggles',
        'Document the difference between a forecast input and an observed value',
    ],
    dataset={
        'name': 'Synthetic hourly solar output (solar.csv)',
        'synthetic': True,
        'origin': 'Generated by make_data.py with a fixed seed; the physics is simplified and the site is fictional.',
        'description': T('''8,760 hours of 2025 for a 100 kW installation: noisy cloud-cover and temperature
            forecasts, and the output in kW. Output is zero at night, follows the sun's path by day, and drops under
            clouds and during ten dust episodes of two to four days.'''),
        'columns': [
            ['time', 'timestamp', 'Start of the hour'],
            ['cloud_forecast', '0 to 1', 'Forecast cloud cover; noisy, like a real forecast'],
            ['temperature_forecast_c', 'number', 'Forecast air temperature in Celsius'],
            ['output_kw', 'number', 'Target: average output during the hour, kW'],
        ],
        'generator': F('make_data.py', GEN_SOLAR),
    },
    setup=setup('''
        scikit-learn==1.9.1
        pandas==3.0.2
        numpy==2.4.4
        matplotlib==3.10.8
    ''', extra=['Save make_data.py and run it: python make_data.py']),
    milestones=[
        dict(id='m1', title='See the patterns', goal='Understand the daily and seasonal shape.',
             steps=['Plot one week of output, and the average output by hour for each month.', 'Find the dust episodes in the data.'],
             done_when='You can describe the daily cycle, the season and the dust effect from your charts.'),
        dict(id='m2', title='Features without the future', goal='Only what is known the day before.',
             steps=['Add hour and seasonal sine and cosine features.', 'Add output from the same hour yesterday with shift(24).',
                    'Write down, for each feature, why it is available at forecast time.'],
             done_when='No feature uses a value from the hour being predicted.'),
        dict(id='m3', title='Baseline and holdout', goal='A fair comparison on the future.',
             steps=['Reserve the last two months as a holdout.', 'Score the persistence baseline on the holdout.'],
             done_when='The baseline MAE is recorded.'),
        dict(id='m4', title='Model and time-series validation', goal='Beat the baseline honestly.',
             steps=['Train gradient boosting on the earlier period.', 'Run TimeSeriesSplit on the training period.', 'Score once on the holdout.'],
             done_when='The model beats persistence on the holdout and the folds are reasonably consistent.'),
        dict(id='m5', title='Error analysis and report', goal='Know when the forecast fails.',
             steps=['Compute errors by hour and for dust days.', 'Write the report with limitations of synthetic data.'],
             done_when='The report says when the forecast should be trusted less.'),
    ],
    starter=[F('forecast.py', '''
        """Solar forecasting. Fill in the TODOs."""
        import numpy as np
        import pandas as pd


        def features(df):
            """TODO: hour, season_sin, season_cos, cloud_forecast, temperature_forecast_c, output_yesterday (shift 24)."""


        if __name__ == "__main__":
            df = pd.read_csv("solar.csv", parse_dates=["time"])
            print(df.describe())
    ''')],
    deliverables=['forecast.py reproducing all results', 'Charts: daily profile by month, a week of forecasts against actual output',
                  'A README with the baseline comparison, cross-validation folds, error breakdown and limitations'],
    validation=[
        'No feature uses information from the hour being predicted or later.',
        'The holdout is the final period and is used once.',
        'The model\'s holdout MAE is clearly below the same-hour-yesterday baseline.',
        'Errors are reported separately for daylight hours, where they matter.',
    ],
    rubric=[
        dict(criterion='Time discipline', weight=30, strong='Lagged features only, time-ordered splits, holdout untouched.', developing='Shuffled splits or features from the same hour.'),
        dict(criterion='Baseline comparison', weight=20, strong='Persistence baseline computed on the same holdout and beaten with a margin.', developing='No baseline, or a different evaluation period.'),
        dict(criterion='Validation', weight=15, strong='TimeSeriesSplit folds reported and discussed.', developing='A single score only.'),
        dict(criterion='Error analysis', weight=20, strong='Errors by hour and by condition, such as dust, explained.', developing='Overall MAE only, including night hours.'),
        dict(criterion='Documentation', weight=15, strong='Features justified; synthetic limits stated.', developing='Unclear what is known when.'),
    ],
    mistakes=[
        'Using train_test_split with shuffling, which lets the model see hours after the ones it predicts.',
        'Using the observed cloud cover instead of the forecast, which is not available the day before.',
        'Creating rolling means that include the current hour.',
        'Reporting MAE over all hours, half of which are night with a trivially correct zero.',
        'Skipping the persistence baseline, which is surprisingly hard to beat on stable days.',
    ],
    hints=[
        T('''A feature is safe if you could compute it at, say, 18:00 the day before. shift(24) moves yesterday's value
            into today's row; rolling means must be computed on the shifted series.'''),
        T('''Hour and day of year are cyclical: encode the season with sine and cosine so that 31 December and 1
            January are close. Trees can usually handle the hour directly.'''),
        T('''TimeSeriesSplit(n_splits=4) always trains on the past and validates on the following block. Keep a final
            holdout after all of it for the one score you report.'''),
    ],
    solution={
        'overview': T('''The reference solution builds only day-ahead features, scores a persistence baseline and a
            gradient boosting model on the final two months, reports time-series cross-validation folds, and gives the
            daylight error separately.'''),
        'files': [F('forecast.py', SOLAR)],
        'explanation': [
            T('''Persistence is a strong baseline for solar output because consecutive days are often similar. The
                model wins mainly on days when the weather changes, thanks to the cloud forecast.'''),
            T('''The daylight MAE is larger than the overall MAE, because night hours are easy zeros. Reporting both
                prevents an overly flattering summary.'''),
            T('''Dust episodes are hard: the model only learns about them through yesterday's output, so the first day
                of an episode is predicted badly. A dust forecast would be a valuable additional input.'''),
        ],
    },
    reflection=[
        'Which feature would you most like to add with real data, and would it be available the day before?',
        'How would you forecast the first day of a dust episode better?',
        'How would you present forecast uncertainty to the grid operator?',
    ],
    portfolio=['Show a week of forecast against actual output, with a dust episode in it.',
               'Explain the persistence baseline in one sentence before showing your improvement on it.'],
    references=[('sklearn-tscv', 'TimeSeriesSplit'), ('pandas-timeseries', 'shift, rolling and date components'),
                ('sklearn-hgb', 'HistGradientBoostingRegressor'), ('sklearn-pitfalls', 'Data leakage')],
    _tests=[test('''
        import runpy
        runpy.run_path("make_data.py", run_name="__main__")
        runpy.run_path("forecast.py", run_name="__main__")
    ''', '''
        wrote solar.csv with 8760 hours
        holdout MAE (kW): same hour yesterday 3.57, model 1.73
        time-series CV MAE by fold: [3.38, 2.56, 2.41, 2.76]
        holdout MAE in daylight hours 08-17: 3.77
    ''', files={'make_data.py': GEN_SOLAR, 'forecast.py': SOLAR})],
)

PROJECTS = [P6, P7, P8]
