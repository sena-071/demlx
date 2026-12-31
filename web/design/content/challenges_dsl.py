"""Authoring helpers for the challenge files (kept separate to avoid circular imports)."""
from projects_dsl import T, C

SUBJECTS = {
    'python': 'Python',
    'sql': 'SQL',
    'data-analysis': 'Data analysis',
    'statistics': 'Statistics',
    'machine-learning': 'Machine learning',
    'deep-learning': 'Deep learning',
    'data-engineering': 'Data engineering',
    'mlops': 'MLOps',
}
LEVELS = ('Beginner', 'Intermediate', 'Advanced')
PASS = 'all tests passed'
STARTER_FAILS = 'the starter does not pass yet'


def challenge(**c):
    """Normalise one challenge and attach the two verification runs used by test_examples.py."""
    for key in ('starter', 'solution', 'tests'):
        c[key] = C(c[key])
    for key in ('problem', 'explanation'):
        c[key] = [T(p) for p in c[key]]
    c['hints'] = [T(h) for h in c['hints']]
    c['edge_cases'] = [T(e) for e in c['edge_cases']]
    c['input'], c['output'] = T(c['input']), T(c['output'])
    c['examples'] = [{'call': C(call).strip(), 'result': C(result).strip()} for call, result in c['examples']]
    env = c.pop('env', None)
    wrapped = (c['starter'] + f'\n_TESTS = {c["tests"]!r}\ntry:\n    exec(_TESTS)\nexcept Exception:\n'
               f'    print({STARTER_FAILS!r})\n')
    c['_tests'] = [
        {'code': c['solution'] + '\n' + c['tests'], 'result': PASS, 'env': env},
        {'code': wrapped, 'result': STARTER_FAILS, 'env': env},
    ]
    return c
