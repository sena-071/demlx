"""Authoring helpers for the project files (kept separate to avoid circular imports)."""
from textwrap import dedent


def T(text):
    """Prose: collapse the indentation and line breaks of a triple-quoted string."""
    return ' '.join(text.split())


def C(text):
    """Code: remove the common indentation and surrounding blank lines."""
    return dedent(text).strip('\n') + '\n'


def F(path, code, note=''):
    return {'path': path, 'code': C(code), 'note': T(note)}


def test(code, result, files=None):
    return {'code': C(code), 'result': C(result).rstrip('\n'), 'files': {k: C(v) for k, v in (files or {}).items()}}


def setup(requirements, extra=()):
    return {
        'requirements': C(requirements),
        'steps': [
            'Install Python 3.12 or newer from python.org (all tools in this project are free).',
            'Create a folder for the project and open a terminal in it.',
            'Create a virtual environment: python -m venv .venv',
            'Activate it: .venv\\Scripts\\activate on Windows, or source .venv/bin/activate on macOS and Linux.',
            'Save the requirements below as requirements.txt and run: pip install -r requirements.txt',
            *extra,
        ],
    }


PORTFOLIO_COMMON = [
    'Publish the project in its own GitHub repository with a README that explains the problem, your approach, the results and how to run it.',
    'Commit the data generator or download instructions, never large or private data files.',
    'Add a licence file so others know how they may reuse your code.',
    'Keep the Git history readable: one commit per milestone with a message that says what changed.',
]


def project(**p):
    p.setdefault('server_id', None)
    p['portfolio'] = PORTFOLIO_COMMON + p.get('portfolio', [])
    return p
