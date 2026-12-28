"""
Registry entries added for the MLOps course and the Projects section.

Every URL here was fetched on 2026-12-27 and returned HTTP 200; the title is
the page's own <title> as fetched (trimmed of site suffixes where noted).
build.py merges these into public/data/sources.json without touching the
existing entries.
"""
R = '2026-12-27'

SOURCES = {
    'mlflow-tracking': dict(title='ML Experiment Tracking', org='MLflow (Linux Foundation)', url='https://mlflow.org/docs/latest/ml/tracking/', kind='documentation', version='3.19'),
    'mlflow-registry': dict(title='ML Model Registry', org='MLflow (Linux Foundation)', url='https://mlflow.org/docs/latest/ml/model-registry/', kind='documentation', version='3.19'),
    'fastapi-first-steps': dict(title='First Steps - FastAPI', org='FastAPI (Sebastián Ramírez and contributors)', url='https://fastapi.tiangolo.com/tutorial/first-steps/', kind='documentation'),
    'fastapi-body': dict(title='Request Body - FastAPI', org='FastAPI (Sebastián Ramírez and contributors)', url='https://fastapi.tiangolo.com/tutorial/body/', kind='documentation'),
    'fastapi-response-model': dict(title='Response Model - Return Type - FastAPI', org='FastAPI (Sebastián Ramírez and contributors)', url='https://fastapi.tiangolo.com/tutorial/response-model/', kind='documentation'),
    'fastapi-testing': dict(title='Testing - FastAPI', org='FastAPI (Sebastián Ramírez and contributors)', url='https://fastapi.tiangolo.com/tutorial/testing/', kind='documentation'),
    'fastapi-docker': dict(title='FastAPI in Containers - Docker - FastAPI', org='FastAPI (Sebastián Ramírez and contributors)', url='https://fastapi.tiangolo.com/deployment/docker/', kind='documentation'),
    'pydantic-models': dict(title='Models | Pydantic Validation Docs', org='Pydantic', url='https://docs.pydantic.dev/latest/concepts/models/', kind='documentation', version='2'),
    'docker-container': dict(title='What is a container? | Docker Learn', org='Docker Inc.', url='https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/', kind='documentation'),
    'docker-best-practices': dict(title='Building best practices | Docker Docs', org='Docker Inc.', url='https://docs.docker.com/build/building/best-practices/', kind='documentation'),
    'dockerfile-ref': dict(title='Dockerfile reference | Docker Docs', org='Docker Inc.', url='https://docs.docker.com/reference/dockerfile/', kind='documentation'),
    'docker-compose': dict(title='Docker Compose | Docker Docs', org='Docker Inc.', url='https://docs.docker.com/compose/', kind='documentation'),
    'gha-syntax': dict(title='Workflow syntax for GitHub Actions - GitHub Docs', org='GitHub', url='https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax', kind='documentation'),
    'gha-python': dict(title='Building and testing Python - GitHub Docs', org='GitHub', url='https://docs.github.com/en/actions/tutorials/build-and-test-code/python', kind='documentation'),
    'github-repos': dict(title='Quickstart for repositories - GitHub Docs', org='GitHub', url='https://docs.github.com/en/repositories/creating-and-managing-repositories/quickstart-for-repositories', kind='documentation'),
    'pytest-start': dict(title='Get Started - pytest documentation', org='pytest-dev', url='https://docs.pytest.org/en/stable/getting-started.html', kind='documentation'),
    'pytest-fixtures': dict(title='How to use fixtures - pytest documentation', org='pytest-dev', url='https://docs.pytest.org/en/stable/how-to/fixtures.html', kind='documentation'),
    'sklearn-persistence': dict(title='11. Model persistence — scikit-learn 1.10.0 documentation', org='The scikit-learn developers', url='https://scikit-learn.org/stable/model_persistence.html', kind='documentation', version='1.10.0'),
    'sklearn-compose': dict(title='8.1. Pipelines and composite estimators — scikit-learn 1.10.0 documentation', org='The scikit-learn developers', url='https://scikit-learn.org/stable/modules/compose.html', kind='documentation', version='1.10.0'),
    'sklearn-impute': dict(title='8.4. Imputation of missing values — scikit-learn 1.10.0 documentation', org='The scikit-learn developers', url='https://scikit-learn.org/stable/modules/impute.html', kind='documentation', version='1.10.0'),
    'sklearn-hgb': dict(title='HistGradientBoostingRegressor — scikit-learn 1.10.0 documentation', org='The scikit-learn developers', url='https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html', kind='documentation', version='1.10.0'),
    'sklearn-tscv': dict(title='TimeSeriesSplit — scikit-learn 1.10.0 documentation', org='The scikit-learn developers', url='https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html', kind='documentation', version='1.10.0'),
    'sklearn-california': dict(title='fetch_california_housing — scikit-learn 1.10.0 documentation', org='The scikit-learn developers', url='https://scikit-learn.org/stable/modules/generated/sklearn.datasets.fetch_california_housing.html', kind='documentation', version='1.10.0'),
    'py-venv': dict(title='venv — Creation of virtual environments', org='Python Software Foundation', url='https://docs.python.org/3/library/venv.html', kind='documentation'),
    'py-pickle': dict(title='pickle — Python object serialization', org='Python Software Foundation', url='https://docs.python.org/3/library/pickle.html', kind='documentation'),
    'py-logging': dict(title='Logging guide', org='Python Software Foundation', url='https://docs.python.org/3/howto/logging.html', kind='documentation'),
    'py-hashlib': dict(title='hashlib — Secure hashes and message digests', org='Python Software Foundation', url='https://docs.python.org/3/library/hashlib.html', kind='documentation'),
    'py-sqlite3': dict(title='sqlite3 — DB-API 2.0 interface for SQLite databases', org='Python Software Foundation', url='https://docs.python.org/3/library/sqlite3.html', kind='documentation'),
    'py-random': dict(title='random — Generate pseudo-random numbers', org='Python Software Foundation', url='https://docs.python.org/3/library/random.html', kind='documentation'),
    'pip-guide': dict(title='User Guide - pip documentation', org='Python Packaging Authority', url='https://pip.pypa.io/en/stable/user_guide/', kind='documentation', version='26.3'),
    'git-book': dict(title='Git - What is Git?', org='Scott Chacon and Ben Straub, Pro Git (git-scm.com)', url='https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F', kind='documentation', edition='2nd edition'),
    'dvc-start': dict(title='Get Started with DVC', org='DVC (Iterative)', url='https://dvc.org/doc/start', kind='documentation'),
    'google-rules-ml': dict(title='Rules of Machine Learning', org='Google for Developers (Martin Zinkevich)', url='https://developers.google.com/machine-learning/guides/rules-of-ml', kind='organisation'),
    'hidden-debt': dict(title='Hidden Technical Debt in Machine Learning Systems', org='Sculley et al., NeurIPS 2015', url='https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html', kind='academic'),
    'ml-test-score': dict(title='The ML Test Score: A Rubric for ML Production Readiness and Technical Debt Reduction', org='Breck et al., Google Research', url='https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/', kind='academic'),
    'model-cards': dict(title='Model Cards for Model Reporting', org='Mitchell et al., arXiv:1810.03993', url='https://arxiv.org/abs/1810.03993', kind='academic'),
    'datasheets': dict(title='Datasheets for Datasets', org='Gebru et al., arXiv:1803.09010', url='https://arxiv.org/abs/1803.09010', kind='academic'),
    'scipy-ks2samp': dict(title='ks_2samp — SciPy v1.18.0 Manual', org='The SciPy community', url='https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ks_2samp.html', kind='documentation', version='1.18.0'),
    'pandas-timeseries': dict(title='Time series / date functionality — pandas 3.1.2 documentation', org='The pandas development team', url='https://pandas.pydata.org/docs/user_guide/timeseries.html', kind='documentation', version='3.1.2'),
    'mpl-pyplot': dict(title='Pyplot tutorial — Matplotlib 3.11.2 documentation', org='The Matplotlib development team', url='https://matplotlib.org/stable/tutorials/pyplot.html', kind='documentation', version='3.11.2'),
    'nist-ai-rmf': dict(title='AI Risk Management Framework', org='National Institute of Standards and Technology (NIST)', url='https://www.nist.gov/itl/ai-risk-management-framework', kind='organisation', version='AI RMF 1.0'),
    'owasp-ml-top10': dict(title='OWASP Machine Learning Security Top Ten', org='OWASP Foundation', url='https://owasp.org/www-project-machine-learning-security-top-10/', kind='organisation', version='2023'),
    'fairlearn-assess': dict(title='Assessment - Fairlearn documentation', org='Fairlearn contributors', url='https://fairlearn.org/main/user_guide/assessment/index.html', kind='documentation'),
    'pip-audit': dict(title='pip-audit: audits Python environments and requirements files for known vulnerabilities', org='Python Packaging Authority', url='https://github.com/pypa/pip-audit', kind='documentation'),
    'sklearn-perf': dict(title='Computational Performance', org='scikit-learn developers', url='https://scikit-learn.org/stable/computing/computational_performance.html', kind='documentation'),
    'sklearn-calibration': dict(title='Probability calibration', org='scikit-learn developers', url='https://scikit-learn.org/stable/modules/calibration.html', kind='documentation'),
    'sklearn-metrics': dict(title='Metrics and scoring: quantifying the quality of predictions', org='scikit-learn developers', url='https://scikit-learn.org/stable/modules/model_evaluation.html', kind='documentation'),
    'gha-secrets': dict(title='Using secrets in GitHub Actions', org='GitHub', url='https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets', kind='documentation'),
}


def entries():
    out = {}
    for k, v in SOURCES.items():
        e = {'id': k, **v, 'retrieved': R}
        out[k] = e
    return out
