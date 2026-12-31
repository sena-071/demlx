"""
Run every code example marked run=True and every exercise solution, and
compare what each prints with what the lesson says it prints.

    <venv python> design/content/test_examples.py [module ...]

With no arguments it runs every module file of every course in catalog.py
that exists, then the projects and the challenges.

How an example runs:
  - Python: written to example.py in an empty temporary folder with only
    the files it declares, run with `python -I`, PYTHONHASHSEED=0.
    A block marked chain=True first runs, silently, every earlier
    chain=True block of the same lesson: a notebook-style sequence, the
    way a learner runs the lesson top to bottom in one session.
  - SQL (lang 'sql'): run statement by statement against a fresh SQLite
    (or DuckDB, `_engine='duckdb'`) database built from the block's `_db`
    script; every statement that returns rows prints a header line and
    its rows, columns joined by ' | ', NULL as NULL.
  - Which Python: a block's `_env` (or its module's ENV) picks an
    interpreter from the environment variable DEMLX_PY_<ENV> (for example
    DEMLX_PY_DL for PyTorch), so heavy libraries live in their own venvs.
  - Figures: a block with `_figure` is run with Matplotlib's Agg backend
    and the current figure is saved to public/data/figures/<id>.svg when
    the example passes. That is the image the lesson shows.

Also checks that every exercise's check fragments appear in its solution
(the same normalisation as ExerciseBlock.tsx) and that the starter code
alone does not already pass.
"""
import importlib, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from catalog import COURSES  # noqa: E402

FIGURES = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'public', 'data', 'figures')

# The house chart style, applied only when the harness renders a lesson figure, so the
# example code stays free of styling. Okabe-Ito hues (colour-blind safe) in a fixed order,
# 2px lines, light grid, no top or right spines, text in neutral inks.
FIG_STYLE = {
    'axes.prop_cycle': "cycler(color=['#0072B2', '#D55E00', '#009E73', '#CC79A7'])",
    'lines.linewidth': '2', 'lines.markersize': '6', 'font.size': '11', 'axes.titlesize': '12',
    'axes.spines.top': 'False', 'axes.spines.right': 'False', 'axes.grid': 'True',
    'grid.color': "'#E5E7EB'", 'grid.linewidth': '0.8', 'axes.edgecolor': "'#9CA3AF'",
    'axes.labelcolor': "'#374151'", 'xtick.color': "'#4B5563'", 'ytick.color': "'#4B5563'",
    'text.color': "'#1F2937'", 'legend.frameon': 'False', 'figure.figsize': '(7, 4)', 'axes.axisbelow': 'True',
}
FIG_PRELUDE = ("import matplotlib\nmatplotlib.use('Agg')\nfrom cycler import cycler\n"
               "matplotlib.rcParams['svg.fonttype'] = 'none'\n"
               "matplotlib.rcParams['svg.hashsalt'] = 'demlx'\n"
               + ''.join(f"matplotlib.rcParams[{k!r}] = {v}\n" for k, v in FIG_STYLE.items()))
FIG_POSTLUDE = ("\nimport matplotlib.pyplot as __plt\n"
                "__plt.gcf().savefig('__figure__.svg', format='svg', bbox_inches='tight', metadata={'Date': None})\n")
CHAIN = ("import contextlib as __c, io as __io\n"
         "with __c.redirect_stdout(__io.StringIO()):\n"
         "    exec(compile(open('__chain__.py', encoding='utf-8').read(), '__chain__.py', 'exec'), globals())\n")

SQL_RUNNER = r'''
import sqlite3, sys
engine = sys.argv[1]
setup = open('setup.sql', encoding='utf-8').read()
chain = open('chain.sql', encoding='utf-8').read()
query = open('query.sql', encoding='utf-8').read()

def statements(src):
    buf = ''
    for line in src.splitlines(keepends=True):
        buf += line
        if sqlite3.complete_statement(buf):
            if buf.strip():
                yield buf.strip()
            buf = ''
    if buf.strip():
        yield buf.strip()

def fmt(v):
    return 'NULL' if v is None else str(v)

if engine == 'duckdb':
    import duckdb
    con = duckdb.connect()
else:
    con = sqlite3.connect(':memory:', autocommit=True)
    con.execute('PRAGMA foreign_keys = ON')
for s in statements(setup):
    con.execute(s)
for s in statements(chain):
    try:
        con.execute(s)
    except Exception:
        pass  # earlier blocks of the lesson may fail on purpose; each was checked when it ran
first = True
for s in statements(query):
    try:
        cur = con.execute(s)
    except Exception as e:
        print(type(e).__name__ + ': ' + str(e).splitlines()[0])
        continue
    # DDL never returns rows; Python's sqlite3 can report a spurious column for ALTER TABLE on STRICT tables
    if cur.description and not s.lstrip().upper().startswith(('ALTER', 'CREATE', 'DROP')):
        rows = cur.fetchall()
        if not first:
            print()
        first = False
        print(' | '.join(d[0] for d in cur.description))
        for r in rows:
            print(' | '.join(fmt(v) for v in r))
'''


def normalise(code):
    code = re.sub(r'#[^\n]*', '', code)
    code = re.sub(r'\s+', ' ', code)
    return code.replace("'", '"').strip().lower()


def interpreter(env):
    if not env:
        return sys.executable
    path = os.environ.get('DEMLX_PY_' + env.upper())
    if not path:
        raise SystemExit(f'set DEMLX_PY_{env.upper()} to the python of the {env} environment')
    return path


def run(code, files=None, timeout=240, env=None, chain='', figure=None, lang='python', db='', engine='sqlite'):
    with tempfile.TemporaryDirectory() as d:
        for name, body in (files or {}).items():
            path = os.path.join(d, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'w', encoding='utf-8').write(body + '\n')
        penv = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONHASHSEED='0', MLFLOW_TRACKING_URI='',
                    GIT_PYTHON_REFRESH='quiet', MLFLOW_DISABLE_AGENT_HINT='1')
        if lang == 'sql':
            open(os.path.join(d, 'setup.sql'), 'w', encoding='utf-8').write((db or '') + '\n')
            open(os.path.join(d, 'chain.sql'), 'w', encoding='utf-8').write((chain or '') + '\n')
            open(os.path.join(d, 'query.sql'), 'w', encoding='utf-8').write(code + '\n')
            open(os.path.join(d, 'runner.py'), 'w', encoding='utf-8').write(SQL_RUNNER)
            argv = [interpreter(env), '-X', 'utf8', '-I', 'runner.py', engine]
        else:
            src = code
            if chain:
                open(os.path.join(d, '__chain__.py'), 'w', encoding='utf-8').write(chain + '\n')
                src = CHAIN + src
            if figure:
                src = FIG_PRELUDE + src + FIG_POSTLUDE
            open(os.path.join(d, 'example.py'), 'w', encoding='utf-8').write(src + '\n')
            argv = [interpreter(env), '-X', 'utf8', '-I', 'example.py']
        p = subprocess.run(argv, cwd=d, capture_output=True, text=True, timeout=timeout, env=penv, encoding='utf-8',
                           errors='replace')
        if figure and p.returncode == 0:
            os.makedirs(FIGURES, exist_ok=True)
            shutil.copyfile(os.path.join(d, '__figure__.svg'), os.path.join(FIGURES, figure + '.svg'))
        return p.returncode, strip_taskkill(p.stdout).strip('\n'), p.stderr.strip()


def strip_taskkill(text):
    """On Windows, PySpark's exit handler starts `taskkill` without waiting for it, and its
    message ("SUCCESS: The process with PID ...", localised) can land at the end of stdout.
    It is noise from the test machine, not lesson output: drop it and anything after it."""
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if re.search(r'PID \d+', line) and re.search(r'SUCCESS|process', line):
            return '\n'.join(lines[:i])
    return text


def same(out, want):
    return [l.rstrip() for l in out.splitlines()] == [l.rstrip() for l in want.splitlines()]


def module_names(wanted):
    if wanted:
        return wanted
    names = []
    for c in COURSES:
        names += [m for m in c['modules'] if os.path.exists(os.path.join(HERE, m + '.py'))]
    return names + ['projects_de', 'projects_ml', 'projects_mlops', 'projects_more', 'challenges']


def main():
    wanted = [a for a in sys.argv[1:] if not a.startswith('-')]
    show = '--show' in sys.argv
    ok = bad = 0
    for name in module_names(wanted):
        if not os.path.exists(os.path.join(HERE, name + '.py')):
            continue
        m = importlib.import_module(name)
        menv = getattr(m, 'ENV', None)
        dbs = getattr(m, 'DBS', {})
        for L in getattr(m, 'LESSONS', None) or []:
            chains = {}
            for i, b in enumerate(L['blocks']):
                where = f'{L["id"]} block {i}'
                lang = b.get('lang', 'python')
                env = b.get('_env', menv)
                db = dbs.get(b.get('_db'), b.get('_db') or '')
                key = (lang, b.get('_db'))
                if b['type'] == 'code' and b.get('_run'):
                    chain = '\n'.join(chains.get(key, [])) if b.get('_chain') else ''
                    code, out, err = run(b['code'], b.get('_files'), env=env, chain=chain, figure=b.get('_figure'),
                                         lang=lang, db=db, engine=b.get('_engine', 'sqlite'))
                    want = b.get('result', '')
                    if code == 0 and same(out, want):
                        ok += 1
                        if show:
                            print(f'ok {where}\n{out}\n')
                    else:
                        bad += 1
                        print(f'FAIL {where} (exit {code})\n--- got\n{out}\n--- want\n{want}\n--- stderr\n{err[-1500:]}')
                if b['type'] == 'code' and b.get('_chain') and not b.get('_leaf'):
                    chains.setdefault(key, []).append(b['code'])
                if b['type'] == 'exercise':
                    elang = b.get('lang', 'python')
                    if elang == 'sql':
                        code, out, err = run(b['solution'], b.get('_files'), env=env, lang='sql', db=db,
                                             engine=b.get('_engine', 'sqlite'))
                    else:
                        src = (b.get('_setup', '') + '\n' + b['solution']).strip()
                        code, out, err = run(src, b.get('_files'), env=env)
                    want = b['expected_output']
                    good = code == 0 and same(out, want)
                    missing = [c for c in b['checks'] if normalise(c) not in normalise(b['solution'])]
                    starter_passes = all(normalise(c) in normalise(b.get('starter_code', '')) for c in b['checks'])
                    if good and not missing and not starter_passes:
                        ok += 1
                    else:
                        bad += 1
                        print(f'FAIL {where} exercise {b["id"]}: output ok={good} missing checks={missing} '
                              f'starter passes={starter_passes}\n--- got\n{out}\n--- want\n{want}\n--- stderr\n{err[-1500:]}')
        for P in getattr(m, 'PROJECTS', []) or []:
            for i, b in enumerate(P.get('_tests', [])):
                code, out, err = run(b['code'], b.get('files'), env=b.get('env', menv))
                if code == 0 and same(out, b['result']):
                    ok += 1
                else:
                    bad += 1
                    print(f'FAIL project {P["id"]} test {i}\n--- got\n{out}\n--- want\n{b["result"]}\n--- stderr\n{err[-1500:]}')
        for C in getattr(m, 'CHALLENGES', []) or []:
            for i, b in enumerate(C.get('_tests', [])):
                code, out, err = run(b['code'], b.get('files'), env=b.get('env', menv), lang=b.get('lang', 'python'),
                                     db=b.get('db', ''), engine=b.get('engine', 'sqlite'))
                if code == 0 and same(out, b['result']):
                    ok += 1
                else:
                    bad += 1
                    print(f'FAIL challenge {C["id"]} test {i}\n--- got\n{out}\n--- want\n{b["result"]}\n--- stderr\n{err[-1500:]}')
        print(f'  {name}: done', file=sys.stderr)
    print(f'{ok} passed, {bad} failed')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
