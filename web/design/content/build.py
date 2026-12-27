"""
Build the MLOps course and the Projects catalogue into public/data.

    python design/content/build.py            # validate and write
    python design/content/build.py --check    # validate only

Why a separate bundle (public/data/mlops.json) instead of courses.json:
the API on the backend branch imports courses.json, curricula.json,
lessons.json and quizzes.json directly, and its certificate scope() maps
every course's stage to one of two tracks. A course in a third track would
make GET /certificates/eligibility throw for every learner. Until the
backend registers the MLOps track (docs/part03-backend-handoff.md), the
course ships in its own file, which only the frontend reads. Nothing about
existing courses, track completion or certificates changes.

The gates are the ones recorded in public/data/content-status.json.
"""
import importlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(WEB, 'public', 'data')
sys.path.insert(0, HERE)

from sources_new import entries as new_sources  # noqa: E402

COURSE = {
    'id': 'mlops',
    'title': 'MLOps: From Notebook to Production',
    'stage': 'MLOps',
    'difficulty': 'Advanced',
    'description': (
        'A model that only runs in your notebook helps nobody. This course takes a trained model the rest of the '
        'way: reproducible runs and tracked experiments, automated pipelines, a tested prediction API in a '
        'container, continuous integration, monitoring for drift and safe replacement, then an end-to-end project '
        'you can show an employer. Every tool is introduced by the problem it solves, and everything runs free on '
        'your own machine.'),
    'skills': ['Reproducibility', 'Experiment tracking', 'ML pipelines', 'Model serving', 'CI/CD', 'Monitoring'],
    'tools': ['Python 3', 'scikit-learn', 'MLflow', 'FastAPI', 'Docker', 'GitHub Actions', 'pytest'],
    'learn': [
        'Make any training run reproducible from a clean checkout',
        'Track, compare and register experiments with MLflow',
        'Turn notebook code into a validated, automated training pipeline',
        'Serve a model through a tested FastAPI service in a Docker container',
        'Automate tests and releases with GitHub Actions, with a way back',
        'Monitor data, predictions and drift, and replace a model safely',
    ],
}
MODULE_FILES = ['mlops_m1', 'mlops_m2', 'mlops_m3', 'mlops_m4', 'mlops_m5', 'mlops_m6', 'mlops_m7', 'mlops_m8']
MIN_WORDS = {'Beginner': 1200, 'Intermediate': 1800, 'Advanced': 2000}
FORMATS = {'mcq', 'scenario', 'find-the-bug', 'code-output', 'true-false'}
PRIVATE = ('_run', '_files', '_setup')


def words(text):
    return len(re.findall(r"[\w'’-]+", text or ''))


def prose_words(lesson):
    n = 0
    for b in lesson['blocks']:
        for key in ('text', 'title', 'description', 'instructions', 'hint'):
            n += words(b.get(key, ''))
        for item in b.get('items', []) or []:
            n += words(item)
        for row in (b.get('rows') or []):
            n += sum(words(c) for c in row)
    return n


def load_modules():
    mods = []
    for name in MODULE_FILES:
        if os.path.exists(os.path.join(HERE, name + '.py')):
            mods.append(importlib.import_module(name))
    return mods


def validate(mods, registry):
    errors = []
    seen_ids = set()
    existing = json.load(open(os.path.join(DATA, 'lessons.json'), encoding='utf-8'))
    existing_q = json.load(open(os.path.join(DATA, 'quizzes.json'), encoding='utf-8'))
    for m in mods:
        for L in m.LESSONS:
            lid = L['id']
            if lid in seen_ids or lid in existing:
                errors.append(f'{lid}: duplicate lesson id')
            seen_ids.add(lid)
            if len(L['objectives']) < 3: errors.append(f'{lid}: fewer than 3 objectives')
            if not L['prerequisites']: errors.append(f'{lid}: no prerequisites')
            if not L['references']: errors.append(f'{lid}: no references')
            for r in L['references']:
                if r['sourceId'] not in registry: errors.append(f'{lid}: unknown source {r["sourceId"]}')
            w = prose_words(L)
            if w < MIN_WORDS[COURSE['difficulty']]: errors.append(f'{lid}: {w} words, below {MIN_WORDS[COURSE["difficulty"]]}')
            types = [b['type'] for b in L['blocks']]
            if 'code' not in types: errors.append(f'{lid}: no code example')
            if 'exercise' not in types: errors.append(f'{lid}: no exercise')
            ex_ids = [b['id'] for b in L['blocks'] if b['type'] in ('exercise', 'practice')]
            if len(ex_ids) != len(set(ex_ids)): errors.append(f'{lid}: duplicate exercise ids')
            for b in L['blocks']:
                if b['type'] == 'exercise':
                    for k in ('instructions', 'solution', 'expected_output', 'hint', 'checks'):
                        if not b.get(k): errors.append(f'{lid}/{b["id"]}: missing {k}')
        Qz = m.QUIZ
        if Qz['id'] in existing_q: errors.append(f'{Qz["id"]}: duplicate quiz id')
        kinds = {q['type'] for q in Qz['questions']}
        if len(kinds) < 3: errors.append(f'{Qz["id"]}: only {len(kinds)} question formats')
        if not kinds <= FORMATS: errors.append(f'{Qz["id"]}: unknown format {kinds - FORMATS}')
        for i, q in enumerate(Qz['questions'], 1):
            where = f'{Qz["id"]}#{i}'
            if not q['explanation']: errors.append(f'{where}: no explanation')
            if not 0 <= q['correct'] < len(q['choices']): errors.append(f'{where}: correct index out of range')
            if len(set(q['choices'])) != len(q['choices']): errors.append(f'{where}: duplicate choices')
            if q.get('distractors') and len(q['distractors']) != len(q['choices']): errors.append(f'{where}: distractors length')
            if q['reference']['sourceId'] not in registry: errors.append(f'{where}: unknown source')
    return errors


def public(block):
    return {k: v for k, v in block.items() if k not in PRIVATE}


def assemble(mods):
    curriculum, lessons, quizzes = [], {}, {}
    for m in mods:
        mid, mtitle = m.M
        items = [{'id': L['id'], 'type': 'lesson', 'title': L['title']} for L in m.LESSONS]
        items.append({'id': m.QUIZ['id'], 'type': 'quiz', 'title': f'Module {len(curriculum) + 1} quiz'})
        curriculum.append({'id': mid, 'title': mtitle, 'lessons': items})
        for L in m.LESSONS:
            lessons[L['id']] = {
                'id': L['id'], 'title': L['title'], 'course': COURSE['id'], 'module': mid,
                'objectives': L['objectives'], 'prerequisites': L['prerequisites'],
                'references': L['references'],
                'blocks': [public(b) for b in L['blocks']],
            }
        Qz = m.QUIZ
        quizzes[Qz['id']] = {
            'id': Qz['id'], 'title': Qz['title'], 'course_id': COURSE['id'], 'course_title': COURSE['title'],
            'stage': COURSE['stage'], 'difficulty': Qz['difficulty'], 'module_id': mid,
            'question_count': len(Qz['questions']), 'duration_minutes': Qz['duration_minutes'],
            'questions': Qz['questions'],
        }
    course = dict(COURSE, module_count=len(curriculum), lesson_count=len(lessons), quiz_count=len(quizzes))
    return course, curriculum, lessons, quizzes


def main():
    check_only = '--check' in sys.argv
    src_path = os.path.join(DATA, 'sources.json')
    src_doc = json.load(open(src_path, encoding='utf-8'))
    added = {k: v for k, v in new_sources().items() if k not in src_doc['sources']}
    registry = {**src_doc['sources'], **new_sources()}

    mods = load_modules()
    errors = validate(mods, registry)
    try:
        import projects as P
        errors += P.validate(registry)
    except ModuleNotFoundError:
        P = None
    if errors:
        print('\n'.join('  FAIL ' + e for e in errors))
        print(f'{len(errors)} problem(s); nothing written')
        sys.exit(1)

    course, curriculum, lessons, quizzes = assemble(mods)
    for L in lessons.values():
        print(f'  {L["id"]:<7} {prose_words(L):>5} words  {L["title"]}')
    print(f'MLOps: {len(curriculum)} modules, {len(lessons)} lessons, {len(quizzes)} quizzes, '
          f'{sum(len(q["questions"]) for q in quizzes.values())} questions')
    if P:
        print(f'Projects: {len(P.PROJECTS)}')
    if check_only:
        return

    bundle = {
        '_comment': ('Pending backend registration: read by the frontend only. See build.py and '
                     'docs/part03-backend-handoff.md before moving this into courses.json.'),
        'course': course, 'curriculum': curriculum, 'lessons': lessons, 'quizzes': quizzes,
    }
    with open(os.path.join(DATA, 'mlops.json'), 'w', encoding='utf-8') as f:
        json.dump(bundle, f, ensure_ascii=False, separators=(',', ':'))
    if P:
        with open(os.path.join(DATA, 'projects.json'), 'w', encoding='utf-8') as f:
            json.dump(P.bundle(), f, ensure_ascii=False, separators=(',', ':'))
    if added:
        src_doc['sources'].update(added)
        with open(src_path, 'w', encoding='utf-8') as f:
            json.dump(src_doc, f, ensure_ascii=False, indent=1)
            f.write('\n')
        print(f'sources.json: {len(added)} entries added')
    print('written')


if __name__ == '__main__':
    main()
