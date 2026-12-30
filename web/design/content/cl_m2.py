"""Classification in Depth, module 2: random forests, gradient boosting and XGBoost."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('cl-m2', 'Tree Ensembles')

PUMPS = '''
    import numpy as np
    import pandas as pd

    def make_pumps(n, seed):
        """Synthetic borehole pumps: will a pump fail within 90 days? Generated for teaching."""
        rng = np.random.default_rng(seed)
        age = rng.uniform(0, 20, n)                    # years in service
        hours = rng.uniform(2, 20, n)                  # pumping hours per day
        depth = rng.uniform(10, 150, n)                # metres
        service = rng.uniform(0, 400, n)               # days since last maintenance
        solar = rng.random(n) < 0.45                   # solar-powered rather than diesel
        region = rng.choice(["Trarza", "Brakna", "Hodh El Gharbi", "Adrar"], n, p=[0.35, 0.3, 0.2, 0.15])
        z = (-5.1 + 0.15 * age + 4.5 * (service > 180) * (hours > 12) + 2.25 * (service > 270)
             + 0.06 * np.maximum(depth - 90, 0) - 1.2 * solar + 1.2 * (region == "Adrar"))
        p = 1 / (1 + np.exp(-z))
        failed = (rng.random(n) < p).astype(int)
        df = pd.DataFrame(dict(age_years=age.round(1), hours_per_day=hours.round(1), depth_m=depth.round(0),
                               days_since_service=service.round(0), solar=solar.astype(int), region=region,
                               failed=failed))
        return df, p
'''

L4 = lesson(
    'cl-l4', 'Random Forests', 'cl-m2',
    objectives=[
        'Explain why a single deep decision tree has high variance',
        'Describe bagging and random feature selection, and why averaging decorrelated trees works',
        'Use out-of-bag estimates and choose the number of trees and the main hyperparameters',
        'Compare impurity-based and permutation importance and recognise the bias of the former',
    ],
    prerequisites=[
        'Machine Learning Algorithms: decision trees',
        'Module 1 of this course',
        'Statistical Inference: the bootstrap and the bias-variance trade-off',
    ],
    references=[
        ('sklearn-ensemble', '1.11.2 Random forests and other randomized tree ensembles'),
        ('isl', 'Section 8.2.1 and 8.2.2, Bagging and random forests'),
        ('esl', 'Chapter 15, Random forests'),
        ('sklearn-permutation', '5.2 Permutation feature importance'),
    ],
    blocks=[
        P('''A decision tree is easy to read and handles numeric and categorical inputs, thresholds and interactions
           without any feature engineering. Its weakness is instability: a slightly different sample of training data
           can produce a completely different tree, and a deep tree memorises its training data. A random forest turns
           that weakness into a strength. It grows hundreds of deliberately different trees and averages their votes,
           and the average is far more stable and accurate than any single tree. Random forests need little tuning,
           rarely fail badly, and remain one of the most dependable models for tabular data. This lesson builds the
           idea step by step on a synthetic but realistic problem: predicting which rural water pumps will fail.'''),
        H('The problem: borehole pumps'),
        P('''Across rural Mauritania, villages depend on boreholes with diesel or solar pumps. A failed pump can leave a
           community without safe water for weeks, so maintenance teams want to know which pumps are most at risk.
           The data below are synthetic, generated for teaching, for 3,000 pumps: age, daily pumping hours, borehole
           depth, days since the last maintenance visit, whether the pump is solar powered, and the region. The
           target is whether the pump failed within the next 90 days. The simulation builds in the kinds of
           relationships trees are good at: risk jumps when a pump that runs long hours has not been serviced for six
           months, jumps again after nine months, and rises only for boreholes deeper than 90 metres.'''),
        CODE('python', PUMPS + '''
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    df, p_true = make_pumps(3000, 300)
    print(df.head().to_string())
    print("failure rate", round(df.failed.mean(), 3))
    X = pd.get_dummies(df.drop(columns="failed"), columns=["region"], dtype=int)
    y = df.failed
    X_tr, X_te, y_tr, y_te, p_tr, p_te = train_test_split(X, y, p_true, test_size=0.25, random_state=0, stratify=y)
    auc = lambda model: roc_auc_score(y_te, model.predict_proba(X_te)[:, 1])
    logistic = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(X_tr, y_tr)
    print(f"logistic regression: test accuracy {logistic.score(X_te, y_te):.3f}, AUC {auc(logistic):.3f}")
    print(f"ceiling, using the true probabilities: AUC {roc_auc_score(y_te, p_te):.3f}")
    ''', result='''
               age_years  hours_per_day  depth_m  days_since_service  solar          region  failed
            0       13.4           14.7     77.0               126.0      0          Brakna       0
            1       11.2           13.8     40.0               364.0      1  Hodh El Gharbi       1
            2        7.6           17.6     58.0               119.0      1          Trarza       0
            3        5.0           17.6     97.0                35.0      0          Brakna       1
            4       15.1            9.9     71.0               289.0      1          Brakna       0
            failure rate 0.334
            logistic regression: test accuracy 0.828, AUC 0.898
            ceiling, using the true probabilities: AUC 0.940
            ''', run=True, chain=True),
        P('''AUC, the area under the ROC curve, measures how well a model ranks failing pumps above working ones: 0.5 is
           random and 1 is perfect; module 3 covers it in detail. Because the data are simulated, we know each pump's
           true failure probability, and ranking by it gives an AUC of 0.940: no model can be expected to beat that,
           because the outcome itself is partly random. Logistic regression reaches 0.898. The gap between 0.898 and
           0.940 is what a more flexible model can hope to win.'''),
        H('A single tree overfits'),
        CODE('python', '''
    from sklearn.tree import DecisionTreeClassifier

    for depth in [None, 3, 6]:
        tree = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(X_tr, y_tr)
        print(f"max_depth {str(depth):>4}: leaves {tree.get_n_leaves():>3}, train accuracy {tree.score(X_tr, y_tr):.3f}, "
              f"test accuracy {tree.score(X_te, y_te):.3f}, AUC {auc(tree):.3f}")
    ''', result='''
            max_depth None: leaves 289, train accuracy 1.000, test accuracy 0.787, AUC 0.765
            max_depth    3: leaves   8, train accuracy 0.857, test accuracy 0.819, AUC 0.875
            max_depth    6: leaves  59, train accuracy 0.905, test accuracy 0.836, AUC 0.891
            ''', run=True, chain=True),
        P('''Grown without limit, the tree splits until every leaf is pure: 289 leaves and perfect training accuracy,
           but the worst test performance. Its leaves contain a handful of pumps each, so its predictions are close to
           0 or 1 and its ranking is poor, AUC 0.765. Limiting the depth helps, but even the best single tree stays
           below logistic regression. The deeper problem is variance: the tree depends heavily on exactly which pumps
           it saw.'''),
        CODE('python', '''
    rng = np.random.default_rng(301)
    votes = []
    for _ in range(5):
        rows = rng.integers(0, len(X_tr), len(X_tr))          # a bootstrap sample of the training data
        votes.append(DecisionTreeClassifier(random_state=0).fit(X_tr.iloc[rows], y_tr.iloc[rows]).predict(X_te))
    votes = np.array(votes)
    print(f"test pumps on which five bootstrap trees disagree: {np.mean(votes.min(axis=0) != votes.max(axis=0)):.3f}")
    ''', result='''
            test pumps on which five bootstrap trees disagree: 0.393
            ''', run=True, chain=True),
        P('''Five trees grown on five bootstrap samples of the same data disagree about 39% of the test pumps. Each one
           is confident, and they cannot all be right. That disagreement is exactly what averaging can remove.'''),
        H('Bagging: averaging away variance'),
        P('''Bootstrap aggregating, or bagging, grows many trees, each on its own bootstrap sample, and averages their
           predicted probabilities. If the trees' errors were independent, averaging B of them would divide the
           variance by B. They are not independent, since all are grown from the same data, and the correlation
           between trees sets a floor that more trees cannot break through.'''),
        F(r'\operatorname{Var}\Big(\frac{1}{B}\sum_{b=1}^{B} T_b\Big) = \rho\,\sigma^2 + \frac{1 - \rho}{B}\,\sigma^2',
          ('T_b', 'the prediction of tree b'),
          (r'\sigma^2', 'the variance of a single tree\'s prediction'),
          (r'\rho', 'the correlation between the predictions of two trees'),
          ('B', 'the number of trees')),
        P('''The second term vanishes as B grows; the first does not. To reduce the variance further, the trees must be
           made less correlated. Random forests do this with a second source of randomness: at every split, a tree may
           only choose among a random subset of the features, max_features, by default the square root of the number
           of features for classification. A strong feature can then not dominate the top of every tree, so different
           trees learn different patterns, and their average is more accurate than the average of bagged trees that
           all look alike.'''),
        H('A random forest'),
        CODE('python', '''
    from sklearn.ensemble import RandomForestClassifier

    forest = RandomForestClassifier(n_estimators=300, oob_score=True, random_state=0, n_jobs=-1).fit(X_tr, y_tr)
    print(f"forest: train accuracy {forest.score(X_tr, y_tr):.3f}, out-of-bag accuracy {forest.oob_score_:.3f}, "
          f"test accuracy {forest.score(X_te, y_te):.3f}, AUC {auc(forest):.3f}")
    ''', result='''
            forest: train accuracy 1.000, out-of-bag accuracy 0.871, test accuracy 0.861, AUC 0.924
            ''', run=True, chain=True),
        P('''The forest's trees are each as overfitted as the single deep tree, and the forest still fits the training
           data perfectly, yet its test AUC is 0.924, well above both the single tree (0.765) and logistic regression
           (0.898), and close to the ceiling of 0.940. Training accuracy of 1.000 is normal for a forest and says
           nothing about its quality; never use it to judge one.'''),
        H('Out-of-bag estimates'),
        P('''Each bootstrap sample leaves out about 37% of the rows, because the chance that a given row is never drawn
           in n draws is (1 - 1/n) to the power n, which approaches 1/e. Each row is therefore out of bag for about a
           third of the trees, and those trees can predict it as if it were new. Collecting these predictions gives the
           out-of-bag (OOB) score, an estimate of test performance that comes free with training. Here the OOB accuracy,
           0.871, is close to the test accuracy of 0.861. OOB estimates are convenient for quick comparisons, but for a
           final choice between different kinds of model use the same cross-validation for all of them.'''),
        H('How many trees?'),
        CODE('python', '''
    for n_trees in [1, 5, 25, 100, 300, 1000]:
        model = RandomForestClassifier(n_estimators=n_trees, random_state=0, n_jobs=-1).fit(X_tr, y_tr)
        print(f"{n_trees:>4} trees: test AUC {auc(model):.3f}")
    ''', result='''
               1 trees: test AUC 0.762
               5 trees: test AUC 0.890
              25 trees: test AUC 0.918
             100 trees: test AUC 0.922
             300 trees: test AUC 0.924
            1000 trees: test AUC 0.923
            ''', run=True, chain=True),
        P('''One tree is no better than a single decision tree. Performance rises steeply up to about 25 trees and then
           levels off; beyond a few hundred, extra trees change only the third decimal. Adding trees never causes
           overfitting, because each new tree only refines an average, but it costs memory and prediction time. A few
           hundred trees is a sensible default; check the curve flattens on your own data.'''),
        H('The hyperparameters that matter'),
        CODE('python', '''
    for max_features in ["sqrt", None]:
        for leaf in [1, 5, 20]:
            model = RandomForestClassifier(n_estimators=300, max_features=max_features, min_samples_leaf=leaf,
                                           oob_score=True, random_state=0, n_jobs=-1).fit(X_tr, y_tr)
            print(f"max_features {str(max_features):>4}, min_samples_leaf {leaf:>2}: "
                  f"out-of-bag accuracy {model.oob_score_:.3f}, test AUC {auc(model):.3f}")
    ''', result='''
            max_features sqrt, min_samples_leaf  1: out-of-bag accuracy 0.871, test AUC 0.924
            max_features sqrt, min_samples_leaf  5: out-of-bag accuracy 0.874, test AUC 0.925
            max_features sqrt, min_samples_leaf 20: out-of-bag accuracy 0.869, test AUC 0.923
            max_features None, min_samples_leaf  1: out-of-bag accuracy 0.872, test AUC 0.920
            max_features None, min_samples_leaf  5: out-of-bag accuracy 0.866, test AUC 0.923
            max_features None, min_samples_leaf 20: out-of-bag accuracy 0.870, test AUC 0.923
            ''', run=True, chain=True),
        P('''All six combinations land between 0.920 and 0.925. This robustness is a large part of the appeal of random
           forests: the defaults are usually close to the best, and tuning brings small gains. max_features=None, which
           lets every split consider every feature, turns the forest back into plain bagging and is slightly worse, as
           the decorrelation argument predicts. min_samples_leaf above 1 smooths the probabilities a little, which can
           help when probabilities themselves matter. With only nine features the differences are small; with many
           features, max_features has more effect.'''),
        H('Which features matter?'),
        P('''scikit-learn's feature_importances_ attribute measures how much each feature reduces impurity across all
           the splits in all the trees. It is computed on the training data, and it has a known bias: features with
           many distinct values offer more possible split points, so they can reduce training impurity by chance. A
           sound alternative is permutation importance: shuffle one feature in the test data, breaking its link with
           the target, and measure how much the model's score falls. To see the difference, the code adds a column
           that is pure noise: a random pump ID with a different value for every pump.'''),
        CODE('python', '''
    import matplotlib.pyplot as plt
    from sklearn.inspection import permutation_importance

    X_tr_id = X_tr.assign(pump_id=np.random.default_rng(5).permutation(len(X_tr)))
    X_te_id = X_te.assign(pump_id=np.random.default_rng(6).permutation(len(X_te)))
    forest_id = RandomForestClassifier(n_estimators=300, random_state=0, n_jobs=-1).fit(X_tr_id, y_tr)
    importance = pd.DataFrame({"impurity": forest_id.feature_importances_}, index=X_tr_id.columns)
    perm = permutation_importance(forest_id, X_te_id, y_te, scoring="roc_auc", n_repeats=10, random_state=0)
    importance["permutation"] = perm.importances_mean
    importance = importance.sort_values("permutation", ascending=False)
    print(importance.round(3).to_string())

    fig, ax = plt.subplots(figsize=(7, 4.6))
    importance[::-1].plot.barh(ax=ax, color=["#0072B2", "#D55E00"], width=0.8)
    ax.set_xlabel("importance")
    ax.legend(["impurity (training data)", "permutation (test AUC drop)"], loc="lower right")
    ''', result='''
                                   impurity  permutation
            days_since_service        0.337        0.239
            hours_per_day             0.258        0.148
            depth_m                   0.156        0.062
            age_years                 0.101        0.026
            solar                     0.020        0.008
            region_Adrar              0.019        0.003
            pump_id                   0.086        0.001
            region_Trarza             0.008        0.000
            region_Hodh El Gharbi     0.007       -0.001
            region_Brakna             0.008       -0.001
            ''', run=True, chain=True, figure='cl-importance'),
        FIG('cl-importance', 'Horizontal grouped bars for ten features, each with a blue bar for impurity importance and an orange bar for permutation importance. Days since service and hours per day are largest on both. The random pump ID has a sizeable blue bar, larger than age, solar or any region, but an orange bar of almost zero.',
            '''Impurity importance, computed on the training data, credits the meaningless pump ID with more importance than
               age, solar power or region, because a column with a unique value per pump offers endless split points.
               Permutation importance on test data correctly gives it almost none.'''),
        P('''Both measures agree on the top four: maintenance, pumping hours, depth and age, as the simulation intended.
           But impurity importance gives the random ID 0.086, more than solar power and the regions combined, while
           permutation importance gives it 0.001. Real datasets contain such columns more often than you might think:
           customer numbers, timestamps, postcodes. Prefer permutation importance on held-out data. Remember also that
           both measures share credit between correlated features, as regression coefficients did under
           multicollinearity: two near-duplicate features can each look unimportant because the model can use either.'''),
        WARN('''Importance describes the model, not the world. A feature can be important to the model because it is a
                proxy for something else, or unimportant because a correlated feature carries the same information.
                Do not read importance as a causal effect of maintenance on failure.'''),
        H('Extremely randomised trees'),
        P('''ExtraTreesClassifier pushes the randomisation one step further. Instead of searching for the best threshold
           on each candidate feature, it draws one random threshold per feature and picks the best of those. Each tree is
           then individually worse, but the trees are even less correlated, and training is faster because no threshold
           search is needed. By default extra trees also skip bootstrapping and use all the rows. On some datasets,
           especially noisy ones with many features, extra trees match or beat random forests; on others they lose a
           little. They are cheap to try with the same interface, and a quick cross-validated comparison settles the
           question for your data.'''),
        H('Forests for regression'),
        P('''RandomForestRegressor works the same way: each tree predicts the mean target of its leaf, and the forest
           averages the trees. The out-of-bag estimate becomes an R squared, and permutation importance works with any
           regression metric. The same limits apply, including the inability to extrapolate: a forest trained on houses
           up to 300 square metres will predict roughly the same price for a house of 1,000 square metres as for one of
           300, which is wrong in a different way from the wild extrapolation of a polynomial.'''),
        H('Practical notes'),
        LIST(
            'Random forests need no feature scaling, because splits depend only on the order of values.',
            'They handle interactions and thresholds automatically, as the pump data show.',
            'Deep trees on large data take a lot of memory; limit max_depth or min_samples_leaf if models become too large.',
            'Forest probabilities are averages of votes; they are usually reasonable but rarely reach 0 or 1, so calibrate them when exact probabilities matter.',
            'Forests cannot extrapolate: for inputs beyond the training range, predictions stay at the values seen at the edge.',
            'n_jobs=-1 trains trees in parallel on every processor core; results stay reproducible with a fixed random_state.',
        ),
        H('Common mistakes'),
        LIST(
            'Judging a forest by its training accuracy, which is almost always perfect.',
            'Reading impurity-based importance as truth, especially with identifier-like or high-cardinality columns.',
            'Spending hours tuning a forest whose defaults are already near the best.',
            'Expecting a forest to predict sensibly outside the range of its training data.',
            'Treating importance as causal effect.',
        ),
        EX('ex1', 'The out-of-bag fraction',
           'Check by simulation that about 37% of rows are left out of each bootstrap sample.',
           '''With rng = np.random.default_rng(7) and n = 1000, draw 200 bootstrap samples (rng.integers(0, n, n)) and record,
              for each, the share of the 1,000 rows that never appear. Print the mean share with four decimals, the formula
              (1 - 1/n)^n and 1/e, as shown.''',
           solution='''
            import numpy as np

            rng = np.random.default_rng(7)
            n = 1000
            missing = [1 - len(np.unique(rng.integers(0, n, n))) / n for _ in range(200)]
            print(f"simulated {np.mean(missing):.4f}, formula {(1 - 1 / n) ** n:.4f}, 1/e {np.exp(-1):.4f}")
            ''',
           expected='''
            simulated 0.3678, formula 0.3677, 1/e 0.3679
            ''',
           hint='np.unique counts the distinct rows that were drawn.',
           hints=['The share missing is 1 minus the share of distinct rows drawn.'],
           checks=['rng.integers(0, n, n)', 'np.unique', '(1 - 1 / n) ** n'],
           starter='''
            import numpy as np

            rng = np.random.default_rng(7)
            n = 1000
            ''',
           explanation='''All three agree to three decimals: each tree never sees about 37% of the rows, which is what
              makes out-of-bag estimates possible.'''),
        EX('ex2', 'OOB against cross-validation',
           'Compare the free OOB estimate with five-fold cross-validation.',
           '''On the breast cancer data, fit RandomForestClassifier(n_estimators=300, oob_score=True, random_state=0) to all
              the data and compute the mean 5-fold cross-validated accuracy of the same model without oob_score, using
              StratifiedKFold(5, shuffle=True, random_state=0). Print both with three decimals.''',
           solution='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.ensemble import RandomForestClassifier
            from sklearn.model_selection import StratifiedKFold, cross_val_score

            X, y = load_breast_cancer(return_X_y=True)
            forest = RandomForestClassifier(n_estimators=300, oob_score=True, random_state=0).fit(X, y)
            cv = cross_val_score(RandomForestClassifier(n_estimators=300, random_state=0), X, y,
                                 cv=StratifiedKFold(5, shuffle=True, random_state=0)).mean()
            print(f"OOB accuracy {forest.oob_score_:.3f}, 5-fold CV accuracy {cv:.3f}")
            ''',
           expected='''
            OOB accuracy 0.965, 5-fold CV accuracy 0.958
            ''',
           hint='oob_score_ is available after fitting with oob_score=True.',
           hints=['cross_val_score returns one accuracy per fold; take the mean.'],
           checks=['oob_score=True', 'oob_score_', 'cross_val_score'],
           starter='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.ensemble import RandomForestClassifier
            from sklearn.model_selection import StratifiedKFold, cross_val_score

            X, y = load_breast_cancer(return_X_y=True)
            ''',
           explanation='''The two estimates differ by less than one point: the OOB score is a fair, nearly free estimate
              of performance. Cross-validation is still the better tool when comparing a forest with other kinds of
              model.'''),
        SUMMARY(
            'A single deep tree has low bias and high variance: bootstrap trees disagree on many cases.',
            'Bagging averages trees grown on bootstrap samples; random feature subsets decorrelate them further.',
            'Out-of-bag predictions give a nearly free estimate of test performance.',
            'Performance levels off after a few hundred trees, and defaults are usually near the best.',
            'Prefer permutation importance on held-out data; impurity importance favours high-cardinality columns.',
        ),
    ])

L5 = lesson(
    'cl-l5', 'Gradient Boosting', 'cl-m2',
    objectives=[
        'Explain boosting as a sequence of small trees, each fitted to the errors of the ensemble so far',
        'Implement boosting with stumps by hand and match scikit-learn exactly',
        'Balance the learning rate against the number of trees, and use early stopping',
        'Use HistGradientBoostingClassifier with missing values and categorical features',
    ],
    prerequisites=[
        'Lesson 4 of this course: random forests',
        'Mathematics for ML: gradients and gradient descent',
    ],
    references=[
        ('sklearn-ensemble', '1.11.1 Gradient-boosted trees'),
        ('isl', 'Section 8.2.3, Boosting'),
        ('esl', 'Chapter 10, Boosting and additive trees'),
        ('sklearn-cv', '3.1 Cross-validation: evaluating estimator performance'),
    ],
    blocks=[
        P('''A random forest grows its trees independently and averages them; each tree is deep and the average reduces
           variance. Gradient boosting takes the opposite approach. It grows trees one after another, each small and
           weak on its own, and each fitted to correct the mistakes the ensemble has made so far. The result reduces
           bias step by step, and with a small learning rate and a well-chosen number of trees it is, for many tabular
           problems, the most accurate method available. It also overfits if left to run, so the central skill is
           controlling how far it goes. This lesson builds boosting by hand, connects it to gradient descent, and then
           tunes scikit-learn's fast histogram-based implementation on the pump data from lesson 4.'''),
        H('Boosting by hand'),
        P('''Start with the simplest case: regression with squared error. The first prediction is the mean of y. Compute
           the residuals, the errors still unexplained, and fit a small tree to them; here a stump, a tree with a single
           split. Add a fraction of the stump's predictions, the learning rate, to the current prediction. Repeat.
           Each stump explains a little more of what is left over.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.ensemble import GradientBoostingRegressor
            from sklearn.tree import DecisionTreeRegressor

            rng = np.random.default_rng(310)
            x = np.sort(rng.uniform(0, 10, 80))
            y = np.sin(x) + 0.1 * x + rng.normal(0, 0.2, 80)
            prediction = np.full_like(y, y.mean())
            learning_rate = 0.3
            for m in range(1, 51):
                residual = y - prediction
                stump = DecisionTreeRegressor(max_depth=1).fit(x[:, None], residual)
                prediction += learning_rate * stump.predict(x[:, None])
                if m in (1, 2, 5, 10, 25, 50):
                    print(f"after {m:>2} stumps: training RMSE {np.sqrt(np.mean((y - prediction) ** 2)):.3f}")
            library = GradientBoostingRegressor(n_estimators=50, learning_rate=0.3, max_depth=1).fit(x[:, None], y)
            print("same as scikit-learn:", np.allclose(library.predict(x[:, None]), prediction))
            ''', result='''
            after  1 stumps: training RMSE 0.616
            after  2 stumps: training RMSE 0.573
            after  5 stumps: training RMSE 0.495
            after 10 stumps: training RMSE 0.410
            after 25 stumps: training RMSE 0.300
            after 50 stumps: training RMSE 0.224
            same as scikit-learn: True
            ''', run=True, chain=True),
        P('''Fifty stumps, each able to say only "left of this point, a bit higher; right of it, a bit lower", combine
           into a curve that follows the wave, and the result matches scikit-learn's GradientBoostingRegressor exactly.
           The training error falls steadily, which is precisely the danger: nothing in the loop stops it from
           eventually fitting the noise. The noise standard deviation here is 0.2, so training RMSE much below that
           would mean overfitting.'''),
        H('Why "gradient" boosting'),
        P('''The residual y minus the prediction is, up to a factor, the negative gradient of the squared error with
           respect to the prediction. Fitting each tree to the residuals therefore takes a step of gradient descent,
           not in the space of coefficients as in Mathematics for ML, but in the space of functions. That view
           generalises to any differentiable loss. For classification with log loss, the model works on the log-odds
           scale, and the negative gradient for each case is y minus the current predicted probability: positive for
           a failing pump the model thinks is safe, negative for a working pump it thinks is at risk. Each new tree
           pushes the log-odds in the direction that most reduces the loss.'''),
        F(r'F_m(x) = F_{m-1}(x) + \nu\, h_m(x), \qquad h_m \approx -\frac{\partial L(y, F)}{\partial F}\Big|_{F = F_{m-1}}',
          ('F_m', 'the ensemble prediction after m trees, on the log-odds scale for classification'),
          ('h_m', 'the m-th small tree, fitted to the negative gradient of the loss'),
          (r'\nu', 'the learning rate, a number between 0 and 1')),
        H('Learning rate against number of trees'),
        P('''The learning rate scales every tree's contribution. A large rate makes rapid progress and soon starts to fit
           noise; a small rate needs many more trees but usually ends at a slightly better and more stable model.
           scikit-learn's staged_predict_proba returns the predictions after each tree, so you can watch the test log
           loss throughout training. The pump data from lesson 4 are rebuilt first.'''),
        CODE('python', '''
    import pandas as pd
    import matplotlib.pyplot as plt
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.metrics import log_loss, roc_auc_score
    from sklearn.model_selection import train_test_split
''' + PUMPS + '''
    df, _ = make_pumps(3000, 300)
    X = pd.get_dummies(df.drop(columns="failed"), columns=["region"], dtype=int)
    y = df.failed
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)

    fig, ax = plt.subplots()
    for rate, color in [(0.5, "#D55E00"), (0.1, "#0072B2"), (0.02, "#009E73")]:
        gbm = GradientBoostingClassifier(n_estimators=600, learning_rate=rate, max_depth=3, random_state=0).fit(X_tr, y_tr)
        test_loss = [log_loss(y_te, proba[:, 1]) for proba in gbm.staged_predict_proba(X_te)]
        train_loss = [log_loss(y_tr, proba[:, 1]) for proba in gbm.staged_predict_proba(X_tr)]
        best = int(np.argmin(test_loss)) + 1
        print(f"learning rate {rate:>4}: best at tree {best:>3}, test log loss there {min(test_loss):.4f}, "
              f"after 600 trees {test_loss[-1]:.4f} (training {train_loss[-1]:.4f})")
        ax.plot(range(1, 601), test_loss, color=color, label=f"learning rate {rate}")
        ax.scatter([best], [min(test_loss)], color=color, s=40, zorder=3)
    ax.set_ylim(0.25, 0.8)
    ax.set_xlabel("number of trees")
    ax.set_ylabel("test log loss")
    ax.legend()
    ''', result='''
            learning rate  0.5: best at tree  16, test log loss there 0.3229, after 600 trees 0.8040 (training 0.0016)
            learning rate  0.1: best at tree 102, test log loss there 0.3184, after 600 trees 0.3781 (training 0.0782)
            learning rate 0.02: best at tree 455, test log loss there 0.3201, after 600 trees 0.3221 (training 0.2098)
            ''', run=True, chain=True, figure='cl-boost-curves'),
        FIG('cl-boost-curves', 'Test log loss against the number of trees, from 1 to 600, for three learning rates. The orange curve for rate 0.5 drops to its minimum within the first twenty trees and then climbs steadily past 0.8. The blue curve for 0.1 reaches its minimum near tree 100 and then rises slowly. The green curve for 0.02 descends gradually and is still near its minimum at 600 trees. Dots mark each minimum, all at similar heights around 0.32.',
            '''Test log loss as trees are added. Every learning rate reaches a similar best value, about 0.32, but at very
               different points: tree 16 for 0.5, tree 102 for 0.1, tree 455 for 0.02. After its best point each model
               overfits, quickly with a large rate and slowly with a small one.'''),
        P('''The three learning rates reach almost the same best test loss, 0.318 to 0.323, but at very different numbers
           of trees, and what happens afterwards differs dramatically. With rate 0.5, the training loss falls to
           0.0016, almost perfect memorisation, while the test loss climbs to 0.80, far worse than logistic regression.
           With rate 0.02, the model is still near its best after 600 trees. A smaller learning rate makes the
           model less sensitive to exactly when you stop, at the cost of more trees and longer training. The number of
           trees must therefore be chosen together with the learning rate, and the natural tool is early stopping.'''),
        H('Early stopping'),
        P('''Early stopping holds out part of the training data as a validation set, tracks the validation loss as trees
           are added, and stops when it has not improved for a set number of rounds. The test set stays untouched.
           scikit-learn's HistGradientBoostingClassifier does this automatically when early_stopping=True; with more
           than 10,000 rows it is on by default.'''),
        CODE('python', '''
    from sklearn.ensemble import HistGradientBoostingClassifier

    for rate in [0.3, 0.1, 0.03]:
        hgb = HistGradientBoostingClassifier(learning_rate=rate, max_iter=2000, early_stopping=True,
                                             validation_fraction=0.15, n_iter_no_change=20, random_state=0).fit(X_tr, y_tr)
        print(f"learning rate {rate:>4}: stopped after {hgb.n_iter_:>3} trees, "
              f"test AUC {roc_auc_score(y_te, hgb.predict_proba(X_te)[:, 1]):.3f}, "
              f"test log loss {log_loss(y_te, hgb.predict_proba(X_te)[:, 1]):.4f}")
    ''', result='''
            learning rate  0.3: stopped after  31 trees, test AUC 0.916, test log loss 0.3746
            learning rate  0.1: stopped after  68 trees, test AUC 0.922, test log loss 0.3403
            learning rate 0.03: stopped after 195 trees, test AUC 0.922, test log loss 0.3352
            ''', run=True, chain=True),
        P('''Early stopping chooses the number of trees for each learning rate on its own, and the smaller rates end
           slightly better. The log losses are a little higher than the best points in the figure, for two honest
           reasons: the validation set is only 15% of the training data, so the stopping point is noisy, and these
           models are trained on 15% less data. Neither the AUC of about 0.92 nor the ranking of the models depends on
           peeking at the test set, which the figure did and which is only acceptable for teaching.'''),
        H('Stochastic gradient boosting'),
        P('''Boosting can borrow the random forest's main trick. If each new tree is fitted to a random subsample of the
           rows, say 80%, the trees become less correlated with each other and the ensemble less sensitive to individual
           noisy cases. This variant, stochastic gradient boosting, is enabled in GradientBoostingClassifier with
           subsample below 1 and in XGBoost with subsample and colsample_bytree. It often improves accuracy slightly,
           speeds up training, and works especially well together with a small learning rate. The random subsampling
           also means that random_state must be fixed for results to be reproducible.'''),
        H('Choosing the loss'),
        P('''Because boosting only needs the gradient of a loss, it can optimise whatever loss matches the problem. For
           classification the usual choice is log loss, which produces probabilities. For regression, squared error
           targets the mean; absolute error targets the median and resists outliers; Huber loss combines the two, as in
           Regression in Depth; and quantile loss predicts a chosen quantile, such as the 90th percentile of delivery
           time, which is useful for planning under uncertainty. Fitting two quantile models, at 5% and 95%, gives a
           simple prediction interval. scikit-learn exposes these through the loss parameter of its gradient boosting
           estimators.'''),
        H('Histogram-based boosting'),
        P('''HistGradientBoostingClassifier is scikit-learn's modern implementation. It first sorts each feature's values
           into at most 255 bins, then searches for splits among bin boundaries rather than among every distinct
           value, which makes it many times faster than GradientBoostingClassifier on large data with little loss of
           accuracy. It also handles two common practical problems natively. Missing values need no imputation: at each
           split the model learns whether rows with a missing value should go left or right. And categorical features
           can be used directly, without one-hot encoding, when they are marked as categorical.'''),
        CODE('python', '''
    X_cat = df.drop(columns="failed").copy()
    X_cat["region"] = X_cat["region"].astype("category")
    missing = np.random.default_rng(311).random(len(X_cat)) < 0.1
    X_cat.loc[missing, "days_since_service"] = np.nan          # 10% of maintenance records lost
    Xc_tr, Xc_te, yc_tr, yc_te = train_test_split(X_cat, y, test_size=0.25, random_state=0, stratify=y)
    native = HistGradientBoostingClassifier(categorical_features="from_dtype", random_state=0).fit(Xc_tr, yc_tr)
    print(f"missing values in training data: {Xc_tr.days_since_service.isna().sum()}, "
          f"test AUC {roc_auc_score(yc_te, native.predict_proba(Xc_te)[:, 1]):.3f}")
    ''', result='''
            missing values in training data: 249, test AUC 0.911
            ''', run=True, chain=True),
        P('''With a tenth of the maintenance dates missing, and region given as a single categorical column, the model
           trains without any preprocessing and loses only about a point of AUC. In real data, whether a value is
           missing is often informative in itself, a pump with no maintenance record may never have been serviced, and
           the learned direction for missing values can capture that.'''),
        H('Shallow trees and interactions'),
        P('''Boosting usually works best with small trees: depth 3 to 6, or a limit on the number of leaves. Tree depth
           sets the order of interactions each tree can express: a stump captures one feature at a time, a depth-2 tree
           can capture interactions between two features, such as long hours combined with overdue maintenance in the
           pump data. Deep trees in boosting add variance without much benefit, because later trees can build on
           earlier ones. A depth that matches the real complexity of the interactions is ideal; lesson 6 shows the
           effect directly.'''),
        H('Seeing what the model learned'),
        P('''A boosted ensemble of hundreds of trees cannot be read tree by tree, but its behaviour can be inspected.
           A partial dependence plot shows how the average prediction changes as one feature varies while the others
           keep their observed values; scikit-learn draws one with PartialDependenceDisplay.from_estimator. On the pump
           data it would show risk rising sharply at 180 and 270 days since service, the thresholds built into the
           simulation, and a two-feature plot of hours and days since service would show the interaction. Such plots
           are averages and can hide effects that differ between groups; individual conditional expectation curves,
           the kind="individual" option, show one line per case and reveal that heterogeneity. The Advanced ML course
           develops these tools further.'''),
        H('Boosting or forests?'),
        TABLE(['', 'Random forest', 'Gradient boosting'], [
            ['Trees', 'deep, grown independently', 'shallow, grown in sequence'],
            ['Mainly reduces', 'variance', 'bias'],
            ['Overfits as trees are added?', 'no', 'yes, without early stopping'],
            ['Sensitivity to settings', 'low', 'moderate: learning rate, trees, depth'],
            ['Training', 'parallel across trees', 'sequential across trees, parallel within'],
            ['Typical accuracy on tabular data', 'very good', 'often the best'],
        ]),
        P('''On the pump data the two end up close, 0.924 for the forest and about 0.92 for boosting with early stopping,
           and lesson 6 shows a tuned XGBoost model slightly ahead. On many real problems boosting wins by a little; a
           forest is the safer first model when there is no time to tune, and a useful check on a boosted model's
           results.'''),
        H('Common mistakes'),
        LIST(
            'Training for a fixed large number of trees with a high learning rate and no early stopping.',
            'Using the test set to choose the stopping point, then reporting the test score as unbiased.',
            'Growing deep trees in boosting, which adds variance without adding much accuracy.',
            'One-hot encoding categories for HistGradientBoosting when native categorical support is available.',
            'Comparing learning rates at the same number of trees rather than at each one\'s best number of trees.',
        ),
        EX('ex1', 'Boosting with stumps',
           'Implement boosting by hand and confirm it matches scikit-learn.',
           '''With rng = np.random.default_rng(12), draw x = rng.uniform(0, 6, 60) and y = x^2/6 + rng.normal(0, 0.3, 60). Start
              the prediction at the mean of y and run 20 rounds: fit DecisionTreeRegressor(max_depth=1) to the residuals
              and add 0.5 times its predictions. Print the training RMSE with three decimals and whether the result
              matches GradientBoostingRegressor(n_estimators=20, learning_rate=0.5, max_depth=1) (np.allclose).''',
           solution='''
            import numpy as np
            from sklearn.ensemble import GradientBoostingRegressor
            from sklearn.tree import DecisionTreeRegressor

            rng = np.random.default_rng(12)
            x = rng.uniform(0, 6, 60)
            y = x ** 2 / 6 + rng.normal(0, 0.3, 60)
            prediction = np.full(60, y.mean())
            for _ in range(20):
                stump = DecisionTreeRegressor(max_depth=1).fit(x[:, None], y - prediction)
                prediction += 0.5 * stump.predict(x[:, None])
            library = GradientBoostingRegressor(n_estimators=20, learning_rate=0.5, max_depth=1).fit(x[:, None], y)
            print(f"training RMSE {np.sqrt(np.mean((y - prediction) ** 2)):.3f}, "
                  f"matches scikit-learn: {np.allclose(prediction, library.predict(x[:, None]))}")
            ''',
           expected='''
            training RMSE 0.272, matches scikit-learn: True
            ''',
           hint='The residual is y minus the current prediction.',
           hints=['Each stump is fitted to the residuals, not to y.'],
           checks=['DecisionTreeRegressor(max_depth=1)', 'y - prediction', 'np.allclose'],
           starter='''
            import numpy as np
            from sklearn.ensemble import GradientBoostingRegressor
            from sklearn.tree import DecisionTreeRegressor

            rng = np.random.default_rng(12)
            x = rng.uniform(0, 6, 60)
            y = x ** 2 / 6 + rng.normal(0, 0.3, 60)
            ''',
           explanation='''Twenty stumps fit the parabola to within about the noise level of 0.3, and the hand-written
              loop reproduces the library exactly, because the library does the same thing.'''),
        EX('ex2', 'Early stopping on real data',
           'Let the validation loss choose the number of trees.',
           '''Split the breast cancer data with train_test_split(X, y, test_size=0.25, random_state=0, stratify=y). Fit
              HistGradientBoostingClassifier(max_iter=1000, learning_rate=0.1, early_stopping=True, n_iter_no_change=10,
              validation_fraction=0.2, random_state=0) on the training part, then print the number of trees used and
              the test accuracy with three decimals.''',
           solution='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.ensemble import HistGradientBoostingClassifier
            from sklearn.model_selection import train_test_split

            X, y = load_breast_cancer(return_X_y=True)
            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
            model = HistGradientBoostingClassifier(max_iter=1000, learning_rate=0.1, early_stopping=True,
                                                   n_iter_no_change=10, validation_fraction=0.2,
                                                   random_state=0).fit(X_tr, y_tr)
            print(f"iterations {model.n_iter_}, test accuracy {model.score(X_te, y_te):.3f}")
            ''',
           expected='''
            iterations 75, test accuracy 0.958
            ''',
           hint='The number of trees actually built is stored in n_iter_.',
           hints=['early_stopping=True makes the model hold out validation_fraction of the training data.'],
           checks=['early_stopping=True', 'n_iter_'],
           starter='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.ensemble import HistGradientBoostingClassifier
            from sklearn.model_selection import train_test_split

            X, y = load_breast_cancer(return_X_y=True)
            ''',
           explanation='''Out of a budget of 1,000 trees, early stopping used 75, and the test set played no part in that
              choice, so 0.958 is an honest estimate.'''),
        SUMMARY(
            'Boosting adds small trees one at a time, each fitted to the negative gradient of the loss: the residuals for squared error.',
            'Smaller learning rates need more trees but are less sensitive to when training stops.',
            'Use early stopping on a validation split taken from the training data, never on the test set.',
            'HistGradientBoosting is fast and handles missing values and categorical features natively.',
            'Shallow trees suffice; their depth sets the order of interactions each tree can capture.',
        ),
    ])

L6 = lesson(
    'cl-l6', 'XGBoost', 'cl-m2',
    objectives=[
        'Explain the regularised objective that distinguishes XGBoost and compute an optimal leaf weight',
        'Train XGBClassifier with early stopping on a validation set taken from the training data',
        'Tune the main parameters and interpret the different importance types',
        'Use missing-value handling and monotone constraints, and save a model reproducibly',
    ],
    prerequisites=[
        'Lesson 5 of this course: gradient boosting',
        'Regression in Depth: ridge regression',
    ],
    references=[
        ('xgboost-docs', 'Introduction to boosted trees; Python API; parameters'),
        ('xgboost-paper', 'Chen and Guestrin (2016), XGBoost: A scalable tree boosting system'),
        ('sklearn-ensemble', '1.11.1 Gradient-boosted trees'),
        ('sklearn-cv', '3.1 Cross-validation'),
    ],
    blocks=[
        P('''XGBoost, short for extreme gradient boosting, is an open-source library, released under the Apache 2.0
           licence, that implements gradient-boosted trees with a regularised objective and a highly optimised
           training engine. Since its release in 2014 it has been a fixture of applied machine learning and of data
           science competitions on tabular data, and it runs on an ordinary laptop processor at no cost. The ideas are
           those of lesson 5; what XGBoost adds is a principled penalty on tree complexity, the use of second
           derivatives of the loss, built-in handling of missing values, and a set of controls, such as monotone
           constraints, that are valuable in practice. This lesson uses it through its scikit-learn interface on the
           pump data.'''),
        H('A regularised objective'),
        P('''Gradient boosting as described in lesson 5 limits complexity indirectly, through the learning rate, the
           depth and the number of trees. XGBoost adds an explicit penalty to the objective for every tree: a cost per
           leaf, gamma, and an L2 penalty on the leaf values, lambda, exactly the ridge penalty of Regression in Depth
           applied to the numbers a tree outputs.'''),
        F(r'\mathcal{L} = \sum_{i} \ell(y_i, \hat{y}_i) + \sum_{k} \Big(\gamma T_k + \frac{\lambda}{2}\lVert w_k \rVert^2\Big)',
          (r'\ell', 'the loss for one case, log loss for classification'),
          ('T_k', 'the number of leaves in tree k'),
          ('w_k', 'the values in the leaves of tree k'),
          (r'\gamma, \lambda', 'the per-leaf cost and the L2 penalty, gamma and reg_lambda in the API')),
        P('''XGBoost approximates the loss around the current predictions using both its first derivative, the gradient,
           and its second derivative, the Hessian. For a leaf containing a set of cases, with summed gradients G and
           summed Hessians H, the best leaf value then has a closed form, and lambda visibly shrinks it towards zero.
           For log loss, each case contributes p minus y to G and p times 1 minus p to H.'''),
        F(r'w^{*} = -\frac{G}{H + \lambda}, \qquad G = \sum_{i \in \text{leaf}} (p_i - y_i), \qquad H = \sum_{i \in \text{leaf}} p_i(1 - p_i)',
          ('w^*', 'the optimal value of the leaf, added to the log-odds of its cases'),
          ('p_i', 'the current predicted probability for case i')),
        P('''Take a leaf with four pumps, three of which failed, all currently predicted at p = 0.5. Then G = 2 - 3 = -1 and
           H = 4 × 0.25 = 1. Without regularisation the leaf value is 1.0, raising the log-odds of these pumps by one;
           with lambda = 1 it is 0.5. The penalty matters most for leaves with few cases, where H is small, which is
           exactly where a leaf value is least trustworthy. The same formula decides whether a split is worthwhile: a
           split must improve the objective by more than gamma, otherwise the tree stops growing there.'''),
        H('Defaults against early stopping'),
        CODE('python', '''
    from sklearn.metrics import log_loss, roc_auc_score
    from sklearn.model_selection import train_test_split
    from xgboost import XGBClassifier
''' + PUMPS + '''
    df, _ = make_pumps(3000, 300)
    X = pd.get_dummies(df.drop(columns="failed"), columns=["region"], dtype=int)
    y = df.failed
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
    X_fit, X_val, y_fit, y_val = train_test_split(X_tr, y_tr, test_size=0.2, random_state=1, stratify=y_tr)

    def report(name, model):
        proba = model.predict_proba(X_te)[:, 1]
        print(f"{name}: test AUC {roc_auc_score(y_te, proba):.3f}, test log loss {log_loss(y_te, proba):.4f}")

    report("defaults", XGBClassifier(random_state=0).fit(X_tr, y_tr))
    model = XGBClassifier(n_estimators=2000, learning_rate=0.05, max_depth=4, subsample=0.8, colsample_bytree=0.8,
                          reg_lambda=1.0, early_stopping_rounds=50, eval_metric="logloss", random_state=0)
    model.fit(X_fit, y_fit, eval_set=[(X_val, y_val)], verbose=False)
    print(f"early stopping: best iteration {model.best_iteration}, validation log loss {model.best_score:.4f}")
    report("tuned", model)
    ''', result='''
            defaults: test AUC 0.911, test log loss 0.4386
            early stopping: best iteration 116, validation log loss 0.2823
            tuned: test AUC 0.929, test log loss 0.3153
            ''', run=True, chain=True),
        P('''The defaults, 100 trees with learning rate 0.3 and depth 6, overfit this small dataset: the ranking is
           respectable, AUC 0.911, but the probabilities are poor, log loss 0.439, worse than logistic regression. With
           a smaller learning rate, shallower trees, row and column subsampling, and early stopping on a validation set
           carved out of the training data, the model stops at 116 trees and reaches AUC 0.929 and log loss 0.315, the
           best results on these data so far. Note the split: X_fit trains, X_val decides when to stop, and X_te is
           used once, at the end. When early stopping is used, predict and predict_proba automatically use the trees up
           to the best iteration.'''),
        H('The parameters that matter'),
        TABLE(['Parameter', 'Effect', 'Typical range'], [
            ['n_estimators with early_stopping_rounds', 'number of trees, chosen by validation', 'large budget, stop after 20 to 100 rounds without improvement'],
            ['learning_rate', 'shrinks each tree', '0.01 to 0.3; smaller needs more trees'],
            ['max_depth', 'interaction order and complexity of each tree', '2 to 8'],
            ['min_child_weight', 'minimum summed Hessian in a leaf; blocks tiny leaves', '1 to 10'],
            ['subsample', 'share of rows used per tree', '0.5 to 1'],
            ['colsample_bytree', 'share of features used per tree', '0.5 to 1'],
            ['reg_lambda, reg_alpha', 'L2 and L1 penalties on leaf values', '0 to 10'],
            ['gamma', 'minimum improvement needed to split', '0 to 5'],
            ['scale_pos_weight', 'weight of the positive class, for imbalance', 'about negatives / positives'],
        ]),
        P('''Row and column subsampling bring the decorrelation idea of random forests into boosting: each tree sees a
           different random part of the data, which reduces variance and speeds up training. Tune in order of impact:
           fix a moderate learning rate and let early stopping choose the trees; then tune depth and min_child_weight;
           then subsampling; then the penalties; finally lower the learning rate and let early stopping find the new
           number of trees.'''),
        CODE('python', '''
    from sklearn.model_selection import StratifiedKFold, cross_val_score

    cv = StratifiedKFold(5, shuffle=True, random_state=0)
    for depth in [2, 4, 6, 10]:
        candidate = XGBClassifier(n_estimators=300, learning_rate=0.05, max_depth=depth, subsample=0.8,
                                  colsample_bytree=0.8, random_state=0)
        print(f"max_depth {depth:>2}: cross-validated AUC {cross_val_score(candidate, X_tr, y_tr, cv=cv, scoring='roc_auc').mean():.3f}")
    ''', result='''
            max_depth  2: cross-validated AUC 0.936
            max_depth  4: cross-validated AUC 0.931
            max_depth  6: cross-validated AUC 0.923
            max_depth 10: cross-validated AUC 0.921
            ''', run=True, chain=True),
        P('''The shallowest trees score best. That is not a general rule but a property of these data: the simulation
           contains one two-way interaction, hours combined with overdue maintenance, so depth-2 trees can express
           everything there is to learn, and deeper trees mainly add variance. On real data with richer interactions,
           depth 4 to 6 is more common. Cross-validation, not habit, should decide.'''),
        H('Three kinds of importance'),
        CODE('python', '''
    booster = model.get_booster()
    for kind in ["weight", "gain", "cover"]:
        scores = pd.Series(booster.get_score(importance_type=kind))
        top = (scores / scores.sum()).sort_values(ascending=False).round(3).head(4)
        print(f"{kind:<6}", top.to_dict())
    ''', result='''
            weight {'age_years': 0.236, 'days_since_service': 0.232, 'depth_m': 0.208, 'hours_per_day': 0.207}
            gain   {'days_since_service': 0.244, 'hours_per_day': 0.224, 'depth_m': 0.141, 'region_Adrar': 0.103}
            cover  {'region_Adrar': 0.166, 'days_since_service': 0.153, 'depth_m': 0.14, 'solar': 0.137}
            ''', run=True, chain=True),
        P('''The three built-in measures answer different questions and rank the features differently. Weight counts how
           often a feature is used to split, which favours continuous features with many possible thresholds: age
           comes first although its effect is modest. Gain averages the improvement in the objective from the splits on
           a feature, and its ranking, maintenance and hours first, matches the simulation best. Cover measures how many
           cases the splits affect. None of them is a measure of effect on the outcome. For explanations, use
           permutation importance on held-out data, as in lesson 4, or the SHAP values of the Advanced ML course, which
           XGBoost computes efficiently.'''),
        H('Missing values'),
        CODE('python', '''
    X_missing = X.copy()
    lost = np.random.default_rng(311).random(len(X_missing)) < 0.1
    X_missing.loc[lost, "days_since_service"] = np.nan
    Xm_tr, Xm_te, ym_tr, ym_te = train_test_split(X_missing, y, test_size=0.25, random_state=0, stratify=y)
    with_gaps = XGBClassifier(n_estimators=200, learning_rate=0.05, max_depth=4, random_state=0).fit(Xm_tr, ym_tr)
    print(f"10% of maintenance dates missing: test AUC {roc_auc_score(ym_te, with_gaps.predict_proba(Xm_te)[:, 1]):.3f}")
    ''', result='''
            10% of maintenance dates missing: test AUC 0.912
            ''', run=True, chain=True),
        P('''Like HistGradientBoosting, XGBoost treats NaN as missing and learns at every split which branch missing
           values should follow, choosing the direction that reduces the loss most. No imputation step is needed, and
           the pattern of missingness can itself become a signal.'''),
        H('Monotone constraints'),
        P('''Domain knowledge often says that a relationship should only go one way: an older pump, or one serviced
           longer ago, should never be predicted as safer, all else equal. A flexible model fitted to noisy data can
           still learn small reversals, which look absurd to engineers and erode trust. XGBoost can enforce the
           direction with monotone_constraints, +1 for increasing and -1 for decreasing.'''),
        CODE('python', '''
    constrained = XGBClassifier(n_estimators=300, learning_rate=0.05, max_depth=4, random_state=0,
                                monotone_constraints={"age_years": 1, "days_since_service": 1}).fit(X_tr, y_tr)
    print(f"monotone in age and days since service: test AUC {roc_auc_score(y_te, constrained.predict_proba(X_te)[:, 1]):.3f}")
    ''', result='''
            monotone in age and days since service: test AUC 0.925
            ''', run=True, chain=True),
        P('''The constrained model is nearly as accurate, 0.925, and its predictions can never fall as a pump ages or as
           its last service recedes. A small loss of fit in exchange for behaviour that matches physical reality is
           often a good trade, especially when the model drives decisions that people must accept.'''),
        H('Imbalanced classes'),
        P('''When positives are rare, scale_pos_weight multiplies the gradients and Hessians of positive cases, so each
           one counts for more in every leaf. Setting it to the ratio of negatives to positives balances the classes,
           which can improve ranking measures such as recall at a fixed number of alerts. It also inflates the predicted
           probabilities, just as class weights do in logistic regression, so if calibrated probabilities matter either
           leave it at 1 and move the threshold, or correct the probabilities afterwards; module 3 shows how. Always
           compare against the unweighted model with a metric that suits the decision.'''),
        H('Searching efficiently'),
        P('''Grid search over every parameter is wasteful: with six parameters and four values each, it means 4,096
           fits. Random search over sensible ranges finds good settings with a few dozen fits, because only a few
           parameters usually matter much. Combine it with early stopping so that each candidate uses its own best
           number of trees, and keep a fixed validation scheme so that candidates are compared on equal terms. When
           the gains from further tuning fall below the noise of your validation estimate, stop: chasing the third
           decimal of a validation score mostly fits the validation set.'''),
        H('Reproducibility and deployment'),
        LIST(
            'Fix random_state, and record the library versions: results can change between XGBoost releases.',
            'Save models with model.save_model("pumps.json"), a portable format, rather than pickling the Python object.',
            'Keep the exact list and order of feature columns with the model; XGBoost matches features by name and position.',
            'Store the best iteration and the validation scheme alongside the model so that it can be retrained the same way.',
        ),
        H('XGBoost and its neighbours'),
        P('''LightGBM and CatBoost are open-source libraries built on the same principles. LightGBM grows trees leaf by
           leaf and is often fastest on large data; CatBoost has particularly careful handling of categorical features.
           scikit-learn's HistGradientBoosting borrows many of LightGBM's ideas and needs no extra dependency. Their
           accuracy is usually similar once each is tuned; choose by speed, by how they handle your categorical data,
           and by what your team can maintain. The important skills, early stopping on proper validation data,
           sensible depth and learning rate, and honest evaluation, carry over unchanged.'''),
        H('When not to use XGBoost'),
        P('''Boosted trees are excellent for tabular data, but they are not universal. For images, audio and free text,
           deep learning models that learn their own features do far better, as the Deep Learning course shows. For
           very small datasets, a regularised logistic regression is often as accurate and much easier to explain and
           defend. Where the relationship is known to be smooth and must extrapolate, such as physical growth over
           time, trees struggle by design. And where a decision must be explained to the person it affects, a simpler
           model may be required regardless of accuracy.'''),
        H('Common mistakes'),
        LIST(
            'Using the test set as the eval_set for early stopping, then reporting the test score.',
            'Trusting default parameters on small data: they are tuned for speed, not for every dataset.',
            'Reading weight importance as feature relevance.',
            'Changing feature order or names between training and prediction.',
            'Tuning everything at once on a huge grid instead of in order of impact with early stopping.',
        ),
        EX('ex1', 'An optimal leaf weight',
           'Apply the XGBoost leaf formula for log loss.',
           '''A leaf holds four cases with labels y = [1, 1, 0, 1], all currently predicted at p = 0.5. Compute G = sum(p - y),
              H = sum(p(1 - p)), and the optimal leaf weight -G/(H + lambda) for lambda = 0 and lambda = 1. Print each lambda
              and its weight on its own line.''',
           solution='''
            import numpy as np

            y = np.array([1, 1, 0, 1])
            p = np.full(4, 0.5)
            G = np.sum(p - y)
            H = np.sum(p * (1 - p))
            for lam in [0, 1]:
                print(lam, -G / (H + lam))
            ''',
           expected='''
            0 1.0
            1 0.5
            ''',
           hint='For log loss the gradient of each case is p - y and the Hessian is p(1 - p).',
           hints=['Lambda is added to H in the denominator, so it shrinks the weight.'],
           checks=['np.sum(p - y)', 'np.sum(p * (1 - p))', '-G / (H + lam)'],
           starter='''
            import numpy as np

            y = np.array([1, 1, 0, 1])
            p = np.full(4, 0.5)
            ''',
           explanation='''Three of four cases are positive, so the leaf raises their log-odds; lambda = 1 halves the step,
              the same kind of shrinkage ridge applies to coefficients.'''),
        EX('ex2', 'Early stopping with XGBoost',
           'Train with a validation set carved from the training data.',
           '''Split the breast cancer data into training and test parts with train_test_split(X, y, test_size=0.25,
              random_state=0, stratify=y), then split the training part again into fit and validation parts
              (test_size=0.2, random_state=1, stratify). Fit XGBClassifier(n_estimators=1000, learning_rate=0.05, max_depth=3,
              early_stopping_rounds=30, eval_metric="logloss", random_state=0) with eval_set=[(X_val, y_val)] and
              verbose=False. Print the best iteration and the test accuracy with three decimals.''',
           solution='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            from xgboost import XGBClassifier

            X, y = load_breast_cancer(return_X_y=True)
            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
            X_fit, X_val, y_fit, y_val = train_test_split(X_tr, y_tr, test_size=0.2, random_state=1, stratify=y_tr)
            model = XGBClassifier(n_estimators=1000, learning_rate=0.05, max_depth=3, early_stopping_rounds=30,
                                  eval_metric="logloss", random_state=0)
            model.fit(X_fit, y_fit, eval_set=[(X_val, y_val)], verbose=False)
            print(f"best iteration {model.best_iteration}, test accuracy {model.score(X_te, y_te):.3f}")
            ''',
           expected='''
            best iteration 615, test accuracy 0.944
            ''',
           hint='early_stopping_rounds is a constructor argument in recent XGBoost versions.',
           hints=['The eval_set must not contain test data.'],
           checks=['early_stopping_rounds=30', 'eval_set=[(X_val, y_val)]', 'best_iteration'],
           starter='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            from xgboost import XGBClassifier

            X, y = load_breast_cancer(return_X_y=True)
            ''',
           explanation='''With a small learning rate the validation loss keeps improving for hundreds of trees. The test
              accuracy, 0.944, is a little below the histogram model of lesson 5 on the same split: with 426 training
              cases, differences of one or two test cases are within noise.'''),
        SUMMARY(
            'XGBoost adds a per-leaf cost and an L2 penalty on leaf values to the boosting objective.',
            'For log loss the optimal leaf value is -G/(H + lambda), so small leaves are shrunk most.',
            'Train with early stopping on validation data carved from the training set; keep the test set for the end.',
            'Gain importance is more meaningful than weight; use permutation importance or SHAP for explanations.',
            'Missing values are handled natively, and monotone constraints encode domain knowledge.',
        ),
    ])

LESSONS = [L4, L5, L6]

QUIZ = quiz('cl-m2-quiz', 'Module 2 quiz: Tree ensembles', 'cl-m2', difficulty='Intermediate', minutes=12, questions=[
    Q('mcq', 'Why does averaging many deep trees improve on a single deep tree?',
      ['It reduces bias', 'It reduces variance, because the trees\' errors partly cancel', 'It makes each tree shallower', 'It removes noise from the data'], 1,
      '''Deep trees have low bias and high variance; averaging reduces the variance.''',
      ('isl', 'Section 8.2.1')),
    Q('mcq', 'What does max_features do in a random forest?',
      ['Limits the depth of each tree', 'Restricts each split to a random subset of features, decorrelating the trees',
       'Drops unimportant features before training', 'Sets the number of trees'], 1,
      '''Random feature subsets stop strong features from dominating every tree.''',
      ('sklearn-ensemble', 'Random forests')),
    Q('math', 'Roughly what share of the training rows is left out of a single bootstrap sample of a large dataset?',
      ['About 37%', 'About 50%', 'About 10%', 'About 63%'], 0,
      '''(1 - 1/n)^n approaches 1/e, about 0.368.''',
      ('isl', 'Section 8.2.1, Out-of-bag error estimation')),
    Q('true-false', 'True or false: adding more trees to a random forest eventually causes overfitting.',
      ['True', 'False'], 1,
      '''Extra trees only refine an average; performance levels off rather than declining.''',
      ('esl', 'Chapter 15')),
    Q('scenario', '''A random customer ID column appears among the top features in a forest's feature_importances_. What is the
       best explanation and response?''',
      ['The ID is predictive', 'Impurity importance favours columns with many distinct values; check permutation importance on held-out data',
       'The forest is broken', 'Increase the number of trees'], 1,
      '''Impurity importance is computed on training data and is biased towards high-cardinality features.''',
      ('sklearn-permutation', 'Permutation feature importance')),
    Q('mcq', 'In gradient boosting with squared error, what is each new tree fitted to?',
      ['The original target', 'The residuals of the current ensemble', 'A bootstrap sample of the target', 'The predictions of the previous tree'], 1,
      '''Residuals are the negative gradient of squared error with respect to the prediction.''',
      ('esl', 'Section 10.10')),
    Q('scenario', 'A boosted model with learning rate 0.5 and 600 trees has training log loss 0.002 and test log loss 0.80. What should you do?',
      ['Add more trees', 'Use early stopping on a validation set, and consider a smaller learning rate',
       'Increase the learning rate', 'Report the training loss'], 1,
      '''The model overfitted long ago; early stopping picks the number of trees.''',
      ('sklearn-ensemble', '1.11.1 Gradient-boosted trees: early stopping')),
    Q('find-the-bug', 'What is wrong with this training code?',
      ['XGBoost cannot use eval_set', 'The test set is used to choose when to stop, so the reported test score is optimistic',
       'early_stopping_rounds is too small', 'Nothing'], 1,
      '''Early stopping must use validation data carved from the training set; the test set should be used once at the end.''',
      ('xgboost-docs', 'Early stopping'),
      code='''
        model = XGBClassifier(n_estimators=2000, early_stopping_rounds=50)
        model.fit(X_train, y_train, eval_set=[(X_test, y_test)])
        print(model.score(X_test, y_test))
        '''),
    Q('math', 'An XGBoost leaf has summed gradient G = -2 and summed Hessian H = 3. What is its optimal value with lambda = 1?',
      ['0.5', '0.667', '-0.5', '2.0'], 0,
      '''w* = -G / (H + lambda) = 2 / 4 = 0.5.''',
      ('xgboost-paper', 'Section 2.2')),
    Q('multiple-answer', '''Which statements are true? (1) HistGradientBoosting handles missing values without imputation.
       (2) Weight importance in XGBoost favours features with many split points. (3) Boosting usually works best with very
       deep trees. (4) Monotone constraints can encode domain knowledge about the direction of an effect.''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''Boosting usually works best with shallow trees.''',
      ('sklearn-ensemble', 'Gradient-boosted trees')),
])
