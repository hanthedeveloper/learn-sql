"""Levels S, SS, SSS and their FINAL DEMOS. Rules of these levels: PRIMARY KEY is written with CONSTRAINT,
FOREIGN KEYS are added afterwards with ALTER TABLE."""
import re
from .base import T, PI, FK
from .checks import table_ok, all_of, rows, has


def PK(table, col):
    return (r'CONSTRAINT\s+\w+\s+PRIMARY\s+KEY\s+CLUSTERED\s*\(\s*\[?%s\]?\s+ASC\s*\)' % col,
            f"{table}: write the key as  CONSTRAINT PK_name PRIMARY KEY CLUSTERED ({col} ASC)")


NO_INLINE = (r'\A(?![\s\S]*CREATE\s+TABLE[^;]*\bREFERENCES\b)', "No REFERENCES inside CREATE TABLE here: add the foreign key later with ALTER TABLE.")
ALTER_FK = (r'ALTER\s+TABLE\s+\w+\s+ADD\s+CONSTRAINT\s+\w+\s+FOREIGN\s+KEY', "Use ALTER TABLE t ADD CONSTRAINT FK_name FOREIGN KEY (col) REFERENCES parent (col);")


def Q(id, title, story, sol, **k):
    return T(id, title, story, sol, **k)


def C(id, title, story, sol, cmp, **k):
    return T(id, title, story, sol, 'change', cmp=cmp, **k)


def all_rows(*tables):
    return [f"SELECT * FROM {t} ORDER BY 1" for t in tables]


S = dict(
    name="S", tag="Build, fill, change, ask", short="S",
    story="Rank S. A game guild hires you to run its database: teams and heroes. You build every table, key and row yourself, then answer questions.",
    note="ID INT IDENTITY(1,1) NOT NULL,  Note NVARCHAR(50) NULL\nCONSTRAINT PK_x PRIMARY KEY CLUSTERED (ID ASC)\n"
         "ALTER TABLE c ADD CONSTRAINT FK_x FOREIGN KEY (col) REFERENCES p (col);\nDISTINCT, *, TOP n [PERCENT], WHERE, GROUP BY, HAVING, ORDER BY ASC|DESC, AS\n"
         "AND, OR, =, >, + (join text), (subquery)\nUNION (no duplicates), UNION ALL (keeps them), EXCEPT (A-B), INTERSECT (both)\n"
         "INNER / LEFT / RIGHT / FULL JOIN ... ON ...,  CROSS JOIN",
    tasks=[
        C("5.1", "BUILD: two tables with CONSTRAINT keys",
          "Create tbl_Teams: Team_ID (INT IDENTITY(1,1) NOT NULL), Team_Name (NVARCHAR(40) NOT NULL).\n"
          "Create tbl_Heroes: Hero_ID (INT IDENTITY(1,1) NOT NULL), Hero_Name (NVARCHAR(40) NOT NULL), Power (INT NOT NULL), City (NVARCHAR(40) NULL), Team_ID (INT NULL).\n"
          "Each primary key: CONSTRAINT ... PRIMARY KEY CLUSTERED (... ASC). No foreign key yet!",
          "CREATE TABLE tbl_Teams (Team_ID INT IDENTITY(1,1) NOT NULL, Team_Name NVARCHAR(40) NOT NULL, CONSTRAINT PK_Teams PRIMARY KEY CLUSTERED (Team_ID ASC));\n"
          "CREATE TABLE tbl_Heroes (Hero_ID INT IDENTITY(1,1) NOT NULL, Hero_Name NVARCHAR(40) NOT NULL, Power INT NOT NULL, City NVARCHAR(40) NULL, Team_ID INT NULL, "
          "CONSTRAINT PK_Heroes PRIMARY KEY CLUSTERED (Hero_ID ASC));",
          [PI % 'tbl_Teams', PI % 'tbl_Heroes', FK % 'tbl_Heroes'], must=[PK('tbl_Teams', 'Team_ID'), PK('tbl_Heroes', 'Hero_ID'), NO_INLINE]),
        C("5.2", "LINK: foreign key with ALTER TABLE", "Connect tbl_Heroes.Team_ID to tbl_Teams.Team_ID with ALTER TABLE. Name it FK_Heroes_Team.",
          "ALTER TABLE tbl_Heroes ADD CONSTRAINT FK_Heroes_Team FOREIGN KEY (Team_ID) REFERENCES tbl_Teams (Team_ID);",
          [FK % 'tbl_Heroes'], must=[ALTER_FK]),
        C("5.3", "FILL: insert the guild",
          "Do not type the IDs (IDENTITY). Teams, in this order: Fire, Ice, Shadow.\nHeroes (Hero_Name, Power, City, Team_ID), in this order:\n"
          "Aria 90 Izmit 1 | Bora 70 Ankara 1 | Cem 85 Izmit 2 | Deniz 60 NULL 2 | Ece 95 Istanbul NULL",
          "INSERT INTO tbl_Teams (Team_Name) VALUES ('Fire'),('Ice'),('Shadow');\nINSERT INTO tbl_Heroes (Hero_Name,Power,City,Team_ID) VALUES "
          "('Aria',90,'Izmit',1),('Bora',70,'Ankara',1),('Cem',85,'Izmit',2),('Deniz',60,NULL,2),('Ece',95,'Istanbul',NULL);",
          all_rows('tbl_Teams', 'tbl_Heroes')),
        C("5.4", "CHANGE: UPDATE", "Bora trained: add 10 to his Power. Deniz moved to Bursa.",
          "UPDATE tbl_Heroes SET Power=Power+10 WHERE Hero_Name='Bora';\nUPDATE tbl_Heroes SET City='Bursa' WHERE Hero_Name='Deniz';", all_rows('tbl_Heroes')),
        C("5.5", "DROP a table", "Create a throw-away table tbl_Temp (X INT NULL), then remove it completely with DROP TABLE.",
          "CREATE TABLE tbl_Temp (X INT NULL);\nDROP TABLE tbl_Temp;", ["SELECT name FROM sqlite_master WHERE type='table' ORDER BY 1"],
          must=[(r'DROP\s+TABLE\s+tbl_Temp', "Finish with DROP TABLE tbl_Temp;")]),
        Q("5.6", "TOP, AS, ORDER BY", "Show the 3 strongest heroes: Hero_Name AS Hero and Power, strongest first.",
          "SELECT TOP 3 Hero_Name AS Hero, Power FROM tbl_Heroes ORDER BY Power DESC;", ord=True),
        Q("5.7", "DISTINCT + WHERE", "List every city once (skip NULL) of heroes with Power > 65.",
          "SELECT DISTINCT City FROM tbl_Heroes WHERE Power>65 AND City IS NOT NULL;"),
        Q("5.8", "GROUP BY + HAVING", "Per Team_ID (ignore NULL): Team_ID, COUNT(*), SUM, MIN, MAX and AVG of Power. Keep teams whose AVG is above 75.",
          "SELECT Team_ID, COUNT(*), SUM(Power), MIN(Power), MAX(Power), AVG(Power) FROM tbl_Heroes WHERE Team_ID IS NOT NULL GROUP BY Team_ID HAVING AVG(Power)>75;"),
        Q("5.9", "Subquery", "Show all columns of heroes stronger than the average.", "SELECT * FROM tbl_Heroes WHERE Power > (SELECT AVG(Power) FROM tbl_Heroes);"),
        Q("5.10", "INNER JOIN and + ", "One column named Card: hero name + ' - ' + team name. Only heroes that have a team.",
          "SELECT H.Hero_Name + ' - ' + T.Team_Name AS Card FROM tbl_Heroes H INNER JOIN tbl_Teams T ON H.Team_ID=T.Team_ID;"),
        Q("5.11", "LEFT JOIN", "Every hero with the team name (NULL if none): Hero_Name, Team_Name.",
          "SELECT H.Hero_Name, T.Team_Name FROM tbl_Heroes H LEFT JOIN tbl_Teams T ON H.Team_ID=T.Team_ID;"),
        Q("5.12", "RIGHT JOIN", "Use RIGHT JOIN from tbl_Heroes to tbl_Teams: Hero_Name, Team_Name. The empty team must appear.",
          "SELECT H.Hero_Name, T.Team_Name FROM tbl_Heroes H RIGHT JOIN tbl_Teams T ON H.Team_ID=T.Team_ID;", must=[(r'RIGHT\s+(OUTER\s+)?JOIN', "Use RIGHT JOIN.")]),
        Q("5.13", "FULL and CROSS JOIN", "FULL JOIN heroes and teams: Hero_Name, Team_Name (nobody is lost).",
          "SELECT H.Hero_Name, T.Team_Name FROM tbl_Heroes H FULL JOIN tbl_Teams T ON H.Team_ID=T.Team_ID;", must=[(r'FULL\s+(OUTER\s+)?JOIN', "Use FULL JOIN.")]),
        Q("5.14", "UNION, EXCEPT, INTERSECT", "Team_IDs that exist in tbl_Teams EXCEPT the Team_IDs used by heroes.",
          "SELECT Team_ID FROM tbl_Teams EXCEPT SELECT Team_ID FROM tbl_Heroes;", must=[(r'\bEXCEPT\b', "Use EXCEPT.")],
          h="Also try UNION, UNION ALL and INTERSECT on the same two SELECTs and compare."),
    ])

SS = dict(
    name="SS", tag="Shape the data", short="SS",
    story="Rank SS. You analyse the sales of a game store: combine, filter, pivot and transform.",
    note="FROM a, b  = cartesian product\nSELECT cols = projection, WHERE = selection\n"
         "SELECT g, [a], [b] FROM (SELECT g, f, v FROM t) AS s PIVOT (SUM(v) FOR f IN ([a],[b])) AS p\nIN, NOT IN, NOT EXISTS, BETWEEN, LIKE 'A%'\n"
         "LOWER UPPER SUBSTRING CONCAT | POWER RAND SIN | GETDATE YEAR DAY DATEPART | CONVERT(type, x) CAST(x AS type) | ISNULL ISDATE RANK() OVER\n"
         "CREATE FUNCTION f(@p int) RETURNS TABLE AS RETURN (SELECT ...);",
    tasks=[
        C("6.1", "BUILD + LINK + FILL",
          "tbl_Staff: Emp_ID (INT IDENTITY(1,1) NOT NULL), Emp_Name NVARCHAR(30) NOT NULL, BirthDate DATE NOT NULL, Phone VARCHAR(20) NULL.\n"
          "tbl_Sales: Sale_ID (INT IDENTITY(1,1) NOT NULL), Emp_ID INT NOT NULL, Quarter VARCHAR(2) NOT NULL, Amount INT NOT NULL.\n"
          "CONSTRAINT primary keys, then ALTER TABLE foreign key.\nStaff: Ali 1998-04-12 555-1 | Ayse 2001-09-30 NULL | Mert 1995-01-05 555-3\n"
          "Sales (Emp_ID, Quarter, Amount): 1 Q1 100 | 1 Q2 150 | 2 Q1 200 | 2 Q2 50 | 1 Q1 40",
          "CREATE TABLE tbl_Staff (Emp_ID INT IDENTITY(1,1) NOT NULL, Emp_Name NVARCHAR(30) NOT NULL, BirthDate DATE NOT NULL, Phone VARCHAR(20) NULL, CONSTRAINT PK_Staff PRIMARY KEY CLUSTERED (Emp_ID ASC));\n"
          "CREATE TABLE tbl_Sales (Sale_ID INT IDENTITY(1,1) NOT NULL, Emp_ID INT NOT NULL, Quarter VARCHAR(2) NOT NULL, Amount INT NOT NULL, CONSTRAINT PK_Sales PRIMARY KEY CLUSTERED (Sale_ID ASC));\n"
          "ALTER TABLE tbl_Sales ADD CONSTRAINT FK_Sales_Emp FOREIGN KEY (Emp_ID) REFERENCES tbl_Staff (Emp_ID);\n"
          "INSERT INTO tbl_Staff (Emp_Name,BirthDate,Phone) VALUES ('Ali','1998-04-12','555-1'),('Ayse','2001-09-30',NULL),('Mert','1995-01-05','555-3');\n"
          "INSERT INTO tbl_Sales (Emp_ID,Quarter,Amount) VALUES (1,'Q1',100),(1,'Q2',150),(2,'Q1',200),(2,'Q2',50),(1,'Q1',40);",
          [PI % 'tbl_Staff', PI % 'tbl_Sales', FK % 'tbl_Sales'] + all_rows('tbl_Staff', 'tbl_Sales'),
          must=[PK('tbl_Staff', 'Emp_ID'), PK('tbl_Sales', 'Sale_ID'), ALTER_FK, NO_INLINE]),
        Q("6.2", "Cartesian product", "Every staff + sale combination using a comma: Emp_Name, Amount. No WHERE.",
          "SELECT Emp_Name, Amount FROM tbl_Staff, tbl_Sales;"),
        Q("6.3", "Selection + projection", "From the cartesian product keep only matching rows (WHERE) with Amount BETWEEN 50 AND 150: Emp_Name, Amount.",
          "SELECT Emp_Name, Amount FROM tbl_Staff S, tbl_Sales L WHERE S.Emp_ID=L.Emp_ID AND Amount BETWEEN 50 AND 150;"),
        Q("6.4", "PIVOT", "Show Emp_ID, Q1, Q2: the total Amount of each quarter as a column. Order by Emp_ID.",
          "SELECT Emp_ID, [Q1], [Q2] FROM (SELECT Emp_ID, Quarter, Amount FROM tbl_Sales) AS s PIVOT (SUM(Amount) FOR Quarter IN ([Q1],[Q2])) AS p ORDER BY Emp_ID;",
          ord=True, must=[(r'\bPIVOT\b', "Use PIVOT ... FOR ... IN.")]),
        Q("6.5", "NOT EXISTS / NOT IN", "Names of staff with no sale at all.",
          "SELECT Emp_Name FROM tbl_Staff S WHERE NOT EXISTS (SELECT 1 FROM tbl_Sales L WHERE L.Emp_ID=S.Emp_ID);"),
        Q("6.6", "LIKE and IN", "Emp_Name of staff whose name starts with A and whose Emp_ID is IN (1,2,3).",
          "SELECT Emp_Name FROM tbl_Staff WHERE Emp_Name LIKE 'A%' AND Emp_ID IN (1,2,3);"),
        Q("6.7", "Text functions", "For each staff: UPPER(name), LOWER(name), first 2 letters (SUBSTRING), CONCAT(name,'!').",
          "SELECT UPPER(Emp_Name), LOWER(Emp_Name), SUBSTRING(Emp_Name,1,2), CONCAT(Emp_Name,'!') FROM tbl_Staff;"),
        Q("6.8", "Math and conversion", "One row: POWER(2,10), ROUND(SIN(0),0), CAST('42' AS int), CONVERT(int,'7').",
          "SELECT POWER(2,10), ROUND(SIN(0),0), CAST('42' AS int), CONVERT(int,'7');"),
        Q("6.9", "Dates and general functions", "Emp_Name, YEAR(BirthDate), DAY(BirthDate), ISNULL(Phone,'none'), ISDATE(BirthDate).",
          "SELECT Emp_Name, YEAR(BirthDate), DAY(BirthDate), ISNULL(Phone,'none'), ISDATE(BirthDate) FROM tbl_Staff;"),
        Q("6.10", "Aggregates + RANK", "Per Emp_ID: Emp_ID, COUNT(*), SUM(Amount) and RANK() by the sum, highest = 1.",
          "SELECT Emp_ID, COUNT(*), SUM(Amount), RANK() OVER (ORDER BY SUM(Amount) DESC) FROM tbl_Sales GROUP BY Emp_ID;"),
        C("6.11", "Table function",
          "Create ufn_FindEmployeeAge(@EmpID int) RETURNS TABLE: Emp_Name and Age = DATEPART(year, GETDATE()) - DATEPART(year, BirthDate). Then run SELECT * FROM ufn_FindEmployeeAge(1);",
          "CREATE FUNCTION ufn_FindEmployeeAge (@EmpID int) RETURNS TABLE AS RETURN (SELECT Emp_Name, DATEPART(year, GETDATE()) - DATEPART(year, BirthDate) AS Age FROM tbl_Staff WHERE Emp_ID=@EmpID);\n"
          "SELECT * FROM ufn_FindEmployeeAge(1);", ["SELECT * FROM ufn_FindEmployeeAge(1)", "SELECT * FROM ufn_FindEmployeeAge(3)"]),
    ])

SSS = dict(
    name="SSS", tag="Database programmer", short="SSS",
    story="Rank SSS, the last gate. A bank trusts you with logic that lives inside the database.",
    note="CREATE VIEW v AS SELECT ...;  GO\nCREATE PROCEDURE p (@n int) AS BEGIN ... END;   EXEC p 1;\n"
         "Inside: DECLARE @x int = 0;  SET @x = @x + 1;  IF cond BEGIN ... END ELSE BEGIN ... END  WHILE cond BEGIN ... END  CASE WHEN..THEN..ELSE..END (THEN belongs to CASE, not IF)\n"
         "CREATE TRIGGER t ON tbl AFTER INSERT AS BEGIN ... inserted ... END;\nIF EXISTS (SELECT * FROM inserted WHERE ...) BEGIN ROLLBACK END\n"
         "CREATE TRIGGER t ON DATABASE FOR DROP_TABLE AS BEGIN ... END;\nExtra: index, transaction, CTE (WITH), ROW_NUMBER() OVER",
    tasks=[
        C("7.1", "BUILD + LINK + FILL",
          "tbl_Accounts: Acc_ID (INT IDENTITY(1,1) NOT NULL), Owner NVARCHAR(30) NOT NULL, Balance INT NOT NULL.\n"
          "tbl_Log: Log_ID (INT IDENTITY(1,1) NOT NULL), Acc_ID INT NOT NULL, Amount INT NOT NULL.\nCONSTRAINT keys + ALTER TABLE foreign key.\n"
          "Accounts: '  ali ' 500 | 'ece' 1500 | 'can' 50",
          "CREATE TABLE tbl_Accounts (Acc_ID INT IDENTITY(1,1) NOT NULL, Owner NVARCHAR(30) NOT NULL, Balance INT NOT NULL, CONSTRAINT PK_Accounts PRIMARY KEY CLUSTERED (Acc_ID ASC));\n"
          "CREATE TABLE tbl_Log (Log_ID INT IDENTITY(1,1) NOT NULL, Acc_ID INT NOT NULL, Amount INT NOT NULL, CONSTRAINT PK_Log PRIMARY KEY CLUSTERED (Log_ID ASC));\n"
          "ALTER TABLE tbl_Log ADD CONSTRAINT FK_Log_Acc FOREIGN KEY (Acc_ID) REFERENCES tbl_Accounts (Acc_ID);\n"
          "INSERT INTO tbl_Accounts (Owner,Balance) VALUES ('  ali ',500),('ece',1500),('can',50);",
          [PI % 'tbl_Accounts', PI % 'tbl_Log', FK % 'tbl_Log'] + all_rows('tbl_Accounts'),
          must=[PK('tbl_Accounts', 'Acc_ID'), PK('tbl_Log', 'Log_ID'), ALTER_FK, NO_INLINE]),
        C("7.2", "VIEW", "Create vw_Clean: Acc_ID, Name = UPPER(LTRIM(RTRIM(Owner))), Mirror = REVERSE(LTRIM(RTRIM(Owner))). Then GO.",
          "CREATE VIEW vw_Clean AS SELECT Acc_ID, UPPER(LTRIM(RTRIM(Owner))) AS Name, REVERSE(LTRIM(RTRIM(Owner))) AS Mirror FROM tbl_Accounts;\nGO",
          ["SELECT * FROM vw_Clean ORDER BY 1"]),
        C("7.3", "TRIGGER with inserted", "Create trg_Deposit ON tbl_Log AFTER INSERT: add inserted Amount to the Balance of that account.",
          "CREATE TRIGGER trg_Deposit ON tbl_Log AFTER INSERT AS BEGIN UPDATE tbl_Accounts SET Balance = Balance + (SELECT Amount FROM inserted) "
          "WHERE Acc_ID = (SELECT Acc_ID FROM inserted); END;",
          ["INSERT INTO tbl_Log (Acc_ID,Amount) VALUES (3,25); SELECT * FROM tbl_Accounts ORDER BY 1"]),
        C("7.4", "Stored procedure: IF / ELSE",
          "Create usp_Withdraw (@Acc int, @Amt int): IF the balance >= @Amt, subtract it; ELSE SELECT 'Not enough' AS Msg. Then EXEC usp_Withdraw 1, 100;",
          "CREATE PROCEDURE usp_Withdraw (@Acc int, @Amt int) AS BEGIN IF (SELECT Balance FROM tbl_Accounts WHERE Acc_ID=@Acc) >= @Amt BEGIN "
          "UPDATE tbl_Accounts SET Balance=Balance-@Amt WHERE Acc_ID=@Acc; END ELSE BEGIN SELECT 'Not enough' AS Msg; END END;\nEXEC usp_Withdraw 1, 100;",
          all_rows('tbl_Accounts') + ["EXEC usp_Withdraw 3, 9999", "EXEC usp_Withdraw 2, 500; SELECT * FROM tbl_Accounts ORDER BY 1"]),
        C("7.5", "DECLARE + WHILE", "Create usp_Bonus (@Times int): DECLARE @i int = 0; WHILE @i < @Times add 10 to every Balance. Then EXEC usp_Bonus 3;",
          "CREATE PROCEDURE usp_Bonus (@Times int) AS BEGIN DECLARE @i int = 0; WHILE @i < @Times BEGIN UPDATE tbl_Accounts SET Balance=Balance+10; SET @i = @i + 1; END END;\nEXEC usp_Bonus 3;",
          all_rows('tbl_Accounts') + ["EXEC usp_Bonus 2; SELECT * FROM tbl_Accounts ORDER BY 1"]),
        Q("7.6", "CASE", "Owner and Class: 'gold' if Balance >= 1000, 'silver' if >= 200, else 'bronze'.",
          "SELECT Owner, CASE WHEN Balance>=1000 THEN 'gold' WHEN Balance>=200 THEN 'silver' ELSE 'bronze' END AS Class FROM tbl_Accounts;"),
        Q("7.7", "CTE + ROW_NUMBER", "With a CTE, give each account a number by Balance (highest = 1) and show Owner, Balance of the top 2.",
          "WITH r AS (SELECT Owner, Balance, ROW_NUMBER() OVER (ORDER BY Balance DESC) AS n FROM tbl_Accounts) SELECT Owner, Balance FROM r WHERE n<=2;"),
        C("7.8", "TRIGGER with ROLLBACK", "Create trg_NoDebt ON tbl_Accounts AFTER UPDATE: if any inserted Balance < 0, ROLLBACK.",
          "CREATE TRIGGER trg_NoDebt ON tbl_Accounts AFTER UPDATE AS BEGIN IF EXISTS (SELECT * FROM inserted WHERE Balance<0) BEGIN ROLLBACK END END;",
          ["SELECT name FROM sqlite_master WHERE type='trigger' AND name='trg_NoDebt'"], err=["UPDATE tbl_Accounts SET Balance=-1 WHERE Acc_ID=1"]),
        C("7.9", "TRANSACTION + INDEX", "Create index idx_Log_Acc on tbl_Log(Acc_ID). Then in ONE transaction insert a log row (Acc_ID 2, Amount 200).",
          "CREATE INDEX idx_Log_Acc ON tbl_Log (Acc_ID);\nBEGIN TRANSACTION;\nINSERT INTO tbl_Log (Acc_ID,Amount) VALUES (2,200);\nCOMMIT;",
          ["SELECT name FROM sqlite_master WHERE name='idx_Log_Acc'", "SELECT * FROM tbl_Log ORDER BY 1"] + all_rows('tbl_Accounts'),
          must=[(r'\bBEGIN\s+TRAN', "Use BEGIN TRANSACTION."), (r'\bCOMMIT\b', "Finish with COMMIT.")]),
        C("7.10", "DDL trigger: guard the tables", "Create trg_Guard ON DATABASE FOR DROP_TABLE that does ROLLBACK, so no table can be dropped.",
          "CREATE TRIGGER trg_Guard ON DATABASE FOR DROP_TABLE AS BEGIN ROLLBACK; END;", [], err=["DROP TABLE tbl_Log"]),
    ])


# ---------- FINAL DEMOS: one small world per rank, judged on the resulting database ----------
def _demo(id, rank, parent, child, pid, cid, extra_text, extra_sql, extra_check):
    story = (f"🎮 FINAL DEMO of rank {rank}, new empty database.\n1) {parent}: {pid} INT IDENTITY(1,1) NOT NULL, Name NVARCHAR(30) NOT NULL\n"
             f"2) {child}: {cid} INT IDENTITY(1,1) NOT NULL, {pid} INT NOT NULL, Score INT NOT NULL\n"
             "3) CONSTRAINT primary keys, then the foreign key with ALTER TABLE\n"
             f"4) INSERT into {parent}: Ada, Bob.  Into {child} ({pid}, Score): 1 50, 2 70\n5) {extra_text}")
    sol = (f"CREATE TABLE {parent} ({pid} INT IDENTITY(1,1) NOT NULL, Name NVARCHAR(30) NOT NULL, CONSTRAINT PK_{parent[4:]} PRIMARY KEY CLUSTERED ({pid} ASC));\n"
           f"CREATE TABLE {child} ({cid} INT IDENTITY(1,1) NOT NULL, {pid} INT NOT NULL, Score INT NOT NULL, CONSTRAINT PK_{child[4:]} PRIMARY KEY CLUSTERED ({cid} ASC));\n"
           f"ALTER TABLE {child} ADD CONSTRAINT FK_{child[4:]} FOREIGN KEY ({pid}) REFERENCES {parent} ({pid});\n"
           f"INSERT INTO {parent} (Name) VALUES ('Ada'),('Bob');\nINSERT INTO {child} ({pid},Score) VALUES (1,50),(2,70);\n{extra_sql}")

    def keys(c, m):
        q = "SELECT sql FROM sqlite_master WHERE lower(name)=lower(?)"
        ok = all(re.search(r'CONSTRAINT\s+\w+\s+PRIMARY\s+KEY', (c.execute(q, (t,)).fetchone() or [''])[0], re.I) for t in (parent, child))
        return ('✔', '') if ok else ('✖', 'write both keys with CONSTRAINT')

    def data(c, m):
        a, b = rows(c, parent), rows(c, child)
        ok = has(a, name='Ada') and has(a, name='Bob') and len(b or []) >= 2
        return ('✔', '') if ok else ('✖', 'insert the rows')

    def altered(c, m):
        return ('✔', '') if m.get('alter') else ('✖', 'add it with ALTER TABLE ... ADD CONSTRAINT')

    def trace(c, m, st):
        if re.match(r'(?is)\s*ALTER\s+TABLE\s+.*FOREIGN\s+KEY', st): m['alter'] = True

    checks = [("Tables + foreign key", all_of(table_ok(parent, [pid, 'Name'], pk=pid), table_ok(child, [cid, pid, 'Score'], pk=cid, fks=[(pid, parent)]))),
              ("CONSTRAINT primary keys", keys), ("Foreign key added with ALTER TABLE", altered), ("INSERT the data", data), (extra_text, extra_check)]
    return T(id, f"FINAL DEMO: rank {rank}", story, sol, 'change', h="Tables, ALTER TABLE, data, then the last step.", boss=True, checks=checks, trace=trace)


def _bob(c, m):
    ok = has(rows(c, 'tbl_Runs'), player_id=2, score=80)
    return ('✔', '') if ok else ('✖', "UPDATE Bob's score to 80")


def _view(c, m):
    try:
        ok = sorted(r[0] for r in c.execute('SELECT Name FROM vw_Top')) == ['Bob']
    except Exception:
        ok = False
    return ('✔', '') if ok else ('✖', 'vw_Top must list only Bob')


def _proc(c, m):
    ok = 'usp_top' in c.procs and has(rows(c, 'tbl_Marks'), student_id=1, score=55)
    return ('✔', '') if ok else ('✖', 'create usp_Top and EXEC usp_Top 1')


BOSS_S = _demo("5.B", "S", "tbl_Players", "tbl_Runs", "Player_ID", "Run_ID", "UPDATE Bob's Score to 80",
               "UPDATE tbl_Runs SET Score=80 WHERE Player_ID=2;", _bob)
BOSS_SS = _demo("6.B", "SS", "tbl_Cooks", "tbl_Dishes", "Cook_ID", "Dish_ID", "VIEW vw_Top: Name of cooks with Score above 60",
                "CREATE VIEW vw_Top AS SELECT C.Name FROM tbl_Cooks C, tbl_Dishes D WHERE C.Cook_ID=D.Cook_ID AND D.Score>60;", _view)
BOSS_SSS = _demo("7.B", "SSS", "tbl_Students", "tbl_Marks", "Student_ID", "Mark_ID", "Procedure usp_Top (@id int) adds 5 to that student's Score; EXEC it for student 1",
                 "CREATE PROCEDURE usp_Top (@id int) AS BEGIN UPDATE tbl_Marks SET Score=Score+5 WHERE Student_ID=@id; END;\nEXEC usp_Top 1;", _proc)
