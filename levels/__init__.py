from .level1 import LEVEL as L1
from .level2 import LEVEL as L2
from .level3 import LEVEL as L3
from .level4 import LEVEL as L4
from .bosses import BOSSES
from .level_s import S, SS, SSS, BOSS_S, BOSS_SS, BOSS_SSS

LEVELS = [L1, L2, L3, L4, S, SS, SSS]
for _l, _b in zip(LEVELS, BOSSES + [BOSS_S, BOSS_SS, BOSS_SSS]):
    _l['tasks'].append(_b)      # the FINAL DEMO is always the last task of a level
TASKS = {}


def _build():
    """Each task starts from the database the player built in earlier tasks of the same level,
    so levels play like one continuous story. `setup` is one-off SQL for a single task."""
    for L in LEVELS:
        state = ''
        for t in L['tasks']:
            t['prep'] = '' if t.get('boss') else state + '\n' + t.get('setup', '')
            if t['kind'] == 'change' and 'setup' not in t and not t.get('boss'):
                state += '\n' + t['sol']
            TASKS[t['id']] = t
        L['ids'] = [t['id'] for t in L['tasks']]


_build()
