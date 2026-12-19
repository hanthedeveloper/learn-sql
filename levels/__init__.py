from .level1 import LEVEL as L1
from .level2 import LEVEL as L2
from .level3 import LEVEL as L3

LEVELS = [L1, L2, L3]
TASKS = {}


def _build():
    """Each task starts from the database the player built in earlier tasks of the same level,
    so levels play like one continuous story. `setup` is one-off SQL for a single task."""
    for L in LEVELS:
        state = ''
        for t in L['tasks']:
            t['prep'] = state + ' ' + t.get('setup', '')
            if t['kind'] == 'change' and 'setup' not in t:
                state += ' ' + t['sol']
            TASKS[t['id']] = t
        L['ids'] = [t['id'] for t in L['tasks']]


_build()
