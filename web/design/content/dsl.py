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


def CODE(lang, code, result=None, run=False, files=None, chain=False, figure=None, env=None, db=None,
         engine=None, leaf=False):
    """A code example. `result` is what it prints; run=True means the test
    harness executes it and compares. `files` maps file names to contents the
    example needs in its working folder (never shipped). chain=True runs it
    after every earlier chain=True block of the lesson (same language and
    database), as one session; leaf=True still runs after them but is not
    replayed before later blocks (for expensive steps nothing later needs). `figure` names the SVG the harness saves from
    the example's current Matplotlib figure; show it with FIG(). `env` picks
    a heavier Python environment; `db` names an SQL setup script in the
    module's DBS (or is the script itself); `engine` is 'sqlite' or 'duckdb'."""
    b = {'type': 'code', 'lang': lang, 'code': _t(code)}
    if result is not None:
        b['result'] = _t(result)
    if run:
        b['_run'] = True
    if files:
        b['_files'] = {k: _t(v) for k, v in files.items()}
    if chain:
        b['_chain'] = True
    if leaf:
        b['_leaf'] = True
    if figure:
        b['_figure'] = figure
    if env:
        b['_env'] = env
    if db:
        b['_db'] = db
    if engine:
        b['_engine'] = engine
    return b


def FIG(id, alt, caption):
    """The chart a CODE(..., figure=id) example draws, as the learner sees it."""
    return {'type': 'figure', 'src': f'figures/{id}.svg', 'alt': ' '.join(alt.split()),
            'caption': ' '.join(_t(caption).split())}


def F(tex, *where):
    """A displayed formula in LaTeX, and what each symbol means:
    F(r'\\bar{x} = \\frac{1}{n}\\sum x_i', (r'\\bar{x}', 'the sample mean'), ...)."""
    return {'type': 'formula', 'tex': _t(tex), 'where': [[s, ' '.join(m.split())] for s, m in where]}


def TABLE(headers, rows):
    return {'type': 'table', 'headers': headers, 'rows': rows}


def SUMMARY(*items):
    return {'type': 'summary', 'items': [' '.join(i.split()) for i in items]}


def EX(id, title, description, instructions, solution, expected, hint, checks, starter='', setup=None,
       hints=None, explanation=None, lang=None, files=None, db=None, engine=None, env=None):
    """An answer-checked exercise. The solution is run by the test harness and
    must print `expected`; every check fragment must appear in the solution.
    `setup` is code run before the solution in the harness only (for example
    to create a file); the lesson tells the learner to do the same.
    `hint` is the first hint; `hints` adds the rest, revealed one at a time.
    `explanation` says why the solution works. For lang='sql' the solution
    runs against the database `db` (a name in the module's DBS). `env` picks the
    harness interpreter, as for CODE, when it differs from the module's ENV."""
    all_hints = [' '.join(_t(hint).split())] + [' '.join(_t(h).split()) for h in (hints or [])]
    b = {
        'type': 'exercise', 'id': id, 'title': title,
        'description': ' '.join(_t(description).split()),
        'instructions': ' '.join(_t(instructions).split()),
        'starter_code': _t(starter) + '\n' if starter else '',
        'expected_output': _t(expected),
        'hint': all_hints[0],
        'solution': _t(solution),
        'checks': checks,
    }
    if len(all_hints) > 1:
        b['hints'] = all_hints
    if explanation:
        b['explanation'] = ' '.join(_t(explanation).split())
    if lang:
        b['lang'] = lang
    if setup:
        b['_setup'] = _t(setup)
    if files:
        b['_files'] = {k: _t(v) for k, v in files.items()}
    if db:
        b['_db'] = db
    if engine:
        b['_engine'] = engine
    if env:
        b['_env'] = env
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


def Q(kind, q, choices, correct, explanation, ref, difficulty='Intermediate', code=None, lang=None, distractors=None,
      shuffle=None):
    """One quiz question. kind: mcq, scenario, find-the-bug, code-output, true-false, math, multiple-answer.
    A multiple-answer question lists numbered statements in its stem (or code) and offers one
    choice per combination, so it is scored like any other question.

    The quiz runner shows choices in stored order, so the choices are permuted here, deterministically
    from the question text (sha1), to spread correct answers across positions. True/false questions keep
    True before False. Explanations must not refer to positions ("the first option")."""
    if shuffle is None:
        shuffle = kind != 'true-false'
    if shuffle:
        import hashlib, random
        order = list(range(len(choices)))
        random.Random(hashlib.sha1(q.encode('utf-8')).hexdigest()).shuffle(order)
        choices = [choices[i] for i in order]
        correct = order.index(correct)
        if distractors:
            distractors = [distractors[i] for i in order]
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
    if shuffle:
        d['_shuffle'] = True
    return d


def quiz(id, title, module_id, questions, minutes=12, difficulty='Advanced'):
    """A quiz. Untimed for the learner; `minutes` is only the estimate shown.

    Shuffled questions then have their correct answer moved to a balanced, deterministic
    set of positions (each position used about equally, in an order seeded by the quiz id),
    so no position holds a disproportionate share of the answers."""
    import hashlib, random
    movable = [q for q in questions if q.pop('_shuffle', False)]
    targets = [i % len(q['choices']) for i, q in enumerate(movable)]
    random.Random(hashlib.sha1(id.encode('utf-8')).hexdigest()).shuffle(targets)
    for q, t in zip(movable, targets):
        t %= len(q['choices'])
        c = q['correct']
        if c != t:
            for key in ('choices', 'distractors'):
                if key in q:
                    q[key][c], q[key][t] = q[key][t], q[key][c]
            q['correct'] = t
    return {'id': id, 'title': title, 'module_id': module_id, 'questions': questions,
            'duration_minutes': minutes, 'difficulty': difficulty}
