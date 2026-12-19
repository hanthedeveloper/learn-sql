"""One FINAL DEMO per level. Each demo has its OWN empty database (the right panel is cleared first)
and summarises the level. Players can press Ctrl+Enter at any time to see their progress drawn."""
from .base import T, PI, FK

B1 = T("1.B", "FINAL DEMO: Pet Shop",
       "🎮 Mini game. The right panel is cleared: this demo has its own EMPTY database.\n"
       "Write everything in this one editor, top to bottom, and press Ctrl+Enter whenever you want to see what you have built so far.\n"
       "1) CREATE tbl_Owners: Owner_ID (PRIMARY KEY), Owner_Name (text, NOT NULL)\n"
       "2) CREATE tbl_Pets: Pet_ID (PRIMARY KEY), Pet_Name (text, NOT NULL), Age (whole number), Owner_ID (NOT NULL, FOREIGN KEY to tbl_Owners)\n"
       "3) INSERT owners: 1 Ayla, 2 Baris\n"
       "4) INSERT pets (Pet_ID, Pet_Name, Age, Owner_ID): 1 Mochi 3 owner 1 | 2 Pixel 5 owner 1 | 3 Bean 2 owner 2\n"
       "5) UPDATE: Pixel (Pet_ID 2) had a birthday, add 1 to the age\n"
       "6) DELETE: Bean (Pet_ID 3) was adopted away, remove the row",
       "CREATE TABLE tbl_Owners (Owner_ID INTEGER PRIMARY KEY, Owner_Name TEXT NOT NULL);\n"
       "CREATE TABLE tbl_Pets (Pet_ID INTEGER PRIMARY KEY, Pet_Name TEXT NOT NULL, Age INTEGER, Owner_ID INTEGER NOT NULL, FOREIGN KEY (Owner_ID) REFERENCES tbl_Owners(Owner_ID));\n"
       "INSERT INTO tbl_Owners (Owner_ID,Owner_Name) VALUES (1,'Ayla'),(2,'Baris');\n"
       "INSERT INTO tbl_Pets (Pet_ID,Pet_Name,Age,Owner_ID) VALUES (1,'Mochi',3,1),(2,'Pixel',5,1),(3,'Bean',2,2);\n"
       "UPDATE tbl_Pets SET Age=Age+1 WHERE Pet_ID=2;\nDELETE FROM tbl_Pets WHERE Pet_ID=3;",
       'change', "Do the steps one by one and run after each. Do not forget the WHERE in UPDATE and DELETE!", boss=True,
       cmp=[PI % 'tbl_Owners', PI % 'tbl_Pets', FK % 'tbl_Pets', "SELECT * FROM tbl_Owners ORDER BY 1", "SELECT * FROM tbl_Pets ORDER BY 1"],
       err=["INSERT INTO tbl_Pets(Pet_Name,Owner_ID) VALUES('x',99)", "INSERT INTO tbl_Owners(Owner_ID) VALUES(9)"],
       todo=[("CREATE TABLE tbl_Owners", r'CREATE\s+TABLE\s+tbl_Owners'), ("CREATE TABLE tbl_Pets (with a FOREIGN KEY)", r'CREATE\s+TABLE\s+tbl_Pets.*REFERENCES'),
             ("INSERT the owners", r'INSERT\s+INTO\s+tbl_Owners'), ("INSERT the pets", r'INSERT\s+INTO\s+tbl_Pets'),
             ("UPDATE Pixel's age", r'UPDATE\s+tbl_Pets'), ("DELETE Bean", r'DELETE\s+FROM\s+tbl_Pets')])

B2 = T("2.B", "FINAL DEMO: Rooftop Library",
       "🎮 Mini game, new empty database (the right panel is cleared). Write everything in this editor and press Ctrl+Enter whenever you want to look at your progress.\n"
       "1) tbl_Books: Book_ID (PK), Title (text, NOT NULL), Copies (whole number, NOT NULL, CHECK Copies >= 0)\n"
       "2) tbl_Members: Member_ID (PK), Email (text, NOT NULL, UNIQUE)\n"
       "3) tbl_Loans: Loan_ID (PK), Book_ID and Member_ID (NOT NULL, foreign keys), Returned (whole number, NOT NULL, DEFAULT 0)\n"
       "4) INSERT books (Book_ID, Title, Copies): 1 Dune 3 | 2 Emma 1\n"
       "5) INSERT members (Member_ID, Email): 1 a@lib.test | 2 b@lib.test\n"
       "6) INSERT loans (Loan_ID, Book_ID, Member_ID) and let DEFAULT fill Returned: 1 1 1 | 2 2 1\n"
       "7) UPDATE: loan 1 came back (Returned = 1)\n"
       "8) UPDATE: Emma (Book_ID 2) was lent out, Copies - 1\n"
       "9) DELETE: member 2 never borrowed anything, remove them",
       "CREATE TABLE tbl_Books (Book_ID INTEGER PRIMARY KEY, Title TEXT NOT NULL, Copies INTEGER NOT NULL CHECK (Copies>=0));\n"
       "CREATE TABLE tbl_Members (Member_ID INTEGER PRIMARY KEY, Email TEXT NOT NULL UNIQUE);\n"
       "CREATE TABLE tbl_Loans (Loan_ID INTEGER PRIMARY KEY, Book_ID INTEGER NOT NULL, Member_ID INTEGER NOT NULL, Returned INTEGER NOT NULL DEFAULT 0, "
       "FOREIGN KEY (Book_ID) REFERENCES tbl_Books(Book_ID), FOREIGN KEY (Member_ID) REFERENCES tbl_Members(Member_ID));\n"
       "INSERT INTO tbl_Books (Book_ID,Title,Copies) VALUES (1,'Dune',3),(2,'Emma',1);\n"
       "INSERT INTO tbl_Members (Member_ID,Email) VALUES (1,'a@lib.test'),(2,'b@lib.test');\n"
       "INSERT INTO tbl_Loans (Loan_ID,Book_ID,Member_ID) VALUES (1,1,1),(2,2,1);\n"
       "UPDATE tbl_Loans SET Returned=1 WHERE Loan_ID=1;\nUPDATE tbl_Books SET Copies=Copies-1 WHERE Book_ID=2;\nDELETE FROM tbl_Members WHERE Member_ID=2;",
       'change', "Tables first, then data. Parents (books, members) before children (loans).", boss=True,
       cmp=[PI % 'tbl_Books', PI % 'tbl_Members', PI % 'tbl_Loans', FK % 'tbl_Loans', "SELECT * FROM tbl_Books ORDER BY 1",
            "SELECT * FROM tbl_Members ORDER BY 1", "SELECT * FROM tbl_Loans ORDER BY 1"],
       err=["INSERT INTO tbl_Books(Title,Copies) VALUES('x',-1)", "INSERT INTO tbl_Members(Email) VALUES('a@lib.test'); INSERT INTO tbl_Members(Email) VALUES('a@lib.test')",
            "INSERT INTO tbl_Loans(Book_ID,Member_ID) VALUES(99,99)"],
       todo=[("3 CREATE TABLE statements", r'CREATE\s+TABLE\s+tbl_Books.*CREATE\s+TABLE\s+tbl_Members.*CREATE\s+TABLE\s+tbl_Loans'), ("CHECK rule on Copies", r'CHECK'), ("UNIQUE e-mail", r'UNIQUE'),
             ("DEFAULT 0 for Returned", r'DEFAULT\s+0'), ("INSERT books, members and loans", r'INSERT\s+INTO\s+tbl_Books.*INSERT\s+INTO\s+tbl_Members.*INSERT\s+INTO\s+tbl_Loans'),
             ("UPDATE (loan returned, copies - 1)", r'UPDATE\s+tbl_Loans.*UPDATE\s+tbl_Books|UPDATE\s+tbl_Books.*UPDATE\s+tbl_Loans'), ("DELETE member 2", r'DELETE\s+FROM\s+tbl_Members')])

B3 = T("3.B", "FINAL DEMO: Arcade Leaderboard",
       "🎮 Mini game, new empty database (the right panel is cleared). Press Ctrl+Enter whenever you want to see progress. Order matters!\n"
       "1) tbl_Players: Player_ID (PK), Nick (text, NOT NULL, UNIQUE), Best (whole number, NOT NULL, DEFAULT 0)\n"
       "2) tbl_Score_Log: Log_ID (PK), Player_ID (NOT NULL), Old_Best, New_Best (whole numbers)\n"
       "3) TRIGGER trg_Best: AFTER UPDATE OF Best ON tbl_Players, log (Player_ID, Old_Best, New_Best) from OLD / NEW\n"
       "4) INDEX idx_Players_Best on tbl_Players(Best)\n"
       "5) Three UPSERTs into tbl_Players (Nick, Best), each ON CONFLICT(Nick) DO UPDATE SET Best = excluded.Best: zed 50 | amy 80 | zed 70\n"
       "6) VIEW vw_Leaderboard: Nick, Best and Pos = RANK() OVER (ORDER BY Best DESC)",
       "CREATE TABLE tbl_Players (Player_ID INTEGER PRIMARY KEY, Nick TEXT NOT NULL UNIQUE, Best INTEGER NOT NULL DEFAULT 0);\n"
       "CREATE TABLE tbl_Score_Log (Log_ID INTEGER PRIMARY KEY, Player_ID INTEGER NOT NULL, Old_Best INTEGER, New_Best INTEGER);\n"
       "CREATE TRIGGER trg_Best AFTER UPDATE OF Best ON tbl_Players BEGIN INSERT INTO tbl_Score_Log (Player_ID, Old_Best, New_Best) VALUES (OLD.Player_ID, OLD.Best, NEW.Best); END;\n"
       "CREATE INDEX idx_Players_Best ON tbl_Players(Best);\n"
       "INSERT INTO tbl_Players (Nick,Best) VALUES ('zed',50) ON CONFLICT(Nick) DO UPDATE SET Best=excluded.Best;\n"
       "INSERT INTO tbl_Players (Nick,Best) VALUES ('amy',80) ON CONFLICT(Nick) DO UPDATE SET Best=excluded.Best;\n"
       "INSERT INTO tbl_Players (Nick,Best) VALUES ('zed',70) ON CONFLICT(Nick) DO UPDATE SET Best=excluded.Best;\n"
       "CREATE VIEW vw_Leaderboard AS SELECT Nick, Best, RANK() OVER (ORDER BY Best DESC) AS Pos FROM tbl_Players;",
       'change', "Create the trigger BEFORE the upserts, otherwise the log stays empty.", boss=True,
       cmp=[PI % 'tbl_Players', PI % 'tbl_Score_Log', "SELECT * FROM tbl_Players ORDER BY 1", "SELECT * FROM tbl_Score_Log ORDER BY 1",
            "SELECT * FROM vw_Leaderboard ORDER BY Pos, Nick", "SELECT name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%'"],
       err=["INSERT INTO tbl_Players(Nick) VALUES('amy')"],
       todo=[("CREATE both tables", r'CREATE\s+TABLE\s+tbl_Players.*CREATE\s+TABLE\s+tbl_Score_Log'), ("CREATE TRIGGER (OLD / NEW)", r'CREATE\s+TRIGGER.*OLD\..*NEW\.'),
             ("CREATE INDEX idx_Players_Best", r'CREATE\s+INDEX\s+idx_Players_Best'), ("UPSERT (ON CONFLICT) x3", r'ON\s+CONFLICT.*ON\s+CONFLICT.*ON\s+CONFLICT'),
             ("CREATE VIEW with RANK() OVER", r'CREATE\s+VIEW\s+vw_Leaderboard.*RANK\s*\(\s*\)\s*OVER')])

BOSSES = [B1, B2, B3]
