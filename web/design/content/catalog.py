"""
The course catalogue: every course the content pipeline writes, and the
order of every course in courses.json.

Hand-written courses (the ones in courses.json before the pipeline
existed) are named in ORDER but not in COURSES, and the build leaves their
lessons and quizzes exactly as they are. A course in COURSES is generated
from its module files; when it shares an id with a hand-written course
(training-first-model, models-in-production) it replaces it, keeping
every lesson and quiz id, so saved progress still points at the same items.

`bundle` is where a course is written:
  'main'  - courses.json, curricula.json, lessons.json, quizzes.json, which
            both the frontend and the API on the backend branch read;
  'mlops' - mlops.json, read by the frontend only, until the API registers
            a third track (docs/part03-backend-handoff.md).
"""

RED, PURPLE = '#E8291B', '#A466E8'

# Path order inside each track. Hand-written courses keep their ids.
ORDER = [
    # Data Engineering
    'python-foundations', 'python-craft', 'sql-fundamentals', 'sql-databases',
    'data-cleaning-pandas', 'data-analysis', 'data-pipelines', 'production-pipelines', 'data-platforms',
    # Machine Learning
    'math-for-ml', 'statistics-for-ml', 'statistical-inference', 'core-ml-algorithms',
    'training-first-model', 'regression', 'classification', 'unsupervised',
    'models-in-production', 'advanced-ml', 'deep-learning',
]

COURSES = [
    dict(
        id='python-craft', bundle='main', prefix='pc', stage='Data Engineering', stage_color=RED,
        icon='fa-brands fa-python', title='Writing Real Python', difficulty='Intermediate',
        description=(
            'Python Foundations taught you the language; this course teaches you to write Python other people can '
            'run, read and trust. Text processing, errors that are handled instead of hidden, modules, packages and '
            'virtual environments, classes, iterators and generators for data too big for memory, then debugging, '
            'testing with pytest and the habits that keep code clean as it grows.'),
        skills=['Strings and text', 'Exceptions', 'Modules and packages', 'Virtual environments', 'Classes',
                'Generators', 'Debugging', 'pytest'],
        tools=['Python 3', 'venv and pip', 'pytest', 'VS Code'],
        learn=[
            'Clean and parse real text with string methods and f-strings',
            'Handle, raise and design exceptions so bad records never pass silently',
            'Split code into modules and packages, and isolate dependencies in a virtual environment',
            'Model data with classes and dataclasses, and know when a function is enough',
            'Stream large files with iterators and generators',
            'Find bugs methodically, prove fixes with pytest, and keep code readable',
        ],
        modules=['pc_m1', 'pc_m2', 'pc_m3', 'pc_m4', 'pc_m5'], final='pc-final'),
    dict(
        id='sql-databases', bundle='main', prefix='db', stage='Data Engineering', stage_color=RED,
        icon='fa-solid fa-database', title='Databases and Data Modeling', difficulty='Intermediate',
        description=(
            'SQL Fundamentals taught you to ask questions of tables someone else built. This course is about '
            'building them: creating and changing data safely, modelling a real domain, normalising it, then the '
            'tools of working analysts and engineers - window functions, views, indexes and query plans, '
            'transactions - and where relational databases end and analytical and NoSQL systems begin.'),
        skills=['CRUD', 'Data modeling', 'Normalization', 'Window functions', 'Views', 'Indexes',
                'Transactions', 'OLTP vs OLAP', 'NoSQL'],
        tools=['SQLite', 'DuckDB', 'Python 3', 'sqlite3'],
        learn=[
            'Create tables with keys and constraints, and change data without losing any',
            'Model a domain as entities and relationships, and normalise it to third normal form',
            'Rank, compare and accumulate rows with window functions',
            'Read a query plan and add the index that changes it',
            'Use transactions so a multi-step change happens completely or not at all',
            'Choose between transactional, analytical and NoSQL stores for a workload',
        ],
        modules=['db_m1', 'db_m2', 'db_m3', 'db_m4', 'db_m5'], final='db-final'),
    dict(
        id='data-analysis', bundle='main', prefix='da', stage='Data Engineering', stage_color=RED,
        icon='fa-solid fa-chart-column', title='Data Analysis and Visualization', difficulty='Intermediate',
        description=(
            'From a clean table to an answer you can defend. NumPy for fast numerical work, pandas for grouping, '
            'reshaping and joining data from several sources, honest handling of outliers and data quality, then '
            'Matplotlib and Seaborn for charts that show what the data says - finished with a full exploratory '
            'analysis of a realistic dataset.'),
        skills=['NumPy', 'Grouping', 'Reshaping', 'Joins', 'Outliers', 'Data quality', 'Matplotlib', 'Seaborn', 'EDA'],
        tools=['Python 3', 'NumPy', 'pandas', 'Matplotlib', 'Seaborn'],
        learn=[
            'Compute with NumPy arrays, broadcasting and vectorised operations instead of loops',
            'Group, reshape and combine tables without silently losing or duplicating rows',
            'Detect outliers and decide, with a reason, what to do with each kind',
            'Validate a dataset against explicit quality rules',
            'Draw clear charts with Matplotlib and Seaborn and choose the right one for the question',
            'Run an exploratory analysis from question to defensible conclusion',
        ],
        modules=['da_m1', 'da_m2', 'da_m3', 'da_m4'], final='da-final'),
    dict(
        id='data-platforms', bundle='main', prefix='dpf', stage='Data Engineering', stage_color=RED,
        icon='fa-solid fa-network-wired', title='Data Platforms: Architecture, Spark, Kafka and Airflow',
        difficulty='Intermediate',
        description=(
            'How the pieces of a real data platform fit together. Architectures and ingestion from APIs, the file '
            'formats that matter (CSV, JSON, Parquet, Avro), warehouses, lakes and lakehouses, dimensional '
            'modelling and dbt, batch processing with Spark, streams with Kafka, orchestration with Airflow, and '
            'the monitoring, lineage, access control, retention and cost practices that keep it trustworthy. '
            'Everything runs locally and free; where a tool needs a broker, a cluster or Linux, the course says '
            'so, simulates what it can and labels what it cannot run.'),
        skills=['Data architecture', 'API ingestion', 'Parquet and Avro', 'Dimensional modeling', 'dbt',
                'Spark', 'Kafka', 'Airflow', 'Lineage', 'Monitoring'],
        tools=['Python 3', 'DuckDB', 'PyArrow', 'fastavro', 'dbt-core', 'PySpark', 'Apache Airflow',
               'confluent-kafka'],
        learn=[
            'Sketch a data architecture and justify each component against a requirement',
            'Ingest from paginated APIs politely and reliably',
            'Choose a file format from how the data will be read',
            'Design a star schema and build it with dbt models and tests',
            'Process data in batch with Spark and in motion with Kafka',
            'Orchestrate, monitor and govern pipelines so failures are visible and data is traceable',
        ],
        modules=['dpf_m1', 'dpf_m2', 'dpf_m3', 'dpf_m4'], final='dpf-final'),
    dict(
        id='math-for-ml', bundle='main', prefix='mth', stage='Machine Learning', stage_color=PURPLE,
        icon='fa-solid fa-square-root-variable', title='Mathematics for Machine Learning', difficulty='Beginner',
        description=(
            'The mathematics machine learning is built on, explained by intuition first and notation second. '
            'Functions and notation, vectors and matrices and what multiplying them means, derivatives and '
            'gradients and how a model uses them to learn, then probability: Bayes\' theorem and the '
            'distributions every later course assumes. Every formula is computed in NumPy so you can check it.'),
        skills=['Notation', 'Vectors', 'Matrices', 'Derivatives', 'Gradients', 'Optimization', "Bayes' theorem",
                'Distributions'],
        tools=['Python 3', 'NumPy', 'SciPy'],
        learn=[
            'Read the notation in ML papers and documentation without stalling',
            'Compute with vectors and matrices and explain what each operation means',
            'Explain a derivative and a gradient, and check one numerically',
            'Minimise a function with gradient descent and choose a learning rate',
            "Update a belief with Bayes' theorem and avoid the base-rate trap",
            'Recognise the common probability distributions and compute with them',
        ],
        modules=['mth_m1', 'mth_m2', 'mth_m3'], final='mth-final'),
    dict(
        id='statistical-inference', bundle='main', prefix='inf', stage='Machine Learning', stage_color=PURPLE,
        icon='fa-solid fa-scale-balanced', title='Statistical Inference and Testing', difficulty='Intermediate',
        description=(
            'How to tell a real effect from noise. Sampling distributions and the central limit theorem, '
            'estimation and the bias and variance of an estimator, hypothesis tests and what a p-value does and '
            'does not say, Student\'s t-tests, Fisher\'s F-test and ANOVA, covariance and correlation, and the '
            'difference between statistical and practical significance. Every test is run in SciPy and checked '
            'by simulation.'),
        skills=['Sampling distributions', 'Estimation', 'Hypothesis testing', 't-tests', 'F-test', 'ANOVA',
                'Covariance', 'Effect size', 'Bias and variance'],
        tools=['Python 3', 'NumPy', 'SciPy', 'statsmodels'],
        learn=[
            'Explain a sampling distribution and compute a standard error',
            'Judge an estimator by its bias, variance and mean squared error',
            'Run and interpret a hypothesis test, and state its errors honestly',
            'Choose and run the right t-test, F-test or ANOVA for a comparison',
            'Measure association with covariance and correlation without claiming causation',
            'Separate statistical significance from practical importance',
        ],
        modules=['inf_m1', 'inf_m2', 'inf_m3'], final='inf-final'),
    dict(
        id='training-first-model', bundle='main', prefix='tm', stage='Machine Learning', stage_color=PURPLE,
        icon='fa-solid fa-brain', title='Training Your First Model', difficulty='Intermediate',
        description=(
            'The complete workflow every machine learning project follows, done properly: framing the problem, '
            'splitting data into training, validation and test sets, scaling and encoding features, building '
            'pipelines that cannot leak, engineering features, measuring with cross-validation, diagnosing over- '
            'and underfitting through the bias-variance trade-off, then tuning hyperparameters and regularising.'),
        skills=['ML workflow', 'Train/validation/test', 'Scaling and encoding', 'Pipelines', 'Feature engineering',
                'Cross-validation', 'Bias-variance', 'Hyperparameter tuning', 'Regularization'],
        tools=['Python 3', 'scikit-learn', 'pandas'],
        learn=[
            'Frame a problem as supervised, unsupervised or semi-supervised learning',
            'Split data so the final score is an honest estimate',
            'Scale and encode features inside a pipeline that cannot leak',
            'Engineer features that carry real signal',
            'Measure with cross-validation and read learning curves',
            'Tune hyperparameters and regularise without fooling yourself',
        ],
        modules=['tm_m1', 'tm_m2', 'tm_m3'], final='tm-q2', replaces=True),
    dict(
        id='regression', bundle='main', prefix='rg', stage='Machine Learning', stage_color=PURPLE,
        icon='fa-solid fa-chart-line', title='Regression in Depth', difficulty='Intermediate',
        description=(
            'Regression from the ground up: ordinary least squares by hand and in scikit-learn, cost functions and '
            'gradient descent, multiple regression and how to interpret it, the assumptions behind it and the '
            'residual plots that test them, multicollinearity, every common metric from MAE to adjusted R-squared, '
            'polynomial features, and Ridge, Lasso and Elastic Net.'),
        skills=['OLS', 'Gradient descent', 'Multiple regression', 'Residual analysis', 'Multicollinearity',
                'Regression metrics', 'Polynomial regression', 'Regularization'],
        tools=['Python 3', 'NumPy', 'scikit-learn', 'statsmodels'],
        learn=[
            'Fit a line by ordinary least squares and by gradient descent, and show they agree',
            'Interpret coefficients in a multiple regression, with their limits',
            'Test regression assumptions with residuals and act on what they show',
            'Detect multicollinearity and explain why it makes coefficients unstable',
            'Choose between MAE, RMSE, R-squared and adjusted R-squared for a decision',
            'Control model complexity with polynomial features and Ridge, Lasso or Elastic Net',
        ],
        modules=['rg_m1', 'rg_m2', 'rg_m3'], final='rg-final'),
    dict(
        id='classification', bundle='main', prefix='cl', stage='Machine Learning', stage_color=PURPLE,
        icon='fa-solid fa-tags', title='Classification in Depth', difficulty='Intermediate',
        description=(
            'The classifiers you will actually use and how to judge them. Logistic regression, k-nearest neighbours, '
            'Naive Bayes and support vector machines; random forests, gradient boosting and XGBoost; then the '
            'confusion matrix, precision, recall and F1, ROC and precision-recall curves, threshold selection and '
            'class imbalance.'),
        skills=['Logistic regression', 'KNN', 'Naive Bayes', 'SVM', 'Random forests', 'Gradient boosting', 'XGBoost',
                'Precision and recall', 'ROC AUC', 'Class imbalance'],
        tools=['Python 3', 'scikit-learn', 'XGBoost', 'pandas'],
        learn=[
            'Explain how each major classifier draws its decision boundary',
            'Choose a classifier from the data and the constraints, not from habit',
            'Build and tune random forests and gradient-boosted trees',
            'Read a confusion matrix and pick the metric the problem needs',
            'Use ROC and precision-recall curves to choose a threshold',
            'Handle imbalanced classes without fooling the evaluation',
        ],
        modules=['cl_m1', 'cl_m2', 'cl_m3'], final='cl-final'),
    dict(
        id='unsupervised', bundle='main', prefix='us', stage='Machine Learning', stage_color=PURPLE,
        icon='fa-solid fa-circle-nodes', title='Unsupervised Learning', difficulty='Intermediate',
        description=(
            'Finding structure without labels. K-means, hierarchical clustering and DBSCAN, and how to tell whether '
            'clusters are real; principal component analysis and dimensionality reduction; and anomaly detection '
            'for the rare cases that matter most.'),
        skills=['K-means', 'Hierarchical clustering', 'DBSCAN', 'Cluster evaluation', 'PCA',
                'Dimensionality reduction', 'Anomaly detection'],
        tools=['Python 3', 'scikit-learn', 'SciPy', 'Matplotlib'],
        learn=[
            'Cluster data with k-means, hierarchical clustering and DBSCAN, and know when each fails',
            'Evaluate clusters with silhouette scores and with judgement',
            'Reduce dimensions with PCA and explain what a component is',
            'Detect anomalies with statistical rules, Isolation Forest and local outlier factor',
        ],
        modules=['us_m1', 'us_m2'], final='us-final'),
    dict(
        id='models-in-production', bundle='main', prefix='mp', stage='Machine Learning', stage_color=PURPLE,
        icon='fa-solid fa-shield-halved', title='Models That Survive Contact', difficulty='Advanced',
        description=(
            'A model that scores 0.95 in a notebook and fails in production usually was not a good model to begin '
            'with: the evaluation was wrong. This course covers leakage, the traps in accuracy, splitting data that '
            'has time in it, choosing a threshold from the cost of mistakes, and what happens to a model after it '
            'ships.'),
        skills=['Data leakage', 'Class imbalance', 'Time-aware validation', 'Threshold selection', 'Drift monitoring'],
        tools=['Python 3', 'scikit-learn', 'pandas', 'SciPy'],
        learn=[
            'Spot the four kinds of leakage before they flatter your results',
            'Explain why accuracy is the wrong metric for a rare event',
            'Split data correctly when the rows have an order in time',
            'Choose a decision threshold from the cost of each mistake',
            'Tell the difference between a drifting model and a broken pipeline',
        ],
        modules=['mp_m1', 'mp_m2', 'mp_m3'], final='mp-final', replaces=True),
    dict(
        id='advanced-ml', bundle='main', prefix='aml', stage='Machine Learning', stage_color=PURPLE,
        icon='fa-solid fa-wand-magic-sparkles', title='Applied ML: Time Series, Ensembles and Explainability',
        difficulty='Advanced',
        description=(
            'The topics that separate a working model from a trustworthy one. Time-series fundamentals and honest '
            'forecasting, ensemble learning, feature importance and SHAP for explaining models, and fairness and '
            'responsible AI for deciding whether a model should be used at all.'),
        skills=['Time series', 'Forecasting', 'Ensembles', 'Feature importance', 'SHAP', 'Fairness'],
        tools=['Python 3', 'pandas', 'scikit-learn', 'statsmodels', 'SHAP'],
        learn=[
            'Decompose a time series and build forecasts that beat honest baselines',
            'Combine models with voting, bagging, boosting and stacking, and know when it helps',
            'Explain a model globally and per prediction with permutation importance and SHAP',
            'Measure a model\'s behaviour across groups and document its limits',
        ],
        modules=['aml_m1', 'aml_m2', 'aml_m3'], final='aml-final'),
    dict(
        id='deep-learning', bundle='main', prefix='dl', stage='Machine Learning', stage_color=PURPLE,
        icon='fa-solid fa-diagram-project', title='Deep Learning and Modern AI Foundations', difficulty='Advanced',
        description=(
            'Neural networks from the single perceptron to the transformer, built up one idea at a time. Activation '
            'functions, forward propagation and loss, backpropagation derived and coded, optimisers, then PyTorch, '
            'convolutional networks, sequence models, embeddings, attention, transformers and how large language '
            'models work - finished with what these models cannot do and how to use them responsibly.'),
        skills=['Perceptrons', 'Neural networks', 'Backpropagation', 'Optimizers', 'PyTorch', 'CNNs', 'RNNs',
                'Embeddings', 'Attention', 'Transformers', 'LLMs'],
        tools=['Python 3', 'NumPy', 'PyTorch'],
        learn=[
            'Build and train a neural network from scratch in NumPy, backpropagation included',
            'Choose activations, losses and optimisers and explain each choice',
            'Train models in PyTorch with a correct, reproducible training loop',
            'Explain convolution, recurrence, embeddings and attention, and code each one',
            'Describe how a transformer and a large language model work, and where they fail',
        ],
        modules=['dl_m1', 'dl_m2', 'dl_m3', 'dl_m4', 'dl_m5'], final='dl-final'),
]

MLOPS = dict(
    id='mlops', bundle='mlops', prefix='mo', stage='MLOps', title='MLOps: From Notebook to Production',
    difficulty='Advanced',
    description=(
        'A model that only runs in your notebook helps nobody. This course takes a trained model the rest of the '
        'way: reproducible runs and tracked experiments, automated pipelines, a tested prediction API in a '
        'container, continuous integration, monitoring for drift and safe replacement, then an end-to-end project '
        'you can show an employer. Every tool is introduced by the problem it solves, and everything runs free on '
        'your own machine.'),
    skills=['Reproducibility', 'Experiment tracking', 'ML pipelines', 'Model serving', 'CI/CD', 'Monitoring'],
    tools=['Python 3', 'scikit-learn', 'MLflow', 'FastAPI', 'Docker', 'GitHub Actions', 'pytest'],
    learn=[
        'Make any training run reproducible from a clean checkout',
        'Track, compare and register experiments with MLflow',
        'Turn notebook code into a validated, automated training pipeline',
        'Serve a model through a tested FastAPI service in a Docker container',
        'Automate tests and releases with GitHub Actions, with a way back',
        'Monitor data, predictions and drift, and replace a model safely',
    ],
    modules=['mlops_m1', 'mlops_m2', 'mlops_m3', 'mlops_m4', 'mlops_m5', 'mlops_m6', 'mlops_m7', 'mlops_m8'],
    final='mlops-final')

COURSES.append(MLOPS)
BY_ID = {c['id']: c for c in COURSES}
