"""SQL Quest - a pixel-art game that teaches SQL.   pip install -r requirements.txt && python app.py"""
import json, os, sys
from flask import Flask, jsonify, request, send_from_directory
from engine import check, friendly, new_db, run, schema_of, steps_of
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


def level_db(lv, only_done=True, p=None):
    """Rebuild the player's database of one level by replaying the code of tasks they solved."""
    p, c = p if p is not None else progress(), new_db()
    for t in LEVELS[lv]["tasks"]:
        if t["kind"] == "change" and "setup" not in t and (not only_done or p.get(t["id"], {}).get("done")):
            try:
                run(c, p.get(t["id"], {}).get("code") or t["sol"])
            except Exception:
                pass
    return c


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/levels")
def api_levels():
    keys = ("id", "title", "story", "h", "kind")
    return jsonify([dict(name=l["name"], tag=l["tag"], story=l["story"], note=l["note"],
                         tasks=[{k: t[k] for k in keys} for t in l["tasks"]]) for l in LEVELS])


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
    return jsonify(schema_of(level_db(lv)))


@app.post("/api/free")
def api_free():
    d, lv = request.json, int(request.json.get("level", 0))
    if lv not in SANDBOX or d.get("reset"):
        SANDBOX[lv] = level_db(lv, only_done=False)      # sandbox = the finished level, with its data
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
        full = {t["id"]: dict(done=True, code=t["sol"]) for t in LEVELS[lv]["tasks"]}
        s = schema_of(level_db(lv, p=full))
        print(f"level {lv+1}:", {x['name']: (len(x['cols']), x['rows']) for x in s['tables']})
    print("Broken tasks:", bad or "none")
    return not bad


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(0 if self_test() else 1)
    print("SQL Quest running -> http://127.0.0.1:5000")
    app.run(debug=False, port=5000)
