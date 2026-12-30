"""Unsupervised Learning, module 1: k-means, hierarchical clustering, DBSCAN and cluster evaluation."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('us-m1', 'Clustering')

CUSTOMERS = '''
    import numpy as np
    import pandas as pd

    def make_customers(n, seed):
        """Synthetic mobile-money customers with four hidden segments. Generated for teaching."""
        rng = np.random.default_rng(seed)
        segment = rng.choice(4, size=n, p=[0.45, 0.25, 0.2, 0.1])
        tx = np.array([6, 25, 12, 60])[segment] * rng.lognormal(0, 0.25, n)              # transactions per month
        amount = np.array([1500, 2500, 9000, 4000])[segment] * rng.lognormal(0, 0.3, n)  # average amount, MRU
        rural = np.clip(np.array([0.6, 0.2, 0.15, 0.3])[segment] + rng.normal(0, 0.08, n), 0, 1)
        airtime = np.clip(np.array([0.3, 0.5, 0.1, 0.15])[segment] + rng.normal(0, 0.07, n), 0, 1)
        df = pd.DataFrame({"tx_per_month": tx.round(0), "avg_amount_mru": amount.round(-1),
                           "rural_share": rural.round(2), "airtime_share": airtime.round(2)})
        return df, segment
'''

L1 = lesson(
    'us-l1', 'K-Means Clustering', 'us-m1',
    objectives=[
        'State the k-means objective and run its two alternating steps by hand',
        'Explain why initialisation matters and what k-means++ and n_init do',
        'Prepare features so that distance means what you intend, and describe clusters in the original units',
        'Recognise the cluster shapes k-means cannot find, and when a Gaussian mixture is the better tool',
    ],
    prerequisites=[
        'Training Your First Model: unsupervised learning',
        'Mathematics for ML: vectors, norms and distances',
        'Data Analysis and Visualization: pandas grouping',
    ],
    references=[
        ('sklearn-clustering', '2.3.2 K-means'),
        ('isl', 'Section 12.4.1, K-means clustering'),
        ('esl', 'Section 14.3.6, K-means'),
        ('sklearn-metrics', 'Clustering performance evaluation: adjusted Rand index'),
    ],
    blocks=[
        P('''Supervised learning starts from labelled examples: this transfer was fraud, this pump failed. Much of the data
           an organisation holds has no such labels, and the questions asked of it are different. Which kinds of
           customers do we have? Which weather stations behave alike? Which transactions look like nothing we have seen
           before? Unsupervised learning looks for structure in the features alone. Training Your First Model gave a
           first taste, clustering wines without being told their grape. This course does the job properly: three
           clustering methods and how to judge them in this module, then dimensionality reduction and anomaly detection
           in the next. K-means comes first because it is simple, fast and widely used, and because its failures teach
           what every clustering method has to decide.'''),
        H('The objective'),
        P('''K-means divides n points into k groups, each summarised by its centre, the mean of its points. It looks for the
           centres that make the points as close as possible to their own centre, measured by the total squared
           distance, called the inertia or within-cluster sum of squares. Each point belongs to exactly one cluster, the one
           whose centre is nearest.'''),
        F(r'\text{inertia} = \sum_{i=1}^{n} \lVert x_i - \mu_{c(i)} \rVert^2',
          ('x_i', 'the i-th data point, a vector of feature values'),
          (r'\mu_{c(i)}', 'the centre of the cluster that point i is assigned to'),
          (r'\lVert \cdot \rVert^2', 'squared Euclidean distance')),
        P('''Finding the best possible centres is computationally hard in general, so k-means uses a simple iterative
           method, Lloyd's algorithm, that is guaranteed to improve the inertia at every step but may stop at a local
           minimum. It alternates two steps. In the assignment step, each point joins the cluster with the nearest
           centre. In the update step, each centre moves to the mean of the points now assigned to it. Neither step can
           increase the inertia, so the process settles, usually within a few dozen iterations.'''),
        H("Lloyd's algorithm by hand"),
        CODE('python', '''
            import numpy as np
            from sklearn.datasets import make_blobs

            X, _ = make_blobs(n_samples=300, centers=[[0, 0], [5, 1], [2, 5]], cluster_std=1.0, random_state=500)
            rng = np.random.default_rng(500)
            centres = X[rng.choice(len(X), 3, replace=False)]           # start from three random points
            for step in range(10):
                sq_dist = ((X[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
                labels = sq_dist.argmin(axis=1)                           # assignment step
                inertia = sq_dist[np.arange(len(X)), labels].sum()
                print(f"step {step}: inertia {inertia:7.1f}, cluster sizes {np.bincount(labels, minlength=3)}")
                new_centres = np.array([X[labels == k].mean(axis=0) for k in range(3)])   # update step
                if np.allclose(new_centres, centres):
                    break
                centres = new_centres
            ''', result='''
            step 0: inertia  5064.4, cluster sizes [ 34 157 109]
            step 1: inertia  1296.5, cluster sizes [ 88 117  95]
            step 2: inertia   617.3, cluster sizes [ 96 102 102]
            step 3: inertia   566.4, cluster sizes [100 101  99]
            step 4: inertia   564.7, cluster sizes [100 101  99]
            ''', run=True, chain=True),
        P('''The array X[:, None, :] - centres[None, :, :] uses broadcasting to subtract every centre from every point at
           once, giving a 300 × 3 × 2 array; summing the squares over the last axis gives each point's squared distance
           to each centre. The first assignment, from three randomly chosen points, is poor: one cluster has 34 points and
           another 157. Each round moves the centres towards the real groups, and the inertia falls from 5,064 to 565.
           By step 4 the centres no longer move and the algorithm stops.'''),
        CODE('python', '''
            from sklearn.cluster import KMeans

            km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(X)
            order = lambda c: c[np.argsort(c[:, 0])].round(2).tolist()
            print(f"by hand: inertia {inertia:.1f}; scikit-learn: inertia {km.inertia_:.1f}")
            print("centres by hand:    ", order(centres))
            print("centres, sklearn:   ", order(km.cluster_centers_))
            ''', result='''
            by hand: inertia 564.7; scikit-learn: inertia 564.7
            centres by hand:     [[0.05, 0.06], [1.87, 5.03], [4.89, 0.94]]
            centres, sklearn:    [[0.05, 0.06], [1.87, 5.03], [4.89, 0.94]]
            ''', run=True, chain=True),
        P('''scikit-learn reaches the same solution. Its cluster numbers may differ from ours, because cluster labels are
           arbitrary names, so the centres are sorted before comparing. The true centres were (0, 0), (5, 1) and (2, 5);
           the estimates are close because the groups are round, equally spread and well separated, exactly the
           situation k-means is built for.'''),
        H('Initialisation and local minima'),
        P('''Lloyd's algorithm only ever improves locally, so where it starts decides where it ends. With many clusters, a
           random start often places two centres inside one true group and none in another, and no amount of iteration
           fixes it. Two remedies are standard. The k-means++ initialisation chooses the first centre at random and each
           later centre with probability proportional to its squared distance from the centres already chosen, which
           spreads the starting centres out. And n_init runs the whole algorithm several times from different starts
           and keeps the solution with the lowest inertia.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.cluster import KMeans
            from sklearn.datasets import make_blobs

            X8, _ = make_blobs(n_samples=1500, centers=8, cluster_std=0.7, random_state=510)
            for init in ["random", "k-means++"]:
                runs = [KMeans(8, init=init, n_init=1, random_state=s).fit(X8).inertia_ for s in range(20)]
                print(f"{init:<10} one start each, 20 seeds: best {min(runs):.0f}, worst {max(runs):.0f}")
            print(f"k-means++ with n_init=10: {KMeans(8, n_init=10, random_state=0).fit(X8).inertia_:.0f}")
            ''', result='''
            random     one start each, 20 seeds: best 1341, worst 6864
            k-means++  one start each, 20 seeds: best 1341, worst 1763
            k-means++ with n_init=10: 1341
            ''', run=True),
        P('''With eight clusters, a single random start can end with an inertia five times worse than the best. k-means++
           narrows the spread a great deal but still sometimes stops short, and ten restarts find the best solution.
           scikit-learn uses k-means++ by default; set n_init explicitly, since its default has changed between versions,
           and fix random_state so that results can be reproduced.'''),
        H('Distance decides everything'),
        P('''K-means has no idea what the features mean; it sees only distances. A feature measured in large units dominates
           every distance, and the clusters then reflect that feature alone. The example is a set of 2,000 synthetic
           mobile-money customers in Mauritania, described by transactions per month, average transaction amount in
           ouguiya (MRU), the share of transfers sent to rural areas and the share spent on airtime. The data were
           generated from four hidden segments, which a real analyst would not know; here they let us check what each
           preparation recovers, using the adjusted Rand index, ARI, which is 1 for identical groupings and about 0 for
           agreement no better than chance, whatever the cluster numbers are called.'''),
        CODE('python', CUSTOMERS + '''
    from sklearn.cluster import KMeans
    from sklearn.metrics import adjusted_rand_score
    from sklearn.preprocessing import StandardScaler

    customers, hidden_segment = make_customers(2000, 520)
    print(customers.describe().loc[["mean", "std", "min", "max"]].round(2).to_string())
    raw = KMeans(4, n_init=10, random_state=0).fit_predict(customers)
    scaled = KMeans(4, n_init=10, random_state=0).fit_predict(StandardScaler().fit_transform(customers))
    logged = customers.assign(tx_per_month=np.log(customers.tx_per_month),
                              avg_amount_mru=np.log(customers.avg_amount_mru))
    Z = StandardScaler().fit_transform(logged)
    segments = KMeans(4, n_init=10, random_state=0).fit_predict(Z)
    for name, labels in [("raw units", raw), ("standardised", scaled), ("log, then standardised", segments)]:
        print(f"{name:<24} ARI with the hidden segments {adjusted_rand_score(hidden_segment, labels):.3f}")
''', result='''
      tx_per_month  avg_amount_mru  rural_share  airtime_share
mean         18.04         3786.26         0.37           0.30
std          17.57         3502.17         0.22           0.16
min           3.00          680.00         0.00           0.00
max         127.00        22290.00         0.81           0.68
raw units                ARI with the hidden segments 0.466
standardised             ARI with the hidden segments 0.994
log, then standardised   ARI with the hidden segments 0.998
''', run=True, chain=True),
        P('''In raw units the average amount, with a standard deviation of 3,502 ouguiya, swamps the shares, whose standard
           deviations are about 0.2. K-means on raw data is essentially clustering on transfer size alone, and it
           recovers the segments poorly, ARI 0.466. Standardising each feature to mean 0 and standard deviation 1 gives
           every feature an equal say and recovers them almost perfectly. Taking logs of the two skewed count and money
           features first helps a little more, because it stops the few very large values from stretching the scale.
           Standardising is a reasonable default, not a law: if one feature genuinely matters more, you may weight it
           more, and if two features measure nearly the same thing, they effectively count twice.'''),
        H('Describing the clusters'),
        CODE('python', '''
            profile = customers.groupby(segments).mean().round(2)
            profile["customers"] = np.bincount(segments)
            print(profile.to_string())
            ''', result='''
   tx_per_month  avg_amount_mru  rural_share  airtime_share  customers
0          6.33         1574.80         0.60           0.30        877
1         25.78         2549.15         0.20           0.50        505
2         12.65         9698.00         0.16           0.11        421
3         61.83         4168.68         0.30           0.15        197
''', run=True, chain=True),
        P('''Clusters only become useful when they are described in the original units. Cluster 0, the largest, makes about
           six small transfers a month, mostly to rural areas: households supporting family in the villages. Cluster 1
           transacts often, in small amounts, with half its spending on airtime: everyday urban users. Cluster 2 sends
           fewer but much larger transfers, almost 10,000 ouguiya on average: traders and small businesses. Cluster 3, the
           smallest, makes over sixty transactions a month: likely agents or merchants. These names are hypotheses that
           someone who knows the business must check, but they are the kind of output a marketing or product team can
           act on.'''),
        H('Choosing k: the elbow'),
        CODE('python', '''
            for k in range(1, 9):
                print(f"k={k}: inertia {KMeans(k, n_init=10, random_state=0).fit(Z).inertia_:6.0f}")
            ''', result='''
            k=1: inertia   8000
            k=2: inertia   4087
            k=3: inertia   1910
            k=4: inertia   1156
            k=5: inertia   1046
            k=6: inertia    985
            k=7: inertia    926
            k=8: inertia    875
            ''', run=True, chain=True),
        P('''Inertia always falls as k grows, reaching zero when every point is its own cluster, so its minimum cannot
           choose k. What matters is where the fall flattens. Here the drops are large up to k = 4 and small afterwards, an
           elbow at four. With one feature per point standardised, the inertia for k = 1 is exactly n times the number of
           features, 2,000 × 4 = 8,000. Real elbows are often less clear than this one; lesson 3 adds the silhouette,
           stability checks and, most importantly, usefulness as further guides.'''),
        H('Where k-means fails'),
        P('''Because every point joins its nearest centre, k-means divides the space into convex regions with straight
           boundaries halfway between centres. It therefore assumes clusters that are roughly round, similar in spread
           and not intertwined. The figure tests four situations that break these assumptions, and compares a Gaussian
           mixture model, which fits each cluster as a normal distribution with its own covariance and assigns points by
           probability.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt
            import numpy as np
            from sklearn.cluster import KMeans
            from sklearn.datasets import make_blobs, make_moons
            from sklearn.metrics import adjusted_rand_score, silhouette_score
            from sklearn.mixture import GaussianMixture

            X_moons, y_moons = make_moons(n_samples=400, noise=0.06, random_state=530)
            X_blobs, y_blobs = make_blobs(n_samples=600, centers=3, random_state=170)
            X_stretched = X_blobs @ np.array([[0.6, -0.64], [-0.41, 0.85]])
            X_spread, y_spread = make_blobs(n_samples=600, centers=3, cluster_std=[1.0, 2.5, 0.5], random_state=170)
            X_uniform = np.random.default_rng(540).uniform(0, 10, size=(500, 2))
            colours = np.array(["#0072B2", "#D55E00", "#009E73"])
            cases = [("two moons", X_moons, y_moons, 2), ("stretched clusters", X_stretched, y_blobs, 3),
                     ("unequal spread", X_spread, y_spread, 3), ("no clusters at all", X_uniform, None, 3)]
            fig, axes = plt.subplots(2, 2, figsize=(9, 8))
            for ax, (name, X, truth, k) in zip(axes.ravel(), cases):
                labels = KMeans(k, n_init=10, random_state=0).fit_predict(X)
                if truth is None:
                    print(f"{name:<19} k-means silhouette {silhouette_score(X, labels):.3f}")
                else:
                    gmm = GaussianMixture(k, covariance_type="full", n_init=5, random_state=0).fit(X)
                    print(f"{name:<19} k-means ARI {adjusted_rand_score(truth, labels):.3f}, "
                          f"Gaussian mixture ARI {adjusted_rand_score(truth, gmm.predict(X)):.3f}")
                ax.scatter(X[:, 0], X[:, 1], c=colours[labels], s=10)
                ax.set_title(f"k-means: {name}")
                ax.set_xticks([])
                ax.set_yticks([])
            fig.tight_layout()
            ''', result='''
            two moons           k-means ARI 0.258, Gaussian mixture ARI 0.489
            stretched clusters  k-means ARI 0.582, Gaussian mixture ARI 1.000
            unequal spread      k-means ARI 0.803, Gaussian mixture ARI 0.956
            no clusters at all  k-means silhouette 0.381
            ''', run=True, figure='us-kmeans-failures'),
        FIG('us-kmeans-failures', 'Four scatter plots coloured by k-means cluster. Two moons: each moon is cut in half by a straight boundary, so both colours appear in each moon. Stretched clusters: three diagonal elongated groups are cut across rather than along their length. Unequal spread: the wide central group loses its edge points to its compact neighbours. No clusters at all: points spread uniformly over a square are divided into three neat regions anyway.',
            '''K-means on four datasets that break its assumptions. It cuts crescents with straight lines, slices stretched
               clusters across, hands the edge of a wide cluster to its tighter neighbours, and finds three tidy clusters
               in data that contain none.'''),
        P('''The moons are cut by a straight line, because no straight boundary between two centres can follow a curve. The
           stretched clusters are sliced across, because k-means measures distance the same way in every direction. In
           the unequal-spread case, the outer points of the wide cluster are nearer to the compact neighbours' centres.
           The Gaussian mixture handles the second and third cases almost perfectly, since it learns an elliptical shape
           and a spread for each cluster, but even it cannot follow the moons; lesson 2's density-based method can. The
           fourth panel is the most important: given points scattered uniformly with no clusters at all, k-means still
           returns three clean-looking groups, with a respectable silhouette score of 0.381. A clustering algorithm always
           produces clusters. Whether they are real is a separate question.'''),
        H('Gaussian mixtures in brief'),
        P('''A Gaussian mixture model can be seen as a soft, more flexible k-means. Each cluster has a mean, a covariance
           matrix that describes its shape and orientation, and a weight, its share of the data. Fitting alternates
           between computing, for every point, the probability that it belongs to each cluster, and re-estimating the
           means, covariances and weights from those probabilities; this is the expectation-maximisation algorithm.
           predict_proba gives the membership probabilities, which are useful when a point sits between two groups. The
           price is more parameters, which need more data, and the same need to choose k, for which the BIC criterion,
           available as the bic method, is a common guide.'''),
        H('Large and mixed data'),
        P('''Each k-means iteration touches every point, which is fast for thousands of rows and slow for hundreds of
           millions. MiniBatchKMeans updates the centres from small random batches instead, converging to slightly worse
           solutions in a fraction of the time; for customer bases of millions of records it is the usual choice, with
           the full algorithm reserved for checking a sample. K-means also assumes numeric features where averages make
           sense. For categorical features, such as region or phone model, Euclidean distance on one-hot columns is a poor
           notion of similarity, and the mean of a category is meaningless. Methods built for mixed data, such as k-modes
           or hierarchical clustering on a Gower distance, which combines numeric differences and categorical mismatches
           on a common scale, are better suited. When most features are categorical, it is worth asking whether simple
           cross-tabulations answer the question without any clustering at all.'''),
        H('Common mistakes'),
        LIST(
            'Clustering unscaled features, so that the feature with the largest units decides everything.',
            'Treating cluster numbers as meaningful or stable between runs.',
            'Running a single initialisation, or forgetting random_state.',
            'Using k-means on clusters that are elongated, nested or of very different spread.',
            'Presenting clusters as discoveries without checking that they are more than an artefact of the algorithm.',
        ),
        EX('ex1', 'One round of k-means by hand',
           'Run one assignment step and one update step.',
           '''Seven points and two starting centres are given. Assign each point to its nearest centre by squared Euclidean
              distance, then move each centre to the mean of its points. Print the labels and the new centres, rounded to
              three decimals, as a list.''',
           solution='''
            import numpy as np

            points = np.array([[1, 1], [1.5, 2], [2.8, 4], [5, 7], [3.5, 5], [4.5, 5], [3.5, 4.5]])
            centres = np.array([[1.0, 1.0], [5.0, 7.0]])
            sq_dist = ((points[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
            labels = sq_dist.argmin(axis=1)
            new_centres = np.array([points[labels == k].mean(axis=0) for k in range(2)])
            print(labels, new_centres.round(3).tolist())
            ''',
           expected='''
            [0 0 0 1 1 1 1] [[1.767, 2.333], [4.125, 5.375]]
            ''',
           hint='Broadcast points[:, None, :] against centres[None, :, :] to get every point-centre difference.',
           hints=['argmin(axis=1) picks the nearest centre for each point; the new centre is the mean of the points with that label.'],
           checks=['argmin(axis=1)', '.mean(axis=0)'],
           starter='''
            import numpy as np

            points = np.array([[1, 1], [1.5, 2], [2.8, 4], [5, 7], [3.5, 5], [4.5, 5], [3.5, 4.5]])
            centres = np.array([[1.0, 1.0], [5.0, 7.0]])
            ''',
           explanation='''The point (2.8, 4) is closer to (1, 1), squared distance 12.24, than to (5, 7), 13.84, so it joins the
              first cluster and pulls that centre towards it. Repeating the two steps would continue until nothing changes.'''),
        EX('ex2', 'Scaling and the wine data',
           'Measure how much standardisation changes a clustering.',
           '''Cluster the 13 wine measurements into three groups with KMeans(3, n_init=10, random_state=0), once on the raw
              values and once after StandardScaler. Print the adjusted Rand index of each against the cultivar labels,
              rounded to three decimals.''',
           solution='''
            from sklearn.cluster import KMeans
            from sklearn.datasets import load_wine
            from sklearn.metrics import adjusted_rand_score
            from sklearn.preprocessing import StandardScaler

            X, y = load_wine(return_X_y=True)
            raw = KMeans(3, n_init=10, random_state=0).fit_predict(X)
            scaled = KMeans(3, n_init=10, random_state=0).fit_predict(StandardScaler().fit_transform(X))
            print(round(adjusted_rand_score(y, raw), 3), round(adjusted_rand_score(y, scaled), 3))
            ''',
           expected='''
            0.371 0.897
            ''',
           hint='adjusted_rand_score takes the true labels first and ignores how clusters are numbered.',
           hints=['fit_predict returns the cluster label of each row.'],
           checks=['StandardScaler()', 'adjusted_rand_score'],
           starter='''
            from sklearn.cluster import KMeans
            from sklearn.datasets import load_wine
            from sklearn.metrics import adjusted_rand_score
            from sklearn.preprocessing import StandardScaler

            X, y = load_wine(return_X_y=True)
            ''',
           explanation='''Proline is measured in hundreds while most features are below 10, so raw k-means clusters mainly on
              proline. Standardising lets all 13 measurements contribute, and agreement with the cultivars more than doubles.'''),
        SUMMARY(
            'K-means minimises the total squared distance of points to their cluster centre by alternating assignment and update steps.',
            'It finds a local minimum: use k-means++, several restarts and a fixed random_state.',
            'Distances depend on units: standardise, and transform skewed features, before clustering.',
            'Describe clusters in the original units; their names are hypotheses to check.',
            'K-means assumes round, similar clusters and always returns k groups, even when the data have none.',
        ),
    ])

L2 = lesson(
    'us-l2', 'Hierarchical Clustering and DBSCAN', 'us-m1',
    objectives=[
        'Build an agglomerative clustering by hand and read its dendrogram',
        'Explain how single, complete, average and Ward linkage define the distance between clusters, and how each behaves',
        'Describe how DBSCAN separates core, border and noise points, and choose eps with a k-distance check',
        'Choose between k-means, hierarchical clustering and density-based methods for a given problem',
    ],
    prerequisites=['Lesson 1 of this course'],
    references=[
        ('sklearn-clustering', '2.3.6 Hierarchical clustering; 2.3.7 DBSCAN; 2.3.8 HDBSCAN'),
        ('isl', 'Section 12.4.2, Hierarchical clustering'),
        ('esl', 'Section 14.3.12, Hierarchical clustering'),
        ('scipy-hierarchy', 'scipy.cluster.hierarchy'),
    ],
    blocks=[
        P('''K-means asks for the number of clusters in advance and assumes they are round. This lesson covers two families
           that relax those demands. Hierarchical clustering builds a whole tree of nested groupings, from every point
           alone up to one cluster containing everything, and lets you choose where to cut it after seeing its shape.
           Density-based clustering, DBSCAN and its successor HDBSCAN, defines a cluster as a region where points are
           packed closely together, so clusters can take any shape, and points in sparse regions are labelled as noise
           rather than forced into a group. Both make different assumptions from k-means, and knowing those assumptions is
           what lets you choose.'''),
        H('Agglomerative clustering'),
        P('''Agglomerative clustering starts with every point as its own cluster and repeatedly merges the two closest
           clusters until one remains. The only real decision is what "closest" means for clusters that contain several
           points, the linkage. Single linkage uses the distance between the two nearest members, complete linkage the
           distance between the two farthest, average linkage the mean distance over all pairs, and Ward's method the
           increase in total within-cluster variance that the merge would cause, which makes it the hierarchical relative
           of k-means.'''),
        TABLE(['Linkage', 'Distance between clusters A and B', 'Tends to produce'], [
            ['single', 'the smallest distance between a point in A and a point in B', 'long chains; follows any shape but joins groups through stray bridges'],
            ['complete', 'the largest such distance', 'compact clusters of similar diameter'],
            ['average', 'the mean distance over all pairs', 'a compromise between single and complete'],
            ['ward', 'the increase in within-cluster sum of squares', 'compact, similar-sized clusters, like k-means'],
        ]),
        CODE('python', '''
            import numpy as np
            from scipy.cluster.hierarchy import linkage

            x = np.array([1.0, 2.0, 4.0, 8.0, 9.0]).reshape(-1, 1)
            for method in ["single", "complete", "average"]:
                merges = linkage(x, method=method)
                print(f"{method:<8} merge heights {merges[:, 2].round(2).tolist()}")
            print(linkage(x, method="average").round(2))
            ''', result='''
            single   merge heights [1.0, 1.0, 2.0, 4.0]
            complete merge heights [1.0, 1.0, 3.0, 8.0]
            average  merge heights [1.0, 1.0, 2.5, 6.17]
            [[0.   1.   1.   2.  ]
             [3.   4.   1.   2.  ]
             [2.   5.   2.5  3.  ]
             [6.   7.   6.17 5.  ]]
            ''', run=True, chain=True),
        P('''Five points on a line make the mechanics visible. The first two merges are the same for every linkage: 1 with 2,
           and 8 with 9, both at distance 1. Then the point 4 joins the cluster {1, 2}: at height 2 under single linkage,
           its distance to the nearer point 2; at 3 under complete linkage, its distance to the farther point 1; and at
           2.5 under average linkage. The final merge of {1, 2, 4} with {8, 9} happens at 4, 8 or 6.17, the last being
           the mean of the six pairwise distances, 37 / 6. Each row of scipy's linkage matrix records one merge: the two
           clusters joined, where numbers from 5 upwards refer to clusters created by earlier rows, the merge height, and
           the size of the new cluster.'''),
        H('Reading a dendrogram'),
        CODE('python', '''
            import matplotlib.pyplot as plt
            from scipy.cluster.hierarchy import cophenet, dendrogram, fcluster, set_link_color_palette
            from scipy.spatial.distance import pdist
            from sklearn.datasets import make_blobs

            X, y = make_blobs(n_samples=30, centers=[[0, 0], [4, 0], [2, 3.5]], cluster_std=0.6, random_state=560)
            Z = linkage(X, method="ward")
            print("heights of the last four merges:", Z[-4:, 2].round(2).tolist())
            for k in [2, 3, 4]:
                print(f"cut into {k} clusters: sizes {np.bincount(fcluster(Z, t=k, criterion='maxclust'))[1:].tolist()}")
            print("cut at height 4.0: sizes", np.bincount(fcluster(Z, t=4.0, criterion="distance"))[1:].tolist())
            print(f"cophenetic correlation {cophenet(Z, pdist(X))[0]:.3f}")
            set_link_color_palette(["#0072B2", "#009E73", "#CC79A7"])
            fig, ax = plt.subplots(figsize=(9, 4.5))
            dendrogram(Z, ax=ax, color_threshold=4.0, above_threshold_color="#9CA3AF", no_labels=True)
            ax.axhline(4.0, color="#D55E00", linestyle="--", linewidth=1.5)
            ax.set_ylabel("merge height (Ward)")
            ax.set_xlabel("30 points")
            ''', result='''
            heights of the last four merges: [2.31, 3.81, 12.71, 12.87]
            cut into 2 clusters: sizes [10, 20]
            cut into 3 clusters: sizes [10, 10, 10]
            cut into 4 clusters: sizes [10, 10, 4, 6]
            cut at height 4.0: sizes [10, 10, 10]
            cophenetic correlation 0.885
            ''', run=True, chain=True, figure='us-dendrogram'),
        FIG('us-dendrogram', 'A dendrogram of 30 points. Three coloured subtrees of ten leaves each join at low heights, all below about 4. Two grey links above them join the three subtrees at heights of about 12.7 and 12.9. A dashed horizontal line at height 4 crosses exactly three vertical branches.',
            '''Ward dendrogram of 30 points drawn from three groups. Leaves are points; the height of each join is the cost
               of that merge. The long vertical gap between about 4 and 12.7 says the data fall naturally into three
               clusters, and the dashed cut at 4 recovers them.'''),
        P('''The dendrogram draws every merge as a horizontal bar at its height. Read it from the top: the last two merges
           happen at 12.7 and 12.9, far above everything else, while all merges below them are under 4. That long gap is
           the signal: cutting anywhere inside it gives three clusters, and the three groups of ten match the three
           generating centres exactly. fcluster cuts the tree either into a requested number of clusters or at a
           height. The cophenetic correlation, 0.885, measures how faithfully the tree's merge heights preserve the
           original pairwise distances; values near 1 mean the tree is an honest summary.'''),
        H('Linkage changes the answer'),
        CODE('python', '''
            import numpy as np
            from sklearn.cluster import AgglomerativeClustering
            from sklearn.datasets import make_blobs, make_moons
            from sklearn.metrics import adjusted_rand_score

            X_moons, y_moons = make_moons(n_samples=400, noise=0.06, random_state=530)
            X_blobs, y_blobs = make_blobs(n_samples=600, centers=3, random_state=170)
            X_spread, y_spread = make_blobs(n_samples=600, centers=3, cluster_std=[1.0, 2.5, 0.5], random_state=170)
            print(f"{'linkage':<9}{'moons':>7}{'blobs':>7}{'spread':>8}")
            for method in ["single", "complete", "average", "ward"]:
                scores = [adjusted_rand_score(y, AgglomerativeClustering(n_clusters=k, linkage=method).fit_predict(X))
                          for X, y, k in [(X_moons, y_moons, 2), (X_blobs, y_blobs, 3), (X_spread, y_spread, 3)]]
                print(f"{method:<9}{scores[0]:>7.3f}{scores[1]:>7.3f}{scores[2]:>8.3f}")
            sizes = np.bincount(AgglomerativeClustering(n_clusters=3, linkage="single").fit_predict(X_blobs))
            print("single linkage on the blobs, cluster sizes:", sizes.tolist())
            ''', result='''
            linkage    moons  blobs  spread
            single     1.000  0.570   0.000
            complete   0.329  1.000   0.753
            average    0.274  1.000   0.863
            ward       0.279  1.000   0.951
            single linkage on the blobs, cluster sizes: [399, 200, 1]
            ''', run=True),
        P('''No linkage wins everywhere. Single linkage is the only one that separates the two moons, because it joins
           clusters through their nearest points and can follow a curve. The same property ruins it on the other datasets:
           two of the three blobs are chained together through a few points that happen to lie between them, and a
           single stray point becomes a cluster of its own. Ward and average linkage recover the blobs perfectly and do
           best on the unequal spreads, but cut the moons like k-means. Choose the linkage for the shape of cluster you
           expect, and look at the dendrogram before trusting a cut.'''),
        P('''Hierarchical clustering has a practical limit. It needs the distance between every pair of points: for 20,000
           points that is 200 million distances, about 1.6 GB in double precision, and the time grows faster still. It
           suits hundreds to a few tens of thousands of points, which covers many real tasks, such as grouping weather
           stations, regions or products, where the tree itself is part of the answer.'''),
        H('DBSCAN: clusters as dense regions'),
        P('''DBSCAN, density-based spatial clustering of applications with noise, takes a different view. Fix a radius, eps,
           and a count, min_samples. A point with at least min_samples points, itself included, within distance eps is a
           core point. Core points within eps of each other belong to the same cluster, and so do the non-core points
           within eps of a core point, called border points. Everything else is noise, label -1. The number of clusters
           is not specified; it emerges from the data. Clusters can have any shape, because they grow by chaining dense
           neighbourhoods, and isolated points are not forced into a group.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt
            import numpy as np
            from sklearn.cluster import DBSCAN
            from sklearn.datasets import make_moons
            from sklearn.metrics import adjusted_rand_score

            X, y = make_moons(n_samples=400, noise=0.06, random_state=530)
            for eps in [0.05, 0.1, 0.2, 0.3, 0.5]:
                labels = DBSCAN(eps=eps, min_samples=5).fit_predict(X)
                n_clusters = len(set(labels)) - (-1 in labels)
                print(f"eps {eps:<4}: {n_clusters:>2} cluster(s), {np.sum(labels == -1):>3} noise points, "
                      f"ARI {adjusted_rand_score(y, labels):.3f}")
            palette = np.array(["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00"])
            fig, axes = plt.subplots(1, 3, figsize=(10, 3.4))
            for ax, eps in zip(axes, [0.1, 0.15, 0.5]):
                labels = DBSCAN(eps=eps, min_samples=5).fit_predict(X)
                ax.scatter(X[:, 0], X[:, 1], c=np.where(labels == -1, "#9CA3AF", palette[labels % 5]), s=8)
                ax.set_title(f"eps = {eps}")
                ax.set_xticks([])
                ax.set_yticks([])
            fig.tight_layout()
            ''', result='''
            eps 0.05: 22 cluster(s), 252 noise points, ARI 0.018
            eps 0.1 :  5 cluster(s),   9 noise points, ARI 0.516
            eps 0.2 :  2 cluster(s),   0 noise points, ARI 1.000
            eps 0.3 :  2 cluster(s),   0 noise points, ARI 1.000
            eps 0.5 :  1 cluster(s),   0 noise points, ARI 0.000
            ''', run=True, chain=True, figure='us-dbscan-eps'),
        FIG('us-dbscan-eps', 'Three scatter plots of the two moons. At eps 0.1 the moons are broken into five coloured fragments with a few grey noise points. At eps 0.15 each moon is one colour, blue and orange. At eps 0.5 both moons are a single blue cluster.',
            '''DBSCAN on the two moons with three radii. Too small, and the moons break into fragments with grey noise
               points; well chosen, and each moon is one cluster; too large, and the dense regions bridge into one.'''),
        P('''With a radius of 0.05, most points do not have five neighbours that close, so 252 are noise and the rest form
           22 fragments. Between 0.15 and 0.3, DBSCAN recovers both moons perfectly, ARI 1.000, something neither k-means
           nor any linkage except single could do. At 0.5 the radius bridges the gap between the moons and everything
           becomes one cluster. DBSCAN is powerful, but eps must suit the data's density.'''),
        H('Choosing eps: the k-distance check'),
        CODE('python', '''
            from sklearn.neighbors import NearestNeighbors

            distances, _ = NearestNeighbors(n_neighbors=5).fit(X).kneighbors(X)
            k_dist = np.sort(distances[:, -1])
            print("distance to the 5th neighbour, percentiles 50/90/95/99/100:",
                  np.percentile(k_dist, [50, 90, 95, 99, 100]).round(3))
            db = DBSCAN(eps=0.15, min_samples=5).fit(X)
            core = np.zeros(len(X), dtype=bool)
            core[db.core_sample_indices_] = True
            print(f"eps 0.15: {core.sum()} core points, {np.sum(~core & (db.labels_ != -1))} border points, "
                  f"{np.sum(db.labels_ == -1)} noise; ARI {adjusted_rand_score(y, db.labels_):.3f}")
            ''', result='''
            distance to the 5th neighbour, percentiles 50/90/95/99/100: [0.069 0.104 0.128 0.155 0.202]
            eps 0.15: 393 core points, 7 border points, 0 noise; ARI 1.000
            ''', run=True, chain=True),
        P('''For each point, find the distance to its min_samples-th nearest neighbour; kneighbors counts the point itself
           as its first neighbour, matching how DBSCAN counts. Points inside clusters have small values; noise points have
           large ones. Sorting these distances and plotting them usually shows a bend, and eps is chosen near it, so that
           almost all points in dense regions are core points. Here 99% of points have their fifth neighbour within 0.155,
           and eps = 0.15 makes 393 of the 400 points core points and recovers both moons. For min_samples, a common
           starting point is twice the number of features, larger for noisy data.'''),
        H('HDBSCAN: varying density'),
        CODE('python', '''
            from sklearn.cluster import HDBSCAN

            hdb = HDBSCAN(min_cluster_size=20).fit(X)
            print(f"HDBSCAN: {len(set(hdb.labels_)) - (-1 in hdb.labels_)} clusters, {np.sum(hdb.labels_ == -1)} noise points, "
                  f"ARI {adjusted_rand_score(y, hdb.labels_):.3f}")
            ''', result='''
            HDBSCAN: 2 clusters, 4 noise points, ARI 0.970
            ''', run=True, chain=True),
        P('''DBSCAN uses one radius for the whole dataset, so it struggles when some clusters are much denser than others:
           any eps that separates the dense clusters dissolves the sparse ones into noise. HDBSCAN, available in
           scikit-learn since version 1.3, effectively runs DBSCAN at every radius and keeps the clusters that persist
           across the widest range. Its main parameter, min_cluster_size, is far easier to choose than eps, because it is
           expressed in points rather than distance units. Here it finds both moons without any tuning of a radius, labelling
           four points as noise.'''),
        P('''Density-based methods have two practical requirements. Features must be scaled, exactly as for k-means,
           because eps is a single distance applied in every direction. And they work best in few dimensions: as lesson 2 of
           Classification in Depth showed, distances between points become more and more alike as the number of features
           grows, so the contrast between dense and sparse regions fades and no eps separates them cleanly. With more than
           a handful of features, reduce the dimensions first, with PCA from module 2, and cluster the reduced data.'''),
        H('Geography and connectivity'),
        P('''Many clustering tasks in practice are spatial: grouping boreholes, health posts or market sites by location, or
           grouping neighbouring districts into service regions. Two features of scikit-learn help. First, DBSCAN accepts
           metric="haversine" with algorithm="ball_tree", which measures great-circle distance on the Earth's surface;
           coordinates must be given as latitude and longitude in radians, and eps is then a distance in kilometres
           divided by the Earth's radius, about 6,371 km, so a 5 km radius is eps = 5 / 6371. Treating degrees of
           latitude and longitude as ordinary coordinates distorts distances, especially far from the equator. Second,
           AgglomerativeClustering accepts a connectivity matrix, for example from kneighbors_graph, that allows merges
           only between neighbours. Clusters then stay geographically contiguous, which matters when the result must be
           a set of regions a field team can actually cover.'''),
        H('Choosing a method'),
        TABLE(['Method', 'Needs k?', 'Cluster shapes', 'Noise points', 'Scale'], [
            ['k-means', 'yes', 'round, similar spread', 'forced into clusters', 'millions of points'],
            ['Gaussian mixture', 'yes', 'elliptical, each its own spread', 'forced, but with low probability', 'large'],
            ['agglomerative (ward)', 'cut the tree', 'compact', 'forced into clusters', 'up to tens of thousands'],
            ['agglomerative (single)', 'cut the tree', 'any, but chains', 'can isolate outliers', 'up to tens of thousands'],
            ['DBSCAN', 'no', 'any, one density', 'labelled -1', 'large, with an index'],
            ['HDBSCAN', 'no', 'any, varying density', 'labelled -1', 'large'],
        ]),
        H('Common mistakes'),
        LIST(
            'Cutting a dendrogram at an arbitrary height without looking for a gap in merge heights.',
            'Using single linkage on noisy data, where one bridge of points chains clusters together.',
            'Choosing eps without looking at the scale of nearest-neighbour distances, or without scaling features first.',
            'Discarding DBSCAN noise points without examining them; they may be the most interesting rows.',
            'Running hierarchical clustering on so many points that the distance matrix exhausts memory.',
        ),
        EX('ex1', 'Single and complete linkage by hand',
           'Predict merge heights, then check them with scipy.',
           '''For the one-dimensional points 2, 3, 7, 12 and 13, work out the four merge heights under single and under complete
              linkage by hand. Then print the merge heights from scipy's linkage for both methods as lists.''',
           solution='''
            import numpy as np
            from scipy.cluster.hierarchy import linkage

            x = np.array([2.0, 3.0, 7.0, 12.0, 13.0]).reshape(-1, 1)
            print(linkage(x, "single")[:, 2].tolist(), linkage(x, "complete")[:, 2].tolist())
            ''',
           expected='''
            [1.0, 1.0, 4.0, 5.0] [1.0, 1.0, 5.0, 11.0]
            ''',
           hint='The first two merges, 2 with 3 and 12 with 13, are the same under both linkages.',
           hints=['Under complete linkage, the distance from 7 to the cluster {2, 3} is 7 - 2 = 5.'],
           checks=['linkage(x, "single")', 'linkage(x, "complete")'],
           starter='''
            import numpy as np
            from scipy.cluster.hierarchy import linkage

            x = np.array([2.0, 3.0, 7.0, 12.0, 13.0]).reshape(-1, 1)
            ''',
           explanation='''Single linkage joins 7 to {2, 3} at 4 and the two groups at 12 - 7 = 5; complete linkage joins 7 at 5
              and the two groups at 13 - 2 = 11. Complete linkage's final merge is much higher because it measures the widest gap.'''),
        EX('ex2', 'DBSCAN finds planted outliers',
           'Use the noise label to flag unusual points.',
           '''The starter builds two dense groups of 300 points in total and appends 15 points scattered uniformly over the
              area. Run DBSCAN(eps=0.8, min_samples=8), then print the number of clusters, the number of noise points, and
              how many of the 15 planted points are labelled noise.''',
           solution='''
            import numpy as np
            from sklearn.cluster import DBSCAN
            from sklearn.datasets import make_blobs

            X_groups, _ = make_blobs(n_samples=300, centers=[[0, 0], [6, 6]], cluster_std=0.8, random_state=570)
            planted = np.random.default_rng(570).uniform(-4, 10, size=(15, 2))
            X = np.vstack([X_groups, planted])
            labels = DBSCAN(eps=0.8, min_samples=8).fit_predict(X)
            print(len(set(labels)) - (-1 in labels), int(np.sum(labels == -1)), int(np.sum(labels[-15:] == -1)))
            ''',
           expected='''
            2 18 13
            ''',
           hint='Noise points have the label -1; the planted points are the last 15 rows.',
           hints=['The number of clusters is the number of distinct labels, minus one if -1 is among them.'],
           checks=['DBSCAN(eps=0.8, min_samples=8)', 'labels[-15:]'],
           starter='''
            import numpy as np
            from sklearn.cluster import DBSCAN
            from sklearn.datasets import make_blobs

            X_groups, _ = make_blobs(n_samples=300, centers=[[0, 0], [6, 6]], cluster_std=0.8, random_state=570)
            planted = np.random.default_rng(570).uniform(-4, 10, size=(15, 2))
            X = np.vstack([X_groups, planted])
            ''',
           explanation='''DBSCAN finds the two groups and labels 18 points as noise: 13 of the planted points, plus 5 genuine
              points on the fringes of the groups. Two planted points happened to fall inside a dense group and cannot be
              told apart from it. Noise labels are a useful first screen for anomalies, the subject of module 2.'''),
        SUMMARY(
            'Agglomerative clustering merges the closest clusters step by step; the linkage defines "closest".',
            'A dendrogram shows every merge; a long gap in merge heights suggests where to cut.',
            'Single linkage follows any shape but chains; Ward and average linkage favour compact clusters.',
            'DBSCAN grows clusters from dense neighbourhoods and labels sparse points as noise; eps must match the density.',
            'HDBSCAN handles clusters of different densities and needs only a minimum cluster size.',
        ),
    ])

L3 = lesson(
    'us-l3', 'Evaluating Clusters', 'us-m1',
    objectives=[
        'Compute the silhouette of a point by hand and compare k with internal indices',
        'Recognise when internal indices mislead, including on data with no clusters at all',
        'Test whether clusters are stable under resampling with the adjusted Rand index',
        'Describe clusters with simple rules and judge them by whether they support a decision',
    ],
    prerequisites=['Lessons 1 and 2 of this course', 'Statistical Inference: the bootstrap'],
    references=[
        ('sklearn-metrics', 'Clustering performance evaluation'),
        ('sklearn-clustering', '2.3.11 Clustering performance evaluation'),
        ('isl', 'Section 12.4.3, Practical issues in clustering'),
        ('esl', 'Section 14.3.11, Practical issues'),
    ],
    blocks=[
        P('''A supervised model can be checked against held-out labels. A clustering has no such answer key, which makes
           evaluation both harder and more important: every algorithm returns clusters, and lesson 1 showed k-means
           cutting perfectly uniform data into three tidy groups. This lesson assembles the evidence that clusters are
           worth something. Internal indices measure how compact and separated clusters are. Stability checks ask
           whether the same clusters appear when the data change slightly. External checks compare clusters with
           information that was not used to make them. And usefulness, the final test, asks whether anyone can act
           differently because of them. No single number settles the question; together they make a case.'''),
        H('The silhouette'),
        P('''The silhouette compares, for each point, how close it is to its own cluster with how close it is to the nearest
           other cluster. Let a be the point's mean distance to the other members of its cluster, and b its mean distance
           to the members of the nearest other cluster. The silhouette is near 1 when the point sits well inside its
           cluster, near 0 when it lies on a boundary, and negative when it is closer to another cluster than to its
           own.'''),
        F(r's(i) = \frac{b(i) - a(i)}{\max\{a(i),\, b(i)\}}',
          ('a(i)', 'mean distance from point i to the other points in its own cluster'),
          ('b(i)', 'mean distance from point i to the points of the nearest other cluster'),
          ('s(i)', 'between -1 and 1; the mean over all points summarises the clustering')),
        CODE('python', '''
            import numpy as np
            from sklearn.metrics import silhouette_samples, silhouette_score

            X = np.array([[0, 0], [0, 1], [1, 0], [5, 5], [5, 6], [6, 5.5]], dtype=float)
            labels = np.array([0, 0, 0, 1, 1, 1])
            a = np.mean([np.linalg.norm(X[0] - X[j]) for j in [1, 2]])        # own cluster
            b = np.mean([np.linalg.norm(X[0] - X[j]) for j in [3, 4, 5]])     # nearest other cluster
            print(f"point 0: a = {a:.3f}, b = {b:.3f}, silhouette = {(b - a) / max(a, b):.3f}")
            print("all points:", silhouette_samples(X, labels).round(3), "mean", round(silhouette_score(X, labels), 3))
            ''', result='''
            point 0: a = 1.000, b = 7.674, silhouette = 0.870
            all points: [0.87  0.827 0.828 0.84  0.856 0.855] mean 0.846
            ''', run=True),
        P('''The first point is at distance 1 from both of its companions and about 7.7 from the other group, so its
           silhouette is (7.674 - 1) / 7.674 = 0.870. All six points score above 0.8: two tight, distant groups.
           Computing the silhouette needs every pairwise distance, so for large datasets pass sample_size to
           silhouette_score to estimate it from a random subset.'''),
        H('Comparing k with internal indices'),
        P('''Two other indices are common. The Davies-Bouldin index averages, over clusters, the worst ratio of within-cluster
           spread to between-centre distance; lower is better. The Calinski-Harabasz index is the ratio of between-cluster
           to within-cluster dispersion, adjusted for the number of clusters; higher is better. Applied to the customer
           data of lesson 1, all three can be computed for each candidate k alongside the inertia.'''),
        CODE('python', CUSTOMERS + '''
    import matplotlib.pyplot as plt
    from sklearn.cluster import KMeans
    from sklearn.metrics import calinski_harabasz_score, davies_bouldin_score, silhouette_score
    from sklearn.preprocessing import StandardScaler

    customers, hidden_segment = make_customers(2000, 520)
    logged = customers.assign(tx_per_month=np.log(customers.tx_per_month),
                              avg_amount_mru=np.log(customers.avg_amount_mru))
    Z = StandardScaler().fit_transform(logged)
    ks, inertias, silhouettes = list(range(2, 9)), [], []
    print("k   silhouette  Davies-Bouldin  Calinski-Harabasz")
    for k in ks:
        model = KMeans(k, n_init=10, random_state=0).fit(Z)
        inertias.append(model.inertia_)
        silhouettes.append(silhouette_score(Z, model.labels_))
        print(f"{k:<2}  {silhouettes[-1]:>10.3f}  {davies_bouldin_score(Z, model.labels_):>14.3f}  "
              f"{calinski_harabasz_score(Z, model.labels_):>17.0f}")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.6))
    ax1.plot(ks, inertias, marker="o", color="#0072B2")
    ax1.set_xlabel("number of clusters k")
    ax1.set_ylabel("inertia")
    ax1.set_title("Elbow")
    ax2.plot(ks, silhouettes, marker="o", color="#009E73")
    ax2.set_xlabel("number of clusters k")
    ax2.set_ylabel("mean silhouette")
    ax2.set_title("Silhouette")
    fig.tight_layout()
''', result='''
            k   silhouette  Davies-Bouldin  Calinski-Harabasz
            2        0.485           0.876               1913
            3        0.593           0.665               3185
            4        0.631           0.559               3940
            5        0.425           1.075               3317
            6        0.420           1.102               2839
            7        0.310           1.384               2536
            8        0.226           1.577               2319
            ''', run=True, chain=True, figure='us-choose-k'),
        FIG('us-choose-k', 'Two line charts against the number of clusters from 2 to 8. Left, inertia falls steeply from 2 to 4 and then flattens. Right, the mean silhouette rises from about 0.49 at k 2 to a peak of about 0.63 at k 4, then drops sharply to about 0.43 at k 5 and keeps falling to about 0.23 at k 8.',
            '''Two views of the same choice for the customer data. The inertia flattens after k = 4, and the silhouette peaks at
               k = 4. When independent views agree, the choice is easier to defend.'''),
        P('''Here every index agrees: silhouette and Calinski-Harabasz are highest, and Davies-Bouldin lowest, at k = 4, which
           is also where the elbow sits. This is the easy case, because the data were generated from four well-separated
           segments. On real data the indices often disagree, or rise and fall gently with no clear winner, and then they
           narrow the range of sensible k rather than choose it.'''),
        H('When indices mislead'),
        CODE('python', '''
            import numpy as np
            from sklearn.cluster import KMeans
            from sklearn.datasets import make_moons
            from sklearn.metrics import silhouette_score

            uniform = np.random.default_rng(540).uniform(0, 10, size=(500, 2))
            for k in [2, 3, 4, 5]:
                labels = KMeans(k, n_init=10, random_state=0).fit_predict(uniform)
                print(f"structureless data, k={k}: silhouette {silhouette_score(uniform, labels):.3f}")
            X, y = make_moons(n_samples=400, noise=0.06, random_state=530)
            print(f"two moons: k-means split {silhouette_score(X, KMeans(2, n_init=10, random_state=0).fit_predict(X)):.3f}, "
                  f"true moons {silhouette_score(X, y):.3f}")
            ''', result='''
            structureless data, k=2: silhouette 0.357
            structureless data, k=3: silhouette 0.381
            structureless data, k=4: silhouette 0.393
            structureless data, k=5: silhouette 0.382
            two moons: k-means split 0.492, true moons 0.331
            ''', run=True),
        P('''Two warnings in one output. First, uniformly scattered points with no clusters at all reach silhouettes near
           0.4 at every k. A silhouette of 0.4 on real data is therefore weak evidence of structure; compare it with the
           silhouette of the same algorithm on data with the structure removed, for example each column shuffled
           independently, or uniform points in the same range. Second, on the two moons, k-means' wrong answer scores
           0.492 while the true moons score only 0.331. The silhouette uses straight-line distances to whole clusters, so
           it favours compact, convex clusters, exactly what k-means produces. Internal indices share the assumptions of
           the algorithms they resemble, and cannot referee between algorithms with different assumptions.'''),
        H('Stability'),
        P('''Real clusters should survive small changes to the data. A stability check refits the clustering on bootstrap
           samples, assigns every original point with each refitted model, and measures agreement with the original
           clustering using the adjusted Rand index. Clusters that appear only for one particular sample are artefacts.'''),
        CODE('python', '''
            from sklearn.metrics import adjusted_rand_score

            for k in [3, 4, 5, 6]:
                rng = np.random.default_rng(550)
                reference = KMeans(k, n_init=10, random_state=0).fit(Z)
                scores = []
                for b in range(20):
                    rows = rng.integers(0, len(Z), len(Z))
                    refit = KMeans(k, n_init=10, random_state=b).fit(Z[rows])
                    scores.append(adjusted_rand_score(reference.labels_, refit.predict(Z)))
                print(f"k={k}: mean ARI {np.mean(scores):.3f}, worst {np.min(scores):.3f}")
            ''', result='''
            k=3: mean ARI 0.999, worst 0.994
            k=4: mean ARI 1.000, worst 0.999
            k=5: mean ARI 0.950, worst 0.874
            k=6: mean ARI 0.827, worst 0.685
            ''', run=True, chain=True),
        P('''With three or four clusters, every bootstrap refit reproduces the original grouping almost exactly. With five
           or six, k-means must split a real segment somewhere, and where it splits changes from sample to sample: the
           worst agreement falls to 0.685. Stability alone cannot pick k, since a too-small k can be very stable, as k = 3
           shows, but it is good evidence against clusters that are not really there.'''),
        H('Describing clusters with rules'),
        CODE('python', '''
            from sklearn.tree import DecisionTreeClassifier, export_text

            segments = KMeans(4, n_init=10, random_state=0).fit_predict(Z)
            tree = DecisionTreeClassifier(max_depth=3, random_state=0).fit(customers, segments)
            print(export_text(tree, feature_names=list(customers.columns), decimals=1))
            print(f"these rules reproduce {tree.score(customers, segments):.1%} of the cluster assignments")
            ''', result='''
            |--- rural_share <= 0.4
            |   |--- airtime_share <= 0.3
            |   |   |--- tx_per_month <= 29.5
            |   |   |   |--- class: 2
            |   |   |--- tx_per_month >  29.5
            |   |   |   |--- class: 3
            |   |--- airtime_share >  0.3
            |   |   |--- tx_per_month <= 12.0
            |   |   |   |--- class: 0
            |   |   |--- tx_per_month >  12.0
            |   |   |   |--- class: 1
            |--- rural_share >  0.4
            |   |--- tx_per_month <= 23.5
            |   |   |--- airtime_share <= 0.6
            |   |   |   |--- class: 0
            |   |   |--- airtime_share >  0.6
            |   |   |   |--- class: 1
            |   |--- tx_per_month >  23.5
            |   |   |--- airtime_share <= 0.4
            |   |   |   |--- class: 3
            |   |   |--- airtime_share >  0.4
            |   |   |   |--- class: 1

            these rules reproduce 99.6% of the cluster assignments
            ''', run=True, chain=True),
        P('''A shallow decision tree trained to predict the cluster labels from the original features turns clusters into
           rules in business terms: a customer sending at most 40% of transfers to rural areas, spending at most 30% on
           airtime and making fewer than 30 transactions a month is in the large-transfer segment. The rules reproduce
           99.6% of the assignments, so they are a faithful summary. When a shallow tree cannot reproduce the clusters,
           the clusters depend on subtle combinations of features, which makes them harder to explain and to act on.'''),
        H('External checks and usefulness'),
        P('''The strongest evidence comes from outside the clustering. If labels exist for some rows, compare them with the
           clusters using the adjusted Rand index, as lesson 1 did with the hidden segments. If other variables exist that
           were not used to build the clusters, check whether clusters differ on them: if the large-transfer segment also
           has far more business registrations, the clustering has captured something real. And ask the decisive
           question: would the organisation do anything differently for each cluster, different products, different
           messages, different support? Clusters that are statistically tidy but lead to no different action are not
           worth maintaining; clusters that are slightly untidy but match how the business works often are.'''),
        H('A no-structure baseline in practice'),
        P('''The uniform example above suggests a general check. Make a copy of the prepared data in which each column is
           shuffled independently, which keeps every feature's distribution but destroys the relationships between
           features, and therefore any clusters. Run the same algorithm with the same k on the shuffled copy, repeat a few
           times, and compare the silhouettes. If the real data's silhouette is far above the shuffled ones, the clusters
           reflect relationships between features. If the two are close, the clusters may simply be slicing up
           a cloud. The same idea underlies the gap statistic, which compares the inertia on real data with its
           expected value under a reference distribution with no clusters.'''),
        H('Comparing two clusterings'),
        P('''The adjusted Rand index counts pairs of points: it asks, for every pair, whether the two clusterings agree on
           putting them together or apart, then corrects for the agreement expected by chance. The adjusted mutual
           information, adjusted_mutual_info_score, measures instead how much knowing one clustering tells you about the
           other. Both ignore cluster names and both are 1 for identical partitions and about 0 for random ones. Use them
           to compare two algorithms, two values of k or two runs, and to compare a clustering with labels when labels
           exist. Neither says which of two clusterings is right; they say only how much they agree.'''),
        H('Clusters over time'),
        P('''Segments built today will be rebuilt next quarter on new data, and two problems follow. Cluster numbers are
           arbitrary, so the "large-transfer" segment may be cluster 2 this time and cluster 0 next time; match new clusters
           to old ones by their centres, for example with scipy.optimize.linear_sum_assignment on the matrix of distances
           between old and new centres, so that names stay stable. And the segments themselves can change: a segment that
           grows or shrinks sharply, or whose profile shifts, is a business signal worth reporting, not a nuisance to
           hide. Keep the preparation steps, such as the log transform and the scaler fitted on the reference data,
           fixed and versioned, or changes in the clusters will reflect changes in preparation rather than in
           customers.'''),
        H('Reporting a clustering'),
        P('''A clustering report that others can trust states what was clustered and why, which features were used and how
           they were prepared, which algorithms and values of k were tried, the evidence for the chosen solution from
           indices, stability and outside variables, a profile of each cluster in original units with its size, and the
           limits: what the clusters do not capture, and which customers sit near boundaries. That last point matters,
           because a customer who is 51% like one segment and 49% like another should not be treated as firmly in
           either.'''),
        H('A checklist'),
        LIST(
            'Prepare features deliberately: scaling, transformations and weighting decide what "similar" means.',
            'Try more than one algorithm and more than one k, and look at the clusters, not just the indices.',
            'Compare internal indices with the same algorithm on structureless data.',
            'Check stability under bootstrap resampling.',
            'Describe clusters in original units and with simple rules.',
            'Validate against outside information and against the decision the clusters are meant to support.',
        ),
        H('Common mistakes'),
        LIST(
            'Treating the k with the best silhouette as the true number of clusters.',
            'Using the silhouette to compare algorithms with different cluster shapes, such as k-means and DBSCAN.',
            'Reporting clusters without a stability check.',
            'Describing clusters only in standardised units that no stakeholder understands.',
            'Forgetting that clusters are a summary chosen by the analyst, not a fact discovered in the data.',
        ),
        EX('ex1', 'A silhouette by hand',
           'Compute a and b for one point, then the silhouette.',
           '''For the points [[1, 1], [2, 1], [1, 2], [6, 6], [7, 6]] with labels [0, 0, 0, 1, 1], compute a and b for the first
              point by hand with np.linalg.norm, then its silhouette. Print a, b and the silhouette rounded to three
              decimals, followed by silhouette_samples for the first point rounded to three decimals.''',
           solution='''
            import numpy as np
            from sklearn.metrics import silhouette_samples

            X = np.array([[1, 1], [2, 1], [1, 2], [6, 6], [7, 6]], dtype=float)
            labels = np.array([0, 0, 0, 1, 1])
            a = np.mean([np.linalg.norm(X[0] - X[j]) for j in [1, 2]])
            b = np.mean([np.linalg.norm(X[0] - X[j]) for j in [3, 4]])
            print(round(a, 3), round(b, 3), round((b - a) / max(a, b), 3), round(silhouette_samples(X, labels)[0], 3))
            ''',
           expected='''
            1.0 7.441 0.866 0.866
            ''',
           hint='a uses the other members of the point\'s own cluster; b uses the members of the other cluster.',
           hints=['The distances from (1, 1) to (6, 6) and (7, 6) are the square roots of 50 and 61.'],
           checks=['np.linalg.norm', 'silhouette_samples'],
           starter='''
            import numpy as np
            from sklearn.metrics import silhouette_samples

            X = np.array([[1, 1], [2, 1], [1, 2], [6, 6], [7, 6]], dtype=float)
            labels = np.array([0, 0, 0, 1, 1])
            ''',
           explanation='''a = 1 and b = (7.071 + 7.810) / 2 = 7.441, so the silhouette is 6.441 / 7.441 = 0.866, matching
              scikit-learn.'''),
        EX('ex2', 'Choosing k by silhouette',
           'Compare k from 2 to 8 on generated data.',
           '''Generate make_blobs(n_samples=500, centers=5, cluster_std=1.2, random_state=580). For k from 2 to 8, fit
              KMeans(k, n_init=10, random_state=0) and compute the mean silhouette. Print a dictionary from k to the
              silhouette rounded to three decimals, then the k with the highest silhouette.''',
           solution='''
            from sklearn.cluster import KMeans
            from sklearn.datasets import make_blobs
            from sklearn.metrics import silhouette_score

            X, _ = make_blobs(n_samples=500, centers=5, cluster_std=1.2, random_state=580)
            scores = {k: round(silhouette_score(X, KMeans(k, n_init=10, random_state=0).fit_predict(X)), 3)
                      for k in range(2, 9)}
            print(scores, max(scores, key=scores.get))
            ''',
           expected='''
            {2: 0.573, 3: 0.529, 4: 0.638, 5: 0.505, 6: 0.495, 7: 0.418, 8: 0.369} 4
            ''',
           hint='A dictionary comprehension keeps k and its score together.',
           hints=['max(scores, key=scores.get) returns the key with the largest value.'],
           checks=['silhouette_score', 'range(2, 9)'],
           starter='''
            from sklearn.cluster import KMeans
            from sklearn.datasets import make_blobs
            from sklearn.metrics import silhouette_score

            X, _ = make_blobs(n_samples=500, centers=5, cluster_std=1.2, random_state=580)
            ''',
           explanation='''The silhouette prefers four clusters, although the data were generated from five centres: two of
              the centres lie only 0.7 apart, so their points overlap almost completely and treating them as one group
              scores better. The number of clusters is a modelling choice, not a fact the data reveal unambiguously.'''),
        SUMMARY(
            'The silhouette compares each point\'s distance to its own cluster with its distance to the nearest other cluster.',
            'Silhouette, Davies-Bouldin and Calinski-Harabasz narrow the choice of k but favour compact, convex clusters.',
            'Structureless data can score respectably, so compare with a no-structure baseline.',
            'Stable clusters reappear under bootstrap resampling; unstable ones are likely artefacts.',
            'Describe clusters with simple rules in original units, and judge them by the decisions they support.',
        ),
    ])

LESSONS = [L1, L2, L3]

QUIZ = quiz('us-m1-quiz', 'Module 1 quiz: Clustering', 'us-m1', difficulty='Intermediate', minutes=12, questions=[
    Q('mcq', 'Which quantity does k-means try to minimise?',
      ['The number of clusters', 'The total squared distance from points to their cluster centres', 'The silhouette', 'The distance between centres'], 1,
      '''That total is the inertia, or within-cluster sum of squares.''',
      ('sklearn-clustering', 'K-means')),
    Q('scenario', 'Customer data contain income in ouguiya and the share of spending on airtime. K-means on raw values produces clusters that differ only in income. Why?',
      ['K-means ignores small features', 'Income has far larger units, so it dominates the distances', 'Too few clusters', 'The data have no structure'], 1,
      '''Standardise the features so that each contributes comparably.''',
      ('sklearn-preprocessing', 'Standardization')),
    Q('true-false', 'True or false: k-means can return three clusters for data that contain no clusters at all.',
      ['True', 'False'], 0,
      '''K-means always returns k groups; whether they are real must be checked separately.''',
      ('isl', 'Section 12.4.3')),
    Q('mcq', 'Which clustering method can recover two interleaved crescent shapes?',
      ['K-means', 'Ward linkage', 'DBSCAN with a suitable eps', 'A Gaussian mixture with two components'], 2,
      '''DBSCAN grows clusters through dense neighbourhoods and can follow curves.''',
      ('sklearn-clustering', 'DBSCAN')),
    Q('math', 'One-dimensional points 1, 2 and 6. Under complete linkage, at what height does 6 join the cluster {1, 2}?',
      ['4', '5', '4.5', '1'], 1,
      '''Complete linkage uses the largest distance, 6 - 1 = 5.''',
      ('scipy-hierarchy', 'linkage')),
    Q('mcq', 'In DBSCAN, what is a border point?',
      ['A point with no neighbours', 'A point within eps of a core point that is not itself a core point', 'The centre of a cluster', 'Any point labelled -1'], 1,
      '''Border points join a cluster without having enough neighbours to extend it.''',
      ('sklearn-clustering', 'DBSCAN')),
    Q('math', 'A point has mean distance 2 to its own cluster and 8 to the nearest other cluster. What is its silhouette?',
      ['0.75', '0.25', '-0.75', '4'], 0,
      '''(8 - 2) / 8 = 0.75.''',
      ('sklearn-metrics', 'Silhouette coefficient')),
    Q('scenario', 'k-means on the two moons has a higher silhouette than the true moon labels. What does this show?',
      ['The moons are not real clusters', 'The silhouette favours compact, convex clusters and cannot referee between methods with different assumptions', 'k-means is correct', 'The silhouette was computed wrongly'], 1,
      '''Internal indices share the assumptions of centroid-based methods.''',
      ('sklearn-metrics', 'Clustering performance evaluation')),
    Q('code-output', 'What does this print?',
      ['1.0', '0.0', '-1.0', '0.5'], 0,
      '''The two labelings define the same partition; ARI ignores the names of clusters.''',
      ('sklearn-metrics', 'Adjusted Rand index'),
      code='''
        from sklearn.metrics import adjusted_rand_score
        print(adjusted_rand_score([0, 0, 1, 1, 2, 2], [2, 2, 0, 0, 1, 1]))
        '''),
    Q('multiple-answer', '''Which are good evidence that clusters are real? (1) They reappear under bootstrap resampling.
       (2) They differ on variables not used to build them. (3) k-means converged. (4) Their silhouette clearly exceeds that
       of the same method on structureless data.''',
      ['1, 2 and 4', '1 and 3', '3 and 4', 'All four'], 0,
      '''Convergence only means the algorithm stopped; it always converges.''',
      ('isl', 'Section 12.4.3')),
])
