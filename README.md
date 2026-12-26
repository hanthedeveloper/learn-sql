# 🕹️ SQL QUEST

A pixel-art game that teaches you SQL by making you **build a real database, one task at a time**.
You type SQL, the game runs it, tells you *why* it is wrong (or right), and draws your database live on the right side of the screen.

## Features
- **4 levels, 4 different stories** (56 tasks)
- **Live database diagram**: tables appear when you `CREATE` them, columns appear when you `ALTER` them, foreign keys are drawn as arrows. The layout is fixed (not draggable).
- **Rows are drawn too**: INSERT adds rows to the diagram, UPDATE changes them, DELETE removes them
- **Live preview**: press `Ctrl+Enter` any time, even on an unfinished task, and the right panel shows what your code built so far (you can also INSERT random rows to experiment)
- **A FINAL DEMO at the end of every level** with its own empty database; its checklist looks at the database you built (extra tables / columns / rows are fine, a DROP turns items red again)
- **Your hero grows**: glasses after level 1, a book after level 2, a cape after level 3 and a wizard hat after level 4, then the **SQL MASTER** screen
- **Every foreign key arrow has its own colour**
- **"What does my code do?"** breakdown after every run, plus hints and solutions
- **Sandbox** with a finished copy of each level's database
- Progress is saved locally; confetti when you finish **every** task 🎉
- Runs on SQLite in memory: nothing to install except Python. T-SQL habits (`IDENTITY`, `nvarchar`, `TOP`, `+`) are translated for you.

## Levels
**Ranks S, SS, SSS** follow levels 1-4 (keys with `CONSTRAINT`, foreign keys with `ALTER TABLE`; needs SQLite 3.39+).

| # | Story | What you learn |
|---|-------|----------------|
| 1 | **Atlas Payroll** - a mini payroll system | The classic commands: CREATE, ALTER, DROP, INSERT, UPDATE, DELETE, SELECT, JOIN, GROUP BY, VIEW |
| 2 | **Atlas High** - students, courses and grades | Everything behind "I know SQL": constraints, filters, NULL, aggregates, all JOINs, subqueries, UNION, CASE, text functions |
| 3 | **Neon Noodles** - a ramen delivery startup | ADVANCED: upsert, CTE, window functions, conditional counting, EXISTS, views, indexes, triggers |
| 4 | **Pixel Market** - your first real job | Real-life SQL: 4-table shop schema, soft delete, monthly reports, top-N per group, data cleaning, transactions, pagination, recursive CTE, JSON |

Each level ends with a mini-game (**FINAL DEMO**: Pet Shop, Rooftop Library, Arcade Leaderboard, Corner Cafe) on a fresh, empty database. Every level starts from an empty database, so you always build the tables yourself first.

## Quick start
```bash
git clone <your-repo-url>
cd sql-quest
pip install -r requirements.txt
python app.py
```
Open <http://127.0.0.1:5000>. Python 3.9+ is required.

Check that every task is solvable: `python app.py --test`

## How to play
1. Pick a level (L1 / L2 / L3) in the left panel, read the task, write SQL, press **RUN** (or `Ctrl+Enter`).
2. Not solved? Read the red messages and the code breakdown. Still stuck? 💡 HINT, then 👀 SOLUTION.
3. Solved tasks reveal their name and update your database on the right.
4. Finish all 37 tasks for the confetti.

Your save file is `progress.json` (ignored by git). Use **RESET SAVE** in the sidebar to start over.

## Project layout
```
app.py            Flask server + API
engine.py         runs SQL (SQLite), checks answers, explains code
levels/           one file per level (base.py has the task helper)
static/           index.html, style.css, game.js (the whole UI)
DEVLOG.md         what each level contains and what we built when
```

## Add your own level
1. Copy `levels/level3.py` to `levels/level4.py` and edit the story and tasks.
2. Register it in `levels/__init__.py` (`LEVELS = [L1, L2, L3, L4]`).
3. Run `python app.py --test`. Tasks are cumulative: each one starts from the database the player built earlier in the same level.

Task kinds: `select` (the result table must match) and `change` (the database must end up like the solution's, compared with `cmp` queries; `err` lists statements the database must reject).

## License
MIT
