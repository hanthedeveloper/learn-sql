"""State-based checklist helpers for the FINAL DEMOS.

A checker is a function  f(db, memo) -> (symbol, message)   symbol: '✔' done, '⚠' partly, '✖' not done.
It looks at the database that the player's code BUILT (not at the text of the code), so extra tables,
columns and rows never hurt, and a later DROP / DELETE turns an item red again.
`memo` is a small dict filled by the level's `trace` function after EVERY command. It remembers things that
can no longer be seen at the end (e.g. 'Bean existed before he was deleted')."""
import re, sqlite3, unicodedata


def fold(x):
    """'Barış' == 'baris' == 'BARIS' (case and Turkish letters do not matter)."""
    s = unicodedata.normalize('NFKD', str(x))
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    return s.replace('ı', 'i').replace('İ', 'i').lower().strip()


def tab(c, name):
    r = c.execute("SELECT name FROM sqlite_master WHERE type='table' AND lower(name)=lower(?)", (name,)).fetchone()
    return r[0] if r else None


def info(c, name):
    t = tab(c, name)
    if not t:
        return None
    return {r[1].lower(): dict(name=r[1], nn=bool(r[3]), dflt=r[4], pk=r[5] > 0) for r in c.execute(f'PRAGMA table_info("{t}")')}


def rows(c, name):
    t = tab(c, name)
    if not t:
        return None
    cur = c.execute(f'SELECT * FROM "{t}"')
    ks = [d[0].lower() for d in cur.description]
    return [dict(zip(ks, r)) for r in cur.fetchall()]


def fk_to(c, name, col, parent):
    t = tab(c, name)
    return bool(t and tab(c, parent) and any(r[3].lower() == col.lower() and r[2].lower() == parent.lower()
                                             for r in c.execute(f'PRAGMA foreign_key_list("{t}")')))


def has(rs, **want):
    """Is there a row with these values? A tuple means 'any of these'. Text ignores case / Turkish letters."""
    def eq(a, b):
        if isinstance(b, (tuple, list, set)):
            return any(eq(a, x) for x in b)
        return fold(a) == fold(b) if isinstance(b, str) else a == b
    return any(all(eq(r.get(k), v) for k, v in want.items()) for r in rs or [])


def rejects(c, sqls, needle):
    """Try the commands inside a savepoint (nothing stays). True if the LAST one is refused with `needle`."""
    try:
        c.execute('SAVEPOINT chk')
    except Exception:
        return False
    try:
        for s in sqls[:-1]:
            c.execute(s)
        try:
            c.execute(sqls[-1])
            return False
        except sqlite3.IntegrityError as e:
            return needle in str(e)
    except Exception:
        return False
    finally:
        try:
            c.execute('ROLLBACK TO chk')
            c.execute('RELEASE chk')
        except Exception:
            pass


def table_ok(name, cols, pk=None, nn=(), fks=()):
    def f(c, m):
        i = info(c, name)
        if i is None:
            return ('✖', f'{name} does not exist')
        miss = [x for x in cols if x.lower() not in i]
        if miss:
            return ('⚠', f'{name} exists but is missing column(s): {", ".join(miss)}')
        bad = []
        if pk and not i[pk.lower()]['pk']:
            bad.append(f'{pk} must be the PRIMARY KEY')
        bad += [f'{x} must be NOT NULL' for x in nn if not i[x.lower()]['nn']]
        for col, parent in fks:
            if not fk_to(c, name, col, parent):
                bad.append(f'{col} needs a FOREIGN KEY to {parent}' + ('' if tab(c, parent) else ' (and it does not exist)'))
        return ('⚠', f'{name}: ' + '; '.join(bad)) if bad else ('✔', '')
    return f


def all_of(*fs):
    def f(c, m):
        bad = [r for r in (fn(c, m) for fn in fs) if r[0] != '✔']
        if not bad:
            return ('✔', '')
        return ('✖' if all(r[0] == '✖' for r in bad) else '⚠', '; '.join(r[1] for r in bad))
    return f


def _missing(miss, total):
    return ('⚠' if len(miss) < total else '✖', 'missing: ' + ', '.join(miss))


# ====================== LEVEL 1: Pet Shop ======================
def trace1(c, m, st):
    if tab(c, 'tbl_Pets') is None:                      # table gone -> forget its history
        m.pop('bean', None); m.pop('pixel5', None)
    for r in rows(c, 'tbl_Pets') or []:
        if r.get('pet_id') == 3 and fold(r.get('pet_name')) == 'bean': m['bean'] = True
        if r.get('pet_id') == 2 and fold(r.get('pet_name')) == 'pixel' and r.get('age') == 5: m['pixel5'] = True


def owners1(c, m):
    rs = rows(c, 'tbl_Owners')
    if rs is None: return ('✖', 'tbl_Owners does not exist')
    miss = [f'owner {n}' for i, n in ((1, 'Ayla'), (2, 'Baris')) if not has(rs, owner_id=i, owner_name=n)]
    return ('✔', '') if not miss else _missing(miss, 2)


def pets1(c, m):
    rs = rows(c, 'tbl_Pets')
    if rs is None: return ('✖', 'tbl_Pets does not exist')
    miss = [n for n, w in (('Mochi (1, age 3, owner 1)', dict(pet_id=1, pet_name='Mochi', age=3, owner_id=1)),
                           ('Pixel (2, age 5, owner 1)', dict(pet_id=2, pet_name='Pixel', age=(5, 6), owner_id=1)))
            if not has(rs, **w)]
    if not has(rs, pet_id=3, pet_name='Bean', age=2, owner_id=2) and not (m.get('bean') and not has(rs, pet_id=3)):
        miss.append('Bean (3, age 2, owner 2)')
    return ('✔', '') if not miss else _missing(miss, 3)


def update1(c, m):
    rs = rows(c, 'tbl_Pets')
    if rs is None: return ('✖', 'tbl_Pets does not exist')
    px = [r for r in rs if r.get('pet_id') == 2 and fold(r.get('pet_name')) == 'pixel']
    if not px: return ('✖', 'Pixel (Pet_ID 2) is not in tbl_Pets')
    if px[0].get('age') == 6 and m.get('pixel5'): return ('✔', '')
    if px[0].get('age') == 5: return ('✖', "Pixel is still 5 (UPDATE ... SET Age = Age + 1 WHERE Pet_ID = 2)")
    return ('✖', 'insert Pixel with age 5 first, then UPDATE it to 6')


def delete1(c, m):
    rs = rows(c, 'tbl_Pets')
    if rs is None: return ('✖', 'tbl_Pets does not exist')
    if has(rs, pet_id=3): return ('✖', 'Bean (Pet_ID 3) is still there')
    if not m.get('bean'): return ('✖', 'Bean was never inserted, so there is nothing to delete yet')
    return ('✔', '')


CHECKS1 = [
    ("CREATE TABLE tbl_Owners", table_ok('tbl_Owners', ['Owner_ID', 'Owner_Name'], pk='Owner_ID', nn=['Owner_Name'])),
    ("CREATE TABLE tbl_Pets (with a FOREIGN KEY)",
     table_ok('tbl_Pets', ['Pet_ID', 'Pet_Name', 'Age', 'Owner_ID'], pk='Pet_ID', nn=['Pet_Name', 'Owner_ID'], fks=[('Owner_ID', 'tbl_Owners')])),
    ("INSERT the owners", owners1),
    ("INSERT the pets", pets1),
    ("UPDATE Pixel's age", update1),
    ("DELETE Bean", delete1),
]


# ====================== LEVEL 2: Rooftop Library ======================
def trace2(c, m, st):
    if tab(c, 'tbl_Loans') is None: m.pop('loan1', None)
    if tab(c, 'tbl_Books') is None: m.pop('emma1', None)
    if tab(c, 'tbl_Members') is None: m.pop('m2', None)
    for r in rows(c, 'tbl_Loans') or []:
        if r.get('loan_id') == 1 and r.get('returned') == 0: m['loan1'] = True
    for r in rows(c, 'tbl_Books') or []:
        if r.get('book_id') == 2 and fold(r.get('title')) == 'emma' and r.get('copies') == 1: m['emma1'] = True
    for r in rows(c, 'tbl_Members') or []:
        if r.get('member_id') == 2: m['m2'] = True


def _need(c, *names):
    for n in names:
        if tab(c, n) is None:
            return ('✖', f'{n} does not exist')


def check_copies(c, m):
    e = _need(c, 'tbl_Books')
    if e: return e
    if 'copies' not in info(c, 'tbl_Books') or 'title' not in info(c, 'tbl_Books'): return ('✖', 'tbl_Books needs Title and Copies first')
    return ('✔', '') if rejects(c, ["INSERT INTO tbl_Books (Title, Copies) VALUES ('x', -1)"], 'CHECK') \
        else ('✖', 'the database still accepts negative Copies (CHECK Copies >= 0)')


def unique_email(c, m):
    e = _need(c, 'tbl_Members')
    if e: return e
    if 'email' not in info(c, 'tbl_Members'): return ('✖', 'tbl_Members needs an Email column first')
    q = "INSERT INTO tbl_Members (Email) VALUES ('uniq@check.test')"
    return ('✔', '') if rejects(c, [q, q], 'UNIQUE') else ('✖', 'the same e-mail can still be inserted twice (UNIQUE)')


def default_returned(c, m):
    e = _need(c, 'tbl_Loans')
    if e: return e
    i = info(c, 'tbl_Loans')
    if 'returned' not in i: return ('✖', 'tbl_Loans needs a Returned column first')
    return ('✔', '') if str(i['returned']['dflt']).strip("() '") == '0' else ('✖', 'Returned has no DEFAULT 0')


def insert2(c, m):
    e = _need(c, 'tbl_Books', 'tbl_Members', 'tbl_Loans')
    if e: return e
    b, mm, l = rows(c, 'tbl_Books'), rows(c, 'tbl_Members'), rows(c, 'tbl_Loans')
    miss = []
    if not has(b, book_id=1, title='Dune', copies=3): miss.append('book Dune')
    if not has(b, book_id=2, title='Emma', copies=(0, 1)): miss.append('book Emma')
    if not has(mm, member_id=1, email='a@lib.test'): miss.append('member 1')
    if not (has(mm, member_id=2, email='b@lib.test') or (m.get('m2') and not has(mm, member_id=2))): miss.append('member 2')
    if not has(l, loan_id=1, book_id=1, member_id=1): miss.append('loan 1')
    if not has(l, loan_id=2, book_id=2, member_id=1): miss.append('loan 2')
    return ('✔', '') if not miss else _missing(miss, 6)


def update2(c, m):
    e = _need(c, 'tbl_Books', 'tbl_Loans')
    if e: return e
    miss = []
    if not (has(rows(c, 'tbl_Loans'), loan_id=1, returned=1) and m.get('loan1')): miss.append('loan 1 Returned = 1 (insert it with DEFAULT 0 first)')
    if not (has(rows(c, 'tbl_Books'), book_id=2, copies=0) and m.get('emma1')): miss.append('Emma Copies - 1')
    return ('✔', '') if not miss else _missing(miss, 2)


def delete2(c, m):
    e = _need(c, 'tbl_Members')
    if e: return e
    if has(rows(c, 'tbl_Members'), member_id=2): return ('✖', 'member 2 is still there')
    return ('✔', '') if m.get('m2') else ('✖', 'member 2 was never inserted, so there is nothing to delete yet')


CHECKS2 = [
    ("3 tables: tbl_Books, tbl_Members, tbl_Loans (with FOREIGN KEYs)", all_of(
        table_ok('tbl_Books', ['Book_ID', 'Title', 'Copies'], pk='Book_ID', nn=['Title', 'Copies']),
        table_ok('tbl_Members', ['Member_ID', 'Email'], pk='Member_ID', nn=['Email']),
        table_ok('tbl_Loans', ['Loan_ID', 'Book_ID', 'Member_ID', 'Returned'], pk='Loan_ID', nn=['Book_ID', 'Member_ID', 'Returned'],
                 fks=[('Book_ID', 'tbl_Books'), ('Member_ID', 'tbl_Members')]))),
    ("CHECK rule on Copies", check_copies),
    ("UNIQUE e-mail", unique_email),
    ("DEFAULT 0 for Returned", default_returned),
    ("INSERT books, members and loans", insert2),
    ("UPDATE (loan returned, copies - 1)", update2),
    ("DELETE member 2", delete2),
]


# ====================== LEVEL 3: Arcade Leaderboard ======================
def trace3(c, m, st):
    if tab(c, 'tbl_Players') is None: m.pop('upsert', None)
    elif re.search(r'ON\s+CONFLICT', st, re.I): m['upsert'] = True


def players_rules(c, m):
    i = info(c, 'tbl_Players')
    if not i or 'nick' not in i or 'best' not in i: return ('✔', '')       # table_ok already reports this
    bad = []
    if str(i['best']['dflt']).strip("() '") != '0': bad.append('Best needs DEFAULT 0')
    if not rejects(c, ["INSERT INTO tbl_Players (Nick) VALUES ('u@x')", "INSERT INTO tbl_Players (Nick) VALUES ('u@x')"], 'UNIQUE'):
        bad.append('Nick must be UNIQUE')
    return ('⚠', 'tbl_Players: ' + '; '.join(bad)) if bad else ('✔', '')


def trigger3(c, m):
    found = c.execute("SELECT sql FROM sqlite_master WHERE type='trigger' AND lower(tbl_name)='tbl_players'").fetchall()
    if not found: return ('✖', 'no trigger on tbl_Players yet')
    for (sql,) in found:
        if all(re.search(rx, sql or '', re.I) for rx in (r'AFTER\s+UPDATE', r'\bOLD\.', r'\bNEW\.', r'tbl_Score_Log')):
            return ('✔', '')
    return ('⚠', 'a trigger exists, but it should be AFTER UPDATE and write OLD / NEW values into tbl_Score_Log')


def index3(c, m):
    r = c.execute("SELECT name FROM sqlite_master WHERE type='index' AND lower(name)='idx_players_best' AND lower(tbl_name)='tbl_players'").fetchone()
    if not r: return ('✖', 'idx_Players_Best does not exist on tbl_Players')
    cols = [x[2].lower() for x in c.execute(f'PRAGMA index_info("{r[0]}")')]
    return ('✔', '') if 'best' in cols else ('⚠', 'the index should be on the Best column')


def upsert3(c, m):
    p, lg = rows(c, 'tbl_Players'), rows(c, 'tbl_Score_Log')
    if p is None: return ('✖', 'tbl_Players does not exist')
    miss = [x for x, ok in (('zed = 70', has(p, nick='zed', best=70)), ('amy = 80', has(p, nick='amy', best=80))) if not ok]
    if miss: return _missing(miss, 2)
    if not m.get('upsert'): return ('⚠', 'use INSERT ... ON CONFLICT(Nick) DO UPDATE SET Best = excluded.Best')
    zed = [r for r in p if fold(r.get('nick')) == 'zed'][0]
    if not has(lg, player_id=zed.get('player_id'), old_best=50, new_best=70):
        return ('⚠', 'the log has no zed 50 -> 70 row: create the TRIGGER before the upserts, and upsert zed 50 first, zed 70 last')
    return ('✔', '')


def view3(c, m):
    r = c.execute("SELECT sql FROM sqlite_master WHERE type='view' AND lower(name)='vw_leaderboard'").fetchone()
    if not r: return ('✖', 'vw_Leaderboard does not exist')
    if not re.search(r'RANK\s*\(\s*\)\s*OVER', r[0] or '', re.I): return ('⚠', 'the view should use RANK() OVER (ORDER BY Best DESC)')
    try:
        data = c.execute('SELECT Nick, Best, Pos FROM vw_Leaderboard').fetchall()
    except Exception:
        return ('⚠', 'the view cannot be read: it needs the columns Nick, Best and Pos (and the table behind it)')
    bests = [d[1] for d in data]
    if any(pos != 1 + sum(1 for b in bests if b > best) for _, best, pos in data):
        return ('⚠', 'Pos should be the rank by Best, highest first')
    return ('✔', '')


CHECKS3 = [
    ("CREATE both tables", all_of(
        table_ok('tbl_Players', ['Player_ID', 'Nick', 'Best'], pk='Player_ID', nn=['Nick', 'Best']), players_rules,
        table_ok('tbl_Score_Log', ['Log_ID', 'Player_ID', 'Old_Best', 'New_Best'], pk='Log_ID', nn=['Player_ID']))),
    ("CREATE TRIGGER (OLD / NEW)", trigger3),
    ("CREATE INDEX idx_Players_Best", index3),
    ("UPSERT (ON CONFLICT) x3", upsert3),
    ("CREATE VIEW with RANK() OVER", view3),
]