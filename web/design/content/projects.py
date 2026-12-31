"""
The DEMLX Projects section: fifteen guided projects across Data Engineering, Machine Learning and MLOps.

Content lives in projects_de.py, projects_ml.py, projects_mlops.py and projects_more.py; this module defines the shape,
validates it (build.py calls validate) and produces public/data/projects.json (build.py calls bundle).
Reference solutions and dataset generators are executed by test_examples.py through each project's
_tests entries, so every number a project page quotes was produced by its own code.

Server persistence: only two project ids exist on the backend today (GET/PUT /projects):
pipeline-audit and model-drift. The shipping and monitoring projects map to them through server_id.
Every other project is described in docs/part03-backend-handoff.md as proposed, not implemented.
"""

TRACKS = ('data-engineering', 'machine-learning', 'mlops')
LEVELS = ('Beginner', 'Intermediate', 'Advanced')
SERVER_IDS = {'pipeline-audit': 'production-pipelines', 'model-drift': 'models-in-production'}
from catalog import ORDER as _ORDER  # noqa: E402
COURSES = set(_ORDER) | {'mlops'}
_OLD_COURSES = {'python-foundations', 'sql-fundamentals', 'data-cleaning-pandas', 'data-pipelines',
           'production-pipelines', 'statistics-for-ml', 'core-ml-algorithms', 'training-first-model',
           'models-in-production', 'mlops'}


from projects_dsl import T, C, F, test, setup, project  # noqa: F401  (re-exported)


REQUIRED_TEXT = ('id', 'title', 'track', 'level', 'summary')
REQUIRED_LISTS = {'problem': 1, 'objectives': 3, 'prerequisites': 1, 'skills': 3, 'technologies': 2,
                  'milestones': 3, 'deliverables': 2, 'validation': 2, 'rubric': 3, 'mistakes': 3,
                  'hints': 3, 'reflection': 3, 'portfolio': 4, 'references': 2, '_tests': 1}


def all_projects():
    out = []
    for name in ('projects_de', 'projects_ml', 'projects_mlops', 'projects_more'):
        try:
            mod = __import__(name)
        except ModuleNotFoundError:
            continue
        out += mod.PROJECTS
    return out


PROJECTS = all_projects()


def validate(registry):
    errors, seen = [], set()
    for p in PROJECTS:
        pid = p.get('id', '?')
        where = f'project {pid}'
        if pid in seen:
            errors.append(f'{where}: duplicate id')
        seen.add(pid)
        for key in REQUIRED_TEXT:
            if not p.get(key):
                errors.append(f'{where}: missing {key}')
        for key, n in REQUIRED_LISTS.items():
            if len(p.get(key) or []) < n:
                errors.append(f'{where}: {key} needs at least {n}')
        if p.get('track') not in TRACKS:
            errors.append(f'{where}: unknown track {p.get("track")}')
        if p.get('level') not in LEVELS:
            errors.append(f'{where}: unknown level {p.get("level")}')
        lo, hi = p.get('estimate_hours', (0, 0))
        if not 0 < lo < hi:
            errors.append(f'{where}: estimate_hours must be a range')
        if p['server_id'] and p['server_id'] not in SERVER_IDS:
            errors.append(f'{where}: server_id {p["server_id"]} is not a backend project')
        for c in p.get('courses', []):
            if c not in COURSES:
                errors.append(f'{where}: unknown course {c}')
        if not p.get('courses'):
            errors.append(f'{where}: link at least one course')
        d = p.get('dataset') or {}
        for key in ('name', 'description', 'origin', 'columns'):
            if not d.get(key):
                errors.append(f'{where}: dataset.{key} missing')
        if d.get('synthetic') and not d.get('generator'):
            errors.append(f'{where}: a synthetic dataset needs its generator')
        if not (p.get('setup') or {}).get('steps'):
            errors.append(f'{where}: setup steps missing')
        for m in p.get('milestones', []):
            for key in ('id', 'title', 'goal', 'steps', 'done_when'):
                if not m.get(key):
                    errors.append(f'{where}: milestone {m.get("id")} missing {key}')
        if sum(r.get('weight', 0) for r in p.get('rubric', [])) != 100:
            errors.append(f'{where}: rubric weights must add up to 100')
        for r in p.get('rubric', []):
            for key in ('criterion', 'weight', 'strong', 'developing'):
                if not r.get(key):
                    errors.append(f'{where}: rubric row missing {key}')
        if not (p.get('starter') or []):
            errors.append(f'{where}: starter files missing')
        s = p.get('solution') or {}
        if not (s.get('overview') and s.get('files') and s.get('explanation')):
            errors.append(f'{where}: solution needs overview, files and explanation')
        for sid, loc in p.get('references', []):
            if sid not in registry:
                errors.append(f'{where}: unknown source {sid}')
            if not loc:
                errors.append(f'{where}: reference {sid} has no locator')
    if len(PROJECTS) != 15:
        errors.append(f'projects: expected 15, found {len(PROJECTS)}')
    return errors


def public(p):
    out = {k: v for k, v in p.items() if not k.startswith('_')}
    out['references'] = [{'sourceId': s, 'locator': loc} for s, loc in p['references']]
    return out


def bundle():
    return {
        '_comment': ('Generated by design/content/build.py from projects*.py. Durations are estimates. '
                     'server_id names the two projects the backend stores today; the rest are proposed '
                     'in docs/part03-backend-handoff.md.'),
        'tracks': list(TRACKS),
        'levels': list(LEVELS),
        'projects': [public(p) for p in PROJECTS],
    }
