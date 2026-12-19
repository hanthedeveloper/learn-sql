"""SQL Quest - a pixel-art game that teaches SQL.   pip install -r requirements.txt && python app.py"""
import json, os, re, sys
from flask import Flask, jsonify, request, send_from_directory
from engine import check, friendly, new_db, run, schema_of, steps_of, stmts
from levels import LEVELS, TASKS

BASE = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.join(BASE, "progress.json")          # your local save file (git-ignored)
app = Flask(__name__, static_folder=os.path.join(BASE, "static"), static_url_path="/static")
SANDBOX = {}                                         # level index -> in-memory db


def progress():
    try:
        return json.load(open(PROG, encoding="utf-8"))
    except Exception:
        return {}


def save(p):
    json.dump(p, open(PROG, "w", encoding="utf-8"), ensure_ascii=False)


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
    """Draw everything that is correct and skip only what is wrong (errors are reported below the editor anyway)."""
    try:
        c.execute(st)
        return
    except Exception:
        pass
    m = re.match(r'(?is)(INSERT\s+INTO\s+.+?\bVALUES)\s*(.*?);?\s*$', st)
    if m:                                             # insert the good rows one by one
        for tup in _tuples(m.group(2)):
            try:
                c.execute(m.group(1) + ' ' + tup)
            except Exception:
                pass
        return
    fixed = re.sub(r',\s*\)', ')', st)               # e.g. a trailing comma in CREATE TABLE
    if fixed != st:
        try:
            c.execute(fixed)
        except Exception:
            pass


def play_db(lv, cur=None, p=None):
    """The database drawn on the right. Replays the LATEST code saved for each task of the level, in order,
    so unfinished attempts show up too (Ctrl+Enter = 'what have I built so far?').
    A FINAL DEMO has its own empty database and only replays its own code."""
    p = p if p is not None else progress()
    c = new_db()
    tasks = LEVELS[lv]["tasks"]
    tasks = [TASKS[cur]] if cur in TASKS and TASKS[cur].get("boss") else [t for t in tasks if not t.get("boss")]
    for t in tasks:
        code = p.get(t["id"], {}).get("code")
        for sql in ([t["setup"]] if "setup" in t and (code or t["id"] == cur) else []) + ([code] if code else []):
            try:
                parts = stmts(sql)
            except Exception:
                continue
            for st in parts:                          # one by one: a broken command is skipped, the good ones are still drawn
                lenient_exec(c, st)
    return c


def solved_db(lv):
    """Finished copy of a level's main database (used by the sandbox)."""
    c = new_db()
    for t in LEVELS[lv]["tasks"]:
        if t["kind"] == "change" and "setup" not in t and not t.get("boss"):
            run(c, t["sol"])
    return c


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/levels")
def api_levels():
    keys = ("id", "title", "story", "h", "kind", "boss")
    return jsonify([dict(name=l["name"], tag=l["tag"], story=l["story"], note=l["note"],
                         tasks=[{k: t.get(k) for k in keys} for t in l["tasks"]]) for l in LEVELS])


@app.get("/api/progress")
def api_progress():
    return jsonify(progress())


@app.post("/api/check")
def api_check():
    d = request.json
    r, p = check(TASKS[d["id"]], d["code"]), progress()
    p[d["id"]] = dict(code=d["code"], done=bool(r["ok"] or p.get(d["id"], {}).get("done")))
    save(p)
    return jsonify(r)


@app.get("/api/solution/<id>")
def api_solution(id):
    return jsonify(sol=TASKS[id]["sol"])


@app.get("/api/schema/<int:lv>")
def api_schema(lv):
    return jsonify(schema_of(play_db(lv, request.args.get("cur"))))


@app.post("/api/free")
def api_free():
    d, lv = request.json, int(request.json.get("level", 0))
    if lv not in SANDBOX or d.get("reset"):
        SANDBOX[lv] = solved_db(lv)                       # sandbox = the finished level, with its data
    if d.get("reset"):
        return jsonify(ok=True, msgs=["Sandbox reset."], cols=[], rows=[])
    try:
        r = run(SANDBOX[lv], d.get("code", ""))
    except Exception as e:
        return jsonify(ok=False, msgs=["SQL error: " + friendly(e)])
    return jsonify(ok=True, msgs=["Ran fine" if r else "Done (no result table)"], cols=r[0] if r else [], rows=r[1][:200] if r else [])


@app.post("/api/reset")
def api_reset():
    save({})
    return jsonify(ok=True)


def self_test():
    bad = []
    for i, t in TASKS.items():
        if not check(t, t["sol"])["ok"]:
            bad.append(i)
        if check(t, "SELECT 1;")["ok"] or not steps_of(t):
            bad.append(i + "(accepts wrong answer)")
    for lv in range(len(LEVELS)):
        main = {t["id"]: dict(done=True, code=t["sol"]) for t in LEVELS[lv]["tasks"]}
        s = schema_of(play_db(lv, p=main))
        print(f"level {lv+1}:", {x['name']: (len(x['cols']), x['rows']) for x in s['tables']})
        boss = LEVELS[lv]["tasks"][-1]["id"]
        sb = schema_of(play_db(lv, boss, main))
        print(f"  demo {boss}:", {x['name']: x['rows'] for x in sb['tables']})
    # live preview: an unfinished attempt must already be drawn, a random INSERT must show up
    part = {"1.1": dict(code="CREATE TABLE tbl_Departments (Dept_ID INTEGER PRIMARY KEY);", done=False),
            "1.9": dict(code="INSERT INTO tbl_Departments (Dept_ID) VALUES (7);", done=False)}
    s = schema_of(play_db(0, "1.1", part))["tables"][0]
    if (s["name"], s["rows"], len(s["cols"])) != ("tbl_Departments", 1, 1):
        bad.append("live preview")
    print("Broken tasks:", bad or "none")
    return not bad


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(0 if self_test() else 1)
    print("SQL Quest running -> http://127.0.0.1:5000")
    app.run(debug=False, port=5000)