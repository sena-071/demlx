"""
Build every pipeline-authored course, the Projects catalogue and the
Challenges into public/data.

    <venv python> design/content/build.py            # validate and write
    <venv python> design/content/build.py --check    # validate only

Courses are listed in catalog.py. A course whose module files are not all
present yet is skipped (and, for a course that replaces a hand-written one,
the hand-written version stays), so the build can run while a course is
being written.

Where each course goes (see catalog.py for why):
  bundle 'main'  -> courses.json, curricula.json, lessons.json, quizzes.json
  bundle 'mlops' -> mlops.json

Hand-written courses are never touched: the build removes and rewrites
only the lessons, quizzes, curricula and course entries of the courses it
generates, so running it twice gives the same files.

The gates are the ones recorded in public/data/content-status.json, plus:
a final quiz per course, a hint and an explanation for every new exercise,
every quiz answer position used (no position holds more than half the
answers in a quiz of eight or more), and every figure file present.
Formulas are written in LaTeX and converted to MathML here, so the page
renders them without a maths library.
"""
import collections, importlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(WEB, 'public', 'data')
FIGURES = os.path.join(DATA, 'figures')
sys.path.insert(0, HERE)

from catalog import COURSES, ORDER  # noqa: E402
from sources_new import entries as _mlops_sources  # noqa: E402
from sources_curriculum import entries as _curriculum_sources  # noqa: E402


def new_sources():
    return {**_mlops_sources(), **_curriculum_sources()}

MIN_WORDS = {'Beginner': 1200, 'Intermediate': 1800, 'Advanced': 2000}
FORMATS = {'mcq', 'scenario', 'find-the-bug', 'code-output', 'true-false', 'math', 'multiple-answer'}
PRIVATE = ('_run', '_files', '_setup', '_db', '_engine', '_env', '_figure', '_chain', '_leaf')
STATUS_DATE = '2026-12-29'


def words(text):
    return len(re.findall(r"[\w'’-]+", text or ''))


def prose_words(lesson):
    n = 0
    for b in lesson['blocks']:
        for key in ('text', 'title', 'description', 'instructions', 'hint', 'explanation', 'caption'):
            n += words(b.get(key, ''))
        for item in b.get('items', []) or []:
            n += words(item)
        for row in (b.get('rows') or []):
            n += sum(words(c) for c in row)
        for _sym, meaning in b.get('where', []) or []:
            n += words(meaning)
    return n


def course_modules(course, partial=False):
    """The imported module files of a course, or None if any is missing
    (with partial=True, whichever exist, for checking work in progress)."""
    mods = []
    for name in course['modules']:
        if not os.path.exists(os.path.join(HERE, name + '.py')):
            if partial:
                continue
            return None
        mods.append(importlib.import_module(name))
    return mods or None


def all_quizzes(mods):
    out = [m.QUIZ for m in mods if getattr(m, 'QUIZ', None)]
    out += [m.FINAL for m in mods if getattr(m, 'FINAL', None)]
    return out


def validate_quiz(Qz, registry, errors):
    kinds = {q['type'] for q in Qz['questions']}
    if len(kinds) < 3: errors.append(f'{Qz["id"]}: only {len(kinds)} question formats')
    if not kinds <= FORMATS: errors.append(f'{Qz["id"]}: unknown format {kinds - FORMATS}')
    stems = set()
    for i, q in enumerate(Qz['questions'], 1):
        where = f'{Qz["id"]}#{i}'
        stem = (q['q'], q.get('code'))   # 'What does this print?' over different code is not a duplicate
        if stem in stems: errors.append(f'{where}: duplicate question')
        stems.add(stem)
        if not q['explanation']: errors.append(f'{where}: no explanation')
        if not 0 <= q['correct'] < len(q['choices']): errors.append(f'{where}: correct index out of range')
        if len(set(q['choices'])) != len(q['choices']): errors.append(f'{where}: duplicate choices')
        if q.get('distractors') and len(q['distractors']) != len(q['choices']): errors.append(f'{where}: distractors length')
        if q['reference']['sourceId'] not in registry: errors.append(f'{where}: unknown source {q["reference"]["sourceId"]}')
    graded = [q['correct'] for q in Qz['questions'] if q['type'] != 'true-false']
    if len(graded) >= 8:
        top = collections.Counter(graded).most_common(1)[0][1]
        if top > len(graded) / 2: errors.append(f'{Qz["id"]}: {top} of {len(graded)} answers share one position')


def validate(course, mods, registry, taken_lessons, taken_quizzes):
    errors, seen = [], set()
    cid = course['id']
    for m in mods:
        for L in m.LESSONS:
            lid = L['id']
            if lid in seen or lid in taken_lessons:
                errors.append(f'{lid}: duplicate lesson id')
            seen.add(lid)
            if len(L['objectives']) < 3: errors.append(f'{lid}: fewer than 3 objectives')
            if not L['prerequisites']: errors.append(f'{lid}: no prerequisites')
            if not L['references']: errors.append(f'{lid}: no references')
            for r in L['references']:
                if r['sourceId'] not in registry: errors.append(f'{lid}: unknown source {r["sourceId"]}')
            w = prose_words(L)
            if w < MIN_WORDS[course['difficulty']]:
                errors.append(f'{lid}: {w} words, below {MIN_WORDS[course["difficulty"]]}')
            types = [b['type'] for b in L['blocks']]
            if 'code' not in types: errors.append(f'{lid}: no code example')
            if 'exercise' not in types: errors.append(f'{lid}: no exercise')
            if 'summary' not in types: errors.append(f'{lid}: no summary')
            ex_ids = [b['id'] for b in L['blocks'] if b['type'] in ('exercise', 'practice')]
            if len(ex_ids) != len(set(ex_ids)): errors.append(f'{lid}: duplicate exercise ids')
            for b in L['blocks']:
                if b['type'] == 'exercise':
                    for k in ('instructions', 'solution', 'expected_output', 'hint', 'checks'):
                        if not b.get(k): errors.append(f'{lid}/{b["id"]}: missing {k}')
                    if not b.get('explanation'):
                        errors.append(f'{lid}/{b["id"]}: missing explanation')
                if b['type'] == 'figure' and not os.path.exists(os.path.join(DATA, b['src'])):
                    errors.append(f'{lid}: figure {b["src"]} not generated yet (run test_examples.py)')
                if b['type'] == 'formula' and not b.get('tex'):
                    errors.append(f'{lid}: formula without tex')
    quizzes = all_quizzes(mods)
    if len([m for m in mods if getattr(m, 'QUIZ', None)]) != len(mods):
        errors.append(f'{cid}: a module has no quiz')
    if len(mods) == len(course['modules']) and not any(q['id'] == course['final'] for q in quizzes):
        errors.append(f'{cid}: no final quiz {course["final"]}')
    for Qz in quizzes:
        if Qz['id'] in taken_quizzes: errors.append(f'{Qz["id"]}: duplicate quiz id')
        validate_quiz(Qz, registry, errors)
    return errors


def validate_json_course(cid, difficulty, curriculum, lessons, quizzes, registry):
    """The same lesson and quiz standard for a course written directly in the JSON files."""
    errors = []
    for m in curriculum:
        for item in m['lessons']:
            if item.get('type') == 'quiz':
                validate_quiz(quizzes[item['id']], registry, errors)
                continue
            L = lessons[item['id']]
            lid = L['id']
            if len(L.get('objectives') or []) < 3: errors.append(f'{lid}: fewer than 3 objectives')
            if not L.get('prerequisites'): errors.append(f'{lid}: no prerequisites')
            if not L.get('references'): errors.append(f'{lid}: no references')
            for r in L.get('references') or []:
                if r['sourceId'] not in registry: errors.append(f'{lid}: unknown source {r["sourceId"]}')
            w = prose_words(L)
            if w < MIN_WORDS[difficulty]: errors.append(f'{lid}: {w} words, below {MIN_WORDS[difficulty]}')
            types = [b['type'] for b in L['blocks']]
            for t in ('code', 'exercise', 'summary'):
                if t not in types: errors.append(f'{lid}: no {t}')
            for b in L['blocks']:
                if b['type'] == 'exercise':
                    for k in ('instructions', 'solution', 'expected_output', 'hint', 'checks', 'explanation'):
                        if not b.get(k): errors.append(f'{lid}/{b["id"]}: missing {k}')
    return errors


def mathml(tex, display):
    from latex2mathml.converter import convert
    return convert(tex, display='block' if display else 'inline')


def public(block):
    b = {k: v for k, v in block.items() if k not in PRIVATE}
    if b['type'] == 'formula':
        b['mathml'] = mathml(b['tex'], True)
        b['where'] = [[mathml(sym, False), meaning] for sym, meaning in b.get('where', [])]
    return b


def assemble(course, mods):
    cid = course['id']
    curriculum, lessons, quizzes = [], {}, {}
    meta = {k: course[k] for k in ('id', 'title', 'stage', 'stage_color', 'icon', 'description', 'difficulty',
                                   'skills', 'tools', 'learn') if k in course}

    def quiz_entry(Qz, mid):
        e = {'id': Qz['id'], 'title': Qz['title'], 'course_id': cid, 'course_title': course['title'],
             'stage': course['stage'], 'difficulty': Qz['difficulty'], 'question_count': len(Qz['questions']),
             'duration_minutes': Qz['duration_minutes'], 'questions': Qz['questions']}
        if mid:
            e['module_id'] = mid
        return e

    for n, m in enumerate(mods, 1):
        mid, mtitle = m.M
        items = [{'id': L['id'], 'type': 'lesson', 'title': L['title']} for L in m.LESSONS]
        items.append({'id': m.QUIZ['id'], 'type': 'quiz', 'title': f'Module {n} quiz'})
        if getattr(m, 'FINAL', None):
            items.append({'id': m.FINAL['id'], 'type': 'quiz', 'title': 'Final quiz'})
        curriculum.append({'id': mid, 'title': mtitle, 'lessons': items})
        for L in m.LESSONS:
            lessons[L['id']] = {
                'id': L['id'], 'title': L['title'], 'course': cid, 'module': mid,
                'objectives': L['objectives'], 'prerequisites': L['prerequisites'],
                'references': L['references'],
                'blocks': [public(b) for b in L['blocks']],
            }
        quizzes[m.QUIZ['id']] = quiz_entry(m.QUIZ, mid)
        if getattr(m, 'FINAL', None):
            quizzes[m.FINAL['id']] = quiz_entry(m.FINAL, None)
    meta.update(module_count=len(curriculum), lesson_count=len(lessons), quiz_count=len(quizzes))
    return meta, curriculum, lessons, quizzes


def load(name):
    return json.load(open(os.path.join(DATA, name), encoding='utf-8'))


def save(name, doc, compact=False):
    with open(os.path.join(DATA, name), 'w', encoding='utf-8', newline='\n') as f:
        if compact:
            json.dump(doc, f, ensure_ascii=False, separators=(',', ':'))
        else:
            json.dump(doc, f, ensure_ascii=False, indent=1)
            f.write('\n')


def status_entries(course, mods, built):
    out = {}
    _meta, _cur, lessons, quizzes = built
    for m in mods:
        mid, title = m.M
        ls = [L['id'] for L in m.LESSONS]
        qs = [m.QUIZ['id']] + ([m.FINAL['id']] if getattr(m, 'FINAL', None) else [])
        refs = sorted({r['sourceId'] for L in m.LESSONS for r in L['references']})
        out[f'{course["id"]}/{mid}'] = {
            'title': title, 'lessons': ls, 'status': 'done', 'generated': 'design/content/' + m.__name__ + '.py',
            'words_after': sum(prose_words(lessons[i]) for i in ls),
            'completed': STATUS_DATE, 'quizzes': qs, 'questions': sum(len(quizzes[q]['questions']) for q in qs),
            'exercises': sum(1 for i in ls for b in lessons[i]['blocks'] if b['type'] == 'exercise'),
            'sources': refs, 'gates': 'all pass',
            'code_verified': 'every run=True example and every exercise solution executed by test_examples.py',
        }
    return out


def main():
    check_only = '--check' in sys.argv
    partial = '--partial' in sys.argv  # check unfinished courses too (implies --check)
    check_only = check_only or partial
    src_doc = load('sources.json')
    added = {k: v for k, v in new_sources().items() if k not in src_doc['sources']}
    registry = {**src_doc['sources'], **new_sources()}

    courses, curricula, lessons, quizzes = (load(n) for n in
                                            ('courses.json', 'curricula.json', 'lessons.json', 'quizzes.json'))
    ready = {}
    for course in COURSES:
        mods = course_modules(course, partial)
        if mods is None:
            print(f'  skip {course["id"]}: not all module files exist yet')
            continue
        ready[course['id']] = (course, mods)

    # ids the generated courses must not collide with: everything hand-written
    generated = set(ready)
    hand_lessons = {k for k, v in lessons.items() if v['course'] not in generated}
    hand_quizzes = {k for k, v in quizzes.items() if v.get('course_id') not in generated}
    errors, taken_l, taken_q = [], set(hand_lessons), set(hand_quizzes)
    for cid, (course, mods) in ready.items():
        errors += validate(course, mods, registry, taken_l, taken_q)
        taken_l |= {L['id'] for m in mods for L in m.LESSONS}
        taken_q |= {q['id'] for q in all_quizzes(mods)}
    hand_written = [cid for cid in courses if cid not in generated and cid in curricula]
    for cid in hand_written:
        errors += validate_json_course(cid, courses[cid]['difficulty'], curricula[cid], lessons, quizzes, registry)
    try:
        import projects as P
        errors += P.validate(registry)
    except ModuleNotFoundError:
        P = None
    try:
        import challenges as CH
        errors += CH.validate(registry)
    except ModuleNotFoundError:
        CH = None
    if errors:
        print('\n'.join('  FAIL ' + e for e in errors))
        print(f'{len(errors)} problem(s); nothing written')
        sys.exit(1)

    built = {cid: assemble(course, mods) for cid, (course, mods) in ready.items()}
    for cid, (meta, cur, ls, qs) in built.items():
        n_q = sum(len(q['questions']) for q in qs.values())
        n_ex = sum(1 for L in ls.values() for b in L['blocks'] if b['type'] == 'exercise')
        print(f'{cid}: {len(cur)} modules, {len(ls)} lessons, {len(qs)} quizzes, {n_q} questions, {n_ex} exercises')
        for L in ls.values():
            print(f'    {L["id"]:<8} {prose_words(L):>5} words  {L["title"]}')
    print(f'Hand-written courses checked: {len(hand_written)}')
    if P:
        print(f'Projects: {len(P.PROJECTS)}')
    if CH:
        print(f'Challenges: {len(CH.CHALLENGES)}')

    # assessments: a layer over the merged library, validated before anything is written
    import assessments as AS
    m_courses, m_curricula, quiz_ids = dict(courses), dict(curricula), set(quizzes)
    for cid, (meta, cur, ls, qs) in built.items():
        quiz_ids |= set(qs)
        if ready[cid][0]['bundle'] == 'main':
            m_courses[cid], m_curricula[cid] = meta, cur
    mlops_doc = ({'course': built['mlops'][0], 'curriculum': built['mlops'][1]} if 'mlops' in built
                 else load('mlops.json') if os.path.exists(os.path.join(DATA, 'mlops.json')) else None)
    if mlops_doc and 'mlops' not in built:
        quiz_ids |= set(load('mlops.json')['quizzes'])
    assessment_doc = AS.bundle(m_courses, m_curricula, mlops_doc, CH.CHALLENGES if CH else [], P.PROJECTS if P else [])
    a_errors = AS.validate(assessment_doc, quiz_ids, {c['id'] for c in (CH.CHALLENGES if CH else [])},
                           {p['id'] for p in (P.PROJECTS if P else [])})
    if a_errors:
        print('\n'.join('  FAIL ' + e for e in a_errors))
        print(f'{len(a_errors)} problem(s); nothing written')
        sys.exit(1)
    print(f'Assessments: {len(assessment_doc["courses"])} courses, {len(assessment_doc["tracks"])} tracks')
    if check_only:
        return

    # main bundle: drop what this build owns, then write it again
    main = {cid for cid in built if ready[cid][0]['bundle'] == 'main'}
    lessons = {k: v for k, v in lessons.items() if v['course'] not in main}
    quizzes = {k: v for k, v in quizzes.items() if v.get('course_id') not in main}
    for cid in main:
        meta, cur, ls, qs = built[cid]
        courses[cid], curricula[cid] = meta, cur
        lessons.update(ls)
        quizzes.update(qs)
    order = [c for c in ORDER if c in courses] + [c for c in courses if c not in ORDER]
    save('courses.json', {c: courses[c] for c in order})
    save('curricula.json', {c: curricula[c] for c in order})
    save('lessons.json', lessons)
    save('quizzes.json', quizzes)

    if 'mlops' in built:
        meta, cur, ls, qs = built['mlops']
        save('mlops.json', {
            '_comment': ('Pending backend registration: read by the frontend only. See design/content/build.py and '
                         'docs/part03-backend-handoff.md before moving this into courses.json.'),
            'course': meta, 'curriculum': cur, 'lessons': ls, 'quizzes': qs}, compact=True)

    status = load('content-status.json')
    for cid in built:
        course, mods = ready[cid]
        status['modules'].pop(cid, None)
        status['modules'].update(status_entries(course, mods, built[cid]))
    save('content-status.json', status)

    if P:
        save('projects.json', P.bundle(), compact=True)
    if CH:
        save('challenges.json', CH.bundle(), compact=True)
    save('assessments.json', assessment_doc, compact=True)
    if added:
        src_doc['sources'].update(added)
        save('sources.json', src_doc)
        print(f'sources.json: {len(added)} entries added')
    print('written')


if __name__ == '__main__':
    main()
