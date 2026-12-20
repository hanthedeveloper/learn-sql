from .base import T, PI, FK

LEVEL = dict(
    name="Atlas High", tag="Students, courses and grades",
    story="Atlas High School still keeps grades on paper. You are rebuilding it as a real database. "
          "Level 1 taught you the commands; this level teaches you what you need before you can honestly say 'I know SQL': "
          "tables with rules, filters, NULL, aggregates, every kind of JOIN, subqueries, UNION, CASE and text functions. "
          "Building, filling and editing are one task each now: several tables at once.",
    note="RULES in a column: NOT NULL, UNIQUE, DEFAULT value, CHECK (condition), REFERENCES parent(col). Create parents before children.\n"
         "FILTERS: WHERE a >= 5 AND b IN (1,2) AND c BETWEEN 1 AND 9 AND d LIKE '%x' AND e IS NULL      (= NULL never works, use IS NULL)\n"
         "NULL:    COALESCE(x,'text') / ISNULL(x,'text') replaces NULL.     DISTINCT removes duplicates.     TOP 3 (or LIMIT 3) = first 3 rows.\n"
         "GROUP BY with COUNT/SUM/AVG/MIN/MAX; WHERE filters rows, HAVING filters groups.\n"
         "JOIN: INNER keeps matches only, LEFT JOIN keeps every left row (right side NULL). Chain as many JOINs as you need.\n"
         "SUBQUERY: WHERE x > (SELECT AVG(x) FROM t)   /   WHERE id IN (SELECT id FROM u WHERE ...)\n"
         "UNION puts two result lists under each other (UNION ALL keeps duplicates).   CASE WHEN cond THEN x ELSE y END.\n"
         "TEXT: UPPER(x), LOWER(x), LEN(x), SUBSTRING(x, start, length), a || b (or a + b) joins text.\n"
         "Scalar MIN(a,b) / MAX(a,b) with two arguments returns the smaller / larger value.",
    tasks=[
        T("2.1", "BUILD: the school database (3 tables)",
          "Build the whole school database with ONE script. Parents first, children last.\n"
          "1) tbl_Students: Student_ID (PRIMARY KEY), Student_No (text, NOT NULL, UNIQUE), Full_Name (text, NOT NULL), Birth_Year (whole number), Email (text)\n"
          "2) tbl_Courses: Course_ID (PRIMARY KEY), Course_Code (text, NOT NULL, UNIQUE), Course_Name (text, NOT NULL), Credits (whole number, NOT NULL, between 1 and 10)\n"
          "3) tbl_Grades: Grade_ID (PRIMARY KEY), Student_ID and Course_ID (whole numbers, NOT NULL, foreign keys to the two tables), "
          "Exam_Type (text, NOT NULL, DEFAULT 'Final'), Score (whole number, between 0 and 100)",
          "CREATE TABLE tbl_Students (Student_ID INTEGER PRIMARY KEY, Student_No TEXT NOT NULL UNIQUE, Full_Name TEXT NOT NULL, Birth_Year INTEGER, Email TEXT);\n"
          "CREATE TABLE tbl_Courses (Course_ID INTEGER PRIMARY KEY, Course_Code TEXT NOT NULL UNIQUE, Course_Name TEXT NOT NULL, Credits INTEGER NOT NULL CHECK (Credits BETWEEN 1 AND 10));\n"
          "CREATE TABLE tbl_Grades (Grade_ID INTEGER PRIMARY KEY, Student_ID INTEGER NOT NULL, Course_ID INTEGER NOT NULL, Exam_Type TEXT NOT NULL DEFAULT 'Final', "
          "Score INTEGER CHECK (Score BETWEEN 0 AND 100), FOREIGN KEY (Student_ID) REFERENCES tbl_Students(Student_ID), FOREIGN KEY (Course_ID) REFERENCES tbl_Courses(Course_ID));",
          'change', "Three CREATE TABLE commands, each ending with ;   Rules: Student_No TEXT NOT NULL UNIQUE,  Credits INTEGER NOT NULL CHECK (Credits BETWEEN 1 AND 10),  "
          "two FOREIGN KEY (...) REFERENCES ... lines in tbl_Grades.",
          cmp=[PI % 'tbl_Students', PI % 'tbl_Courses', PI % 'tbl_Grades', FK % 'tbl_Grades',
               "INSERT INTO tbl_Students(Student_No,Full_Name) VALUES('x','y'); INSERT INTO tbl_Courses(Course_Code,Course_Name,Credits) VALUES('c','n',3); "
               "INSERT INTO tbl_Grades(Student_ID,Course_ID,Score) VALUES(1,1,50); SELECT lower(Exam_Type) FROM tbl_Grades"],
          err=["INSERT INTO tbl_Students(Student_No,Full_Name) VALUES('S1','a'); INSERT INTO tbl_Students(Student_No,Full_Name) VALUES('S1','b')",
               "INSERT INTO tbl_Students(Full_Name) VALUES('a')",
               "INSERT INTO tbl_Courses(Course_Code,Course_Name,Credits) VALUES('q1','b',0)",
               "INSERT INTO tbl_Courses(Course_Code,Course_Name,Credits) VALUES('q2','b',20)",
               "INSERT INTO tbl_Grades(Student_ID,Course_ID,Score) VALUES(99,99,50)",
               "INSERT INTO tbl_Students(Student_No,Full_Name) VALUES('e1','a'); INSERT INTO tbl_Courses(Course_Code,Course_Name,Credits) VALUES('e2','b',3); "
               "INSERT INTO tbl_Grades(Student_ID,Course_ID,Score) VALUES((SELECT MAX(Student_ID) FROM tbl_Students),(SELECT MAX(Course_ID) FROM tbl_Courses),101)"]),
        T("2.2", "FILL: enrol, schedule and grade (3 INSERTs)",
          "Fill all three tables, parents first. One INSERT per table.\n"
          "Students (Student_ID, Student_No, Full_Name, Birth_Year, Email):\n"
          "1 S001 Ada Demir 2006 ada@atlas.edu | 2 S002 Berk Aydin 2005 (no e-mail: NULL) | 3 S003 Cem Polat 2006 cem@atlas.edu | "
          "4 S004 Defne Koc 2004 defne@atlas.edu | 5 S005 Ece Tan 2005 (NULL)\n"
          "Courses (Course_ID, Course_Code, Course_Name, Credits): 1 MAT101 Calculus 6 | 2 PHY101 Physics 5 | 3 CSE101 Programming 4\n"
          "Grades (Grade_ID, Student_ID, Course_ID, Exam_Type, Score): 1 1 1 Midterm 92 | 2 1 1 Final 88 | 3 2 1 Midterm 55 | 4 2 2 Final 62 | 5 3 2 Final 78 | 6 4 3 Final 70\n"
          "(Student 5 has no grades yet.)",
          "INSERT INTO tbl_Students (Student_ID,Student_No,Full_Name,Birth_Year,Email) VALUES (1,'S001','Ada Demir',2006,'ada@atlas.edu'),(2,'S002','Berk Aydin',2005,NULL),"
          "(3,'S003','Cem Polat',2006,'cem@atlas.edu'),(4,'S004','Defne Koc',2004,'defne@atlas.edu'),(5,'S005','Ece Tan',2005,NULL);\n"
          "INSERT INTO tbl_Courses (Course_ID,Course_Code,Course_Name,Credits) VALUES (1,'MAT101','Calculus',6),(2,'PHY101','Physics',5),(3,'CSE101','Programming',4);\n"
          "INSERT INTO tbl_Grades (Grade_ID,Student_ID,Course_ID,Exam_Type,Score) VALUES (1,1,1,'Midterm',92),(2,1,1,'Final',88),(3,2,1,'Midterm',55),(4,2,2,'Final',62),(5,3,2,'Final',78),(6,4,3,'Final',70);",
          'change', "Missing value = NULL (no quotes). Text in 'quotes', numbers without. Students and courses must exist before grades (foreign keys).",
          cmp=["SELECT * FROM tbl_Students ORDER BY 1", "SELECT * FROM tbl_Courses ORDER BY 1", "SELECT * FROM tbl_Grades ORDER BY 1"]),
        T("2.3", "EDIT: curve, correct and extend",
          "Three edits in one script:\n"
          "1) The midterm was too hard: add 5 points to every MIDTERM score, but no score may go above 100.\n"
          "2) Grade 3 was typed for the wrong student: delete only that grade.\n"
          "3) Courses need a room: add a column Room (text) to tbl_Courses, then set the room of CSE101 to 'Lab 2'.",
          "UPDATE tbl_Grades SET Score = MIN(Score+5,100) WHERE Exam_Type='Midterm';\n"
          "DELETE FROM tbl_Grades WHERE Grade_ID=3;\n"
          "ALTER TABLE tbl_Courses ADD Room TEXT;\n"
          "UPDATE tbl_Courses SET Room='Lab 2' WHERE Course_Code='CSE101';",
          'change', "SET Score = MIN(Score + 5, 100) WHERE Exam_Type = 'Midterm'   |   DELETE FROM ... WHERE Grade_ID = 3   |   ALTER TABLE ... ADD Room TEXT, then UPDATE ... WHERE Course_Code = 'CSE101'",
          cmp=["SELECT Grade_ID,Score FROM tbl_Grades ORDER BY 1", PI % 'tbl_Courses', "SELECT * FROM tbl_Courses ORDER BY 1"]),
        T("2.4", "Top scores (JOIN + ORDER BY)", "List Full_Name and Score of every grade of 70 or more, highest score first.",
          "SELECT S.Full_Name, G.Score FROM tbl_Students S JOIN tbl_Grades G ON S.Student_ID=G.Student_ID WHERE G.Score>=70 ORDER BY G.Score DESC;", ord=True,
          h="JOIN the two tables, WHERE Score >= 70, ORDER BY Score DESC"),
        T("2.5", "Pattern + range filter (LIKE, BETWEEN)", "Full_Name of students whose e-mail ends with @atlas.edu AND who were born in 2005 or 2006 (use BETWEEN).",
          "SELECT Full_Name FROM tbl_Students WHERE Email LIKE '%@atlas.edu' AND Birth_Year BETWEEN 2005 AND 2006;", h="LIKE '%text' matches anything that ends with text."),
        T("2.6", "Each value once (DISTINCT + IN)", "List every Birth_Year only ONCE, but only years that are IN (2005, 2006), smallest year first.",
          "SELECT DISTINCT Birth_Year FROM tbl_Students WHERE Birth_Year IN (2005,2006) ORDER BY Birth_Year;", ord=True, h="SELECT DISTINCT col ... WHERE col IN (a, b) ORDER BY col"),
        T("2.7", "The podium (TOP / LIMIT)", "Show Full_Name and Score of the three best grades, best first. (T-SQL: SELECT TOP 3 ...; SQLite: ... LIMIT 3)",
          "SELECT S.Full_Name, G.Score FROM tbl_Students S JOIN tbl_Grades G ON S.Student_ID=G.Student_ID ORDER BY G.Score DESC LIMIT 3;", ord=True,
          h="ORDER BY Score DESC first, then keep only 3 rows."),
        T("2.8", "Missing e-mails (NULL)", "Show Full_Name and Contact of every student. Contact is the e-mail, or the text 'no e-mail' when it is NULL.",
          "SELECT Full_Name, COALESCE(Email,'no e-mail') AS Contact FROM tbl_Students;", h="COALESCE(Email, 'no e-mail')   (T-SQL: ISNULL(Email, 'no e-mail'))"),
        T("2.9", "Averages with HAVING", "Per student: Full_Name and AvgScore (average of their scores), but only students whose average is 70 or more.",
          "SELECT S.Full_Name, AVG(G.Score) AS AvgScore FROM tbl_Students S JOIN tbl_Grades G ON S.Student_ID=G.Student_ID GROUP BY S.Student_ID, S.Full_Name HAVING AVG(G.Score)>=70;",
          h="The condition on an aggregate goes into HAVING, not WHERE."),
        T("2.10", "Course report (COUNT, MAX, MIN)", "Per course: Course_Name, Grades (how many grades it has), Best (highest score) and Worst (lowest score).",
          "SELECT C.Course_Name, COUNT(*) AS Grades, MAX(G.Score) AS Best, MIN(G.Score) AS Worst FROM tbl_Courses C JOIN tbl_Grades G ON C.Course_ID=G.Course_ID GROUP BY C.Course_ID, C.Course_Name;",
          h="GROUP BY the course, then COUNT(*), MAX(Score), MIN(Score)"),
        T("2.11", "Three tables at once", "For every grade show Full_Name, Course_Name, Exam_Type and Score. You need two JOINs.",
          "SELECT S.Full_Name, C.Course_Name, G.Exam_Type, G.Score FROM tbl_Grades G JOIN tbl_Students S ON S.Student_ID=G.Student_ID JOIN tbl_Courses C ON C.Course_ID=G.Course_ID;",
          h="FROM tbl_Grades G JOIN tbl_Students S ON ... JOIN tbl_Courses C ON ..."),
        T("2.12", "Who has no grades? (LEFT JOIN)", "Full_Name of students who have no grade at all. A plain JOIN cannot show them: use a LEFT JOIN and look for NULL on the right side.",
          "SELECT S.Full_Name FROM tbl_Students S LEFT JOIN tbl_Grades G ON S.Student_ID=G.Student_ID WHERE G.Grade_ID IS NULL;", h="... LEFT JOIN tbl_Grades G ON ... WHERE G.Grade_ID IS NULL"),
        T("2.13", "Above average (subquery)", "Show Full_Name and Score of every grade that is ABOVE the average of all scores. Calculate the average with a subquery, do not type the number.",
          "SELECT S.Full_Name, G.Score FROM tbl_Students S JOIN tbl_Grades G ON S.Student_ID=G.Student_ID WHERE G.Score > (SELECT AVG(Score) FROM tbl_Grades);",
          h="WHERE G.Score > (SELECT AVG(Score) FROM tbl_Grades)"),
        T("2.14", "Nested subqueries (IN)", "Full_Name of students who have a grade in a course worth 5 credits or more. Use IN with a subquery inside a subquery.",
          "SELECT Full_Name FROM tbl_Students WHERE Student_ID IN (SELECT Student_ID FROM tbl_Grades WHERE Course_ID IN (SELECT Course_ID FROM tbl_Courses WHERE Credits>=5));",
          h="Inner: course ids with Credits >= 5. Middle: student ids with a grade in those courses. Outer: the names."),
        T("2.15", "Letter grades (CASE)", "For every grade show Full_Name, Score and Letter: A for 90+, B for 80+, C for 70+, otherwise F.",
          "SELECT S.Full_Name, G.Score, CASE WHEN G.Score>=90 THEN 'A' WHEN G.Score>=80 THEN 'B' WHEN G.Score>=70 THEN 'C' ELSE 'F' END AS Letter FROM tbl_Students S JOIN tbl_Grades G ON S.Student_ID=G.Student_ID;",
          h="CASE WHEN cond THEN 'A' WHEN cond THEN 'B' ... ELSE 'F' END AS Letter"),
        T("2.16", "One list from two tables (UNION)", "Make ONE column called Name that holds every student name AND every course name, no duplicates, alphabetical.",
          "SELECT Full_Name AS Name FROM tbl_Students UNION SELECT Course_Name FROM tbl_Courses ORDER BY 1;", ord=True,
          h="SELECT ... FROM a UNION SELECT ... FROM b ORDER BY 1   (both SELECTs need the same number of columns)"),
        T("2.17", "Student tags (text functions)", "For every student show Full_Name and Tag: the first 3 letters of the name in UPPER case, a dash, then Student_No. Example: ADA-S001.",
          "SELECT Full_Name, UPPER(SUBSTRING(Full_Name,1,3)) || '-' || Student_No AS Tag FROM tbl_Students;",
          h="UPPER(SUBSTRING(Full_Name, 1, 3)) || '-' || Student_No   (T-SQL style + also works)"),
    ])
