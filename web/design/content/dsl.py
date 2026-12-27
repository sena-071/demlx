"""
DEMLX content authoring helpers.

Lessons, quizzes and projects are written as Python so they can be checked
before they ship: build.py validates every gate in public/data/content-status.json
and test_examples.py runs every code block marked run=True and every exercise
solution, comparing what it prints with the output the lesson claims.

The JSON these produce has exactly the shapes in web/src/types/index.ts.
"""
import textwrap


def _t(s):
    """Dedent a triple-quoted string and trim the blank first/last lines."""
    return textwrap.dedent(s).strip('\n')


def P(text):
    return {'type': 'paragraph', 'text': ' '.join(_t(text).split())}


def H(text):
    return {'type': 'heading', 'text': text}


def LIST(*items):
    return {'type': 'list', 'items': [' '.join(i.split()) for i in items]}


def TIP(text):
    return {'type': 'tip', 'text': ' '.join(_t(text).split())}


def WARN(text):
    """A common mistake, or a trap worth stopping for."""
    return {'type': 'warning', 'text': ' '.join(_t(text).split())}


def CODE(lang, code, result=None, run=False, files=None):
    """A code example. `result` is what it prints; run=True means the test
    harness executes it and compares. `files` maps file names to contents the
    example needs in its working folder (never shipped)."""
    b = {'type': 'code', 'lang': lang, 'code': _t(code)}
    if result is not None:
        b['result'] = _t(result)
    if run:
        b['_run'] = True
    if files:
        b['_files'] = {k: _t(v) for k, v in files.items()}
    return b


def TABLE(headers, rows):
    return {'type': 'table', 'headers': headers, 'rows': rows}


def SUMMARY(*items):
    return {'type': 'summary', 'items': [' '.join(i.split()) for i in items]}


def EX(id, title, description, instructions, solution, expected, hint, checks, starter='', setup=None):
    """An answer-checked exercise. The solution is run by the test harness and
    must print `expected`; every check fragment must appear in the solution.
    `setup` is code run before the solution in the harness only (for example
    to create a file); the lesson tells the learner to do the same."""
    b = {
        'type': 'exercise', 'id': id, 'title': title,
        'description': ' '.join(_t(description).split()),
        'instructions': ' '.join(_t(instructions).split()),
        'starter_code': _t(starter) + '\n' if starter else '',
        'expected_output': _t(expected),
        'hint': ' '.join(_t(hint).split()),
        'solution': _t(solution),
        'checks': checks,
    }
    if setup:
        b['_setup'] = _t(setup)
    return b


def PRACTICE(id, title, description, instructions, items):
    """Work done on the learner's own machine: nothing in the page runs it."""
    return {
        'type': 'practice', 'id': id, 'title': title,
        'description': ' '.join(_t(description).split()),
        'instructions': ' '.join(_t(instructions).split()),
        'items': [' '.join(i.split()) for i in items],
    }


def lesson(id, title, module, objectives, prerequisites, references, blocks):
    return {
        'id': id, 'title': title, 'module': module,
        'objectives': objectives, 'prerequisites': prerequisites,
        'references': [{'sourceId': s, 'locator': l} for s, l in references],
        'blocks': blocks,
    }


def Q(kind, q, choices, correct, explanation, ref, difficulty='Intermediate', code=None, lang=None, distractors=None):
    """One quiz question. kind: mcq, scenario, find-the-bug, code-output, true-false."""
    d = {
        'type': kind, 'difficulty': difficulty, 'q': ' '.join(_t(q).split()),
        'choices': choices, 'correct': correct,
        'explanation': ' '.join(_t(explanation).split()),
        'reference': {'sourceId': ref[0], 'locator': ref[1]},
    }
    if code:
        d['code'] = _t(code)
        d['lang'] = lang or 'python'
    if distractors:
        d['distractors'] = distractors
    return d


def quiz(id, title, module_id, questions, minutes=12, difficulty='Advanced'):
    return {'id': id, 'title': title, 'module_id': module_id, 'questions': questions,
            'duration_minutes': minutes, 'difficulty': difficulty}
