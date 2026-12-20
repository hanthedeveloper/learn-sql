"""Helpers for writing levels. To add a level: copy level3.py, edit it, register it in __init__.py."""
PI = "SELECT name,pk,CASE WHEN pk THEN 0 ELSE \"notnull\" END FROM pragma_table_info('%s') ORDER BY cid"
FK = "SELECT \"from\",\"table\",\"to\" FROM pragma_foreign_key_list('%s') ORDER BY 1"


def T(id, title, story, sol, kind='select', h='', **k):
    """kind='select'  -> result table must match the solution.
    kind='change'  -> DB must end up like the solution's (compared with `cmp` queries);
                      `err` = statements the DB must REJECT (rules like NOT NULL, CHECK...).
    ord=True       -> row order matters.   setup='SQL' -> extra SQL run before this task only."""
    return dict(id=id, title=title, story=story, sol=sol, kind=kind, h=h, **k)
