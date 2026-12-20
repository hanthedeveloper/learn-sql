# SQL Quest dev log

## v1 (project restructure + 3 levels)
- Split the single `app.py` into `engine.py`, `levels/`, `static/`. All text is English.
- UI: sidebar narrowed; right panel draws the player's database live (table names on top, columns appear with ALTER, FK arrows, fixed layout, no dragging).
- Tasks are cumulative inside a level (each starts from the DB the player built so far). Diagram = replay of the player's solved tasks.
- Confetti only when ALL tasks are done (`CONFETTI_SCOPE` in `static/game.js`; `'level'` = after each level).
- Added: trigger-aware statement splitter, UNIQUE/CHECK/DEFAULT rule checks, sandbox per level, reset save.

## v2
- Diagram shows table rows (max 8 per table); single full-width column, smaller margins.
- Live preview: the diagram replays the latest saved code of EVERY task of the level (solved or not), so Ctrl+Enter always updates it. Random INSERTs in any editor show up.
- FINAL DEMO per level (ids 1.B, 2.B, 3.B): own empty database, own `todo` checklist. 37 tasks in total.

## Level contents (database after the level)
**Level 1 - Atlas Payroll (11 tasks)**: tbl_Departments(Dept_ID PK, Dept_Name, Dept_Phone); tbl_Employees(Empl_ID PK, FName, LName, Wage, Dept_ID FK, Is_Empl_Active, + City, Email via ALTER). 3 departments, 3 employees (4 hired, 1 deleted). View vw_EmployeeList.

**Level 2 - Atlas High (13 tasks)**: tbl_Students (5 rows), tbl_Courses (3, CHECK Credits 1-10), tbl_Grades (5 rows, FKs to both, Exam_Type default 'Final', CHECK Score 0-100). Covers UPDATE with cap, DELETE, LIKE/BETWEEN, GROUP BY + HAVING, LEFT JOIN ... IS NULL, CASE.

**Level 3 - Neon Noodles (10 tasks)**: tbl_Customers (UNIQUE Email), tbl_Orders (FK, CHECK Total>0, default Status/Created_At), tbl_Order_Log. Upsert, CTE, ROW_NUMBER window, vw_CustomerSpend, idx_Orders_Customer, trigger trg_Order_Status.

## Ideas / TODO
- Level 4 (transactions, JSON, recursive CTEs)
- Show views/indexes/triggers in the diagram
- Optional Turkish translation of the UI

## v3 (FINAL DEMO rewrite)
- FINAL DEMO checklist is now STATE-BASED (`levels/checks.py`): it looks at the database the player's code built, not at the text of the code.
  Extra tables / columns / rows are allowed; Turkish letters and case are ignored in data (Barış = Baris).
- A later command that breaks something (e.g. DROP TABLE) turns the item red again and a warning names the command that broke it.
- DROP TABLE in the demo really happens even if another table points to it (with a warning). Broken commands are skipped and listed under the editor (`warns`).
- `lenient_exec` / `replay` moved from app.py to engine.py. `todo`/`cmp`/`err` of the bosses replaced by `checks` + `trace`.


## v4 (4 levels)
- Level 2 rebuilt: BUILD / FILL / EDIT are one task each (several tables at once), then 14 query tasks (NULL, DISTINCT/IN, TOP, aggregates, 3-table JOIN, subqueries, UNION, text functions).
- Level 3 (advanced) now: BUILD + SEED in one task each, plus running total / LAG, conditional counting, EXISTS.
- NEW level 4 "Pixel Market" (real-life SQL) with FINAL DEMO "Corner Cafe" (`checks.py`: trace4 / CHECKS4).
- Progress: `_v` marker in progress.json. Old saves keep level 1 only; level 1 task ids never change.
- Engine: multi-command tasks are explained command by command; a broken CREATE TABLE is still drawn with its valid parts; BEGIN / COMMIT supported (`must=[(regex, message)]` on a task);
  /api/check saves the code first and never crashes the game.
- Front-end: one colour per FK arrow, hero accessories, SQL MASTER screen.
