"""SQL Quest engine: runs player SQL in an in-memory SQLite DB, checks it against
the reference solution and explains what the player's code does."""
import re, sqlite3
from collections import Counter
from datetime import datetime


# ---------- T-SQL friendliness layer (the course PDF uses SQL Server syntax) ----------
def _pdate(x):
    for f in ("%Y-%m-%d", "%d.%m.%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(str(x).strip(), f)
        except Exception:
            pass


def _register(c):
    f = c.create_function
    f("CONCAT", -1, lambda *a: "".join("" if x is None else str(x) for x in a))
    f("GETDATE", 0, lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    for n in ("year", "month", "day"):
        f(n.upper(), 1, lambda x, n=n: getattr(_pdate(x), n, None))
    f("LEN", 1, lambda x: None if x is None else len(str(x).rstrip()))
    f("ISNULL", 2, lambda a, b: b if a is None else a)
    f("SUBSTRING", 3, lambda s, n, m: None if s is None else str(s)[n - 1:n - 1 + m])


def translate(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'--[^\n]*', '', s)
    s = re.sub(r'(?im)^\s*GO\s*$', '', s)
    s = re.sub(r'\[?\bdbo\]?\.', '', s, flags=re.I)
    s = re.sub(r'\b(NON)?CLUSTERED\b', '', s, flags=re.I)
    s = re.sub(r'\bint\s+IDENTITY\s*\(\s*\d+\s*,\s*\d+\s*\)', 'INTEGER', s, flags=re.I)
    s = re.sub(r'\bIDENTITY\s*\(\s*\d+\s*,\s*\d+\s*\)', '', s, flags=re.I)
    s = re.sub(r'\bint(eger)?\s+PRIMARY\s+KEY', 'INTEGER PRIMARY KEY', s, flags=re.I)
    s = re.sub(r'(?i)\bBEGIN\s+TRAN\b', 'BEGIN TRANSACTION', s)
    s = re.sub(r'(?i)\b(COMMIT|ROLLBACK)\s+TRAN(SACTION)?\b', r'\1', s)
    s = re.sub(r"\+\s*'", "|| '", s)
    s = re.sub(r"'\s*\+", "' ||", s)
    return s


def split_statements(sql):
    out, buf = [], ''
    for p in sql.split(';'):
        buf = buf + ';' + p if buf else p
        # a trigger body contains ';' – keep gluing until the closing END
        if re.match(r'(?is)\s*CREATE\s+(TEMP\s+)?TRIGGER\b', buf) and not re.search(r'(?is)\bEND\s*$', buf.strip()):
            continue
        if buf.strip():
            out.append(buf.strip())
        buf = ''
    if buf.strip():
        out.append(buf.strip())
    return out


def stmts(sql):
    out = []
    for st in split_statements(translate(sql)):
        if re.match(r'(?i)(USE\b|SET\b|CREATE\s+DATABASE)', st):
            continue
        m = re.search(r'\bTOP\s+(\d+)\s+', st, re.I)
        if m and re.match(r'(?i)SELECT', st):
            st = st[:m.start()] + st[m.end():] + " LIMIT " + m.group(1)
        m = re.match(r'(?is)ALTER\s+TABLE\s+(\S+)\s+ADD\s+(?:COLUMN\s+)?(.*)$', st)
        if m:
            out += [f"ALTER TABLE {m.group(1)} ADD COLUMN {re.sub(r'(?i)^ADD\s+(COLUMN\s+)?', '', p.strip())}"
                    for p in re.split(r',(?![^()]*\))', m.group(2)) if p.strip()]
        else:
            out.append(st)
    return out


def run(c, sql):
    res = None
    for st in stmts(sql):
        cur = c.execute(st)
        if cur.description:
            res = ([d[0] for d in cur.description], [list(r) for r in cur.fetchall()])
    return res


def new_db(prep=""):
    c = sqlite3.connect(":memory:", check_same_thread=False)
    c.isolation_level = None
    c.execute("PRAGMA foreign_keys=ON")
    _register(c)
    if prep:
        run(c, prep)
    return c


def schema_of(c):
    tabs = []
    for (n,) in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid").fetchall():
        cols = [dict(name=r[1], type=r[2], nn=bool(r[3]), pk=bool(r[5])) for r in c.execute(f"PRAGMA table_info('{n}')")]
        fks = [dict(frm=r[3], table=r[2], to=r[4]) for r in c.execute(f"PRAGMA foreign_key_list('{n}')")]
        rows = c.execute(f'SELECT COUNT(*) FROM "{n}"').fetchone()[0]
        data = [list(r) for r in c.execute(f'SELECT * FROM "{n}" LIMIT 8')]
        tabs.append(dict(name=n, cols=cols, fks=fks, rows=rows, data=data))
    return dict(tables=tabs)


# ---------- lenient replay (used for the drawing on the right and for the FINAL DEMO checks) ----------
def _tuples(body):
    """Split '(1,'a') (2,'b'),(3,'c')' into single row tuples, even when a comma is missing."""
    out, depth, q, start = [], 0, False, 0
    for i, ch in enumerate(body):
        if ch == "'":
            q = not q
        elif not q:
            if ch == '(':
                if depth == 0: start = i
                depth += 1
            elif ch == ')' and depth:
                depth -= 1
                if depth == 0: out.append(body[start:i + 1])
    return out


def lenient_exec(c, st):
    """Run ONE command and never raise. Everything that works is applied, only the broken part is skipped.
    Returns a list of plain-language problems ([] = no problem)."""
    try:
        c.execute(st)
        return []
    except Exception as e:
        err = friendly(e)
    if re.match(r'(?is)\s*DROP\s+TABLE\b', st):       # a DROP must really happen, even if another table points to it
        try:
            c.execute("PRAGMA foreign_keys=OFF")
            c.execute(st)
            return ["A table was dropped although another table still has a FOREIGN KEY to it. "
                    "SQL Server would refuse this; here it is allowed so you can see the result."]
        except Exception:
            return [err]
        finally:
            c.execute("PRAGMA foreign_keys=ON")
    m = re.match(r'(?is)(INSERT\s+INTO\s+.+?\bVALUES)\s*(.*?);?\s*$', st)
    if m:                                                # insert the good rows one by one
        bad = []
        for tup in _tuples(m.group(2)):
            try:
                c.execute(m.group(1) + ' ' + tup)
            except Exception as e2:
                bad.append(friendly(e2))
        return [f"{len(bad)} row(s) were not inserted: {bad[0]}"] if bad else [err]
    fixed = re.sub(r',\s*\)', ')', st)                   # e.g. a trailing comma in CREATE TABLE
    if fixed != st:
        try:
            c.execute(fixed)
            return [err]
        except Exception:
            pass
    m = re.match(r'(?is)\s*CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([\[\]\w.]+)\s*\((.*)$', st)
    if m:                                                # a broken CREATE TABLE: still draw the table with every part that is valid
        body = m.group(2).rstrip().rstrip(';').rstrip()
        while body.count(')') > body.count('(') and body.endswith(')'):
            body = body[:-1]                              # one ')' too many closes the table: drop it
        if _salvage_table(c, m.group(1), body):
            return [err + "  (the parts that were valid are drawn anyway)"]
    return [err]


def _salvage_table(c, name, body):
    items = [x.strip() for x in _top_split(body) if x.strip()]
    con = lambda x: re.match(r'(?i)(CONSTRAINT|PRIMARY|FOREIGN|UNIQUE|CHECK)\b', x)
    ok = []
    for x in [i for i in items if not con(i)] + [i for i in items if con(i)]:   # columns first, rules after
        try:
            c.execute('CREATE TABLE "__salvage__" (' + ', '.join(ok + [x]) + ')')
            c.execute('DROP TABLE "__salvage__"')
            ok.append(x)
        except Exception:
            c.execute('DROP TABLE IF EXISTS "__salvage__"')
    if not ok:
        return False
    try:
        c.execute(f'CREATE TABLE {name} (' + ', '.join(ok) + ')')
        return True
    except Exception:
        return False


def replay(code, c=None, on_step=None):
    """Run every command of `code` one by one in database `c` (fresh one if None).
    Returns (db, problems). `on_step(db, number, command)` is called after each command."""
    c = c or new_db()
    problems = []
    try:
        parts = stmts(code)
    except Exception as e:
        return c, ["Could not read your code: " + str(e)]
    for i, st in enumerate(parts, 1):
        problems += [f"Command {i} ({_short(st)}): {m}" for m in lenient_exec(c, st)]
        if on_step: on_step(c, i, st)
    return c, problems


def _short(st, n=40):
    st = re.sub(r'\s+', ' ', st).strip()
    return st[:n] + ('…' if len(st) > n else '')


def _safe(fn, c, memo):
    try:
        return fn(c, memo)
    except Exception as e:
        return ('✖', 'could not be checked (' + str(e)[:60] + ')')


def _boss_check(t, code):
    """FINAL DEMO: the checklist is judged on the RESULTING DATABASE, not on the text of the code.
    Extra tables / columns / rows are fine. If a later command breaks something that was done, it turns red again."""
    checks, memo, good, broke = t['checks'], {}, set(), {}

    def step(c, i, st):
        if t.get('trace'):
            try: t['trace'](c, memo, st)
            except Exception: pass
        for k, (_, fn) in enumerate(checks):
            if _safe(fn, c, memo)[0] == '✔':
                good.add(k); broke.pop(k, None)
            elif k in good:
                good.discard(k); broke[k] = (i, st)

    c, problems = replay(code, on_step=step)
    steps = []
    for lab, fn in checks:
        sym, msg = _safe(fn, c, memo)
        steps.append([sym, lab if sym == '✔' or not msg else f"{lab} — {msg}"])
    ok = all(x[0] == '✔' for x in steps)
    warns = problems[:6] + (['… and %d more problem(s).' % (len(problems) - 6)] if len(problems) > 6 else [])
    for k, (i, st) in sorted(broke.items()):
        warns.append(f"'{checks[k][0]}' was done, but command {i} ({_short(st)}) broke it again.")
    if problems:
        warns += hints(code)
    return dict(ok=ok, steps=steps, warns=warns,
                msgs=["Correct ✔"] if ok else ["The demo is not finished yet, and that is fine. What you built so far is drawn on the right; "
                                               "the checklist below shows what is still missing."])


# ---------- comparing results ----------
def _norm(rows):
    return [[round(float(v), 2) if isinstance(v, (int, float)) else v for v in r] for r in rows]


def _same(a, b, ordered):
    if not a or not b:
        return False
    x, y = _norm(a[1]), _norm(b[1])
    if not ordered:
        x, y = sorted(x, key=repr), sorted(y, key=repr)
    return x == y


def _diff(ur, sr, ordered, name):
    if not ur:
        return [name + ": no result table was produced."]
    if len(ur[0]) != len(sr[0]):
        more = len(ur[0]) > len(sr[0])
        return [f"{name}: expected {len(sr[0])} columns, you returned {len(ur[0])} ({'too many' if more else 'too few'})."]
    U, S = _norm(ur[1]), _norm(sr[1])
    cu, cs = Counter(map(repr, U)), Counter(map(repr, S))
    ex, ms = list((cu - cs).elements()), list((cs - cu).elements())
    if not ex and not ms:
        return [name + ": right rows, wrong ORDER (check ORDER BY column/direction)."] if ordered and U != S else []
    if Counter(repr(sorted(map(repr, r))) for r in U) == Counter(repr(sorted(map(repr, r))) for r in S):
        return [name + ": values are right but the COLUMN ORDER differs."]
    if ex and not ms:
        return [f"{name}: {len(ex)} row(s) should not be there (filter too loose, or a join duplicates rows). Example: {ex[0]}"]
    if ms and not ex:
        return [f"{name}: {len(ms)} row(s) missing (condition too strict, or a join drops rows). Example missing: {ms[0]}"]
    return [f"{name}: {len(ex)} extra and {len(ms)} missing rows - wrong column, condition, calculation or alias? Extra: {ex[0]} | Missing: {ms[0]}"]


def friendly(e):
    m = str(e)
    if 'incomplete input' in m: return "the statement is unfinished (missing parenthesis, column list or ending)."
    if m.startswith('no such table'): return "table '%s' does not exist (not created yet, or misspelled)." % m.split(': ')[-1]
    if m.startswith('no such column'): return "column '%s' does not exist (misspelled, or not added to the table)." % m.split(': ')[-1]
    if 'already exists' in m: return "that name is already taken (%s)." % m
    if 'syntax error' in m: return "syntax error -> %s (check commas, parentheses and keywords)." % m
    if 'UNIQUE constraint' in m: return "UNIQUE rule violated: %s" % m
    if 'FOREIGN KEY' in m: return "FOREIGN KEY rule violated: that value does not exist in the parent table."
    if 'NOT NULL' in m: return "NOT NULL rule violated: %s" % m
    return m


def _label(q):
    return ("Table structure" if 'pragma_table_info' in q else "Foreign keys" if 'pragma_foreign_key' in q
            else "Database objects" if 'sqlite_master' in q else "Data / behaviour")


def hints(code):
    """Plain-language help for the most common beginner slips."""
    out, c = [], re.sub(r'--[^\n]*', '', code)
    m = re.search(r'(?i)\bCREATE\s+(?!TABLE\b|VIEW\b|INDEX\b|UNIQUE\b|TRIGGER\b|TEMP\b|TEMPORARY\b|DATABASE\b)(\w+)', c)
    if m: out.append(f"Tip: after CREATE you must say WHAT you create. You wrote 'CREATE {m.group(1)}': did you forget the word TABLE? (CREATE TABLE name (...))")
    if re.search(r',\s*\)', c): out.append("Tip: there is a comma right before a closing ). Remove the last comma of the list.")
    if re.search(r'\)\s*\(', c) and re.search(r'(?i)\bVALUES\b', c):
        out.append("Tip: in INSERT ... VALUES, rows must be separated by a comma: (1,'a'),(2,'b'). Check for a missing comma between ) and (.")
    if c.count('(') != c.count(')'): out.append(f"Tip: parentheses do not match ( = {c.count('(')}, ) = {c.count(')')}.")
    if c.strip() and not c.strip().endswith(';') and len(split_statements(c)) > 1: out.append("Tip: separate commands with ; and end each one with ;")
    return out


def _check(t, code):
    u, s = new_db(t['prep']), new_db(t['prep'])
    try:
        ur = run(u, code)
    except Exception as e:
        return dict(ok=False, msgs=["SQL error: " + friendly(e)] + hints(code))
    sr = run(s, t['sol'])
    out = dict(cols=ur[0], rows=ur[1][:50]) if ur else {}
    msgs = []
    if t['kind'] == 'select':
        if not ur: msgs.append("No SELECT result found.")
        elif not _same(ur, sr, t.get('ord')):
            msgs += _diff(ur, sr, t.get('ord'), "Query result") or ["Result differs from the expected one."]
    else:
        for q in t.get('cmp', []):
            try: a = run(u, q)
            except Exception as e: msgs.append("Expected object/column not found: %s" % e); continue
            b = run(s, q)                                   # run ONCE: a query that inserts rows must not be run twice
            if not _same(a, b, True):
                msgs += _diff(a, b, True, _label(q)) or ["Difference found: " + _label(q)]
        for q in t.get('err', []):
            try:
                run(u, q); msgs.append("The database should have REJECTED this, but accepted it (missing rule?) -> " + q[:70])
            except Exception:
                pass
    for rx, why in t.get('must', []):
        if not re.search(rx, code, re.I | re.S):
            msgs.append(why)
    out.update(ok=not msgs, msgs=msgs or ["Correct ✔"])
    return out


# ---------- "What does my code do?" analysis ----------
D = {"CREATE TABLE": "creates a new table", "ALTER TABLE": "changes an EXISTING table (does not create a new one)",
     "DROP TABLE": "deletes a table", "CREATE VIEW": "stores a query as a virtual table", "CREATE INDEX": "builds an index",
     "CREATE TRIGGER": "stores code that fires automatically on INSERT/UPDATE/DELETE", "INSERT INTO": "adds new rows",
     "UPDATE": "changes existing rows", "DELETE FROM": "deletes rows", "SELECT": "reads data",
     "BEGIN": "starts a transaction (everything after it can still be undone)", "COMMIT": "saves the whole transaction for good",
     "ROLLBACK": "undoes the whole transaction"}
FLAGS = [("NOT NULL", r'NOT\s+NULL'), ("UNIQUE", r'UNIQUE'), ("DEFAULT", r'DEFAULT'), ("CHECK", r'CHECK')]
CL = [("DISTINCT", r'\bDISTINCT\b', "removes duplicates"), ("TOP n", r'\bTOP\s+\d+|\bLIMIT\b', "first n rows"), ("FROM", r'\bFROM\b', "which table"),
      ("JOIN", r'\bJOIN\b', "combines tables"), ("ON", r'\bON\b', "join condition / target"), ("SET", r'\bSET\b', "which column gets which value"),
      ("VALUES", r'\bVALUES\b', "the values to insert"), ("WHERE", r'\bWHERE\b', "which rows (in UPDATE/DELETE, no WHERE = ALL rows!)"),
      ("GROUP BY", r'\bGROUP\s+BY\b', "groups"), ("HAVING", r'\bHAVING\b', "filters groups"), ("ORDER BY", r'\bORDER\s+BY\b', "sorting"),
      ("WITH", r'^\s*WITH\b', "common table expression (CTE)"), ("OVER", r'\bOVER\s*\(', "window function"), ("CASE", r'\bCASE\b', "if/else inside a query"),
      ("LIKE", r'\bLIKE\b', "pattern match"), ("ON CONFLICT", r'\bON\s+CONFLICT\b', "upsert rule"), ("IN", r'\bIN\s*\(', "list / subquery check"),
      ("BETWEEN", r'\bBETWEEN\b', "range"), ("IS NULL", r'\bIS\s+NULL\b', "empty-value check"), ("AS", r'\bAS\b', "alias"),
      ("COUNT", r'\bCOUNT\s*\(', "counts"), ("SUM", r'\bSUM\s*\(', "adds up"), ("AVG", r'\bAVG\s*\(', "average"),
      ("MIN", r'\bMIN\s*\(', "smallest"), ("MAX", r'\bMAX\s*\(', "largest")]


def _has(c, rx): return re.search(rx, c, re.I | re.S)


def _verb(st):
    if re.match(r'\s*WITH\b', st, re.I): return "SELECT"
    for k in D:
        if re.match(r'\s*' + k.replace(' ', r'\s+') + r'\b', st, re.I): return k


def _top_split(x):
    out, d, cur = [], 0, ''
    for ch in x:
        d += (ch == '(') - (ch == ')')
        if ch == ',' and d == 0: out.append(cur); cur = ''
        else: cur += ch
    return out + [cur]


def _colitem(p):
    if re.match(r'(?i)(CONSTRAINT|PRIMARY|FOREIGN|UNIQUE|CHECK)\b', p):
        lab, rx = ("FOREIGN KEY ... REFERENCES ...", r'FOREIGN\s+KEY.*REFERENCES') if _has(p, r'FOREIGN\s+KEY') else ("table-level key/rule", r'PRIMARY\s+KEY|UNIQUE|CHECK')
        return (lab, lambda c: ("✔", lab + " present") if _has(c, rx) else ("✖", lab + " missing"))
    w = p.split(); n = w[0].strip('[]'); ty = w[1] if len(w) > 1 else ''
    fl = [k for k, rx in FLAGS if _has(p, rx)]

    def f(c):
        if not _has(c, r'\b' + n + r'\b'): return ("✖", f"column {n} is not there yet")
        miss = [k for k, rx in FLAGS if k in fl and not _has(c, r'\b' + n + r'\b(?:[^,()]|\([^)]*\))*?' + rx)]
        return ("⚠", f"{n} is there but missing: {', '.join(miss)}") if miss else ("✔", f"column {n} looks good")
    return (f"Column: {n} {ty} {' '.join(fl)}".strip(), f)


def _plan(sol):
    sts = [x.strip() for x in re.sub(r'--[^\n]*', '', sol).split(';') if x.strip()]
    st, full = sts[0], re.sub(r'--[^\n]*', '', sol)
    sv = _verb(st)
    if sv is None:
        return [("Command", lambda c: ("ℹ️", "This command is not analysed, but it still runs."))]

    def v0(c):
        ss = stmts(c); u = _verb(ss[0]) if ss else None
        if u == sv: return ("✔", f"You start with {sv} ({D[sv]})")
        if u: return ("✖", f"You wrote {u} ({D[u]}). This task needs {sv} ({D[sv]}).")
        return ("✖", f"The command should start with {sv}.")
    it = [(f"Write {sv}", v0)]
    if sv in ('CREATE TABLE', 'ALTER TABLE'):
        n, rest = re.match(r'(?is)(?:CREATE|ALTER)\s+TABLE\s+\[?(?:dbo\]?\.\[?)?(\w+)\]?\s*(?:ADD\s+)?(.*)$', st).groups()
        it.append((f"Table name: {n}", lambda c: ("✔", n + " is spelled right") if _has(c, r'\b' + n + r'\b') else ("✖", n + " is not in your code")))
        if sv == 'CREATE TABLE':
            it.append(("Open ( the column list", lambda c: ("✔", "Parenthesis opened") if '(' in c else ("✖", "Missing column list: ( col1 type, col2 type ... )")))
            parts = _top_split(rest[rest.index('(') + 1:rest.rindex(')')])
        else:
            parts = _top_split(rest)
        it += [_colitem(p.strip()) for p in parts if p.strip()]
        if sv == 'CREATE TABLE':
            it.append((") close it and end with ;", lambda c: ("✔", "Parentheses balanced") if c.count('(') == c.count(')') else ("✖", f"Parentheses do not match: ( = {c.count('(')}, ) = {c.count(')')}")))
        return it
    for t in sorted(dict.fromkeys(re.findall(r'\b(?:tbl|vw|idx|trg)_\w+', full)), key=lambda x: full.find(x)):
        it.append((f"Object name: {t}", lambda c, t=t: ("✔", t + " used") if _has(c, r'\b' + t + r'\b') else ("✖", t + " not found in your code")))
    for lab, rx, d in sorted([x for x in CL if _has(full, x[1])], key=lambda x: _has(full, x[1]).start()):
        it.append((f"{lab}: {d}", lambda c, lab=lab, rx=rx, d=d: ("✔", f"{lab} present") if _has(c, rx) else ("✖", f"{lab} missing: {d}")))
    cols = [x for x in dict.fromkeys(re.findall(r'\b[A-Za-z]+_\w+\b', full)) if not re.match(r'(?:tbl|vw|idx|trg)_', x)]
    if cols:
        it.append(("Columns: " + ", ".join(cols), lambda c: (lambda m: ("✖", "Columns you have not used yet: " + ", ".join(m)) if m else ("✔", "All needed columns used"))([x for x in cols if not _has(c, r'\b' + x + r'\b')])))
    return it


def _clean(sql):
    return re.sub(r'--[^\n]*', '', re.sub(r'/\*.*?\*/', '', sql, flags=re.S))


_TGT = re.compile(r'(?is)^\s*(?:CREATE\s+(?:UNIQUE\s+)?(?:TEMP\s+|TEMPORARY\s+)?(?:TABLE|VIEW|INDEX|TRIGGER)|ALTER\s+TABLE|DROP\s+TABLE|INSERT\s+INTO|UPDATE|DELETE\s+FROM)'
                  r'\s+(?:IF\s+(?:NOT\s+)?EXISTS\s+)?\[?(?:dbo\]?\.\[?)?(\w+)')


def _target(st):
    m = _TGT.match(st)
    return (_verb(st), m.group(1).lower() if m else None)


def explain(t, code):
    """Command by command: every command of the reference solution is looked up in the player's code
    (same verb + same table / view name) and analysed on its own."""
    if not code.strip():
        return [["ℹ️", "You have not written any code yet. First say the task in your own words, then turn it into SQL."]]
    sol, usr = split_statements(_clean(t['sol'])), split_statements(_clean(code))
    ut, used, out = [_target(s) for s in usr], set(), []
    for i, ss in enumerate(sol, 1):
        tg = _target(ss)
        j = next((k for k, x in enumerate(ut) if k not in used and x == tg), None)
        if j is None:
            j = next((k for k, x in enumerate(ut) if k not in used and x[0] == tg[0]), None)
        if len(sol) > 1:
            nm = _TGT.match(ss)
            out.append(["▸", f"Command {i}: {tg[0] or 'statement'}" + (f" {nm.group(1)}" if nm else "")])
        if j is None:
            out.append(["✖", f"Your code has no {tg[0] or 'matching'} command for this part."])
            continue
        used.add(j)
        out += [list(f(usr[j])) for _, f in _plan(ss)]
    return out


def steps_of(t):
    if t.get('checks'): return [l for l, _ in t['checks']]
    return [l for ss in split_statements(_clean(t['sol'])) for l, _ in _plan(ss)]


def check(t, code):
    if t.get('boss'):
        return _boss_check(t, code)
    r = _check(t, code)
    try:
        r['steps'] = explain(t, code)
    except Exception:
        r['steps'] = []
    return r