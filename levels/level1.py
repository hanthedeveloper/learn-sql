from .base import T, PI, FK

LEVEL = dict(
    name="Atlas Payroll", tag="The course project, mini edition",
    story="You are the new intern in the HR office of Atlas University. The boss wants a tiny payroll system: "
          "departments, employees and a few reports. Nothing exists yet, so you build it from zero. "
          "Every command you meet here appears in the database course (CREATE, ALTER, DROP, INSERT, UPDATE, DELETE, SELECT, JOIN, GROUP BY, VIEW).",
    note="CREATE TABLE name (col type rules, ...);  ALTER TABLE name ADD col type;  DROP TABLE name;\n"
         "INSERT INTO t (cols) VALUES (...),(...);  UPDATE t SET col=value WHERE ...;  DELETE FROM t WHERE ...;\n"
         "SELECT cols FROM t JOIN u ON t.k=u.k WHERE ... GROUP BY ... ORDER BY ...;  CREATE VIEW v AS SELECT ...;\n"
         "End every command with ;   SQL ignores upper/lower case.  T-SQL style (IDENTITY, nvarchar, TOP) also works here.",
    tasks=[
        T("1.1", "Departments table", "There is nowhere to store departments. Create tbl_Departments:\n"
          "Dept_ID (whole number, PRIMARY KEY), Dept_Name (text, must not be empty), Dept_Phone (text).",
          "CREATE TABLE tbl_Departments (Dept_ID INTEGER PRIMARY KEY, Dept_Name TEXT NOT NULL, Dept_Phone TEXT);", 'change',
          "CREATE TABLE name ( column type, column type NOT NULL, ... );",
          cmp=[PI % 'tbl_Departments'], err=["INSERT INTO tbl_Departments(Dept_Phone) VALUES ('1')"]),
        T("1.2", "Employees table + FK", "Now the people. Create tbl_Employees:\n"
          "Empl_ID (PRIMARY KEY), Empl_FName and Empl_LName (text, NOT NULL), Empl_Wage (REAL),\n"
          "Dept_ID (whole number, NOT NULL, FOREIGN KEY to tbl_Departments), Is_Empl_Active (whole number, NOT NULL, DEFAULT 1).",
          "CREATE TABLE tbl_Employees (Empl_ID INTEGER PRIMARY KEY, Empl_FName TEXT NOT NULL, Empl_LName TEXT NOT NULL, Empl_Wage REAL, "
          "Dept_ID INTEGER NOT NULL, Is_Empl_Active INTEGER NOT NULL DEFAULT 1, FOREIGN KEY (Dept_ID) REFERENCES tbl_Departments(Dept_ID));", 'change',
          "Last line inside the parentheses: FOREIGN KEY (Dept_ID) REFERENCES tbl_Departments(Dept_ID)",
          cmp=[PI % 'tbl_Employees', FK % 'tbl_Employees',
               "INSERT INTO tbl_Departments VALUES(1,'x','1'); INSERT INTO tbl_Employees(Empl_FName,Empl_LName,Dept_ID) VALUES('a','b',1); SELECT Is_Empl_Active FROM tbl_Employees"],
          err=["INSERT INTO tbl_Employees(Empl_FName,Empl_LName,Dept_ID) VALUES('a','b',99)",
               "INSERT INTO tbl_Employees(Empl_FName,Dept_ID) VALUES('a',1)"]),
        T("1.3", "Add columns (ALTER)", "HR also wants a city and an e-mail per employee. Do NOT rebuild the table: "
          "add Empl_City (text) and Empl_Email (text) to the existing tbl_Employees.",
          "ALTER TABLE tbl_Employees ADD Empl_City TEXT, Empl_Email TEXT;", 'change',
          "ALTER TABLE table ADD col type, col type;", cmp=[PI % 'tbl_Employees']),
        T("1.4", "Clean up (DROP)", "A scratch table called tbl_Scratch was left behind by the last intern. Delete it. Everything else must stay.",
          "DROP TABLE tbl_Scratch;", 'change', "DROP TABLE name;", setup="CREATE TABLE tbl_Scratch (a INTEGER);",
          cmp=["SELECT name FROM sqlite_master WHERE type='table' ORDER BY 1"]),
        T("1.5", "Insert departments", "Fill tbl_Departments with ONE INSERT statement (give all three columns):\n"
          "1 IT 3721112222\n2 Marketing 3722223333\n3 Sales 3723334444",
          "INSERT INTO tbl_Departments (Dept_ID, Dept_Name, Dept_Phone) VALUES (1,'IT','3721112222'),(2,'Marketing','3722223333'),(3,'Sales','3723334444');",
          'change', "INSERT INTO t (cols) VALUES (...),(...),(...);", cmp=["SELECT * FROM tbl_Departments ORDER BY 1"]),
        T("1.6", "Insert employees", "Hire four people with ONE INSERT. Columns: Empl_FName, Empl_LName, Empl_Wage, Dept_ID, Empl_City (do not give Empl_ID, it is automatic):\n"
          "Mira Kaya 4500 dept 1 Ankara\nDeniz Arslan 2750 dept 3 Istanbul\nLeyla Sahin 3900 dept 2 Bursa\nCan Yilmaz 2600 dept 3 Istanbul",
          "INSERT INTO tbl_Employees (Empl_FName,Empl_LName,Empl_Wage,Dept_ID,Empl_City) VALUES ('Mira','Kaya',4500,1,'Ankara'),('Deniz','Arslan',2750,3,'Istanbul'),('Leyla','Sahin',3900,2,'Bursa'),('Can','Yilmaz',2600,3,'Istanbul');",
          'change', "Text goes in 'quotes', numbers do not.",
          cmp=["SELECT Empl_FName,Empl_LName,Empl_Wage,Dept_ID,Empl_City,Is_Empl_Active FROM tbl_Employees ORDER BY 1"]),
        T("1.7", "Raise (UPDATE)", "Sales (Dept_ID = 3) gets a 10% raise. Update only them.",
          "UPDATE tbl_Employees SET Empl_Wage = Empl_Wage*1.10 WHERE Dept_ID=3;", 'change',
          "UPDATE t SET col = col * 1.10 WHERE ...;  (no WHERE = everybody!)", cmp=["SELECT Empl_ID,Empl_Wage FROM tbl_Employees ORDER BY 1"]),
        T("1.8", "Resignation (DELETE)", "Can Yilmaz (Empl_ID = 4) quit. Remove only him.",
          "DELETE FROM tbl_Employees WHERE Empl_ID=4;", 'change', "DELETE FROM t WHERE ...;", cmp=["SELECT Empl_ID FROM tbl_Employees ORDER BY 1"]),
        T("1.9", "Who works where (JOIN)", "Report: first name, last name and department NAME of every employee.",
          "SELECT E.Empl_FName, E.Empl_LName, D.Dept_Name FROM tbl_Employees AS E JOIN tbl_Departments AS D ON E.Dept_ID=D.Dept_ID;",
          h="... FROM tbl_Employees E JOIN tbl_Departments D ON E.Dept_ID = D.Dept_ID"),
        T("1.10", "Head count (GROUP BY)", "Report: for each Dept_ID show Number (how many employees) and AvgWage (average wage).",
          "SELECT Dept_ID, COUNT(*) AS Number, AVG(Empl_Wage) AS AvgWage FROM tbl_Employees GROUP BY Dept_ID;",
          h="SELECT col, COUNT(*) AS Number ... GROUP BY col"),
        T("1.11", "Save the report (VIEW)", "Accounting wants the report from 1.9 as a permanent object. Create the view vw_EmployeeList with the same three columns.",
          "CREATE VIEW vw_EmployeeList AS SELECT E.Empl_FName, E.Empl_LName, D.Dept_Name FROM tbl_Employees E JOIN tbl_Departments D ON E.Dept_ID=D.Dept_ID;",
          'change', "CREATE VIEW name AS SELECT ...;", cmp=["SELECT * FROM vw_EmployeeList ORDER BY 1"]),
    ])
