"""Challenges in machine learning, deep learning, data engineering and MLOps. Imported by challenges.py."""
from challenges_dsl import challenge

CHALLENGES = [
    # ------------------------------------------------------------------ Machine learning
    challenge(
        id='ml-classification-metrics', title='Precision, recall and F1 from scratch', subject='machine-learning',
        level='Beginner', minutes=25,
        summary='Compute the standard classification metrics by hand, with sensible behaviour when they are undefined.',
        problem=['''A screening model flags households for a nutrition programme: 1 means "needs support". Write a function that
                    computes accuracy, precision, recall and F1 for the positive class from the true and predicted labels.
                    When a metric's denominator is zero (no positive predictions, no positive cases), it is 0.0, as with
                    scikit-learn's zero_division=0.'''],
        input='y_true, y_pred: equal-length lists of 0 and 1.',
        output='''A dict with keys accuracy, precision, recall and f1, each rounded to 4 decimals. Empty or unequal-length
                  inputs raise ValueError.''',
        examples=[('classification_metrics([1, 0, 1, 1, 0, 0, 1, 0], [1, 1, 0, 1, 1, 0, 1, 0])',
                   "{'accuracy': 0.625, 'precision': 0.6, 'recall': 0.75, 'f1': 0.6667}")],
        starter=r'''
            def classification_metrics(y_true, y_pred):
                # your code here
                return {"accuracy": 0.0, "precision": 0.0, "recall": 0.0, "f1": 0.0}
        ''',
        tests=r'''
            from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

            y_true = [1, 0, 1, 1, 0, 0, 1, 0]
            y_pred = [1, 1, 0, 1, 1, 0, 1, 0]
            m = classification_metrics(y_true, y_pred)
            assert m == {"accuracy": 0.625, "precision": 0.6, "recall": 0.75, "f1": 0.6667}, m
            for t, p in [([0, 1, 1, 0, 1], [0, 0, 0, 0, 0]), ([0, 0, 0], [1, 0, 1]), ([1, 1, 0, 1], [1, 1, 0, 1])]:
                m = classification_metrics(t, p)
                assert m["precision"] == round(precision_score(t, p, zero_division=0), 4)
                assert m["recall"] == round(recall_score(t, p, zero_division=0), 4)
                assert m["f1"] == round(f1_score(t, p, zero_division=0), 4)
                assert m["accuracy"] == round(accuracy_score(t, p), 4)
            for bad in [([], []), ([1, 0], [1])]:
                try:
                    classification_metrics(*bad)
                except ValueError:
                    pass
                else:
                    raise AssertionError(f"{bad} must raise ValueError")
            print("all tests passed")
        ''',
        hints=['Count the four cells of the confusion matrix: true positives, false positives, false negatives, true negatives.',
               'precision = TP / (TP + FP); recall = TP / (TP + FN); F1 is their harmonic mean, 2PR / (P + R).',
               'Check each denominator before dividing, and return 0.0 when it is zero.'],
        edge_cases=['No positive predictions: precision is 0.0.', 'No positive cases: recall is 0.0.',
                    'Precision and recall both 0: F1 is 0.0.', 'A perfect classifier.', 'Empty or mismatched inputs.'],
        solution=r'''
            def classification_metrics(y_true, y_pred):
                if not y_true or len(y_true) != len(y_pred):
                    raise ValueError("y_true and y_pred must be non-empty and of equal length")
                pairs = list(zip(y_true, y_pred))
                tp = sum(t == 1 and p == 1 for t, p in pairs)
                fp = sum(t == 0 and p == 1 for t, p in pairs)
                fn = sum(t == 1 and p == 0 for t, p in pairs)
                precision = tp / (tp + fp) if tp + fp else 0.0
                recall = tp / (tp + fn) if tp + fn else 0.0
                f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
                accuracy = sum(t == p for t, p in pairs) / len(pairs)
                return {k: round(v, 4) for k, v in
                        {"accuracy": accuracy, "precision": precision, "recall": recall, "f1": f1}.items()}
        ''',
        explanation=['''Precision answers "of the households we flagged, how many needed support?"; recall answers "of the
                        households that needed support, how many did we flag?". For a screening programme, a missed
                        household usually costs more than an unnecessary visit, so recall deserves more weight than accuracy.''',
                     '''Undefined metrics are a matter of convention. Returning 0.0 is what scikit-learn does with
                        zero_division=0, and the convention must be stated wherever the numbers are reported.'''],
        references=[('sklearn-metrics', 'Precision, recall and F-measures'), ('google-mlcc', 'Classification: precision and recall')],
        courses=['classification'], requires=['Python 3.10 or newer', 'scikit-learn (for the tests only)'],
    ),
    challenge(
        id='ml-knn', title='k-nearest neighbours that agree with scikit-learn', subject='machine-learning',
        level='Intermediate', minutes=40,
        summary='Implement a k-nearest-neighbours classifier with NumPy and match scikit-learn\'s predictions exactly.',
        problem=['''Implement k-nearest-neighbours classification with Euclidean distance and NumPy only. Each new point takes the
                    most common label among its k nearest training points; if several labels tie for most common, choose the
                    smallest label, as scikit-learn does.'''],
        input='''X_train: an (n, d) array; y_train: n integer labels; X_new: an (m, d) array; k: an integer with
                 1 <= k <= n.''',
        output='''An array of m predicted labels. k outside 1..n raises ValueError.''',
        examples=[('knn_predict([[0, 0], [0, 1], [5, 5], [6, 5]], [0, 0, 1, 1], [[1, 0], [5, 6]], 3)', 'array([0, 1])')],
        starter=r'''
            import numpy as np


            def knn_predict(X_train, y_train, X_new, k):
                # your code here
                return np.zeros(len(X_new), dtype=int)
        ''',
        tests=r'''
            import numpy as np
            from sklearn.datasets import make_classification
            from sklearn.neighbors import KNeighborsClassifier

            pred = knn_predict(np.array([[0, 0], [0, 1], [5, 5], [6, 5]]), np.array([0, 0, 1, 1]),
                               np.array([[1, 0], [5, 6]]), 3)
            assert list(pred) == [0, 1]
            tie = knn_predict(np.array([[0.0], [2.0]]), np.array([3, 1]), np.array([[1.2]]), 2)
            assert list(tie) == [1], "a tie in the vote goes to the smallest label"
            X, y = make_classification(n_samples=300, n_features=5, n_informative=3, n_classes=3, random_state=1)
            X_train, y_train, X_test = X[:200], y[:200], X[200:]
            for k in (1, 5, 15):
                reference = KNeighborsClassifier(n_neighbors=k, algorithm="brute").fit(X_train, y_train).predict(X_test)
                assert (knn_predict(X_train, y_train, X_test, k) == reference).all(), f"k = {k} disagrees with scikit-learn"
            for bad_k in (0, 201):
                try:
                    knn_predict(X_train, y_train, X_test, bad_k)
                except ValueError:
                    pass
                else:
                    raise AssertionError(f"k = {bad_k} must raise ValueError")
            print("all tests passed")
        ''',
        hints=['''Broadcasting computes all distances at once: X_new[:, None, :] - X_train[None, :, :] has shape (m, n, d);
                  sum the squares over the last axis.''',
               'np.argsort(distances, axis=1)[:, :k] gives the indices of the k nearest training points for every new point.',
               '''For each row, np.bincount(labels, minlength=...) counts votes, and np.argmax returns the first, that is the
                  smallest, label among those tied for the maximum.'''],
        edge_cases=['k = 1.', 'A tie in the vote.', 'k equal to the number of training points.', 'k out of range.'],
        solution=r'''
            import numpy as np


            def knn_predict(X_train, y_train, X_new, k):
                X_train, y_train, X_new = np.asarray(X_train, float), np.asarray(y_train), np.asarray(X_new, float)
                if not 1 <= k <= len(X_train):
                    raise ValueError(f"k must be between 1 and {len(X_train)}")
                distances = ((X_new[:, None, :] - X_train[None, :, :]) ** 2).sum(axis=2)
                nearest = np.argsort(distances, axis=1, kind="stable")[:, :k]
                votes = y_train[nearest]
                n_labels = y_train.max() + 1
                return np.array([np.argmax(np.bincount(row, minlength=n_labels)) for row in votes])
        ''',
        explanation=['''Squared distances rank points exactly as distances do, so the square root is unnecessary. The
                        broadcast computes m x n distances in one vectorised step, at the cost of an (m, n, d) temporary
                        array: for large data, scikit-learn's tree and batched methods avoid that memory.''',
                     '''Matching a reference implementation on hundreds of points is a strong test, but only because the
                        features are continuous: with duplicated points, ties in distance would make the result depend on
                        how each implementation orders equal distances.'''],
        references=[('sklearn-neighbors', 'Nearest neighbors classification'), ('numpy-broadcasting', 'Broadcasting')],
        courses=['classification'], requires=['Python 3.10 or newer', 'NumPy', 'scikit-learn (for the tests only)'],
    ),
    challenge(
        id='ml-logistic-gradient', title='Logistic regression, gradient and all', subject='machine-learning',
        level='Advanced', minutes=50,
        summary='Write a numerically stable loss and gradient for L2-regularised logistic regression.',
        problem=['''Implement the loss and gradient of logistic regression with an L2 penalty on the weights (not the
                    intercept): the mean log loss over the n examples plus lam / 2 times the squared norm of w. It must not
                    overflow for very large scores. The tests check your gradient against finite differences, then train
                    with plain gradient descent and compare the result with scikit-learn.'''],
        input='w: (d,) weights; b: intercept; X: (n, d) features; y: (n,) labels in {0, 1}; lam: penalty strength >= 0.',
        output='A tuple (loss, grad_w, grad_b): a float, a (d,) array and a float.',
        examples=[('loss_and_gradient(np.zeros(d), 0.0, X, y, lam)[0]', 'log(2) = 0.6931 for any data')],
        starter=r'''
            import numpy as np


            def loss_and_gradient(w, b, X, y, lam):
                # your code here
                return 0.0, np.zeros_like(w), 0.0
        ''',
        tests=r'''
            import numpy as np
            from sklearn.datasets import make_classification
            from sklearn.linear_model import LogisticRegression

            X, y = make_classification(n_samples=200, n_features=4, n_informative=3, n_redundant=0, random_state=0)
            X = (X - X.mean(axis=0)) / X.std(axis=0)
            lam = 0.05
            loss0, _, _ = loss_and_gradient(np.zeros(4), 0.0, X, y, lam)
            assert np.isclose(loss0, np.log(2)), "with zero weights every probability is 0.5"
            rng = np.random.default_rng(0)
            w, b = rng.normal(size=4), 0.3
            _, gw, gb = loss_and_gradient(w, b, X, y, lam)
            eps = 1e-6
            numeric = [(loss_and_gradient(w + eps * e, b, X, y, lam)[0] - loss_and_gradient(w - eps * e, b, X, y, lam)[0])
                       / (2 * eps) for e in np.eye(4)]
            assert np.allclose(gw, numeric, atol=1e-6), "grad_w disagrees with finite differences"
            numeric_b = (loss_and_gradient(w, b + eps, X, y, lam)[0] - loss_and_gradient(w, b - eps, X, y, lam)[0]) / (2 * eps)
            assert np.isclose(gb, numeric_b, atol=1e-6), "grad_b disagrees with finite differences"
            big, gbig, _ = loss_and_gradient(np.full(4, 500.0), 0.0, X, y, 0.0)
            assert np.isfinite(big) and np.isfinite(gbig).all(), "large scores must not overflow"
            w, b = np.zeros(4), 0.0
            for _ in range(3000):
                _, gw, gb = loss_and_gradient(w, b, X, y, lam)
                w, b = w - 0.5 * gw, b - 0.5 * gb
            sk = LogisticRegression(C=1 / (lam * len(y)), tol=1e-10, max_iter=10000).fit(X, y)
            assert np.allclose(w, sk.coef_[0], atol=1e-6) and np.isclose(b, sk.intercept_[0], atol=1e-6)
            print("all tests passed")
        ''',
        hints=['''With z = Xw + b, the log loss of one example is log(1 + e^z) - y z. np.logaddexp(0, z) computes
                  log(1 + e^z) without overflow.''',
               '''The gradient of the mean log loss with respect to z is (sigmoid(z) - y) / n; multiply by X transposed for w and
                  sum for b, then add lam * w to grad_w.''',
               '''Compute the sigmoid stably, for example as np.exp(-np.logaddexp(0, -z)), so that large negative scores do not
                  overflow either.'''],
        edge_cases=['Zero weights give a loss of log 2.', 'Very large scores.', 'lam = 0.',
                    'The intercept is not penalised.'],
        solution=r'''
            import numpy as np


            def loss_and_gradient(w, b, X, y, lam):
                z = X @ w + b
                loss = np.mean(np.logaddexp(0, z) - y * z) + lam / 2 * (w @ w)
                p = np.exp(-np.logaddexp(0, -z))          # sigmoid(z), stable for large |z|
                err = (p - y) / len(y)
                return float(loss), X.T @ err + lam * w, float(err.sum())
        ''',
        explanation=['''log(1 + e^z) overflows for z around 710 if computed directly; logaddexp rearranges it as
                        max(0, z) + log(1 + e^-|z|), which never does. The same care applies to the sigmoid.''',
                     '''scikit-learn minimises C times the summed loss plus half the squared norm, which has the same minimum
                        as the mean loss plus lam / 2 times the squared norm when C = 1 / (lam n). Agreement to 1e-6 after
                        gradient descent confirms both the gradient and that convention.'''],
        references=[('sklearn-linear', 'Logistic regression'), ('esl', 'Section 4.4: logistic regression')],
        courses=['classification', 'math-for-ml'], requires=['Python 3.10 or newer', 'NumPy', 'scikit-learn (for the tests only)'],
    ),
    challenge(
        id='ml-ridge-closed-form', title='Ridge regression in closed form', subject='machine-learning',
        level='Intermediate', minutes=35,
        summary='Fit ridge regression with an unpenalised intercept by solving the normal equations, and match scikit-learn.',
        problem=['''Implement ridge regression without scikit-learn: minimise the sum of squared errors plus alpha times the
                    squared norm of the weights, with an intercept that is not penalised. Solve the regularised normal
                    equations on centred data instead of inverting a matrix.'''],
        input='X: an (n, d) array; y: an (n,) array; alpha > 0.',
        output='''fit_ridge returns (w, b): a (d,) weight array and a float intercept. alpha <= 0 raises ValueError.''',
        examples=[('fit_ridge(X, y, alpha=1.0)', 'the same weights and intercept as sklearn.linear_model.Ridge(alpha=1.0)')],
        starter=r'''
            import numpy as np


            def fit_ridge(X, y, alpha):
                # your code here
                return np.zeros(np.asarray(X).shape[1]), 0.0
        ''',
        tests=r'''
            import numpy as np
            from sklearn.datasets import make_regression
            from sklearn.linear_model import Ridge

            X, y = make_regression(n_samples=120, n_features=5, noise=10.0, random_state=0)
            for alpha in (0.1, 10.0):
                w, b = fit_ridge(X, y, alpha)
                ref = Ridge(alpha=alpha).fit(X, y)
                assert np.allclose(w, ref.coef_, atol=1e-8) and np.isclose(b, ref.intercept_, atol=1e-8), alpha
            w0, b0 = fit_ridge(X, y, 1.0)
            w1, b1 = fit_ridge(X, y + 100.0, 1.0)
            assert np.allclose(w0, w1) and np.isclose(b1, b0 + 100.0), "the intercept is not penalised"
            Xdup = np.column_stack([X, X[:, 0]])                      # a perfectly collinear column
            w, _ = fit_ridge(Xdup, y, 1.0)
            assert np.isclose(w[0], w[-1]), "ridge splits weight evenly between identical columns"
            try:
                fit_ridge(X, y, 0.0)
            except ValueError:
                pass
            else:
                raise AssertionError("alpha must be positive")
            print("all tests passed")
        ''',
        hints=['Centre X and y by subtracting their column means; then the intercept drops out of the problem.',
               'The weights solve (Xc^T Xc + alpha I) w = Xc^T yc: use np.linalg.solve, which is faster and more accurate than inv.',
               'The intercept is y.mean() - X.mean(axis=0) @ w.'],
        edge_cases=['Collinear features, where plain least squares has no unique solution.', 'A shifted target.',
                    'A non-positive alpha.'],
        solution=r'''
            import numpy as np


            def fit_ridge(X, y, alpha):
                if alpha <= 0:
                    raise ValueError("alpha must be positive")
                X, y = np.asarray(X, float), np.asarray(y, float)
                x_mean, y_mean = X.mean(axis=0), y.mean()
                Xc, yc = X - x_mean, y - y_mean
                w = np.linalg.solve(Xc.T @ Xc + alpha * np.eye(X.shape[1]), Xc.T @ yc)
                return w, float(y_mean - x_mean @ w)
        ''',
        explanation=['''Centring removes the intercept from the penalised problem, so it is estimated freely afterwards, which is
                        what scikit-learn does. Adding alpha to the diagonal makes the matrix invertible even when columns are
                        collinear, the property that made ridge regression useful in the first place.''',
                     '''With two identical columns the penalty is smallest when the weight is shared equally, so ridge keeps
                        both; the lasso, by contrast, would tend to keep one.'''],
        references=[('sklearn-linear', 'Ridge regression'), ('esl', 'Section 3.4.1: ridge regression')],
        courses=['regression', 'math-for-ml'], requires=['Python 3.10 or newer', 'NumPy', 'scikit-learn (for the tests only)'],
    ),
    challenge(
        id='ml-kmeans', title='k-means, step by step', subject='machine-learning', level='Intermediate', minutes=40,
        summary="Implement Lloyd's algorithm from given starting centroids and reproduce scikit-learn's clustering.",
        problem=['''Implement k-means clustering with Lloyd's algorithm, starting from given centroids so that the result is
                    deterministic. Repeat: assign each point to its nearest centroid, then move each centroid to the mean of
                    its points, until no assignment changes or max_iter rounds have run. A centroid that loses all its points
                    stays where it was.'''],
        input='X: an (n, d) array; centroids: a (k, d) array of starting centroids; max_iter: 300 by default.',
        output='''A tuple (labels, centroids, inertia): an (n,) integer array, a (k, d) array, and the sum of squared distances
                  from each point to its centroid. The input centroids are not modified.''',
        examples=[('kmeans(X, X[:3].copy())', 'the labels and centroids of KMeans(init=X[:3], n_init=1, tol=0)')],
        starter=r'''
            import numpy as np


            def kmeans(X, centroids, max_iter=300):
                # your code here
                return np.zeros(len(X), dtype=int), centroids, 0.0
        ''',
        tests=r'''
            import numpy as np
            from sklearn.cluster import KMeans
            from sklearn.datasets import make_blobs

            X, _ = make_blobs(n_samples=300, centers=4, cluster_std=1.5, random_state=2)
            start = X[[0, 1, 2, 3]].copy()
            before = start.copy()
            labels, centroids, inertia = kmeans(X, start)
            ref = KMeans(n_clusters=4, init=start, n_init=1, tol=0.0, max_iter=300, algorithm="lloyd").fit(X)
            assert (labels == ref.labels_).all(), "labels differ from scikit-learn"
            assert np.allclose(centroids, ref.cluster_centers_) and np.isclose(inertia, ref.inertia_)
            assert np.array_equal(start, before), "the starting centroids must not be modified"
            far = np.array([[0.0, 0.0], [1.0, 0.0], [100.0, 100.0]])
            pts = np.array([[0.0, 0.1], [0.9, 0.0], [1.1, 0.1]])
            labels, centroids, _ = kmeans(pts, far)
            assert np.allclose(centroids[2], [100.0, 100.0]), "an empty cluster keeps its centroid"
            assert list(labels) == [0, 1, 1]
            print("all tests passed")
        ''',
        hints=['Squared distances between all points and all centroids: ((X[:, None, :] - C[None, :, :]) ** 2).sum(axis=2).',
               'labels = distances.argmin(axis=1); stop when the new labels equal the previous ones.',
               'Update with a loop over clusters, skipping any cluster with no points; copy the centroids first.'],
        edge_cases=['A cluster that becomes empty.', 'Convergence in the first round.', 'Points equidistant from two centroids.'],
        solution=r'''
            import numpy as np


            def kmeans(X, centroids, max_iter=300):
                X = np.asarray(X, float)
                C = np.array(centroids, dtype=float)                 # a copy
                labels = None
                for _ in range(max_iter):
                    d = ((X[:, None, :] - C[None, :, :]) ** 2).sum(axis=2)
                    new = d.argmin(axis=1)
                    if labels is not None and (new == labels).all():
                        break
                    labels = new
                    for j in range(len(C)):
                        members = X[labels == j]
                        if len(members):
                            C[j] = members.mean(axis=0)
                d = ((X - C[labels]) ** 2).sum()
                return labels, C, float(d)
        ''',
        explanation=['''Each step can only lower the inertia: assigning points to the nearest centroid cannot increase any
                        distance, and the mean is the point that minimises squared distances to a group. The algorithm
                        therefore stops, but at a local minimum that depends on the start, which is why libraries run it from
                        several starts.''',
                     '''Empty clusters are where implementations differ: scikit-learn moves an empty centroid to a distant
                        point, this version keeps it in place. The comparison with scikit-learn uses data where no cluster
                        empties, so both rules agree.'''],
        references=[('sklearn-clustering', 'K-means'), ('isl', 'Section 12.4.1: K-means clustering')],
        courses=['unsupervised'], requires=['Python 3.10 or newer', 'NumPy', 'scikit-learn (for the tests only)'],
    ),
    # ------------------------------------------------------------------ Deep learning
    challenge(
        id='dl-softmax-cross-entropy', title='Softmax and cross-entropy that never overflow', subject='deep-learning',
        level='Beginner', minutes=25,
        summary='Implement row-wise softmax and mean cross-entropy that stay finite for any logits.',
        problem=['''Implement softmax over the last axis of a batch of logits, and the mean cross-entropy loss given the index of
                    the correct class for each row. Both must work for logits as large as 1000, where a naive exp
                    overflows.'''],
        input='z: an (n, k) array of logits; y: n integer class indices.',
        output='softmax(z) returns an (n, k) array whose rows sum to 1; cross_entropy(z, y) returns a float.',
        examples=[('cross_entropy(np.array([[2.0, 1.0, 0.0]]), np.array([0]))', '0.4076')],
        starter=r'''
            import numpy as np


            def softmax(z):
                return np.exp(z) / np.exp(z).sum(axis=-1, keepdims=True)


            def cross_entropy(z, y):
                return float(-np.log(softmax(z)[np.arange(len(y)), y]).mean())
        ''',
        tests=r'''
            import warnings
            import numpy as np

            warnings.simplefilter("error")                   # an overflow warning counts as a failure
            p = softmax(np.array([[1000.0, 1000.0], [0.0, np.log(3.0)]]))
            assert np.allclose(p, [[0.5, 0.5], [0.25, 0.75]])
            assert np.isclose(cross_entropy(np.array([[2.0, 1.0, 0.0]]), np.array([0])), 0.4076, atol=1e-4)
            z = np.random.default_rng(0).normal(size=(5, 4))
            assert np.allclose(softmax(z), softmax(z + 100.0)), "softmax ignores a constant added to every logit"
            assert np.allclose(softmax(z).sum(axis=1), 1.0)
            assert np.isclose(cross_entropy(np.zeros((3, 10)), np.array([0, 4, 9])), np.log(10)), "uniform logits give log k"
            assert np.isclose(cross_entropy(np.array([[1000.0, 0.0]]), np.array([1])), 1000.0), "a confident mistake costs 1000"
            print("all tests passed")
        ''',
        hints=['Subtracting the row maximum from every logit changes nothing mathematically and keeps exp() at most 1.',
               '''For the loss, use log softmax(z)_y = z_y - logsumexp(z): compute logsumexp as m + log(sum(exp(z - m))) with
                  m the row maximum, instead of taking the log of a probability that may have underflowed to 0.'''],
        edge_cases=['Logits of 1000.', 'A confident wrong prediction, where the probability of the true class underflows.',
                    'Uniform logits.', 'A constant shift of all logits.'],
        solution=r'''
            import numpy as np


            def softmax(z):
                e = np.exp(z - z.max(axis=-1, keepdims=True))
                return e / e.sum(axis=-1, keepdims=True)


            def cross_entropy(z, y):
                m = z.max(axis=-1, keepdims=True)
                log_sum = (m + np.log(np.exp(z - m).sum(axis=-1, keepdims=True))).ravel()
                return float((log_sum - z[np.arange(len(y)), y]).mean())
        ''',
        explanation=['''Softmax is unchanged by adding a constant to every logit, so subtracting the maximum is free and keeps
                        every exponent at most 0.''',
                     '''The loss needs more than a stable softmax: when the true class has probability e^-1000, the
                        probability underflows to 0 and its log is minus infinity. Working with log-probabilities directly,
                        as PyTorch's cross_entropy does, gives the exact answer, 1000.'''],
        references=[('dl-book', 'Section 4.1: overflow and underflow'), ('d2l', 'Softmax regression implementation')],
        courses=['deep-learning'], requires=['Python 3.10 or newer', 'NumPy'],
    ),
    challenge(
        id='dl-conv2d', title='A convolution layer\'s forward pass', subject='deep-learning', level='Intermediate',
        minutes=40,
        summary='Implement two-dimensional cross-correlation with stride and zero padding.',
        problem=['''Implement the forward pass of a single-channel convolution layer, which, as in every deep learning library,
                    computes a cross-correlation: the kernel slides over the input without being flipped. Support a stride and
                    symmetric zero padding.'''],
        input='x: an (H, W) array; w: a (kh, kw) kernel; stride >= 1; padding >= 0.',
        output='''An array of shape ((H + 2p - kh) // s + 1, (W + 2p - kw) // s + 1), where p is the padding and s the
                  stride.''',
        examples=[('conv2d(np.arange(16.0).reshape(4, 4), np.ones((2, 2)), stride=2)', '[[10, 18], [42, 50]]')],
        starter=r'''
            import numpy as np


            def conv2d(x, w, stride=1, padding=0):
                # your code here
                return x
        ''',
        tests=r'''
            import numpy as np
            from scipy.signal import correlate2d

            x = np.arange(16.0).reshape(4, 4)
            assert np.array_equal(conv2d(x, np.ones((2, 2)), stride=2), [[10, 18], [42, 50]])
            rng = np.random.default_rng(0)
            x, w = rng.normal(size=(7, 9)), rng.normal(size=(3, 2))
            assert np.allclose(conv2d(x, w), correlate2d(x, w, mode="valid")), "stride 1 is cross-correlation"
            assert np.allclose(conv2d(x, w, stride=2), correlate2d(x, w, mode="valid")[::2, ::2])
            padded = conv2d(x, w, padding=1)
            assert padded.shape == (7, 10)
            assert np.allclose(padded, correlate2d(np.pad(x, 1), w, mode="valid"))
            assert conv2d(x, w, stride=3, padding=2).shape == ((7 + 4 - 3) // 3 + 1, (9 + 4 - 2) // 3 + 1)
            assert np.array_equal(conv2d(x, np.array([[1.0]])), x), "a 1 x 1 kernel of 1 is the identity"
            print("all tests passed")
        ''',
        hints=['np.pad(x, padding) adds zeros on every side.',
               'Compute the output shape first, then loop over output positions i, j; the window starts at (i * stride, j * stride).',
               'Each output value is (window * w).sum(). Loops are fine here; libraries vectorise with im2col.'],
        edge_cases=['Strides that do not divide the input evenly.', 'Non-square kernels.', 'Padding.',
                    'A 1 x 1 kernel.'],
        solution=r'''
            import numpy as np


            def conv2d(x, w, stride=1, padding=0):
                x = np.pad(np.asarray(x, float), padding)
                kh, kw = w.shape
                out_h = (x.shape[0] - kh) // stride + 1
                out_w = (x.shape[1] - kw) // stride + 1
                out = np.empty((out_h, out_w))
                for i in range(out_h):
                    for j in range(out_w):
                        r, c = i * stride, j * stride
                        out[i, j] = (x[r:r + kh, c:c + kw] * w).sum()
                return out
        ''',
        explanation=['''The output-size formula is the one to memorise: padding adds 2p, the kernel removes k - 1, and the
                        stride keeps every s-th position, rounding down. When the stride does not divide evenly, the last
                        columns are simply never covered.''',
                     '''Deep learning libraries call this convolution, but it is cross-correlation; since the kernel is
                        learned, flipping it would change nothing but the learned values.'''],
        references=[('cs231n-cnn', 'Convolutional layer'), ('d2l', 'Convolutions for images')],
        courses=['deep-learning'], requires=['Python 3.10 or newer', 'NumPy', 'SciPy (for the tests only)'],
    ),
    challenge(
        id='dl-causal-attention', title='Causal self-attention', subject='deep-learning', level='Advanced', minutes=45,
        summary='Implement scaled dot-product attention with a causal mask, stable for large scores.',
        problem=['''Implement scaled dot-product attention for one sequence: softmax(QK^T / sqrt(d)) V, where position i may only
                    attend to positions 0 to i. Return both the output and the attention weights. It must stay finite when the
                    scores are very large.'''],
        input='Q, K: (T, d) arrays; V: a (T, d_v) array.',
        output='A tuple (output, weights) with shapes (T, d_v) and (T, T); weights above the diagonal are exactly 0.',
        examples=[('Q = K = zeros((T, d))', 'output row i is the mean of V[0] to V[i]')],
        starter=r'''
            import numpy as np


            def causal_attention(Q, K, V):
                # your code here
                T = len(Q)
                weights = np.full((T, T), 1.0 / T)
                return weights @ V, weights
        ''',
        tests=r'''
            import numpy as np

            rng = np.random.default_rng(0)
            Q, K, V = rng.normal(size=(5, 4)), rng.normal(size=(5, 4)), rng.normal(size=(5, 3))
            out, weights = causal_attention(Q, K, V)
            assert out.shape == (5, 3) and weights.shape == (5, 5)
            assert np.allclose(weights.sum(axis=1), 1.0)
            assert (weights[np.triu_indices(5, k=1)] == 0).all(), "no attention to future positions"
            assert np.allclose(out[0], V[0]), "the first position can only see itself"
            zero_out, _ = causal_attention(np.zeros((4, 2)), np.zeros((4, 2)), V[:4])
            assert np.allclose(zero_out, np.cumsum(V[:4], axis=0) / np.arange(1, 5)[:, None]), "equal scores give running means"
            _, w2 = causal_attention(np.array([[1.0, 0.0], [1.0, 0.0]]), np.array([[1.0, 0.0], [0.0, 1.0]]), np.eye(2))
            assert np.isclose(w2[1, 0], 0.6698, atol=1e-4), "scores must be divided by sqrt(d)"
            big_out, big_w = causal_attention(Q * 1000, K * 1000, V)
            assert np.isfinite(big_out).all() and np.isfinite(big_w).all(), "large scores must not overflow"
            print("all tests passed")
        ''',
        hints=['Scores: Q @ K.T / np.sqrt(d). np.triu(np.ones((T, T), dtype=bool), k=1) marks the future.',
               'Set masked scores to -np.inf before the softmax: exp(-inf) is exactly 0.',
               'Subtract each row\'s maximum before exponentiating; the diagonal is never masked, so every row has a finite maximum.'],
        edge_cases=['The first position.', 'Equal scores everywhere.', 'Very large scores.',
                    'd_v different from d.'],
        solution=r'''
            import numpy as np


            def causal_attention(Q, K, V):
                T, d = Q.shape
                scores = Q @ K.T / np.sqrt(d)
                scores = np.where(np.triu(np.ones((T, T), dtype=bool), k=1), -np.inf, scores)
                e = np.exp(scores - scores.max(axis=1, keepdims=True))
                weights = e / e.sum(axis=1, keepdims=True)
                return weights @ V, weights
        ''',
        explanation=['''Masking with minus infinity before the softmax, rather than zeroing weights afterwards, keeps each row a
                        proper probability distribution over the allowed positions.''',
                     '''The test with zero queries and keys is a useful sanity check for any attention code: with equal
                        scores, causal attention reduces to a running mean, which is easy to compute independently.'''],
        references=[('attention-paper', 'Section 3.2.1: scaled dot-product attention'), ('d2l', 'Attention scoring functions')],
        courses=['deep-learning'], requires=['Python 3.10 or newer', 'NumPy'],
    ),
    # ------------------------------------------------------------------ Data engineering
    challenge(
        id='de-validate-deliveries', title='Validate delivery records', subject='data-engineering', level='Beginner',
        minutes=30,
        summary='Split incoming delivery records into valid rows and a precise list of errors.',
        problem=['''A rice cooperative receives delivery records from several weighing stations. Before loading them, check every
                    record and report each problem with its row number and field, instead of failing on the first one.''',
                 '''Rules: id is a non-empty string, unique in the batch (a repeated id is an error on the later row);
                    weight_kg is a number greater than 0, and booleans are not numbers; date is a valid YYYY-MM-DD date;
                    cooperative is a non-empty string after stripping spaces.'''],
        input='rows: a list of dicts, possibly with missing keys.',
        output='''A tuple (valid, errors). valid lists the records with no error, in their original order. errors lists
                  (row_number, field, message) tuples, row numbers starting at 1, ordered by row and, within a row, in the
                  field order id, weight_kg, date, cooperative.''',
        examples=[('validate([{"id": "D2", "weight_kg": -3, "date": "2026-03-01", "cooperative": "Tekane"}])',
                   '([], [(1, "weight_kg", "must be a number greater than 0")])')],
        starter=r'''
            import datetime


            def validate(rows):
                # your code here
                return rows, []
        ''',
        tests=r'''
            rows = [
                {"id": "D1", "weight_kg": 120.5, "date": "2026-03-01", "cooperative": "Tekane"},
                {"id": "D2", "weight_kg": -3, "date": "2026-03-01", "cooperative": "Tekane"},
                {"id": "D3", "weight_kg": "80", "date": "2026-02-30", "cooperative": "Rosso"},
                {"weight_kg": 50, "date": "2026-03-02", "cooperative": "  "},
                {"id": "D5", "weight_kg": 75, "date": "2026-03-03", "cooperative": "Boghé"},
                {"id": "D1", "weight_kg": 60, "date": "2026-03-04", "cooperative": "Tekane"},
                {"id": "D7", "weight_kg": True, "date": "20260305", "cooperative": "Tekane"},
            ]
            valid, errors = validate(rows)
            assert valid == [rows[0], rows[4]]
            assert [(r, f) for r, f, _ in errors] == [(2, "weight_kg"), (3, "weight_kg"), (3, "date"), (4, "id"),
                                                      (4, "cooperative"), (6, "id"), (7, "weight_kg"), (7, "date")], errors
            assert all(isinstance(m, str) and m for _, _, m in errors), "every error needs a message"
            assert validate([]) == ([], [])
            print("all tests passed")
        ''',
        hints=['Check one field at a time with its own small rule, appending to errors as you go; a row is valid if it added none.',
               'isinstance(v, bool) must be tested before isinstance(v, (int, float)), because True is an int in Python.',
               '''datetime.date.fromisoformat raises ValueError for 2026-02-30; also require a length of 10, since recent Python
                  versions accept other ISO forms such as 20260305.''',
               'Keep a set of ids seen so far to detect duplicates.'],
        edge_cases=['A missing key.', 'A number written as a string.', 'An impossible date such as 30 February.',
                    'A boolean where a number is expected.', 'A name made only of spaces.', 'A duplicate id.'],
        solution=r'''
            import datetime


            def validate(rows):
                valid, errors, seen = [], [], set()
                for number, row in enumerate(rows, start=1):
                    problems = []
                    rid = row.get("id")
                    if not isinstance(rid, str) or not rid:
                        problems.append(("id", "must be a non-empty string"))
                    elif rid in seen:
                        problems.append(("id", f"duplicate id {rid}"))
                    weight = row.get("weight_kg")
                    if isinstance(weight, bool) or not isinstance(weight, (int, float)) or weight <= 0:
                        problems.append(("weight_kg", "must be a number greater than 0"))
                    date = row.get("date")
                    try:
                        if not isinstance(date, str) or len(date) != 10:
                            raise ValueError
                        datetime.date.fromisoformat(date)
                    except ValueError:
                        problems.append(("date", "must be a valid YYYY-MM-DD date"))
                    coop = row.get("cooperative")
                    if not isinstance(coop, str) or not coop.strip():
                        problems.append(("cooperative", "must be a non-empty name"))
                    if isinstance(rid, str) and rid:
                        seen.add(rid)
                    errors += [(number, field, message) for field, message in problems]
                    if not problems:
                        valid.append(row)
                return valid, errors
        ''',
        explanation=['''Collecting every problem, rather than raising on the first, lets the station fix a whole batch at once,
                        and row numbers and field names make each error actionable.''',
                     '''The rules are data contracts written as code. In a pipeline the same checks belong at the boundary
                        where data enters, with invalid rows quarantined in their own table rather than silently dropped.'''],
        references=[('dbt-data-tests', 'Data tests'), ('pydantic-models', 'Models and validation')],
        courses=['data-platforms', 'python-craft'], requires=['Python 3.10 or newer'],
    ),
    challenge(
        id='de-upsert-latest', title='Idempotent upserts from an event feed', subject='data-engineering',
        level='Intermediate', minutes=35,
        summary='Apply change events that arrive late, twice or out of order, and always reach the same state.',
        problem=['''A logistics feed sends the full current state of a shipment whenever it changes. Events can arrive late,
                    twice, or out of order. Apply a batch of events to a table so that each shipment ends with the state of its
                    newest event, where newer means a later updated_at or, for equal times, a higher seq. Applying the same
                    batch again, or the batch in any order, must give the same table.'''],
        input='''table: a dict from id to row, where a row holds the state fields plus updated_at and seq. changes: a list of
                 dicts with id, updated_at (ISO text), seq (int) and data (the full state).''',
        output='''A new table; the input table and changes are not modified. A row is data plus updated_at and seq.''',
        examples=[('an event for S1 stamped 08:30 arriving after one stamped 09:00', 'ignored: the 09:00 state stays')],
        starter=r'''
            def apply_changes(table, changes):
                result = dict(table)
                for change in changes:
                    result[change["id"]] = {**change["data"], "updated_at": change["updated_at"], "seq": change["seq"]}
                return result
        ''',
        tests=r'''
            import copy

            table = {"S1": {"status": "packed", "updated_at": "2026-05-01T08:00", "seq": 1}}
            changes = [
                {"id": "S1", "updated_at": "2026-05-01T09:00", "seq": 2, "data": {"status": "shipped"}},
                {"id": "S2", "updated_at": "2026-05-01T09:30", "seq": 1, "data": {"status": "packed"}},
                {"id": "S1", "updated_at": "2026-05-01T08:30", "seq": 5, "data": {"status": "lost"}},
                {"id": "S2", "updated_at": "2026-05-01T09:30", "seq": 3, "data": {"status": "shipped"}},
                {"id": "S2", "updated_at": "2026-05-01T09:30", "seq": 3, "data": {"status": "shipped"}},
            ]
            before_table, before_changes = copy.deepcopy(table), copy.deepcopy(changes)
            result = apply_changes(table, changes)
            assert result == {"S1": {"status": "shipped", "updated_at": "2026-05-01T09:00", "seq": 2},
                              "S2": {"status": "shipped", "updated_at": "2026-05-01T09:30", "seq": 3}}, result
            assert table == before_table and changes == before_changes, "inputs must not be modified"
            assert apply_changes(result, changes) == result, "applying a batch twice changes nothing"
            assert apply_changes(table, changes[::-1]) == result, "the order of arrival does not matter"
            assert apply_changes({}, []) == {}
            print("all tests passed")
        ''',
        hints=['Compare versions as tuples: (updated_at, seq). ISO timestamps in one format compare correctly as text.',
               'Apply an event only if its version is strictly newer than the row\'s current version, or the row is new.',
               'Build each new row as a fresh dict, so that no row of the input table is shared with the result.'],
        edge_cases=['An exact duplicate event.', 'An old event arriving after a newer one.', 'Equal times with different seq.',
                    'An empty batch.'],
        solution=r'''
            def apply_changes(table, changes):
                result = {key: dict(row) for key, row in table.items()}
                for change in changes:
                    version = (change["updated_at"], change["seq"])
                    current = result.get(change["id"])
                    if current is None or version > (current["updated_at"], current["seq"]):
                        result[change["id"]] = {**change["data"], "updated_at": change["updated_at"], "seq": change["seq"]}
                return result
        ''',
        explanation=['''Keeping only the newest version makes the operation idempotent and independent of order, the two
                        properties that let a pipeline retry or replay a batch safely. SQL databases express the same rule as
                        an upsert with a condition, INSERT ... ON CONFLICT DO UPDATE ... WHERE excluded.version > version.''',
                     '''It works because each event carries the full state. With partial updates, a late event could no longer
                        be ignored safely, and versions would have to be kept per field; that is why change feeds usually
                        send whole rows. Deletions need the same care: a deleted row must leave a tombstone with its version,
                        or a late older event would bring it back.'''],
        references=[('sqlite-upsert', 'UPSERT'), ('ddia', 'Chapter 11: stream processing')],
        courses=['data-platforms'], requires=['Python 3.10 or newer'],
    ),
    challenge(
        id='de-watermark-windows', title='Windows, watermarks and late events', subject='data-engineering',
        level='Advanced', minutes=50,
        summary='Count events in tumbling windows, accepting late events until the watermark closes their window.',
        problem=['''Sensors on a solar mini-grid send readings stamped with the time they were measured, but the network delivers
                    them out of order. Count readings in tumbling windows of size seconds: the window of an event at time t
                    starts at t - t % size. Process events in arrival order with a watermark, the largest event time seen so
                    far minus the allowed lateness, starting at minus infinity. Before updating the watermark, drop an event if
                    its window has already closed, that is if window start + size <= watermark; otherwise count it. Then
                    update the watermark.'''],
        input='events: a list of non-negative integer event times in arrival order; size and lateness: integers.',
        output='''A tuple (counts, dropped): counts maps each window start to its number of accepted events; dropped lists the
                  dropped event times in arrival order.''',
        examples=[('window_counts([1, 12, 3, 25, 8, 14, 31, 22], size=10, lateness=5)',
                   '({0: 2, 10: 1, 20: 2, 30: 1}, [8, 14])')],
        starter=r'''
            def window_counts(events, size, lateness):
                counts = {}
                for t in events:
                    start = t - t % size
                    counts[start] = counts.get(start, 0) + 1
                return counts, []
        ''',
        tests=r'''
            events = [1, 12, 3, 25, 8, 14, 31, 22]
            assert window_counts(events, 10, 5) == ({0: 2, 10: 1, 20: 2, 30: 1}, [8, 14])
            assert window_counts(events, 10, 0) == ({0: 1, 10: 1, 20: 1, 30: 1}, [3, 8, 14, 22]), "no lateness allowed"
            assert window_counts(events, 10, 100) == ({0: 3, 10: 2, 20: 2, 30: 1}, []), "generous lateness keeps everything"
            assert window_counts([10, 19, 20], 10, 0) == ({10: 2, 20: 1}, []), "a window includes its start, not its end"
            assert window_counts([], 10, 5) == ({}, [])
            print("all tests passed")
        ''',
        hints=['Keep the watermark in a variable initialised to float("-inf").',
               'For each event: compute its window start, test start + size <= watermark, then count or drop it.',
               'Only after deciding, update the watermark to max(watermark, t - lateness).'],
        edge_cases=['No allowed lateness.', 'Lateness larger than any delay.', 'Events exactly on a window boundary.',
                    'An empty stream.'],
        solution=r'''
            def window_counts(events, size, lateness):
                counts, dropped = {}, []
                watermark = float("-inf")
                for t in events:
                    start = t - t % size
                    if start + size <= watermark:
                        dropped.append(t)
                    else:
                        counts[start] = counts.get(start, 0) + 1
                    watermark = max(watermark, t - lateness)
                return counts, dropped
        ''',
        explanation=['''A stream processor cannot wait for ever for late data. The watermark is its estimate of how far event
                        time has progressed: once it passes a window's end, the window's result is final and late events for it
                        are dropped, or in production sent to a side output for inspection.''',
                     '''The lateness setting trades completeness for latency: 0 drops half of this stream, 100 keeps everything
                        but delays every result by 100 seconds. Engines such as Spark Structured Streaming and Apache Flink
                        expose exactly this choice.'''],
        references=[('ddia', 'Chapter 11: reasoning about time'), ('spark-sql-guide', 'Structured Streaming: watermarking')],
        courses=['data-platforms'], requires=['Python 3.10 or newer'],
    ),
    # ------------------------------------------------------------------ MLOps
    challenge(
        id='mo-config-hash', title='A stable fingerprint for a training configuration', subject='mlops', level='Beginner',
        minutes=20,
        summary='Hash a configuration so that equal settings always give the same short identifier.',
        problem=['''To know which configuration produced which model, a team tags every run with a fingerprint of its settings.
                    Write a function that returns the first 12 hexadecimal characters of the SHA-256 hash of the
                    configuration's canonical JSON: keys sorted at every level, no spaces, UTF-8, and NaN or infinity
                    rejected.'''],
        input='config: a dict of JSON-compatible values, possibly nested.',
        output='''A 12-character lowercase hexadecimal string. A value JSON cannot represent, such as a set, raises TypeError;
                  NaN or infinity raises ValueError.''',
        examples=[('config_hash({"lr": 0.1, "model": {"depth": 3, "type": "tree"}})', '"cbe92ec7f336"')],
        starter=r'''
            import hashlib
            import json


            def config_hash(config):
                return hashlib.sha256(str(config).encode()).hexdigest()[:12]
        ''',
        tests=r'''
            assert config_hash({"lr": 0.1, "model": {"depth": 3, "type": "tree"}}) == "cbe92ec7f336"
            assert config_hash({"model": {"type": "tree", "depth": 3}, "lr": 0.1}) == "cbe92ec7f336", "key order is irrelevant"
            assert config_hash({"lr": 0.01, "model": {"depth": 3, "type": "tree"}}) != "cbe92ec7f336"
            assert config_hash({"layers": (64, 32)}) == config_hash({"layers": [64, 32]}), "tuples and lists are the same JSON"
            assert config_hash({"ville": "Kaédi"}) == config_hash({"ville": "Kaédi"}) and len(config_hash({})) == 12
            for bad, error in [({"cols": {"a", "b"}}, TypeError), ({"x": float("nan")}, ValueError)]:
                try:
                    config_hash(bad)
                except error:
                    pass
                else:
                    raise AssertionError(f"{bad} must raise {error.__name__}")
            print("all tests passed")
        ''',
        hints=['json.dumps(config, sort_keys=True, separators=(",", ":")) gives one canonical text for equal settings.',
               'Pass ensure_ascii=False and encode with UTF-8; pass allow_nan=False to reject NaN and infinity.',
               'hashlib.sha256(data).hexdigest()[:12].'],
        edge_cases=['Different key orders.', 'Nested dicts.', 'Tuples versus lists.', 'Non-ASCII text.',
                    'NaN, which is not equal to itself.', 'Values JSON cannot represent.'],
        solution=r'''
            import hashlib
            import json


            def config_hash(config):
                text = json.dumps(config, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
                return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
        ''',
        explanation=['''str(config) depends on insertion order, so two equal configurations can produce different hashes;
                        canonical JSON fixes the order, the spacing and the encoding.''',
                     '''Rejecting NaN matters because NaN is not equal to itself and is not valid JSON: a configuration
                        containing it cannot be compared or stored reliably. Twelve hex characters, 48 bits, make an
                        accidental collision between a team's runs vanishingly unlikely; keep the full hash for
                        security-sensitive uses.'''],
        references=[('py-hashlib', 'hashlib.sha256'), ('py-json', 'json.dumps: sort_keys and allow_nan')],
        courses=['mlops', 'models-in-production'], requires=['Python 3.10 or newer'],
    ),
    challenge(
        id='mo-psi-drift', title='Population stability index', subject='mlops', level='Intermediate', minutes=35,
        summary='Measure how far a feature\'s live distribution has drifted from its training distribution.',
        problem=['''Implement the population stability index used to monitor input drift, with bins defined by the reference
                    data, exactly as follows. Interior bin edges are np.unique(np.quantile(reference, q)) with
                    q = np.linspace(0, 1, bins + 1)[1:-1]; a value's bin is np.searchsorted(edges, value, side="right").
                    Compute the share of reference and current values in each bin, raise any share below 1e-6 to 1e-6, and
                    return the sum of (current - reference) * ln(current / reference), rounded to 4 decimals. Also write
                    drift_level: "stable" below 0.1, "moderate" below 0.25, "major" otherwise.'''],
        input='reference, current: sequences of numbers; bins: an integer, 10 by default.',
        output='psi returns a float rounded to 4 decimals; drift_level returns one of the three labels.',
        examples=[('psi(reference, reference)', '0.0'), ('drift_level(0.2661)', '"moderate"')],
        starter=r'''
            import numpy as np


            def psi(reference, current, bins=10):
                # your code here
                return 0.0


            def drift_level(value):
                return "stable"
        ''',
        tests=r'''
            import numpy as np

            rng = np.random.default_rng(0)
            reference = rng.normal(50, 10, 5000)
            shifted, changed, same = rng.normal(55, 10, 5000), rng.normal(65, 12, 5000), rng.normal(50, 10, 5000)
            assert psi(reference, reference) == 0.0
            assert psi(reference, shifted) == 0.2661, psi(reference, shifted)
            assert psi(reference, changed) == 1.5821, psi(reference, changed)
            assert psi(reference, same) < 0.02, "a new sample from the same distribution barely moves"
            counts = [1] * 50 + [2] * 30 + [3] * 20
            assert psi(counts, [1] * 20 + [2] * 30 + [3] * 50) == 0.5498, "repeated values give repeated edges"
            assert [drift_level(v) for v in (0.0, 0.09, 0.1, 0.24, 0.25, 1.6)] == [
                "stable", "stable", "moderate", "moderate", "major", "major"]
            print("all tests passed")
        ''',
        hints=['Quantiles of the reference put about the same share of it in every bin.',
               'np.bincount(indices, minlength=len(edges) + 1) / len(values) gives the shares, including empty bins.',
               'np.clip(shares, 1e-6, None) avoids dividing by zero or taking the log of zero.'],
        edge_cases=['Identical data.', 'Values outside the reference range, which fall in the outer bins.',
                    'Discrete data with repeated quantiles.', 'Empty bins in the current data.'],
        solution=r'''
            import numpy as np


            def psi(reference, current, bins=10):
                ref, cur = np.asarray(reference, float), np.asarray(current, float)
                edges = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)[1:-1]))
                r = np.bincount(np.searchsorted(edges, ref, side="right"), minlength=len(edges) + 1) / len(ref)
                c = np.bincount(np.searchsorted(edges, cur, side="right"), minlength=len(edges) + 1) / len(cur)
                r, c = np.clip(r, 1e-6, None), np.clip(c, 1e-6, None)
                return round(float(np.sum((c - r) * np.log(c / r))), 4)


            def drift_level(value):
                return "stable" if value < 0.1 else "moderate" if value < 0.25 else "major"
        ''',
        explanation=['''Each term (c - r) ln(c / r) is never negative, so the index grows with any change in shares, in either
                        direction. Open-ended outer bins catch values beyond anything seen in training, often the first sign
                        of a broken upstream feed.''',
                     '''The 0.1 and 0.25 thresholds are conventions from credit scoring, not laws: tune them on the history of
                        each feature, and remember that drift in an input says nothing by itself about the model's accuracy,
                        which needs labels to measure.'''],
        references=[('scipy-ks2samp', 'Two-sample Kolmogorov-Smirnov test, an alternative drift test'),
                    ('google-rules-ml', 'Rule 37: measure training-serving skew')],
        courses=['mlops', 'models-in-production'], requires=['Python 3.10 or newer', 'NumPy'],
    ),
    challenge(
        id='mo-promotion-gate', title='A promotion gate with slice checks', subject='mlops', level='Advanced', minutes=45,
        summary='Decide whether a candidate model may replace production, checking every evaluation slice.',
        problem=['''Before a new credit-risk model replaces the current one, an automated gate compares their evaluation
                    results overall and on slices such as rural and urban applicants. Write the gate.''',
                 '''Rules: both overall evaluations need at least min_samples examples, and the candidate's overall AUC must
                    beat production's by at least min_gain, comparing differences rounded to 6 decimals. Every production
                    slice must exist in the candidate's results. A slice with fewer than min_samples examples in either
                    evaluation is not assessed; every other slice may lose at most max_slice_drop of AUC.'''],
        input='''candidate, production: dicts {"overall": {"auc", "n"}, "slices": {name: {"auc", "n"}}}; min_gain=0.01;
                 max_slice_drop=0.02; min_samples=100.''',
        output='''A tuple (promote, failures, unassessed): promote is True only when failures is empty; failures lists messages
                  that each start with "overall:" or "<slice>:"; unassessed lists the names of slices skipped for size, in
                  alphabetical order.''',
        examples=[('a candidate 0.02 better overall whose rural AUC falls by 0.05',
                   '(False, ["rural: AUC fell from 0.760 to 0.710"], [])')],
        starter=r'''
            def should_promote(candidate, production, min_gain=0.01, max_slice_drop=0.02, min_samples=100):
                gain = candidate["overall"]["auc"] - production["overall"]["auc"]
                return gain >= min_gain, [], []
        ''',
        tests=r'''
            import copy

            production = {"overall": {"auc": 0.80, "n": 5000},
                          "slices": {"rural": {"auc": 0.76, "n": 800}, "urban": {"auc": 0.82, "n": 4200},
                                     "nomadic": {"auc": 0.70, "n": 40}}}
            good = {"overall": {"auc": 0.82, "n": 5000},
                    "slices": {"rural": {"auc": 0.75, "n": 800}, "urban": {"auc": 0.85, "n": 4200},
                               "nomadic": {"auc": 0.50, "n": 40}}}
            assert should_promote(good, production) == (True, [], ["nomadic"])

            def names(result):
                return [message.split(":")[0] for message in result[1]]

            worse_rural = copy.deepcopy(good)
            worse_rural["slices"]["rural"]["auc"] = 0.71
            result = should_promote(worse_rural, production)
            assert result[0] is False and names(result) == ["rural"], result
            small_gain = copy.deepcopy(good)
            small_gain["overall"]["auc"] = 0.805
            assert names(should_promote(small_gain, production)) == ["overall"]
            exact_gain = copy.deepcopy(good)
            exact_gain["overall"]["auc"] = 0.81
            assert should_promote(exact_gain, production)[0], "a gain of exactly min_gain is enough"
            missing = copy.deepcopy(good)
            del missing["slices"]["urban"]
            assert names(should_promote(missing, production)) == ["urban"]
            tiny = copy.deepcopy(good)
            tiny["overall"]["n"] = 50
            assert "overall" in names(should_promote(tiny, production))
            print("all tests passed")
        ''',
        hints=['Collect failures in a list as you check each rule; decide at the end with promote = not failures.',
               'round(candidate_auc - production_auc, 6) >= min_gain avoids failing on a gain of 0.009999999999.',
               'Loop over sorted(production["slices"]) so that messages and skipped slices come out in a stable order.'],
        edge_cases=['A gain exactly equal to the threshold.', 'A slice missing from the candidate.', 'Small slices.',
                    'An overall evaluation that is too small.', 'Several failures at once.'],
        solution=r'''
            def should_promote(candidate, production, min_gain=0.01, max_slice_drop=0.02, min_samples=100):
                failures, unassessed = [], []
                cand, prod = candidate["overall"], production["overall"]
                if min(cand["n"], prod["n"]) < min_samples:
                    failures.append(f"overall: fewer than {min_samples} evaluation examples")
                gain = round(cand["auc"] - prod["auc"], 6)
                if gain < min_gain:
                    failures.append(f"overall: AUC gain {gain:.3f} is below {min_gain}")
                for name in sorted(production["slices"]):
                    p = production["slices"][name]
                    c = candidate["slices"].get(name)
                    if c is None:
                        failures.append(f"{name}: missing from the candidate's evaluation")
                    elif min(c["n"], p["n"]) < min_samples:
                        unassessed.append(name)
                    elif round(p["auc"] - c["auc"], 6) > max_slice_drop:
                        failures.append(f"{name}: AUC fell from {p['auc']:.3f} to {c['auc']:.3f}")
                return not failures, failures, unassessed
        ''',
        explanation=['''An overall improvement can hide a regression for a group: here the rural slice is a fifth of
                        applicants, and an AUC drop there would go unnoticed in the overall figure. Checking every slice, and
                        failing when a slice is missing, makes the gate fail safe.''',
                     '''Small slices are reported as unassessed rather than silently passed: their AUC is too noisy to judge,
                        and a person, not the gate, should decide whether a 40-person group needs a dedicated evaluation.'''],
        references=[('fairlearn-assess', 'Assessment: disaggregated metrics'), ('mlflow-registry', 'Model registry workflows')],
        courses=['mlops', 'models-in-production'], requires=['Python 3.10 or newer'],
    ),
]
