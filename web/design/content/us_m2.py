"""Unsupervised Learning, module 2: PCA, dimensionality reduction in practice and anomaly detection."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('us-m2', 'Reducing and Detecting')

L4 = lesson(
    'us-l4', 'Principal Component Analysis', 'us-m2',
    objectives=[
        'Explain principal components as the directions of greatest variance, and compute them from the covariance matrix',
        'Relate eigenvalues to explained variance and choose how many components to keep',
        'Interpret component loadings and explain why standardisation changes the result',
        'Project data onto components and reconstruct it, and measure what is lost',
    ],
    prerequisites=[
        'Mathematics for ML: matrices, eigenvalues and eigenvectors',
        'Module 1 of this course',
    ],
    references=[
        ('sklearn-decomposition', '2.5.1 Principal component analysis (PCA)'),
        ('isl', 'Section 12.2, Principal components analysis'),
        ('esl', 'Section 14.5.1, Principal components'),
        ('mml-book', 'Chapter 10, Dimensionality reduction with principal component analysis'),
    ],
    blocks=[
        P('''Real datasets often have many features that move together. Rainfall and vegetation rise and fall together;
           the 64 pixels of a handwritten digit are far from independent; a dozen chemical measurements of a wine
           reflect a few underlying properties. Principal component analysis, PCA, finds new axes for the data, ordered
           so that the first captures as much of the variation as possible, the second as much of what remains while
           being uncorrelated with the first, and so on. Keeping the first few axes compresses the data with the least
           possible loss of variance, makes it possible to plot many-dimensional data in two, removes the correlations
           that trouble some models, and filters out noise. Mathematics for ML introduced eigenvectors; this lesson
           shows them at work.'''),
        H('The idea in two dimensions'),
        P('''Imagine 200 grazing areas in southern Mauritania, each described by its seasonal rainfall and a satellite
           vegetation index. The two are strongly correlated, so the points form an elongated cloud. Most of the
           variation runs along the long axis of the cloud, from dry and bare to wet and green; very little runs across
           it. PCA finds those two directions. The first principal component points along the long axis; the second is
           perpendicular to it. Describing each area by its position along the first axis alone loses only the small
           variation across the cloud. The data here are synthetic, generated for teaching.'''),
        H('Components from the covariance matrix'),
        P('''For standardised data, the covariance matrix holds the variance of each feature on its diagonal and the
           covariances between features elsewhere. Its eigenvectors are the principal directions, and each eigenvalue is
           the variance of the data along its eigenvector. Because the covariance matrix is symmetric, its eigenvectors
           are perpendicular, so the new axes form a rotation of the old ones.'''),
        F(r'\Sigma = \frac{1}{n-1} Z^\top Z, \qquad \Sigma v_j = \lambda_j v_j, \qquad \text{share}_j = \frac{\lambda_j}{\sum_k \lambda_k}',
          (r'Z', 'the centred (here standardised) data matrix, n rows by p features'),
          (r'\Sigma', 'the p × p covariance matrix'),
          (r'v_j, \lambda_j', 'the j-th eigenvector (principal direction) and its eigenvalue (variance along it)'),
          (r'\text{share}_j', 'the proportion of total variance explained by component j')),
        CODE('python', '''
            import numpy as np
            from sklearn.decomposition import PCA
            from sklearn.preprocessing import StandardScaler

            rng = np.random.default_rng(600)
            rain = rng.normal(250, 60, 200)                              # seasonal rainfall, mm
            ndvi = 0.1 + 0.0012 * rain + rng.normal(0, 0.04, 200)        # vegetation index
            Z = StandardScaler().fit_transform(np.column_stack([rain, ndvi]))
            cov = np.cov(Z, rowvar=False)
            values, vectors = np.linalg.eigh(cov)
            order = np.argsort(values)[::-1]                             # largest eigenvalue first
            values, vectors = values[order], vectors[:, order]
            print("covariance matrix:\\n", cov.round(3))
            print("eigenvalues", values.round(3), "share of variance", (values / values.sum()).round(3))
            print("eigenvectors (columns):\\n", vectors.round(3))
            ''', result='''
            covariance matrix:
             [[1.005 0.9  ]
             [0.9   1.005]]
            eigenvalues [1.905 0.105] share of variance [0.948 0.052]
            eigenvectors (columns):
             [[-0.707  0.707]
             [-0.707 -0.707]]
            ''', run=True, chain=True),
        P('''The diagonal shows 1.005 rather than 1 because StandardScaler divides by n while np.cov divides by n - 1, a
           detail with no practical consequence. The correlation between rainfall and vegetation is 0.9. The first
           eigenvector, (-0.707, -0.707), points along the diagonal where both features rise together, and its
           eigenvalue, 1.905, says that 94.8% of the total variance lies in that direction. The second eigenvector is
           perpendicular, and carries only 5.2%. np.linalg.eigh is the right function for symmetric matrices; it returns
           eigenvalues in ascending order, so they are reversed.'''),
        CODE('python', '''
            pca = PCA().fit(Z)
            print("scikit-learn variances", pca.explained_variance_.round(3), "ratios", pca.explained_variance_ratio_.round(3))
            print("components (rows):\\n", pca.components_.round(3))
            scores = pca.transform(Z)
            print("variance of each score", scores.var(axis=0, ddof=1).round(3),
                  f"correlation between scores {abs(np.corrcoef(scores.T)[0, 1]):.6f}")
            ''', result='''
            scikit-learn variances [1.905 0.105] ratios [0.948 0.052]
            components (rows):
             [[ 0.707  0.707]
             [-0.707  0.707]]
            variance of each score [1.905 0.105] correlation between scores 0.000000
            ''', run=True, chain=True),
        P('''scikit-learn agrees, with components stored as rows rather than columns, and with the first component's sign
           flipped. An eigenvector multiplied by -1 is still an eigenvector, so the sign of a component is arbitrary and
           can change between libraries or versions; never interpret a sign without looking at the loadings. The
           transformed values, called scores, have exactly the eigenvalues as variances and are uncorrelated with each
           other: PCA has turned two correlated features into two uncorrelated ones, ordered by importance.
           scikit-learn actually computes PCA with a singular value decomposition of the centred data, which gives the
           same answer more accurately than forming the covariance matrix.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fig, ax = plt.subplots(figsize=(5.6, 5.6))
            ax.scatter(Z[:, 0], Z[:, 1], s=12, color="#0072B2", alpha=0.6)
            for length, direction, colour, name in zip(np.sqrt(pca.explained_variance_), pca.components_,
                                                       ["#D55E00", "#009E73"], ["PC1", "PC2"]):
                ax.annotate("", xy=2 * length * direction, xytext=(0, 0),
                            arrowprops=dict(arrowstyle="->", color=colour, linewidth=2.5))
                ax.text(*(2.3 * length * direction), name, color="#1F2937", fontsize=12)
            ax.set_xlabel("rainfall (standardised)")
            ax.set_ylabel("vegetation index (standardised)")
            ax.set_aspect("equal")
            ''', result='', run=True, chain=True, figure='us-pca-axes'),
        FIG('us-pca-axes', 'A scatter of 200 points forming a narrow cloud along the diagonal from lower left to upper right. A long orange arrow labelled PC1 points from the centre along the diagonal; a short green arrow labelled PC2 points across it, perpendicular.',
            '''Standardised rainfall against vegetation index for 200 synthetic grazing areas. Each arrow is a principal
               component, drawn two standard deviations long: PC1 runs along the cloud and carries 95% of the variance,
               PC2 runs across it and carries 5%.'''),
        H('Standardise first, usually'),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from sklearn.datasets import load_wine
            from sklearn.decomposition import PCA
            from sklearn.preprocessing import StandardScaler

            wine = load_wine(as_frame=True).data
            print("raw:         ", PCA().fit(wine).explained_variance_ratio_[:3].round(4))
            pca_w = PCA().fit(StandardScaler().fit_transform(wine))
            print("standardised:", pca_w.explained_variance_ratio_[:5].round(3))
            print("cumulative:  ", np.cumsum(pca_w.explained_variance_ratio_)[:5].round(3))
            ''', result='''
            raw:          [9.981e-01 1.700e-03 1.000e-04]
            standardised: [0.362 0.192 0.111 0.071 0.066]
            cumulative:   [0.362 0.554 0.665 0.736 0.802]
            ''', run=True, chain=True),
        P('''On the raw wine measurements, the first component explains 99.8% of the variance, which sounds impressive and
           means nothing: proline is measured in the hundreds and has a variance thousands of times larger than any other
           feature, so the first component is essentially proline alone. PCA maximises variance, and variance depends on
           units. After standardising, the first component explains 36%, the first two 55% and the first five 80%, a
           more honest picture of 13 related measurements. Standardise when features are in different units. Leave the
           data unscaled when all features share a unit and their spread is meaningful, such as pixel intensities.'''),
        H('Reading the loadings'),
        CODE('python', '''
            loadings = pd.DataFrame(pca_w.components_[:2].T, index=wine.columns, columns=["PC1", "PC2"])
            print(loadings.sort_values("PC1").round(2).to_string())
            ''', result='''
                                           PC1   PC2
            nonflavanoid_phenols         -0.30  0.03
            malic_acid                   -0.25  0.22
            alcalinity_of_ash            -0.24 -0.01
            color_intensity              -0.09  0.53
            ash                          -0.00  0.32
            magnesium                     0.14  0.30
            alcohol                       0.14  0.48
            proline                       0.29  0.36
            hue                           0.30 -0.28
            proanthocyanins               0.31  0.04
            od280/od315_of_diluted_wines  0.38 -0.16
            total_phenols                 0.39  0.07
            flavanoids                    0.42 -0.00
            ''', run=True, chain=True),
        P('''Each component is a weighted sum of the standardised features, and the weights are its loadings. The first
           component puts large positive weights on flavanoids, total phenols, the OD280 ratio and proanthocyanins, and
           negative weights on non-flavanoid phenols and malic acid: it is roughly a phenolic-content axis. The second is
           dominated by colour intensity, alcohol, proline and ash: roughly an intensity or body axis. Names like these
           are interpretations, useful when loadings cluster cleanly and dangerous when they do not. Components are
           built to explain variance, not to be meaningful, and later components are often mixtures nobody can name.'''),
        H('How many components?'),
        CODE('python', '''
            import matplotlib.pyplot as plt
            import numpy as np
            from sklearn.datasets import load_digits
            from sklearn.decomposition import PCA

            X = load_digits().data                      # 1,797 images of 8 × 8 pixels
            pca_d = PCA().fit(X)
            cumulative = np.cumsum(pca_d.explained_variance_ratio_)
            for target in [0.5, 0.8, 0.9, 0.95, 0.99]:
                print(f"{target:.0%} of the variance needs {np.searchsorted(cumulative, target) + 1} of 64 components")
            for k in [2, 10, 20, 40]:
                model = PCA(k).fit(X)
                error = np.mean((X - model.inverse_transform(model.transform(X))) ** 2)
                print(f"{k} components: mean squared reconstruction error {error:.3f}")
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.plot(np.arange(1, 65), cumulative, color="#0072B2", linewidth=2)
            ax.axhline(0.9, color="#9CA3AF", linestyle="--", linewidth=1)
            ax.axvline(21, color="#9CA3AF", linestyle="--", linewidth=1)
            ax.set_xlabel("number of components")
            ax.set_ylabel("cumulative share of variance")
            ax.set_ylim(0, 1.02)
            ''', result='''
            50% of the variance needs 5 of 64 components
            80% of the variance needs 13 of 64 components
            90% of the variance needs 21 of 64 components
            95% of the variance needs 29 of 64 components
            99% of the variance needs 41 of 64 components
            2 components: mean squared reconstruction error 13.421
            10 components: mean squared reconstruction error 4.914
            20 components: mean squared reconstruction error 1.984
            40 components: mean squared reconstruction error 0.221
            ''', run=True, figure='us-scree'),
        FIG('us-scree', 'A rising curve of cumulative explained variance against the number of components from 1 to 64. It climbs steeply at first, passes 0.9 at 21 components where dashed grey guide lines cross, and flattens close to 1 after about 40.',
            '''Cumulative share of variance for the 64-pixel digits data. Twenty-one components keep 90% of the variance; the
               last twenty or so add almost nothing, because pixels at the image edges are nearly always blank.'''),
        P('''The 64 pixels are highly redundant: 21 components keep 90% of the variance, and 41 keep 99%. Reconstruction
           makes the loss concrete. Projecting onto k components and mapping back with inverse_transform gives the best
           possible approximation that uses only k numbers per image, and its error falls from 13.4 with two components
           to 0.22 with forty. Three rules are common for choosing k: keep enough components for a target share of
           variance, often 90% or 95%; look for an elbow in the curve of individual explained variances, the scree plot;
           or, when PCA feeds a model, choose k by cross-validated performance, as lesson 5 does. scikit-learn accepts a
           fraction directly: PCA(0.95) keeps as many components as needed to explain 95% of the variance.'''),
        F(r'\hat{x} = \mu + \sum_{j=1}^{k} \big(v_j^\top (x - \mu)\big)\, v_j',
          (r'\hat{x}', 'the reconstruction of x from its first k component scores'),
          (r'\mu', 'the mean of the training data'),
          (r'v_j^\top (x - \mu)', 'the score of x on component j')),
        H('Scores and loadings together'),
        P('''A biplot draws the observations by their scores on two components and overlays each original feature as an
           arrow whose coordinates are its loadings. Observations far along an arrow have high values of that feature;
           arrows pointing the same way mark features that move together, and arrows at right angles mark features that
           are roughly uncorrelated. For the wine data, the flavanoid and phenol arrows would point together along the
           first axis and colour intensity along the second, and the three cultivars would separate along both. Biplots
           are a compact way to show a non-specialist what the components mean, provided the first two components carry
           a large enough share of the variance to be worth showing; with 55% here, the picture is useful but
           incomplete.'''),
        H('PCA at scale and its relatives'),
        P('''scikit-learn chooses an algorithm automatically, but three variants are worth knowing. With
           svd_solver="randomized", PCA approximates the leading components quickly when only a few are needed from a large
           matrix. IncrementalPCA processes the data in batches through partial_fit, so a dataset larger than memory can be
           reduced in chunks. TruncatedSVD performs the same decomposition without centring the data, which keeps sparse
           matrices sparse; applied to word-count or TF-IDF matrices of documents it is known as latent semantic analysis.
           Finally, PCA(whiten=True) rescales each component to unit variance after the rotation, which some downstream
           methods prefer; whitening amplifies the small, noisy components, so it should be combined with keeping only
           the leading ones.'''),
        H('Components as predictors'),
        P('''Using the leading principal components as the inputs to a linear regression is called principal component
           regression. It removes collinearity completely, since the components are uncorrelated, and it reduces the number
           of coefficients to estimate. Its weakness follows from PCA's blindness to the target: the components are chosen
           to explain the features, not the outcome, so a direction with little variance but strong predictive value can be
           discarded. Partial least squares, PLSRegression in scikit-learn, addresses this by choosing directions that
           explain the features and correlate with the target at the same time, and it often needs fewer components for the
           same accuracy. Both are common in chemometrics and spectroscopy, where hundreds of strongly correlated wavelength
           measurements predict a single concentration. Ridge regression, from Regression in Depth, is the main alternative:
           it shrinks along the low-variance directions smoothly instead of cutting them off, and in practice it often
           predicts as well as either.'''),
        H('What PCA cannot do'),
        P('''PCA finds linear directions. If the data lie on a curved surface, such as a spiral or a ring, no straight axis
           follows them, and the components mix the structure with distance along the curve. PCA is also driven entirely
           by variance: a direction with little variance may still be the one that separates two classes, and PCA would
           discard it. Outliers have a large influence, because squared distances dominate variance; a few extreme rows
           can capture a whole component. And PCA has no notion of a target: it is unsupervised, so the components that
           explain the most variance in the features need not be the ones that predict anything. Lesson 5 shows the
           consequences, and the non-linear alternatives used for visualisation.'''),
        H('Common mistakes'),
        LIST(
            'Running PCA on features in different units without standardising them.',
            'Interpreting the sign of a component, which is arbitrary.',
            'Naming every component, including later ones that are mixtures without meaning.',
            'Fitting PCA on all the data, test set included, before evaluating a model.',
            'Assuming the components with the most variance are the most useful for prediction.',
        ),
        EX('ex1', 'PCA by hand',
           'Compute eigenvalues and explained variance shares from the covariance matrix.',
           '''For the five points in the starter, centre the data, compute the covariance matrix with np.cov, find its
              eigenvalues with np.linalg.eigh and sort them from largest to smallest. Print the eigenvalues, their shares
              of the total and scikit-learn's explained_variance_ratio_, each rounded to three decimals.''',
           solution='''
            import numpy as np
            from sklearn.decomposition import PCA

            X = np.array([[2.0, 1.0], [3.0, 3.0], [4.0, 3.5], [5.0, 6.0], [6.0, 6.5]])
            values = np.linalg.eigh(np.cov(X - X.mean(axis=0), rowvar=False))[0][::-1]
            print(values.round(3), (values / values.sum()).round(3), PCA().fit(X).explained_variance_ratio_.round(3))
            ''',
           expected='''
            [7.551 0.074] [0.99 0.01] [0.99 0.01]
            ''',
           hint='np.linalg.eigh returns eigenvalues in ascending order; [::-1] reverses them.',
           hints=['rowvar=False tells np.cov that columns are features.'],
           checks=['np.linalg.eigh', 'explained_variance_ratio_'],
           starter='''
            import numpy as np
            from sklearn.decomposition import PCA

            X = np.array([[2.0, 1.0], [3.0, 3.0], [4.0, 3.5], [5.0, 6.0], [6.0, 6.5]])
            ''',
           explanation='''The points lie almost on a line, so one direction carries 99% of the variance. The eigenvalue shares
              and scikit-learn's ratios agree, because both describe the same decomposition.'''),
        EX('ex2', 'Components for 95% of the variance',
           'Find k from the cumulative explained variance, two ways.',
           '''Standardise the 30 breast cancer features. Find the number of components needed for 95% of the variance from the
              cumulative explained variance ratio, and confirm it with PCA(0.95). Print both numbers.''',
           solution='''
            import numpy as np
            from sklearn.datasets import load_breast_cancer
            from sklearn.decomposition import PCA
            from sklearn.preprocessing import StandardScaler

            X, _ = load_breast_cancer(return_X_y=True)
            Z = StandardScaler().fit_transform(X)
            cumulative = np.cumsum(PCA().fit(Z).explained_variance_ratio_)
            print(int(np.searchsorted(cumulative, 0.95) + 1), PCA(0.95).fit(Z).n_components_)
            ''',
           expected='''
            10 10
            ''',
           hint='np.searchsorted(cumulative, 0.95) gives the index of the first value at or above 0.95; add one for a count.',
           hints=['PCA(0.95) stores the number it chose in n_components_.'],
           checks=['np.cumsum', 'PCA(0.95)'],
           starter='''
            import numpy as np
            from sklearn.datasets import load_breast_cancer
            from sklearn.decomposition import PCA
            from sklearn.preprocessing import StandardScaler

            X, _ = load_breast_cancer(return_X_y=True)
            ''',
           explanation='''Ten components keep 95% of the variance of 30 measurements, because many of them, such as radius,
              perimeter and area, describe nearly the same thing.'''),
        SUMMARY(
            'PCA rotates the data onto uncorrelated axes ordered by the variance they carry.',
            'Components are eigenvectors of the covariance matrix; eigenvalues are their variances.',
            'Standardise features in different units; signs of components are arbitrary.',
            'Choose k by a variance target, a scree plot or cross-validated performance; reconstruction shows what is lost.',
            'PCA is linear, sensitive to outliers and blind to any target.',
        ),
    ])

L5 = lesson(
    'us-l5', 'Dimensionality Reduction in Practice', 'us-m2',
    objectives=[
        'Use PCA inside a pipeline, choose the number of components by cross-validation, and judge honestly whether it helps',
        'Use PCA to compress and to denoise data',
        'Make and read a t-SNE map, and state what its distances and cluster sizes do not mean',
        'Choose between feature selection, PCA and non-linear embeddings for a task',
    ],
    prerequisites=['Lesson 4 of this course', 'Training Your First Model: pipelines and cross-validation'],
    references=[
        ('sklearn-decomposition', '2.5.1 Principal component analysis'),
        ('sklearn-manifold', '2.2.8 t-distributed Stochastic Neighbor Embedding (t-SNE)'),
        ('distill-tsne', 'How to use t-SNE effectively'),
        ('sklearn-pitfalls', 'Data leakage during pre-processing'),
    ],
    blocks=[
        P('''Lesson 4 built PCA from first principles. This lesson is about using dimensionality reduction well, which
           mostly means using it for the right reason. Three reasons are common: to feed fewer, uncorrelated features to a
           model; to compress or clean data; and to look at many-dimensional data in two dimensions. Each has its own
           pitfalls. A reduction step fitted on all the data leaks information into evaluation; a reduction that looks
           sensible can still cost accuracy; and the most popular visualisation method, t-SNE, produces maps whose
           distances are easy to misread. The examples use the handwritten digits from lesson 4, 64 pixel features per
           image, and the wine data.'''),
        H('PCA before a model'),
        P('''Put PCA inside a pipeline, after scaling and before the model, so that cross-validation refits it on each
           training fold. Fitting PCA once on all the data and then cross-validating the model would let the test folds
           shape the components, a mild but real leak. Treat the number of components as a hyperparameter and let
           cross-validation choose it, including the option of no reduction at all.'''),
        CODE('python', '''
            from sklearn.datasets import load_digits
            from sklearn.decomposition import PCA
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
            from sklearn.pipeline import Pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_digits(return_X_y=True)
            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
            pipe = Pipeline([("scale", StandardScaler()), ("pca", PCA(random_state=0)),
                             ("clf", LogisticRegression(max_iter=5000))])
            grid = GridSearchCV(pipe, {"pca__n_components": [5, 10, 20, 30, 40, None]},
                                cv=StratifiedKFold(5, shuffle=True, random_state=0))
            grid.fit(X_tr, y_tr)
            results = zip(grid.cv_results_["param_pca__n_components"], grid.cv_results_["mean_test_score"],
                          grid.cv_results_["std_test_score"])
            for n, mean, sd in results:
                print(f"components {str(n):>4}: cross-validated accuracy {mean:.3f} (sd {sd:.3f})")
            print(f"chosen: {grid.best_params_['pca__n_components']}, test accuracy {grid.score(X_te, y_te):.3f}")
            ''', result='''
            components    5: cross-validated accuracy 0.806 (sd 0.023)
            components   10: cross-validated accuracy 0.883 (sd 0.008)
            components   20: cross-validated accuracy 0.944 (sd 0.005)
            components   30: cross-validated accuracy 0.953 (sd 0.006)
            components   40: cross-validated accuracy 0.964 (sd 0.004)
            components None: cross-validated accuracy 0.971 (sd 0.010)
            chosen: None, test accuracy 0.969
            ''', run=True),
        P('''The honest result is that PCA does not help this model: accuracy rises with every component added, and keeping
           all of them, n_components=None, wins. That is common. A regularised linear model already copes with correlated
           features, and the directions PCA discards for having little variance can still carry information about the
           class. PCA earns its place in other situations: when a model is slow and 30 components give nearly the same
           accuracy as 64 in less time, when features vastly outnumber rows, when a model that cannot handle collinearity,
           such as an unregularised regression, needs uncorrelated inputs, or when the reduced features feed a distance-
           based method such as k-means or DBSCAN, where fewer dimensions make distances more meaningful. Always compare
           against the model without reduction, as this grid does.'''),
        H('Compression and denoising'),
        P('''Because PCA keeps the directions of greatest variance, and random noise spreads its variance thinly over all
           directions, projecting onto the first few components and reconstructing keeps most of the signal and discards
           much of the noise. The next example adds heavy random noise to every digit image and reconstructs the noisy
           images from different numbers of components.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt
            import numpy as np
            from sklearn.datasets import load_digits
            from sklearn.decomposition import PCA

            X = load_digits().data
            noisy = X + np.random.default_rng(610).normal(0, 4, X.shape)
            print(f"noisy images: mean squared error to the clean images {np.mean((noisy - X) ** 2):.2f}")
            for k in [5, 10, 15, 20, 30]:
                pca_k = PCA(k, random_state=0).fit(noisy)
                restored = pca_k.inverse_transform(pca_k.transform(noisy))
                print(f"reconstructed from {k} components: error {np.mean((restored - X) ** 2):.2f}")
            pca15 = PCA(15, random_state=0).fit(noisy)
            restored = pca15.inverse_transform(pca15.transform(noisy))
            fig, axes = plt.subplots(3, 5, figsize=(7, 4.4))
            for row, images in enumerate([X, noisy, restored]):
                for col in range(5):
                    axes[row, col].imshow(images[col].reshape(8, 8), cmap="Greys", vmin=0, vmax=16)
                    axes[row, col].set_xticks([])
                    axes[row, col].set_yticks([])
                    axes[row, col].grid(False)
            for row, name in enumerate(["clean", "noisy", "15 components"]):
                axes[row, 0].set_ylabel(name)
            ''', result='''
            noisy images: mean squared error to the clean images 16.06
            reconstructed from 5 components: error 9.88
            reconstructed from 10 components: error 7.60
            reconstructed from 15 components: error 7.22
            reconstructed from 20 components: error 7.47
            reconstructed from 30 components: error 9.10
            ''', run=True, figure='us-denoise'),
        FIG('us-denoise', 'Three rows of five small 8 by 8 pixel images of the digits 0 to 4. Top row, clean digits. Middle row, the same digits covered in grey speckle. Bottom row, reconstructions from 15 components: smoother, with the digit shapes clearly visible again.',
            '''Digits before noise, after noise, and reconstructed from the noisy images using 15 principal components.
               Reconstruction keeps the strokes, which vary together across images, and drops much of the independent
               pixel noise.'''),
        P('''The noise alone gives an error of 16.06 against the clean images. Reconstructing from 15 components more than
           halves it, to 7.22. With fewer components the reconstruction loses real detail of the digits; with more, it
           starts to keep noise again, and at all 64 it reproduces the noisy images exactly. The best number sits in
           between, a bias-variance trade-off of the kind met throughout this curriculum. In practice the clean images
           are not available to measure this; the choice is made by inspecting reconstructions or by the downstream
           task.'''),
        H('Maps for looking: t-SNE'),
        P('''PCA's first two components give the best linear two-dimensional view, but with 64 features and ten classes
           they can show only a fraction of the structure. t-SNE, t-distributed stochastic neighbour embedding, is built
           for visualisation. It turns distances in the original space into probabilities that pairs of points are
           neighbours, then arranges points in two dimensions so that the neighbour probabilities there match as closely
           as possible. Its priority is local: points that are close in the original space stay close in the map. The
           trustworthiness score measures exactly that, the extent to which neighbours in the map were also neighbours in
           the original space, from 0 to 1.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt
            import numpy as np
            from sklearn.datasets import load_digits
            from sklearn.decomposition import PCA
            from sklearn.manifold import TSNE, trustworthiness
            from sklearn.preprocessing import StandardScaler

            X, y = load_digits(return_X_y=True)
            Z = StandardScaler().fit_transform(X)
            pca_2d = PCA(2, random_state=0).fit_transform(Z)
            tsne_2d = TSNE(n_components=2, perplexity=30, init="pca", random_state=0).fit_transform(Z)
            print(f"trustworthiness with 10 neighbours: PCA {trustworthiness(Z, pca_2d, n_neighbors=10):.3f}, "
                  f"t-SNE {trustworthiness(Z, tsne_2d, n_neighbors=10):.3f}")
            fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
            for ax, embedding, title in [(axes[0], pca_2d, "PCA, first two components"), (axes[1], tsne_2d, "t-SNE")]:
                ax.scatter(embedding[:, 0], embedding[:, 1], s=5, color="#0072B2", alpha=0.35)
                for digit in range(10):
                    cx, cy = np.median(embedding[y == digit], axis=0)
                    ax.text(cx, cy, str(digit), ha="center", va="center", fontsize=13, color="#1F2937",
                            bbox=dict(boxstyle="circle,pad=0.2", facecolor="white", edgecolor="#9CA3AF"))
                ax.set_title(title)
                ax.set_xticks([])
                ax.set_yticks([])
            fig.tight_layout()
            ''', result='''
            trustworthiness with 10 neighbours: PCA 0.816, t-SNE 0.986
            ''', run=True, figure='us-tsne'),
        FIG('us-tsne', 'Two scatter plots of 1,797 digit images, each digit class marked by its numeral at the median position. Left, PCA: the points form one overlapping cloud with the numerals crowded together, 0 and 6 on one side and 4 and 7 apart, but most classes overlapping. Right, t-SNE: the points form about ten clearly separated islands, each labelled by one numeral.',
            '''The same digits mapped to two dimensions by PCA and by t-SNE, with each class labelled at its median position.
               t-SNE separates the classes into islands because it preserves local neighbourhoods; PCA keeps the two
               directions of greatest variance, which mix most classes.'''),
        P('''The t-SNE map separates the ten digits into islands, and its trustworthiness, 0.986, shows that neighbours in
           the map really were neighbours among the pixels. PCA's map, at 0.816, mixes most classes. The labels were never
           used by either method; they are drawn afterwards only to show what the maps captured.'''),
        H('Reading a t-SNE map honestly'),
        P('''t-SNE maps are persuasive, which makes their limits important. Distances between islands mean little: t-SNE
           preserves who is near whom, not how far apart separate groups are, so two islands far apart in the map are not
           necessarily more different than two that are close. Island sizes mean little too, because t-SNE expands dense
           regions and contracts sparse ones. The perplexity parameter, roughly the number of neighbours each point
           considers, changes the picture; values between 5 and 50 are typical, and it is good practice to make maps at
           several. Different random seeds give different layouts. And scikit-learn's TSNE has no transform method for new
           points: it describes one dataset and cannot be used as a preprocessing step for a model. UMAP, from the
           separate umap-learn package, is a popular alternative that is faster on large data and keeps somewhat more of
           the global layout; it shares the same cautions and must be installed locally.'''),
        H('More features than rows'),
        P('''Some datasets are wide: a few hundred patients with twenty thousand gene measurements, or a few hundred soil
           samples with a thousand spectral readings. With n rows, the centred data have at most n - 1 non-zero principal
           components, whatever the number of features, so PCA is a natural first step to bring the problem down to a
           manageable size. Wide data also make overfitting easy in every step that looks at the target, including feature
           selection: choosing the 50 genes most correlated with the outcome on all the data, then cross-validating a model on
           those 50, produces optimistic scores even when the outcome is pure noise. The rule from Training Your First Model
           applies with full force: every step that learns from the data, PCA and selection included, belongs inside the
           cross-validated pipeline.'''),
        H('Selection or extraction?'),
        P('''Dimensionality reduction comes in two kinds. Feature selection keeps a subset of the original columns, chosen by
           a univariate test, by a model's coefficients or importances, or by cross-validated search; the result is easy to
           explain, because every remaining feature still means what it meant. Feature extraction, of which PCA is the
           main example, builds new features as combinations of all the old ones; it can capture shared variation that no
           single column holds, but a component that mixes 13 chemical measurements is hard to explain to a winemaker or
           an auditor. When interpretation matters, try selection first. When the features are many, similar and
           individually weak, such as pixels, sensor channels or word counts, extraction usually works better.'''),
        H('Other decompositions'),
        P('''PCA is one member of a family. Non-negative matrix factorisation, NMF, requires all components and weights to
           be non-negative, so data such as word counts or pixel intensities are expressed as sums of parts: topics in a
           collection of documents, strokes in images. Independent component analysis, FastICA, looks for components that
           are statistically independent rather than merely uncorrelated, and is used to separate mixed signals. Kernel
           PCA applies PCA after an implicit non-linear mapping, like the kernel trick of support vector machines, and can
           unroll some curved structures while still offering a transform method for new data. Autoencoders, neural
           networks trained to reconstruct their input through a narrow middle layer, are the deep-learning version of the
           same idea and appear in the Deep Learning course.'''),
        H('A workflow for a new dataset'),
        P('''When meeting a new many-featured dataset, a sequence that works well is: standardise; run PCA and look at the
           explained variance curve to see how many directions really matter; draw the first two components, coloured by
           any known variable such as region or date, to see the broad structure; then draw a t-SNE or UMAP map at two or
           three perplexities to see local groupings; and finally check anything interesting in the original features,
           because the maps are only guides. Groupings that appear in every view and survive a change of seed are worth
           investigating; groupings that appear in one map only are not yet findings. Record the settings of every map you
           show, the preprocessing, perplexity, seed and library version, so that a colleague can reproduce it and see the
           same picture, rather than a different arrangement that invites a different story.'''),
        TABLE(['Goal', 'Tool', 'Why'], [
            ['Fewer features for a model, keeping meaning', 'feature selection', 'keeps original, interpretable columns'],
            ['Fewer, uncorrelated features for a model', 'PCA in a pipeline', 'linear, fast, has transform for new data'],
            ['Compression or denoising', 'PCA', 'optimal linear reconstruction for a given k'],
            ['A picture of clusters and neighbourhoods', 't-SNE or UMAP', 'preserve local structure in two dimensions'],
            ['Preprocessing for distance-based clustering', 'PCA, then cluster', 'fewer dimensions make distances more meaningful'],
        ]),
        H('Common mistakes'),
        LIST(
            'Fitting PCA on the full dataset before cross-validation instead of inside the pipeline.',
            'Assuming PCA improves accuracy without comparing against the model on all features.',
            'Reading distances between t-SNE islands, or their sizes, as meaningful.',
            'Drawing conclusions from a single t-SNE map with one perplexity and one seed.',
            'Using t-SNE coordinates as features for a predictive model.',
        ),
        EX('ex1', 'How many components for a classifier?',
           'Choose the number of components by cross-validation.',
           '''For the breast cancer data, cross-validate a pipeline of StandardScaler, PCA(n) and LogisticRegression(max_iter=5000)
              with StratifiedKFold(5, shuffle=True, random_state=0), for n in 1, 2, 5, 10 and 30. Print a dictionary from n to
              the mean accuracy rounded to three decimals.''',
           solution='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.decomposition import PCA
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import StratifiedKFold, cross_val_score
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_breast_cancer(return_X_y=True)
            cv = StratifiedKFold(5, shuffle=True, random_state=0)
            scores = {n: round(float(cross_val_score(make_pipeline(StandardScaler(), PCA(n), LogisticRegression(max_iter=5000)),
                                                     X, y, cv=cv).mean()), 3) for n in [1, 2, 5, 10, 30]}
            print(scores)
            ''',
           expected='''
            {1: 0.912, 2: 0.958, 5: 0.974, 10: 0.981, 30: 0.979}
            ''',
           hint='Build the pipeline inside the dictionary comprehension so PCA is refitted for each n and each fold.',
           hints=['Convert the mean to a plain float before rounding, so the dictionary prints cleanly.'],
           checks=['make_pipeline(StandardScaler(), PCA(n)', 'cross_val_score'],
           starter='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.decomposition import PCA
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import StratifiedKFold, cross_val_score
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_breast_cancer(return_X_y=True)
            cv = StratifiedKFold(5, shuffle=True, random_state=0)
            ''',
           explanation='''Ten components score as well as all thirty, 0.981 against 0.979, a difference far smaller than the
              fold-to-fold spread. Here PCA could be used to simplify the model without losing accuracy, unlike the digits
              example.'''),
        EX('ex2', 'Trustworthiness of two maps',
           'Compare PCA and t-SNE on the wine data.',
           '''Standardise the wine features and make two-dimensional maps with PCA(2) and with TSNE(2, perplexity=20,
              random_state=0, init="pca"). Print the trustworthiness of each with n_neighbors=5, rounded to three decimals.''',
           solution='''
            from sklearn.datasets import load_wine
            from sklearn.decomposition import PCA
            from sklearn.manifold import TSNE, trustworthiness
            from sklearn.preprocessing import StandardScaler

            X, _ = load_wine(return_X_y=True)
            Z = StandardScaler().fit_transform(X)
            pca_map = PCA(2).fit_transform(Z)
            tsne_map = TSNE(2, perplexity=20, random_state=0, init="pca").fit_transform(Z)
            print(round(trustworthiness(Z, pca_map, n_neighbors=5), 3), round(trustworthiness(Z, tsne_map, n_neighbors=5), 3))
            ''',
           expected='''
            0.871 0.966
            ''',
           hint='trustworthiness takes the original data, the embedding and the number of neighbours.',
           hints=['Both maps must be computed from the same standardised data.'],
           checks=['TSNE(2, perplexity=20', 'trustworthiness(Z, pca_map'],
           starter='''
            from sklearn.datasets import load_wine
            from sklearn.decomposition import PCA
            from sklearn.manifold import TSNE, trustworthiness
            from sklearn.preprocessing import StandardScaler

            X, _ = load_wine(return_X_y=True)
            ''',
           explanation='''t-SNE preserves local neighbourhoods better, as it is designed to. PCA's map is still useful: its axes
              are linear combinations of features with loadings you can read, which t-SNE's axes are not.'''),
        SUMMARY(
            'Put PCA inside a pipeline and choose the number of components by cross-validation, including no reduction.',
            'PCA often does not improve accuracy; it helps with speed, collinearity, wide data and distance-based methods.',
            'Reconstruction from a few components compresses data and removes much of the noise.',
            't-SNE preserves local neighbourhoods for visualisation; distances between islands and their sizes are not meaningful.',
            't-SNE has no transform for new data and its maps depend on perplexity and seed.',
        ),
    ])

L6 = lesson(
    'us-l6', 'Anomaly Detection', 'us-m2',
    objectives=[
        'Flag outliers with z-scores, robust z-scores and IQR fences, and explain masking',
        'Use context, such as a seasonal expectation, to find anomalies that global rules miss',
        'Detect multivariate anomalies with robust Mahalanobis distance, Isolation Forest and local outlier factor',
        'Evaluate detectors with planted anomalies and set thresholds from review capacity rather than defaults',
    ],
    prerequisites=['Lessons 1 to 5 of this course', 'Classification in Depth: precision at k and average precision'],
    references=[
        ('sklearn-outliers', '2.7 Novelty and outlier detection'),
        ('nist-outliers', '1.3.5.17 Detection of outliers'),
        ('pg-isolation', 'Isolation Forest'),
        ('esl', 'Section 14.2.4, Unsupervised as supervised learning'),
    ],
    blocks=[
        P('''Anomaly detection looks for the rows that do not fit: a meter that reads zero for a week, a transfer unlike
           anything an account has made before, a sensor drifting out of range, a household using a fraction of the
           electricity its size suggests. Labels are usually missing or rare, which is why this is an unsupervised
           problem, and the anomalies of interest are often a tiny fraction of the data. Two settings are distinguished.
           In outlier detection, the training data themselves contain the anomalies, and the job is to find them. In
           novelty detection, the training data are clean, and the job is to recognise new cases that differ from them.
           This lesson works through both levels of the problem, single variables and many, on synthetic smart-meter data
           of the kind an electricity distributor in Nouakchott might hold.'''),
        H('One variable: three rules'),
        P('''The simplest detectors look at one variable at a time. The z-score measures distance from the mean in standard
           deviations, and values beyond 3 are often flagged. The robust z-score replaces the mean with the median and the
           standard deviation with the median absolute deviation, MAD, which outliers barely affect; the constant 0.6745
           makes it comparable to an ordinary z-score for normal data, and 3.5 is a common cut-off. Tukey's fences flag
           values more than 1.5 interquartile ranges beyond the quartiles, the rule behind box-plot whiskers.'''),
        F(r'z_i = \frac{x_i - \bar{x}}{s}, \qquad z_i^{\text{robust}} = \frac{0.6745\,(x_i - \tilde{x})}{\mathrm{MAD}}, \qquad \mathrm{MAD} = \operatorname{median}_i \lvert x_i - \tilde{x} \rvert',
          (r'\bar{x}, s', 'the mean and standard deviation'),
          (r'\tilde{x}', 'the median'),
          (r'\mathrm{MAD}', 'the median absolute deviation from the median')),
        CODE('python', '''
            import numpy as np

            rng = np.random.default_rng(620)
            day = np.arange(365)
            expected = 9 + 4 * np.sin(2 * np.pi * (day - 120) / 365)       # typical kWh per day through the year
            kwh = expected * rng.lognormal(0, 0.12, 365)
            faults = rng.choice(365, 9, replace=False)
            kwh[faults[:5]] *= rng.uniform(3, 5, 5)                        # five spikes
            kwh[faults[5:]] = 0.0                                          # four dead readings
            planted = np.zeros(365, dtype=bool)
            planted[faults] = True

            z = (kwh - kwh.mean()) / kwh.std()
            median = np.median(kwh)
            mad = np.median(np.abs(kwh - median))
            robust_z = 0.6745 * (kwh - median) / mad
            q1, q3 = np.percentile(kwh, [25, 75])
            iqr = q3 - q1
            print(f"mean {kwh.mean():.2f}, sd {kwh.std():.2f}; median {median:.2f}, MAD {mad:.2f}")
            rules = {"|z| > 3": np.abs(z) > 3, "|robust z| > 3.5": np.abs(robust_z) > 3.5,
                     "outside IQR fences": (kwh < q1 - 1.5 * iqr) | (kwh > q3 + 1.5 * iqr)}
            for name, flagged in rules.items():
                print(f"{name:<19} flags {flagged.sum()}, of which planted {np.sum(flagged & planted)} of 9")
            print(f"a dead reading has robust z {0.6745 * (0 - median) / mad:.2f}")
            ''', result='''
            mean 9.47, sd 5.14; median 9.21, MAD 2.64
            |z| > 3             flags 5, of which planted 5 of 9
            |robust z| > 3.5    flags 5, of which planted 5 of 9
            outside IQR fences  flags 5, of which planted 5 of 9
            a dead reading has robust z -2.35
            ''', run=True, chain=True),
        P('''A year of daily readings from one synthetic household meter, with nine planted faults: five spikes of three to
           five times the normal reading, and four days reading zero. All three rules find the five spikes and none of the
           dead readings. A zero is not extreme for this meter overall, because the household uses little in the cool
           months; its robust z-score is only -2.35. The standard deviation, 5.14, is also inflated by the spikes: the
           robust equivalent, 1.4826 × MAD, is about 3.9. With more or larger outliers, that inflation can hide the
           outliers themselves, an effect called masking, which is why robust statistics are the safer default.'''),
        H('Context matters'),
        CODE('python', '''
            ratio = kwh / expected                                         # reading relative to the normal for that day
            median_r = np.median(ratio)
            robust_r = 0.6745 * (ratio - median_r) / np.median(np.abs(ratio - median_r))
            flagged = np.abs(robust_r) > 3.5
            print(f"robust z of the ratio to the seasonal expectation: flags {flagged.sum()}, "
                  f"of which planted {np.sum(flagged & planted)} of 9")
            ''', result='''
            robust z of the ratio to the seasonal expectation: flags 9, of which planted 9 of 9
            ''', run=True, chain=True),
        P('''Judging each reading against what is normal for that day of the year, rather than against the whole year, finds
           all nine faults with no false alarms. This is the single most useful idea in practical anomaly detection: an
           anomaly is a departure from what was expected in context, so model the expectation first, by season, time of
           day, customer type or recent history, and look for outliers in the residuals. In real work the expectation
           would be estimated from data, for example a rolling median of the same weekday or a forecasting model; here
           the generating curve is known, which isolates the idea.'''),
        H('Many variables'),
        P('''Monthly summaries for 2,000 synthetic households describe household size, mean daily consumption, the share used
           at night, the number of days with a zero reading and the ratio of the highest day to the average day. Forty
           anomalies are planted, of three kinds. Fifteen are tampered meters, where consumption is a quarter of normal:
           each value is ordinary on its own, but a household of ten using as little as a household of two is not. Thirteen
           are failing meters with many zero days, and twelve have faulty spikes.'''),
        CODE('python', '''
            import pandas as pd

            def make_households(n, seed):
                """Synthetic monthly smart-meter summaries for households. Generated for teaching."""
                rng = np.random.default_rng(seed)
                size = rng.integers(1, 12, n)                                  # people in the household
                use = 3 + 1.1 * size + rng.normal(0, 1.2, n)                   # mean kWh per day
                night = np.clip(0.35 + 0.01 * size + rng.normal(0, 0.05, n), 0.05, 0.9)
                zeros = rng.poisson(0.3, n)                                    # days with a zero reading
                peak = np.clip(2.2 + rng.normal(0, 0.3, n), 1.2, None)         # highest day / mean day
                return pd.DataFrame(dict(household_size=size, mean_kwh=use.round(2), night_share=night.round(3),
                                         zero_days=zeros, peak_ratio=peak.round(2)))

            homes = make_households(2000, 630)
            rng = np.random.default_rng(631)
            odd = rng.choice(len(homes), 40, replace=False)
            tamper, dead, spiky = odd[:15], odd[15:28], odd[28:]
            homes.loc[tamper, "mean_kwh"] = (homes.loc[tamper, "mean_kwh"] * 0.25).round(2)   # bypassed meter
            homes.loc[dead, "zero_days"] = rng.integers(8, 20, len(dead))                       # failing meter
            homes.loc[spiky, "peak_ratio"] = rng.uniform(4.5, 7, len(spiky)).round(2)          # faulty spikes
            is_odd = np.zeros(len(homes), dtype=int)
            is_odd[odd] = 1
            print(homes.describe().loc[["mean", "min", "max"]].round(2).to_string())
            ''', result='''
                  household_size  mean_kwh  night_share  zero_days  peak_ratio
            mean            6.07      9.61         0.41       0.39        2.23
            min             1.00      0.49         0.23       0.00        1.20
            max            11.00     18.42         0.61      18.00        6.97
            ''', run=True, chain=True),
        P('''Four detectors are compared. The largest absolute z-score across features is the one-variable approach applied
           to each column. Robust Mahalanobis distance measures how far a point is from the centre of the data in units
           that account for the correlations between features, using a minimum covariance determinant estimate that
           ignores the most outlying points when estimating the centre and covariance. Isolation Forest builds random
           trees that split on random features at random thresholds; anomalies, being few and different, are isolated in
           fewer splits, so a short average path length means a high anomaly score. The local outlier factor compares the
           density around each point with the density around its neighbours; a point in a much sparser region than its
           neighbours scores high.'''),
        F(r'd_M(x) = \sqrt{(x - \mu)^\top \Sigma^{-1} (x - \mu)}',
          (r'\mu, \Sigma', 'the centre and covariance matrix of the data, here estimated robustly'),
          (r'd_M(x)', 'distance from the centre in units that account for the spread and correlation of the features')),
        CODE('python', '''
            from sklearn.covariance import MinCovDet
            from sklearn.ensemble import IsolationForest
            from sklearn.metrics import average_precision_score
            from sklearn.neighbors import LocalOutlierFactor
            from sklearn.preprocessing import StandardScaler

            Z = StandardScaler().fit_transform(homes)
            scores = {
                "largest |z|": np.abs(Z).max(axis=1),
                "robust Mahalanobis": MinCovDet(random_state=0).fit(Z).mahalanobis(Z),
                "Isolation Forest": -IsolationForest(n_estimators=300, random_state=0).fit(homes).score_samples(homes),
                "local outlier factor": -LocalOutlierFactor(n_neighbors=35).fit(Z).negative_outlier_factor_,
            }
            for name, s in scores.items():
                top = np.argsort(s)[::-1][:40]
                print(f"{name:<21} average precision {average_precision_score(is_odd, s):.3f}, "
                      f"precision in top 40 {is_odd[top].mean():.3f}; found {np.isin(tamper, top).sum()}/15 tampered, "
                      f"{np.isin(dead, top).sum()}/13 dead, {np.isin(spiky, top).sum()}/12 spiky")
            ''', result='''
            largest |z|           average precision 0.696, precision in top 40 0.625; found 0/15 tampered, 13/13 dead, 12/12 spiky
            robust Mahalanobis    average precision 0.978, precision in top 40 0.925; found 12/15 tampered, 13/13 dead, 12/12 spiky
            Isolation Forest      average precision 0.624, precision in top 40 0.525; found 0/15 tampered, 12/13 dead, 9/12 spiky
            local outlier factor  average precision 0.892, precision in top 40 0.850; found 9/15 tampered, 13/13 dead, 12/12 spiky
            ''', run=True, chain=True),
        CODE('python', '''
            import matplotlib.pyplot as plt

            jitter = np.random.default_rng(1).uniform(-0.25, 0.25, len(homes))
            fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
            for ax, name in zip(axes, ["Isolation Forest", "robust Mahalanobis"]):
                flagged = np.zeros(len(homes), dtype=bool)
                flagged[np.argsort(scores[name])[::-1][:40]] = True
                x = homes.household_size.to_numpy() + jitter
                y = homes.mean_kwh.to_numpy()
                ax.scatter(x[~flagged], y[~flagged], s=6, color="#9CA3AF", label="not flagged")
                ax.scatter(x[flagged], y[flagged], s=24, color="#D55E00", label="in the top 40")
                ax.scatter(x[tamper], y[tamper], s=90, facecolors="none", edgecolors="#1F2937", linewidths=1.2,
                           label="planted tampering")
                ax.set_title(name)
                ax.set_xlabel("household size (jittered)")
            axes[0].set_ylabel("mean kWh per day")
            axes[0].legend(loc="upper left")
            fig.tight_layout()
            ''', result='', run=True, chain=True, figure='us-anomaly'),
        FIG('us-anomaly', 'Two scatter plots of mean daily kWh against household size, a band of grey points rising from lower left to upper right. Fifteen black rings mark planted tampered meters, which sit well below the band at large household sizes. Left, Isolation Forest: its orange top-40 points are scattered inside the band and none sits inside a ring. Right, robust Mahalanobis: most rings contain an orange point.',
            '''Consumption against household size, with each detector's 40 highest-scoring households in orange and the
               planted tampered meters ringed. The tampered meters are ordinary on each axis but break the relationship
               between the two; robust Mahalanobis distance, which models that relationship, finds most of them, while
               Isolation Forest finds none.'''),
        P('''The results separate the detectors sharply. The dead and spiky meters are extreme on a single feature, and
           every method except Isolation Forest finds nearly all of them. The tampered meters are the real test: their
           consumption and household size are each ordinary, but the combination is not. The largest z-score cannot see
           them at all. Robust Mahalanobis distance finds 12 of 15, because it models the correlation between size and
           consumption, and achieves an average precision of 0.978. The local outlier factor finds 9, because tampered
           meters sit in sparse regions below the main band. Isolation Forest, despite its popularity, finds none of them
           here and has the lowest average precision: its axis-parallel random splits isolate values that are extreme on
           one feature, and the discrete household size and the long tails of zero days and peak ratio absorb most of its
           splits. Isolation Forest works well on many problems, especially with many features and anomalies that are
           extreme along some of them; this example shows why no detector should be adopted without testing it on
           anomalies of the kind that matter.'''),
        H('Thresholds and contamination'),
        CODE('python', '''
            forest = IsolationForest(n_estimators=300, random_state=0).fit(homes)
            print("default threshold flags", int((forest.predict(homes) == -1).sum()), "of", len(homes), "households")
            forest_2 = IsolationForest(n_estimators=300, contamination=0.02, random_state=0).fit(homes)
            flags = forest_2.predict(homes) == -1
            print(f"contamination=0.02 flags {flags.sum()}, of which planted {is_odd[flags].mean():.1%}")
            ''', result='''
            default threshold flags 295 of 2000 households
            contamination=0.02 flags 40, of which planted 52.5%
            ''', run=True, chain=True),
        P('''Every detector produces a score; turning scores into flags needs a threshold. Isolation Forest's predict method
           with the default contamination="auto" flags 295 households, about 15%, far more than any inspection team could
           visit. Setting contamination to 0.02 flags the top 2%, 40 households, matching the true rate here; but in
           practice the true rate is unknown. The practical rule is the one from Classification in Depth: rank by score,
           and set the cut-off by the capacity to investigate, then measure precision among the cases investigated. Each
           investigation produces a label, and over time those labels allow a supervised model, which usually beats any
           unsupervised detector once enough examples exist.'''),
        H('Streams and time series'),
        P('''Meters, sensors and transactions arrive continuously, and anomalies in streams come in two shapes. Point
           anomalies are single readings far from what was expected, like the spikes and dead days above. Change points are
           shifts in level or behaviour that persist, such as a meter that starts reading 30% low after a repair; each
           reading looks only slightly unusual, but together they are a clear signal, and methods that accumulate evidence
           over time, such as cumulative-sum charts from statistical process control, detect them better than point rules.
           In both cases the expectation should come from recent history, a rolling median or a forecast, and the alert
           threshold should be tuned to how many alerts people can act on, because a detector that raises too many false
           alarms is soon ignored.'''),
        H('Outliers and novelties'),
        P('''Everything so far was outlier detection: the anomalies were inside the data used to fit the detector. In novelty
           detection the detector learns from data believed to be clean and judges new cases as they arrive, for example
           meters installed last month compared with a year of verified normal readings. scikit-learn supports this with
           LocalOutlierFactor(novelty=True), whose predict and score_samples methods can then be applied to new rows, with
           OneClassSVM, and with EllipticEnvelope or Isolation Forest fitted on the clean set. The distinction matters for
           evaluation: a detector fitted with the anomalies inside its training data has partly learned them as normal,
           which is why robust estimators, such as the minimum covariance determinant, were used above. The opposite of
           masking is swamping, where outliers distort the estimates so much that normal points begin to look unusual; robust
           estimation guards against both.'''),
        H('Evaluating without labels'),
        P('''Here the planted anomalies made evaluation easy. Real projects rarely have that luxury, but they can approximate
           it. Plant synthetic anomalies of the kinds you care about into real data and measure how many each detector
           recovers, as this lesson did. Ask domain experts to review a sample of the top-ranked cases and a sample of
           random cases, which estimates both precision and the base rate. Track the confirmed findings over time. And
           keep the detectors simple enough that each flag can be explained: an inspector visiting a household will want
           to know why it was chosen, and "low consumption for its size" is an answer, while "a high isolation score" is
           not.'''),
        H('Common mistakes'),
        LIST(
            'Using mean and standard deviation, which the outliers themselves inflate, instead of median and MAD.',
            'Looking for anomalies globally when they only make sense relative to an expectation.',
            'Adopting a detector without testing it on anomalies of the kind that matter.',
            'Accepting the default threshold, which can flag far more cases than can be investigated.',
            'Removing anomalies from a dataset without examining them; they may be the most valuable rows.',
        ),
        EX('ex1', 'Masking in a small sample',
           'Compare the z-score and the robust z-score of an obvious outlier.',
           '''For the readings [10, 11, 9, 10, 12, 10, 45], compute the z-score of the last value using the mean and the
              population standard deviation (np.std), and its robust z-score using the median and MAD. Print both, rounded
              to two decimals.''',
           solution='''
            import numpy as np

            x = np.array([10, 11, 9, 10, 12, 10, 45], dtype=float)
            z = (x - x.mean()) / x.std()
            median = np.median(x)
            mad = np.median(np.abs(x - median))
            robust_z = 0.6745 * (x - median) / mad
            print(round(z[-1], 2), round(robust_z[-1], 2))
            ''',
           expected='''
            2.44 23.61
            ''',
           hint='The MAD is the median of the absolute deviations from the median.',
           hints=['Here the median is 10 and the absolute deviations are 0, 1, 1, 0, 2, 0 and 35.'],
           checks=['np.median(np.abs(x - median))', '0.6745'],
           starter='''
            import numpy as np

            x = np.array([10, 11, 9, 10, 12, 10, 45], dtype=float)
            ''',
           explanation='''The value 45 raises the mean to 15.29 and the standard deviation to 12.16, so its own z-score is only
              2.44, below the usual cut-off of 3: the outlier masks itself. The median and MAD are untouched by it, and its
              robust z-score is 23.6.'''),
        EX('ex2', 'Isolation Forest on planted points',
           'Measure precision among the top-ranked points.',
           '''The starter builds 500 points in two groups and appends 20 points scattered uniformly. Fit
              IsolationForest(n_estimators=200, random_state=0), take the 20 points with the highest anomaly scores (the
              negated score_samples), and print how many of them are planted and the precision, rounded to two decimals.''',
           solution='''
            import numpy as np
            from sklearn.datasets import make_blobs
            from sklearn.ensemble import IsolationForest

            X_groups, _ = make_blobs(n_samples=500, centers=[[0, 0], [5, 5]], cluster_std=1.0, random_state=640)
            planted = np.random.default_rng(640).uniform(-6, 11, size=(20, 2))
            X = np.vstack([X_groups, planted])
            truth = np.r_[np.zeros(500), np.ones(20)]
            score = -IsolationForest(n_estimators=200, random_state=0).fit(X).score_samples(X)
            top = np.argsort(score)[::-1][:20]
            print(int(truth[top].sum()), round(truth[top].mean(), 2))
            ''',
           expected='''
            15 0.75
            ''',
           hint='score_samples is higher for normal points, so negate it to get an anomaly score.',
           hints=['np.argsort(score)[::-1][:20] gives the positions of the 20 highest scores.'],
           checks=['IsolationForest(n_estimators=200, random_state=0)', 'score_samples'],
           starter='''
            import numpy as np
            from sklearn.datasets import make_blobs
            from sklearn.ensemble import IsolationForest

            X_groups, _ = make_blobs(n_samples=500, centers=[[0, 0], [5, 5]], cluster_std=1.0, random_state=640)
            planted = np.random.default_rng(640).uniform(-6, 11, size=(20, 2))
            X = np.vstack([X_groups, planted])
            truth = np.r_[np.zeros(500), np.ones(20)]
            ''',
           explanation='''Fifteen of the top 20 are planted. The other five planted points fell close to or inside the groups,
              where nothing distinguishes them, and five genuine points at the edges of the groups took their places.'''),
        SUMMARY(
            'Robust z-scores and IQR fences resist masking better than ordinary z-scores.',
            'Model the expected value first, by season or context, and look for outliers in the residuals.',
            'Robust Mahalanobis distance catches anomalies that break correlations; single-feature rules cannot.',
            'Isolation Forest and local outlier factor are useful but must be tested on the anomalies that matter.',
            'Rank by score and set thresholds by investigation capacity; investigated cases become labels.',
        ),
    ])

LESSONS = [L4, L5, L6]

QUIZ = quiz('us-m2-quiz', 'Module 2 quiz: Reducing and detecting', 'us-m2', difficulty='Intermediate', minutes=12, questions=[
    Q('mcq', 'What does the first principal component represent?',
      ['The most important feature', 'The direction along which the data vary most', 'The mean of the data', 'The direction that best predicts the target'], 1,
      '''PCA orders directions by variance, without reference to any target.''',
      ('sklearn-decomposition', 'PCA')),
    Q('math', 'A covariance matrix has eigenvalues 6, 3 and 1. What share of the variance do the first two components explain?',
      ['0.9', '0.6', '0.3', '0.1'], 0,
      '''(6 + 3) / (6 + 3 + 1) = 0.9.''',
      ('isl', 'Section 12.2.3')),
    Q('scenario', 'On raw wine data the first component explains 99.8% of the variance. What is the most likely explanation?',
      ['The data are one-dimensional', 'One feature has far larger units and dominates the variance', 'PCA failed to converge', 'There are too many rows'], 1,
      '''Standardise features measured in different units before PCA.''',
      ('sklearn-preprocessing', 'Standardization')),
    Q('true-false', 'True or false: the sign of a principal component carries meaning and is the same in every library.',
      ['True', 'False'], 1,
      '''An eigenvector times -1 is still an eigenvector; signs are arbitrary.''',
      ('sklearn-decomposition', 'PCA')),
    Q('find-the-bug', 'What is wrong with this evaluation?',
      ['Nothing', 'PCA was fitted on all the data, so the test folds influenced the components', 'Logistic regression cannot follow PCA', 'cv should be 10'], 1,
      '''Put PCA in a pipeline so that it is refitted within each training fold.''',
      ('sklearn-pitfalls', 'Data leakage'),
      code='''
        Z = PCA(20).fit_transform(StandardScaler().fit_transform(X))
        scores = cross_val_score(LogisticRegression(), Z, y, cv=5)
        '''),
    Q('scenario', 'Two islands are far apart on a t-SNE map. What can you conclude?',
      ['They are the most different groups', 'Little about how different they are; t-SNE preserves neighbourhoods, not global distances', 'They have the most points', 'The map is wrong'], 1,
      '''Distances between t-SNE clusters and their sizes are not reliable.''',
      ('distill-tsne', 'Cluster sizes and distances')),
    Q('code-output', 'What does this print?',
      ['10.0', '1.0', '2.0', '0.0'], 1,
      '''The median is 3; absolute deviations are 2, 1, 0, 1, 97, whose median is 1.''',
      ('nist-outliers', 'Detection of outliers'),
      code='''
        import numpy as np
        x = np.array([1, 2, 3, 4, 100])
        print(np.median(np.abs(x - np.median(x))))
        '''),
    Q('scenario', 'A household of ten uses as little electricity as a typical household of two. Which detector is best placed to flag it?',
      ['The largest single-feature z-score', 'Robust Mahalanobis distance on size and consumption', 'IQR fences on consumption', 'None, it is normal'], 1,
      '''The anomaly is in the relationship between features, which Mahalanobis distance models.''',
      ('sklearn-outliers', 'Fitting an elliptic envelope')),
    Q('mcq', 'Why do zero readings in a seasonal meter series escape a global robust z-score?',
      ['Zeros are never anomalies', "Low readings are normal in some seasons, so zero is not extreme overall; it is extreme only relative to the day's expectation", 'The MAD is zero', 'Robust z-scores ignore negative values'], 1,
      '''Compare each reading with its contextual expectation.''',
      ('nist-outliers', 'Detection of outliers')),
    Q('multiple-answer', '''Which statements are true? (1) PCA reconstruction from a few components can remove noise.
       (2) t-SNE can transform new points for a model in scikit-learn. (3) Isolation Forest's default threshold can flag far
       more cases than can be investigated. (4) PCA always improves a classifier's accuracy.''',
      ['1 and 3', '2 and 4', '1, 2 and 3', 'All four'], 0,
      '''scikit-learn's TSNE has no transform, and PCA often does not improve accuracy.''',
      ('sklearn-manifold', 't-SNE')),
])

FINAL = quiz('us-final', 'Final quiz: Unsupervised Learning', 'us-m2', difficulty='Intermediate', minutes=25, questions=[
    Q('mcq', "What are the two alternating steps of Lloyd's k-means algorithm?",
      ['Split and merge', 'Assign each point to the nearest centre; move each centre to the mean of its points', 'Grow trees and average them', 'Compute eigenvalues and project'], 1,
      '''Neither step can increase the inertia, so the algorithm converges.''',
      ('sklearn-clustering', 'K-means')),
    Q('scenario', 'Ten k-means runs with different seeds give different inertias. What should you do?',
      ['Report the worst', 'Use k-means++ with several restarts and keep the lowest inertia', 'Increase k', 'Switch off scaling'], 1,
      '''k-means finds local minima; restarts and good initialisation reduce the risk.''',
      ('sklearn-clustering', 'K-means')),
    Q('true-false', 'True or false: standardising features usually changes the clusters k-means finds.',
      ['True', 'False'], 0,
      '''Distances, and therefore clusters, depend on feature scales.''',
      ('sklearn-preprocessing', 'Standardization')),
    Q('mcq', 'Which linkage tends to chain clusters together through a few intermediate points?',
      ['Ward', 'Complete', 'Average', 'Single'], 3,
      '''Single linkage merges through the closest pair of points.''',
      ('scipy-hierarchy', 'linkage')),
    Q('scenario', 'Clusters must be geographically contiguous service regions. Which option helps?',
      ['A higher k', 'AgglomerativeClustering with a connectivity matrix of neighbours', 'Removing coordinates', 'Using the silhouette'], 1,
      '''Connectivity constraints allow merges only between neighbours.''',
      ('sklearn-clustering', 'Adding connectivity constraints')),
    Q('mcq', 'What does DBSCAN label as -1?',
      ['The largest cluster', 'Noise points that are neither core points nor within eps of one', 'Border points', 'Cluster centres'], 1,
      '''Noise points belong to no cluster.''',
      ('sklearn-clustering', 'DBSCAN')),
    Q('math', 'GPS points are clustered with DBSCAN using the haversine metric in radians. What eps corresponds to 3 km, taking the Earth radius as 6,371 km?',
      ['3 / 6371', '3 × 6371', '3', '6371 / 3'], 0,
      '''With the haversine metric, eps is an angle in radians: distance divided by radius.''',
      ('sklearn-clustering', 'DBSCAN')),
    Q('scenario', 'Structureless uniform data give a silhouette of 0.39 with k-means. Your real data give 0.41. What follows?',
      ['Strong clusters exist', 'The evidence for clusters is weak; compare with a no-structure baseline and check stability', 'k is wrong', 'The silhouette is broken'], 1,
      '''A silhouette near that of structureless data is weak evidence.''',
      ('isl', 'Section 12.4.3')),
    Q('mcq', 'How does a stability check assess clusters?',
      ['By counting iterations', 'By refitting on resampled data and measuring agreement with the adjusted Rand index', 'By maximising inertia', 'By plotting a dendrogram'], 1,
      '''Real clusters reappear under resampling.''',
      ('sklearn-metrics', 'Adjusted Rand index')),
    Q('math', 'Standardised data with 4 features: PCA eigenvalues are 2.4, 1.0, 0.4 and 0.2. What share does the first component explain?',
      ['0.6', '0.4', '2.4', '0.24'], 0,
      '''2.4 / (2.4 + 1.0 + 0.4 + 0.2) = 2.4 / 4 = 0.6.''',
      ('isl', 'Section 12.2.3')),
    Q('scenario', 'A grid search over PCA components chooses n_components=None. What does this tell you?',
      ['PCA failed', 'Reducing dimensions did not help this model; all features performed best', 'The data have one component', 'The grid was wrong'], 1,
      '''Always include the no-reduction option and accept its verdict.''',
      ('sklearn-grid', 'GridSearchCV')),
    Q('mcq', 'Why can PCA denoise images?',
      ['It removes pixels', 'Signal concentrates in the leading components while random noise spreads over all of them', 'It averages neighbouring pixels', 'It increases contrast'], 1,
      '''Reconstruction from a few components keeps most signal and drops much noise.''',
      ('sklearn-decomposition', 'PCA')),
    Q('true-false', 'True or false: in a t-SNE map, a larger island means a more spread-out group in the original data.',
      ['True', 'False'], 1,
      '''t-SNE expands dense regions and contracts sparse ones, so sizes are not reliable.''',
      ('distill-tsne', 'Cluster sizes')),
    Q('scenario', 'An outlier inflates the standard deviation so much that its own z-score is below 3. What is this called, and what is the remedy?',
      ['Swamping; remove all outliers', 'Masking; use robust statistics such as the median and MAD', 'Leakage; refit', 'Overfitting; regularise'], 1,
      '''Robust z-scores are not inflated by the outliers they are meant to find.''',
      ('nist-outliers', 'Detection of outliers')),
    Q('scenario', 'An inspection team can visit 50 households a month. How should anomaly flags be produced?',
      ["Use the detector's default threshold", 'Rank by anomaly score and visit the top 50, recording the outcomes as labels', 'Flag everything above the mean', 'Visit randomly'], 1,
      '''Capacity-based thresholds and recorded outcomes build towards a supervised model.''',
      ('sklearn-outliers', 'Outlier detection')),
    Q('multiple-answer', '''Which statements are true? (1) A Gaussian mixture can model elongated clusters that k-means cuts
       across. (2) HDBSCAN handles clusters of different density better than DBSCAN. (3) The silhouette is a fair referee
       between k-means and DBSCAN on curved clusters. (4) Local outlier factor compares a point's density with that of its
       neighbours.''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''The silhouette favours convex clusters, so it is biased towards k-means.''',
      ('sklearn-clustering', 'Overview of clustering methods')),
])
