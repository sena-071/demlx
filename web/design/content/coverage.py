"""
Write docs/part03-coverage-matrix.md from the generated content in public/data.

Every lesson id named in TOPICS must exist, or the script stops; every count is computed from the JSON
files, so the matrix cannot drift from what learners actually see. Run after build.py:

    <venv python> design/content/coverage.py
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(WEB, 'public', 'data')
OUT = os.path.join(WEB, 'docs', 'part03-coverage-matrix.md')
sys.path.insert(0, HERE)
from build import prose_words  # noqa: E402

# The brief's required topics, mapped to the lessons that teach them.
TOPICS = [
    ('Python', 'Syntax, values, operators, input and output', 'l1 l2 l3 l4'),
    ('Python', 'Control flow and loops', 'l5 l6 l7 l8'),
    ('Python', 'Functions, parameters, scope', 'l9 l10 l11 l12 pc-l8'),
    ('Python', 'Lists, tuples, dictionaries, sets', 'l13 l14 l15 l16'),
    ('Python', 'Files, CSV and JSON', 'l17 l18 l19 l20 pc-l4'),
    ('Python', 'Text, errors, modules and environments', 'pc-l1 pc-l2 pc-l3 pc-l4'),
    ('Python', 'Classes, dataclasses, type hints, generators', 'pc-l5 pc-l6 pc-l7'),
    ('Python', 'Debugging, testing with pytest, clean code', 'pc-l9 pc-l10 pc-l11'),
    ('Maths', 'Notation, vectors and matrices', 'mth-l1 mth-l2 mth-l3'),
    ('Maths', 'Derivatives, gradients, chain rule, gradient descent', 'mth-l4 mth-l5 mth-l6'),
    ('Maths', 'Probability, Bayes, distributions and likelihood', 'st-l4 st-l5 mth-l7 mth-l8 mth-l9'),
    ('Statistics', 'Descriptive statistics and distributions', 'st-l1 st-l2 st-l3 st-l6'),
    ('Statistics', 'Correlation, causation, sampling and bias', 'st-l7 st-l8 inf-l8'),
    ('Statistics', 'Sampling distributions, estimators, confidence intervals, bootstrap', 'st-l9 inf-l1 inf-l2 inf-l3'),
    ('Statistics', 'Hypothesis tests, t-tests, power, ANOVA', 'inf-l4 inf-l5 inf-l6 inf-l7'),
    ('SQL', 'SELECT, filtering, sorting, aggregates, grouping', 'sql-l1 sql-l2 sql-l3 sql-l4 sql-l5 sql-l6 sql-l7'),
    ('SQL', 'Joins, subqueries, CTEs, readable SQL', 'sql-l8 sql-l9 sql-l10 sql-l11 sql-l12 sql-l13 sql-l14'),
    ('SQL', 'Tables, constraints, safe changes, transactions', 'db-l1 db-l2 db-l9'),
    ('SQL', 'Data modelling and normalisation', 'db-l3 db-l4 dpf-l5'),
    ('SQL', 'Window functions, recursive queries, views', 'db-l5 db-l6'),
    ('SQL', 'Indexes, query plans, performance', 'db-l7 db-l8'),
    ('SQL', 'OLAP, DuckDB and NoSQL', 'db-l10 db-l11'),
    ('Data analysis', 'pandas: loading, exploring, selecting, filtering', 'pd-l1 pd-l2 pd-l3 pd-l7 pd-l8 pd-l9'),
    ('Data analysis', 'Cleaning: missing values and duplicates', 'pd-l4 pd-l5 pd-l6'),
    ('Data analysis', 'NumPy, vectorisation and simulation', 'da-l1 da-l2'),
    ('Data analysis', 'Grouping, reshaping and joining', 'da-l3 da-l4'),
    ('Data analysis', 'Outliers and data quality validation', 'da-l5 da-l6'),
    ('Data analysis', 'Visualisation with Matplotlib and Seaborn, EDA', 'da-l7 da-l8 da-l9'),
    ('Data engineering', 'Pipelines, ETL, extraction, transformation, loading', 'dp-l1 dp-l2 dp-l3 dp-l4 dp-l5 dp-l7'),
    ('Data engineering', 'Validation, scheduling and failure handling', 'dp-l6 dp-l8 dp-l9'),
    ('Data engineering', 'Idempotency, incremental loads, quality gates, testing, backfills', 'pp-l1 pp-l2 pp-l3 pp-l4 pp-l5 pp-l6'),
    ('Data engineering', 'Platform architecture and API ingestion', 'dpf-l1 dpf-l2'),
    ('Data engineering', 'File formats, warehouses, lakes and the lakehouse', 'dpf-l3 dpf-l4'),
    ('Data engineering', 'dbt', 'dpf-l6'),
    ('Data engineering', 'Apache Spark', 'dpf-l7'),
    ('Data engineering', 'Apache Kafka and streams', 'dpf-l8'),
    ('Data engineering', 'Apache Airflow', 'dpf-l9'),
    ('Data engineering', 'Observability, lineage and governance', 'dpf-l10'),
    ('ML foundations', 'Workflow, kinds of learning, splitting data', 'tm-l1 tm-l2'),
    ('ML foundations', 'Scaling, encoding, pipelines and leakage', 'tm-l3 tm-l5 mp-l1'),
    ('ML foundations', 'Feature engineering and making predictions', 'tm-l6'),
    ('ML foundations', 'Models, metrics and cross-validation', 'tm-l4 tm-l7 tm-l8'),
    ('ML foundations', 'Under- and overfitting, bias and variance, tuning', 'tm-l9 tm-l10 inf-l9 ca-l9'),
    ('Regression', 'Baselines, least squares, multiple regression', 'ca-l1 ca-l2 rg-l1 rg-l2'),
    ('Regression', 'Metrics, assumptions, residuals', 'ca-l3 rg-l3 rg-l4'),
    ('Regression', 'Multicollinearity, outliers and influence', 'rg-l5 rg-l6'),
    ('Regression', 'Polynomial features, splines, ridge, lasso, elastic net', 'rg-l7 rg-l8 rg-l9'),
    ('Classification', 'Classification, probabilities and thresholds', 'ca-l4 mp-l4'),
    ('Classification', 'Logistic regression', 'ca-l5 cl-l1'),
    ('Classification', 'k-nearest neighbours, naive Bayes, SVM', 'cl-l2 cl-l3'),
    ('Classification', 'Decision trees, random forests, gradient boosting, XGBoost', 'ca-l7 ca-l8 cl-l4 cl-l5 cl-l6'),
    ('Classification', 'Metrics, ROC, precision-recall, calibration, thresholds', 'ca-l6 cl-l7 cl-l8 mp-l4'),
    ('Classification', 'Imbalanced classes and rare events', 'cl-l9 mp-l2'),
    ('Unsupervised', 'k-means, hierarchical clustering, DBSCAN, evaluation', 'us-l1 us-l2 us-l3'),
    ('Unsupervised', 'PCA and dimensionality reduction', 'us-l4 us-l5'),
    ('Unsupervised', 'Anomaly detection', 'us-l6'),
    ('Time series', 'Fundamentals, honest baselines, ML forecasting, time-aware splits', 'aml-l1 aml-l2 aml-l3 mp-l3'),
    ('Ensembles', 'Voting, averaging, stacking, model selection', 'aml-l4 aml-l5 aml-l6'),
    ('Responsible ML', 'Global explanations and SHAP', 'aml-l7 aml-l8'),
    ('Responsible ML', 'Fairness and responsible use', 'aml-l9 mo-l16'),
    ('Deep learning', 'Perceptron, layers, loss, backpropagation, optimisers', 'dl-l1 dl-l2 dl-l3 dl-l4'),
    ('Deep learning', 'PyTorch and training deep networks', 'dl-l5 dl-l6'),
    ('Deep learning', 'Convolutional networks and transfer learning', 'dl-l7 dl-l8 dl-l9'),
    ('Deep learning', 'Recurrent networks and embeddings', 'dl-l10 dl-l11'),
    ('Deep learning', 'Attention, transformers, text generation, LLMs', 'dl-l12 dl-l13 dl-l14 dl-l15'),
    ('MLOps', 'Lifecycle and production readiness', 'mo-l1 mo-l2'),
    ('MLOps', 'Reproducibility, versioning, experiment tracking', 'mo-l3 mo-l4 mo-l5'),
    ('MLOps', 'Training pipelines', 'mo-l6 mo-l7'),
    ('MLOps', 'Serving: batch, real time, FastAPI, Docker', 'mo-l8 mo-l9 mo-l10'),
    ('MLOps', 'Testing and CI/CD', 'mo-l11 mo-l12'),
    ('MLOps', 'Monitoring, drift, retraining, failure handling', 'mo-l13 mo-l14 mo-l15 mp-l5 mp-l6'),
    ('MLOps', 'Security, privacy, cost and architecture', 'mo-l16 mo-l17'),
    ('Integration', 'How data engineering, ML and MLOps fit together', 'dpf-l1 mp-l6 mo-l18 mo-l19'),
]

LOCAL = re.compile(r'Mauritan|Nouakchott|Nouadhibou|Rosso|Kiffa|Kaedi|Kaédi|Morocc|Rabat|Casablanca|Senegal|Africa|ouguiya|MRU')

# Honest limits, kept next to the numbers they qualify.
GAPS = [
    'Exercise kinds (guided, debugging, completion, and so on) are not tagged in the data, so they cannot be '
    'counted; the Courses table above counts what can be measured: exercises per course, and how many are SQL.',
    'Generative image models and reinforcement learning are not taught. The brief does not require them.',
    'Spark, Kafka, Airflow, dbt, MLflow, FastAPI and Docker examples run locally, not in the browser; their '
    'lessons say so and give local instructions.',
    'MLOps is published from mlops.json and is not yet registered on the backend (see the backend handoff).',
    'Challenges are self-checked practice; ranked challenges need server-side evaluation that does not exist yet.',
]


def load(name):
    return json.load(open(os.path.join(DATA, name), encoding='utf-8'))


def main():
    courses, curricula, lessons, quizzes = (load(n) for n in ('courses.json', 'curricula.json', 'lessons.json', 'quizzes.json'))
    if os.path.exists(os.path.join(DATA, 'mlops.json')):
        m = load('mlops.json')
        courses['mlops'], curricula['mlops'] = m['course'], m['curriculum']
        lessons.update(m['lessons'])
        quizzes.update(m['quizzes'])
    projects = load('projects.json')['projects']
    challenges = load('challenges.json')['challenges']
    assessments = load('assessments.json')

    missing = [lid for _, _, ids in TOPICS for lid in ids.split() if lid not in lessons]
    if missing:
        sys.exit(f'coverage: unknown lesson ids {missing}')
    taught = {lid for _, _, ids in TOPICS for lid in ids.split()}

    rows, totals = [], collections.Counter()
    for cid, mods in curricula.items():
        lids = [i['id'] for m in mods for i in m['lessons'] if i.get('type') != 'quiz']
        qids = [i['id'] for m in mods for i in m['lessons'] if i.get('type') == 'quiz']
        blocks = [b for lid in lids for b in lessons[lid]['blocks']]
        ex = [b for b in blocks if b['type'] == 'exercise']
        n_q = sum(len(quizzes[q]['questions']) for q in qids)
        words = [prose_words(lessons[lid]) for lid in lids]
        complete = sum(all(b.get(k) for k in ('hint', 'solution', 'checks', 'explanation', 'expected_output')) for b in ex)
        row = dict(complete=complete, course=cid, title=courses[cid]['title'], level=courses[cid]['difficulty'], modules=len(mods),
                   lessons=len(lids), exercises=len(ex), sql=sum(b.get('lang') == 'sql' for b in ex),
                   quizzes=len(qids), questions=n_q, figures=sum(b['type'] == 'figure' for b in blocks),
                   min_words=min(words), unmapped=[lid for lid in lids if lid not in taught])
        rows.append(row)
        for k in ('modules', 'lessons', 'exercises', 'sql', 'quizzes', 'questions', 'figures', 'complete'):
            totals[k] += row[k]

    out = ['# DEMLX curriculum coverage matrix', '',
           'Generated by `design/content/coverage.py` from `public/data`. Every lesson id below exists; every count is '
           'computed, not typed. Regenerate it after each build.', '',
           '## Totals', '',
           f'- Courses: {len(rows)} ({sum(1 for r in rows if r["course"] != "mlops")} in the main bundle, plus MLOps)',
           f'- Modules: {totals["modules"]}; lessons: {totals["lessons"]}; figures: {totals["figures"]}',
           f'- Exercises: {totals["exercises"]} ({totals["sql"]} in SQL); {totals["complete"]} of them have a hint, an '
           f'expected output, a reference solution, checks and an explanation',
           f'- Quizzes: {totals["quizzes"]} with {totals["questions"]} questions',
           f'- Projects: {len(projects)}; challenges: {len(challenges)}; course assessments: '
           f'{len(assessments["courses"])}; track assessments: {len(assessments["tracks"])}', '',
           '## Topics required by the brief', '',
           '| Area | Topic | Lessons |', '|---|---|---|']
    for area, topic, ids in TOPICS:
        cells = '; '.join(f'`{lid}` {lessons[lid]["title"]}' for lid in ids.split())
        out.append(f'| {area} | {topic} | {cells} |')

    out += ['', '## Courses', '',
            '| Course | Level | Modules | Lessons | Exercises (SQL) | Quizzes | Questions | Figures | Shortest lesson, words |',
            '|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        out.append(f'| {r["title"]} (`{r["course"]}`) | {r["level"]} | {r["modules"]} | {r["lessons"]} | '
                   f'{r["exercises"]} ({r["sql"]}) | {r["quizzes"]} | {r["questions"]} | {r["figures"]} | {r["min_words"]} |')
    extra = [(r['course'], lid) for r in rows for lid in r['unmapped']]
    out += ['', f'Lessons not named in the topic table: {", ".join(f"`{lid}`" for _, lid in extra)}.'
            if extra else 'Every lesson is named in the topic table.']
    with_fig = [r for r in rows if r['figures']]
    GAPS.insert(1, f'Figures appear in {len(with_fig)} of {len(rows)} courses ({totals["figures"]} in all). The others '
                   f'teach through code with its printed output, tables and worked examples; none of the seven original '
                   f'hand-written courses has a figure yet.')

    out += ['', '## Projects', '', '| Project | Track | Level | Data | Local setting | Linked courses |', '|---|---|---|---|---|---|']
    for p in projects:
        text = ' '.join([p['title'], p['summary'], *p['problem'], p['dataset']['description']])
        data = 'synthetic' if p['dataset'].get('synthetic') else 'public'
        out.append(f'| {p["title"]} (`{p["id"]}`) | {p["track"]} | {p["level"]} | {data} | '
                   f'{"yes" if LOCAL.search(text) else "no"} | {", ".join(p["courses"])} |')
    grid = collections.Counter((p['track'], p['level']) for p in projects)
    levels = ['Beginner', 'Intermediate', 'Advanced']
    out += ['', '| Track | ' + ' | '.join(levels) + ' |', '|---|---|---|---|']
    for t in ('data-engineering', 'machine-learning', 'mlops'):
        out.append(f'| {t} | ' + ' | '.join(str(grid[(t, lv)]) for lv in levels) + ' |')

    cg = collections.Counter((c['subject'], c['level']) for c in challenges)
    subjects = sorted({c['subject'] for c in challenges})
    out += ['', '## Challenges', '', '| Subject | ' + ' | '.join(levels) + ' |', '|---|---|---|---|']
    for s in subjects:
        out.append(f'| {s} | ' + ' | '.join(str(cg[(s, lv)]) for lv in levels) + ' |')

    out += ['', '## Assessments', '',
            f'- {len(assessments["courses"])} course assessments, each with a knowledge quiz and at least one practical task.',
            f'- {len(assessments["tracks"])} track assessments: ' + ', '.join(t['name'] for t in assessments['tracks']) + '.',
            '', '## Known limits', ''] + [f'- {g}' for g in GAPS] + ['']
    open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    print(f'wrote {os.path.relpath(OUT, WEB)}: {len(TOPICS)} topics, {len(rows)} courses, {len(projects)} projects')


if __name__ == '__main__':
    main()
