from .base import T, PI, FK

LEVEL = dict(
    name="Atlas High", tag="Students, courses and grades",
    story="Atlas High School still keeps grades on paper. You are rebuilding it as a real database. "
          "This level covers the SQL fundamentals you should be comfortable with before saying 'I know SQL': "
          "rules (UNIQUE, CHECK, DEFAULT), foreign keys, safe updates, filters, grouping, outer joins and CASE.",
    note="Rules in a column: NOT NULL, UNIQUE, DEFAULT value, CHECK (condition), REFERENCES parent(col)\n"
         "Filters: WHERE a >= 5 AND b IN (1,2) AND c BETWEEN 1 AND 9 AND d LIKE '%x' AND e IS NULL\n"
         "GROUP BY with COUNT/SUM/AVG/MIN/MAX; WHERE filters rows, HAVING filters groups.\n"
         "LEFT JOIN keeps unmatched left rows (right side is NULL). CASE WHEN cond THEN x ELSE y END.\n"
         "Scalar MIN(a,b) / MAX(a,b) with two arguments returns the smaller / larger value.",
    tasks=[
        T("2.1", "Students table", "Create tbl_Students: Student_ID (PRIMARY KEY), Student_No (text, NOT NULL, UNIQUE), "
          "Full_Name (text, NOT NULL), Birth_Year (whole number), Email (text).",
          "CREATE TABLE tbl_Students (Student_ID INTEGER PRIMARY KEY, Student_No TEXT NOT NULL UNIQUE, Full_Name TEXT NOT NULL, Birth_Year INTEGER, Email TEXT);",
          'change', "Student_No TEXT NOT NULL UNIQUE", cmp=[PI % 'tbl_Students'],
          err=["INSERT INTO tbl_Students(Student_No,Full_Name) VALUES('S1','a'); INSERT INTO tbl_Students(Student_No,Full_Name) VALUES('S1','b')",
               "INSERT INTO tbl_Students(Full_Name) VALUES('a')"]),
        T("2.2", "Courses table with a CHECK", "Create tbl_Courses: Course_ID (PRIMARY KEY), Course_Code (text, NOT NULL, UNIQUE), Course_Name (text, NOT NULL), "
          "Credits (whole number, NOT NULL, must be between 1 and 10).",
          "CREATE TABLE tbl_Courses (Course_ID INTEGER PRIMARY KEY, Course_Code TEXT NOT NULL UNIQUE, Course_Name TEXT NOT NULL, Credits INTEGER NOT NULL CHECK (Credits BETWEEN 1 AND 10));",
          'change', "Credits INTEGER NOT NULL CHECK (Credits BETWEEN 1 AND 10)", cmp=[PI % 'tbl_Courses'],
          err=["INSERT INTO tbl_Courses(Course_Code,Course_Name,Credits) VALUES('a','b',0)", "INSERT INTO tbl_Courses(Course_Code,Course_Name,Credits) VALUES('a','b',20)"]),
        T("2.3", "Grades table (two FKs)", "Create tbl_Grades: Grade_ID (PRIMARY KEY), Student_ID and Course_ID (whole numbers, NOT NULL, foreign keys to the two tables), "
          "Exam_Type (text, NOT NULL, DEFAULT 'Final'), Score (whole number, between 0 and 100).",
          "CREATE TABLE tbl_Grades (Grade_ID INTEGER PRIMARY KEY, Student_ID INTEGER NOT NULL, Course_ID INTEGER NOT NULL, Exam_Type TEXT NOT NULL DEFAULT 'Final', "
          "Score INTEGER CHECK (Score BETWEEN 0 AND 100), FOREIGN KEY (Student_ID) REFERENCES tbl_Students(Student_ID), FOREIGN KEY (Course_ID) REFERENCES tbl_Courses(Course_ID));",
          'change', "Two FOREIGN KEY (...) REFERENCES ... lines, separated by a comma.",
          cmp=[PI % 'tbl_Grades', FK % 'tbl_Grades',
               "INSERT INTO tbl_Students(Student_No,Full_Name) VALUES('x','y'); INSERT INTO tbl_Courses(Course_Code,Course_Name,Credits) VALUES('c','n',3); INSERT INTO tbl_Grades(Student_ID,Course_ID,Score) VALUES(1,1,50); SELECT Exam_Type FROM tbl_Grades"],
          err=["INSERT INTO tbl_Grades(Student_ID,Course_ID,Score) VALUES(99,99,50)"]),
        T("2.4", "Enrol students", "Insert these five students with ONE statement (Student_ID, Student_No, Full_Name, Birth_Year, Email):\n"
          "1 S001 Ada Demir 2006 ada@atlas.edu\n2 S002 Berk Aydin 2005 (no e-mail: NULL)\n3 S003 Cem Polat 2006 cem@atlas.edu\n"
          "4 S004 Defne Koc 2004 defne@atlas.edu\n5 S005 Ece Tan 2005 (no e-mail: NULL)",
          "INSERT INTO tbl_Students (Student_ID,Student_No,Full_Name,Birth_Year,Email) VALUES (1,'S001','Ada Demir',2006,'ada@atlas.edu'),(2,'S002','Berk Aydin',2005,NULL),"
          "(3,'S003','Cem Polat',2006,'cem@atlas.edu'),(4,'S004','Defne Koc',2004,'defne@atlas.edu'),(5,'S005','Ece Tan',2005,NULL);",
          'change', "Missing value = NULL (no quotes).", cmp=["SELECT * FROM tbl_Students ORDER BY 1"]),
        T("2.5", "Add courses", "Insert three courses (Course_ID, Course_Code, Course_Name, Credits):\n1 MAT101 Calculus 6\n2 PHY101 Physics 5\n3 CSE101 Programming 4",
          "INSERT INTO tbl_Courses (Course_ID,Course_Code,Course_Name,Credits) VALUES (1,'MAT101','Calculus',6),(2,'PHY101','Physics',5),(3,'CSE101','Programming',4);",
          'change', "", cmp=["SELECT * FROM tbl_Courses ORDER BY 1"]),
        T("2.6", "Enter grades", "Insert six grades (Grade_ID, Student_ID, Course_ID, Exam_Type, Score):\n1 1 1 Midterm 92\n2 1 1 Final 88\n3 2 1 Midterm 55\n4 2 2 Final 62\n5 3 2 Final 78\n6 4 3 Final 70\n"
          "(Student 5 has no grades yet.)",
          "INSERT INTO tbl_Grades (Grade_ID,Student_ID,Course_ID,Exam_Type,Score) VALUES (1,1,1,'Midterm',92),(2,1,1,'Final',88),(3,2,1,'Midterm',55),(4,2,2,'Final',62),(5,3,2,'Final',78),(6,4,3,'Final',70);",
          'change', "", cmp=["SELECT * FROM tbl_Grades ORDER BY 1"]),
        T("2.7", "Curve the midterms", "The midterm was too hard: add 5 points to every MIDTERM score, but no score may go above 100.",
          "UPDATE tbl_Grades SET Score = MIN(Score+5,100) WHERE Exam_Type='Midterm';", 'change',
          "SET Score = MIN(Score + 5, 100) WHERE Exam_Type = 'Midterm'  (or use CASE)", cmp=["SELECT Grade_ID,Score FROM tbl_Grades ORDER BY 1"]),
        T("2.8", "Remove a wrong grade", "Grade 3 was typed for the wrong student. Delete only that grade.",
          "DELETE FROM tbl_Grades WHERE Grade_ID=3;", 'change', "", cmp=["SELECT Grade_ID FROM tbl_Grades ORDER BY 1"]),
        T("2.9", "Top scores", "List Full_Name and Score of every grade of 80 or more, highest score first.",
          "SELECT S.Full_Name, G.Score FROM tbl_Students S JOIN tbl_Grades G ON S.Student_ID=G.Student_ID WHERE G.Score>=80 ORDER BY G.Score DESC;", ord=True,
          h="JOIN the two tables, WHERE Score >= 80, ORDER BY Score DESC"),
        T("2.10", "Pattern + range filter", "Full_Name of students whose e-mail ends with @atlas.edu AND who were born in 2005 or 2006 (use BETWEEN).",
          "SELECT Full_Name FROM tbl_Students WHERE Email LIKE '%@atlas.edu' AND Birth_Year BETWEEN 2005 AND 2006;", h="LIKE '%text' matches anything that ends with text."),
        T("2.11", "Averages with HAVING", "Per student: Full_Name and AvgScore (average of their scores), but only students whose average is 70 or more.",
          "SELECT S.Full_Name, AVG(G.Score) AS AvgScore FROM tbl_Students S JOIN tbl_Grades G ON S.Student_ID=G.Student_ID GROUP BY S.Student_ID, S.Full_Name HAVING AVG(G.Score)>=70;",
          h="The condition on an aggregate goes into HAVING, not WHERE."),
        T("2.12", "Who has no grades?", "Full_Name of students who have no grade at all. A plain JOIN cannot show them: use a LEFT JOIN and look for NULL on the right side.",
          "SELECT S.Full_Name FROM tbl_Students S LEFT JOIN tbl_Grades G ON S.Student_ID=G.Student_ID WHERE G.Grade_ID IS NULL;", h="... LEFT JOIN tbl_Grades G ON ... WHERE G.Grade_ID IS NULL"),
        T("2.13", "Letter grades (CASE)", "For every grade show Full_Name, Score and Letter: A for 90+, B for 80+, C for 70+, otherwise F.",
          "SELECT S.Full_Name, G.Score, CASE WHEN G.Score>=90 THEN 'A' WHEN G.Score>=80 THEN 'B' WHEN G.Score>=70 THEN 'C' ELSE 'F' END AS Letter FROM tbl_Students S JOIN tbl_Grades G ON S.Student_ID=G.Student_ID;",
          h="CASE WHEN cond THEN 'A' WHEN cond THEN 'B' ... ELSE 'F' END AS Letter"),
    ])
