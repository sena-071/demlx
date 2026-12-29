"""
Run every code example marked run=True and every exercise solution, and
compare what each prints with what the lesson says it prints.

    <python with scikit-learn, pandas, fastapi, mlflow> design/content/test_examples.py [module ...]

Each example runs in its own empty temporary folder with only the files it
declares. Also checks that every exercise's check fragments appear in its
solution (the same normalisation as ExerciseBlock.tsx) and that the starter
code alone does not already pass.
"""
import importlib, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import MODULE_FILES  # noqa: E402


def normalise(code):
    code = re.sub(r'#[^\n]*', '', code)
    code = re.sub(r'\s+', ' ', code)
    return code.replace("'", '"').strip().lower()


def run(code, files=None, timeout=120):
    with tempfile.TemporaryDirectory() as d:
        for name, body in (files or {}).items():
            path = os.path.join(d, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'w', encoding='utf-8').write(body + '\n')
        open(os.path.join(d, 'example.py'), 'w', encoding='utf-8').write(code + '\n')
        env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONHASHSEED='0', MLFLOW_TRACKING_URI='',
                   GIT_PYTHON_REFRESH='quiet')
        p = subprocess.run([sys.executable, '-I', 'example.py'], cwd=d, capture_output=True, text=True,
                           timeout=timeout, env=env, encoding='utf-8')
        return p.returncode, p.stdout.strip('\n'), p.stderr.strip()


def main():
    wanted = sys.argv[1:] or MODULE_FILES
    ok = bad = 0
    for name in wanted:
        if not os.path.exists(os.path.join(HERE, name + '.py')):
            continue
        m = importlib.import_module(name)
        lessons = getattr(m, 'LESSONS', None) or []
        for L in lessons:
            for i, b in enumerate(L['blocks']):
                where = f'{L["id"]} block {i}'
                if b['type'] == 'code' and b.get('_run'):
                    code, out, err = run(b['code'], b.get('_files'))
                    want = b.get('result', '')
                    if code == 0 and [l.strip() for l in out.splitlines()] == [l.strip() for l in want.splitlines()]:
                        ok += 1
                    else:
                        bad += 1
                        print(f'FAIL {where} (exit {code})\n--- got\n{out}\n--- want\n{want}\n--- stderr\n{err[-1500:]}')
                if b['type'] == 'exercise':
                    src = (b.get('_setup', '') + '\n' + b['solution']).strip()
                    code, out, err = run(src, b.get('_files'))
                    want = b['expected_output']
                    good = code == 0 and [l.strip() for l in out.splitlines()] == [l.strip() for l in want.splitlines()]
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
                code, out, err = run(b['code'], b.get('files'))
                if code == 0 and [l.rstrip() for l in out.splitlines()] == [l.rstrip() for l in b['result'].splitlines()]:
                    ok += 1
                else:
                    bad += 1
                    print(f'FAIL project {P["id"]} test {i}\n--- got\n{out}\n--- want\n{b["result"]}\n--- stderr\n{err[-1500:]}')
    print(f'{ok} passed, {bad} failed')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
