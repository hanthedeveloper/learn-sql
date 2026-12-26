"""SQL Server features that SQLite does not have, emulated for levels S / SS / SSS:
ALTER TABLE ADD CONSTRAINT, PIVOT, CONVERT, TOP n PERCENT, procedures, functions, T-SQL triggers."""
import re, sqlite3

TOK = re.compile(r"'(?:[^']|'')*'|@?\w+|\S")


class DB(sqlite3.Connection):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.procs, self.funcs, self.ddl = {}, {}, {}


def split_statements(sql):
    """Split on ';' but keep BEGIN ... END blocks (triggers, procedures) and CASE ... END together."""
    toks = list(TOK.finditer(sql))
    out, start, depth = [], 0, 0
    for i, m in enumerate(toks):
        w = m.group().upper()
        nxt = toks[i + 1].group().upper() if i + 1 < len(toks) else ';'
        cut = None
        if w == 'CASE' or (w == 'BEGIN' and nxt not in ('TRAN', 'TRANSACTION', ';')):
            depth += 1
        elif w == 'END' and depth:
            depth -= 1
            if not depth and nxt != 'ELSE' and re.match(r'(?is)[\s;]*CREATE\s+(PROC|PROCEDURE|TRIGGER)\b', sql[start:]):
                cut = m.end()
        elif w == ';' and not depth:
            cut = m.start()
        if cut is not None:
            out.append(sql[start:cut])
            start = cut
    out.append(sql[start:])
    return [s for s in (x.strip().strip(';').strip() for x in out) if s]


def _lit(v):
    return 'NULL' if v is None else str(v) if isinstance(v, (int, float)) else "'%s'" % str(v).replace("'", "''")


def _sub(sql, env):
    return re.sub(r'@\w+', lambda m: _lit(env[m.group().lower()]) if m.group().lower() in env else m.group(), sql)


def _params(text):
    return [p.lower() for p in re.findall(r'@\w+', text or '')]


def _args(text):
    return [a.strip() for a in re.split(r",(?=(?:[^']*'[^']*')*[^']*$)", text) if a.strip()]


# ---------- mini interpreter for procedure / DDL trigger bodies ----------
def _parse(s):
    toks, pos = list(TOK.finditer(s)), 0

    def word():
        return toks[pos].group().upper() if pos < len(toks) else None

    def until(stop):
        nonlocal pos
        first, case = pos, 0
        while pos < len(toks):
            w = word()
            if w == 'CASE': case += 1
            elif case and w == 'END': case -= 1
            elif not case and w in stop: break
            pos += 1
        return s[toks[first].start():toks[pos - 1].end()] if pos > first else ''

    def node():
        nonlocal pos
        w = word()
        if w == 'BEGIN':
            pos += 1
            body = []
            while word() not in (None, 'END'):
                if word() == ';': pos += 1
                else: body.append(node())
            if word() != 'END': raise sqlite3.OperationalError("syntax error: BEGIN without END")
            pos += 1
            return ('block', body)
        if w in ('IF', 'WHILE'):
            pos += 1
            cond = until({'BEGIN'})
            if word() != 'BEGIN': raise sqlite3.OperationalError(f"syntax error: write {w} condition BEGIN ... END")
            then, other = node(), None
            if w == 'IF' and word() == 'ELSE':
                pos += 1
                other = node()
            return (w, cond, then, other)
        text = until({';', 'END', 'ELSE'})
        if not text: raise sqlite3.OperationalError(f"syntax error near '{w}'")
        return ('sql', text)

    out = []
    while pos < len(toks):
        if word() == ';': pos += 1
        else: out.append(node())
    return out


def _walk(c, nodes, env, res):
    value = lambda e: c.execute('SELECT ' + _sub(e, env)).fetchone()[0]
    for n in nodes:
        if n[0] == 'block':
            _walk(c, n[1], env, res)
        elif n[0] == 'IF':
            branch = n[2] if value(n[1]) else n[3]
            if branch: _walk(c, [branch], env, res)
        elif n[0] == 'WHILE':
            for _ in range(1000):
                if not value(n[1]): break
                _walk(c, [n[2]], env, res)
            else:
                raise sqlite3.OperationalError("WHILE ran 1000 times: the loop never ends")
        else:
            st = n[1]
            m = re.match(r'(?is)(?:DECLARE|SET)\s+(@\w+)(?:\s+[a-z]+(?:\([\d,\s]+\))?)?\s*(?:=\s*(.+))?$', st)
            if m:
                env[m.group(1).lower()] = value(m.group(2)) if m.group(2) else None
            elif not re.match(r'(?i)(ROLLBACK|SET\s+NOCOUNT)', st):
                r = execute(c, _sub(st, env))
                if r: res[:] = [r]


def _body(c, body, env):
    res = []
    _walk(c, _parse(body), env, res)
    return res[0] if res else None


# ---------- rewrites ----------
def _add_constraint(c, table, rest):
    """SQLite cannot add a FOREIGN KEY later, so the table is rebuilt with the new constraint."""
    r = c.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND lower(name)=lower(?)", (table,)).fetchone()
    if not r: raise sqlite3.OperationalError("no such table: " + table)
    name, sql = r
    extra = [p[0] for p in c.execute("SELECT sql FROM sqlite_master WHERE tbl_name=? AND type IN ('index','trigger') AND sql IS NOT NULL", (name,))]
    rest = re.sub(r'(?i),\s*ADD\s+CONSTRAINT', ', CONSTRAINT', rest)
    body = sql[sql.index('('):sql.rindex(')')]
    cols = ', '.join(f'"{x[1]}"' for x in c.execute(f"PRAGMA table_info('{name}')"))
    c.execute("PRAGMA foreign_keys=OFF")
    c.execute("PRAGMA legacy_alter_table=ON")
    c.execute("SAVEPOINT fk")
    try:
        c.execute(f"CREATE TABLE __new {body}, {rest})")
        c.execute(f'INSERT INTO __new ({cols}) SELECT {cols} FROM "{name}"')
        c.execute(f'DROP TABLE "{name}"')
        c.execute(f'ALTER TABLE __new RENAME TO "{name}"')
        for s in extra: c.execute(s)
        if c.execute(f"PRAGMA foreign_key_check('{name}')").fetchone():
            raise sqlite3.IntegrityError("FOREIGN KEY constraint failed")
        c.execute("RELEASE fk")
    except Exception:
        c.execute("ROLLBACK TO fk")
        c.execute("RELEASE fk")
        raise
    finally:
        c.execute("PRAGMA legacy_alter_table=OFF")
        c.execute("PRAGMA foreign_keys=ON")


def _trigger(c, name, table, event, body):
    """T-SQL trigger -> SQLite trigger. `inserted` / `deleted` hold the affected row."""
    cols = [x[1] for x in c.execute(f"PRAGMA table_info('{table}')")]
    virt = lambda kw, row: '(SELECT %s) AS %s' % (', '.join(f'{row}."{x}" AS "{x}"' for x in cols), kw)
    body = re.sub(r'(?is)^\s*BEGIN\b(.*)\bEND\s*$', r'\1', body.strip())
    body = re.sub(r'(?is)\bIF\s+(EXISTS\s*\(.*?\))\s*BEGIN\s*ROLLBACK[^;]*?;?\s*END', r"SELECT RAISE(ABORT, 'rolled back by the trigger') WHERE \1", body)
    for kw, row in (('inserted', 'NEW'), ('deleted', 'OLD')):
        body = re.sub(r'(?i)\b(FROM|JOIN)\s+%s\b' % kw, lambda m: m.group(1) + ' ' + virt(kw, row), body)
    body = ''.join(s + '; ' for s in split_statements(body))
    c.execute(f"CREATE TRIGGER {name} AFTER {event} ON {table} BEGIN {body}END")


def _pivot(c, sql):
    m = re.match(r'(?is)\s*SELECT\s+(.*?)\s+FROM\s*\((.*)\)\s*(?:AS\s+)?(\w+)\s+PIVOT\s*\(\s*(SUM|COUNT|AVG|MIN|MAX)\s*\(\s*(\w+)\s*\)'
                 r'\s*FOR\s+(\w+)\s+IN\s*\((.*?)\)\s*\)\s*(?:AS\s+)?(\w+)(.*)$', sql)
    if not m: raise sqlite3.OperationalError("syntax error: SELECT .. FROM (SELECT g, f, v FROM t) AS s PIVOT (SUM(v) FOR f IN ([a],[b])) AS p")
    cols, src, _, agg, val, key, values, alias, tail = m.groups()
    names = [d[0] for d in c.execute(f"SELECT * FROM ({src}) LIMIT 0").description]
    group = [n for n in names if n.lower() not in (val.lower(), key.lower())]
    keys = [v.strip().strip('[]"') for v in values.split(',')]
    sel = group + [f"{agg}(CASE WHEN {key}='{k}' THEN {val} END) AS \"{k}\"" for k in keys]
    by = (' GROUP BY ' + ', '.join(group)) if group else ''
    return f"SELECT {cols} FROM (SELECT {', '.join(sel)} FROM ({src}){by}) AS {alias} {tail}"


def execute(c, st):
    """Run one command. Returns (columns, rows) for a result table, else None."""
    st = st.strip().rstrip(';').strip()
    m = re.match(r'(?is)CREATE\s+PROC(?:EDURE)?\s+(\w+)\s*(.*?)\bAS\b(.*)$', st)
    if m:
        name = m.group(1).lower()
        if name in c.procs: raise sqlite3.OperationalError(f"procedure {name} already exists")
        _parse(m.group(3))
        c.procs[name] = (_params(m.group(2)), m.group(3))
        return
    m = re.match(r'(?is)CREATE\s+FUNCTION\s+(\w+)\s*\((.*?)\)\s*RETURNS\s+TABLE\s+AS\s+RETURN\s*\((.*)\)$', st)
    if m:
        c.funcs[m.group(1).lower()] = (_params(m.group(2)), m.group(3))
        return
    m = re.match(r'(?is)CREATE\s+TRIGGER\s+(\w+)\s+ON\s+DATABASE\s+(?:FOR|AFTER)\s+DROP_TABLE\s+AS\b(.*)$', st)
    if m:
        c.ddl[m.group(1).lower()] = m.group(2)
        return
    m = re.match(r'(?is)CREATE\s+TRIGGER\s+(\w+)\s+ON\s+(\w+)\s+(?:AFTER|FOR)\s+(INSERT|UPDATE|DELETE)\s+AS\b(.*)$', st)
    if m:
        return _trigger(c, *m.groups())
    m = re.match(r'(?is)EXEC(?:UTE)?\s+(\w+)\s*(.*)$', st)
    if m:
        name = m.group(1).lower()
        if name not in c.procs: raise sqlite3.OperationalError(f"procedure {name} does not exist")
        params, body = c.procs[name]
        args = _args(m.group(2))
        if len(args) != len(params): raise sqlite3.OperationalError(f"{name} needs {len(params)} parameter(s)")
        return _body(c, body, {p: c.execute('SELECT ' + a.split('=')[-1]).fetchone()[0] for p, a in zip(params, args)})
    m = re.match(r'(?is)ALTER\s+TABLE\s+(\w+)\s+(?:WITH\s+CHECK\s+)?ADD\s+(CONSTRAINT\b.*)$', st)
    if m:
        return _add_constraint(c, *m.groups())
    if c.ddl and re.match(r'(?i)DROP\s+TABLE\b', st):
        if any(re.search(r'(?i)\bROLLBACK\b', b) for b in c.ddl.values()):
            raise sqlite3.OperationalError("the database trigger rolled the DROP TABLE back")
        c.execute(st)
        for b in list(c.ddl.values()): _body(c, b, {})
        return
    for name, (params, sel) in c.funcs.items():
        st = re.sub(r'(?i)\b(FROM|JOIN)\s+%s\s*\(([^()]*)\)' % name,
                    lambda m: f"{m.group(1)} ({_sub(sel, dict(zip(params, [c.execute('SELECT ' + a).fetchone()[0] for a in _args(m.group(2))])))})", st)
    if re.search(r'(?i)\bPIVOT\b', st):
        st = _pivot(c, st)
    st = re.sub(r'(?i)\bCONVERT\s*\(\s*(\w+(?:\(\s*[\d,\s]+\))?)\s*,\s*((?:[^()]|\((?:[^()]|\([^()]*\))*\))+?)\s*\)', r'CAST(\2 AS \1)', st)
    st = re.sub(r'(?i)\bISNULL\s*\(', 'IFNULL(', st)
    st = re.sub(r'(?i)\bDATEPART\s*\(\s*(\w+)\s*,', r"DATEPART('\1',", st)
    m = re.match(r'(?is)SELECT\s+TOP\s*\(?\s*(\d+)\s*\)?\s+PERCENT\s+(.*)$', st)
    if m:
        q = 'SELECT ' + m.group(2)
        st = f"SELECT * FROM ({q}) LIMIT (SELECT (COUNT(*)*{m.group(1)}+99)/100 FROM ({q}))"
    cur = c.execute(st)
    if cur.description:
        return [d[0] for d in cur.description], [list(r) for r in cur.fetchall()]


def register(f):
    import math, random
    f("REVERSE", 1, lambda x: None if x is None else str(x)[::-1])
    f("POWER", 2, lambda a, b: a ** b)
    f("SIN", 1, math.sin)
    f("RAND", 0, random.random)
    f("ISDATE", 1, lambda x: int(bool(re.match(r'\d{4}-\d\d-\d\d', str(x)))))
    f("DATEPART", 2, lambda p, x: None if x is None else int(str(x)[{'year': slice(0, 4), 'month': slice(5, 7), 'day': slice(8, 10)}[p.lower()]]))
