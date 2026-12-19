from .base import T, PI, FK

LEVEL = dict(
    name="Neon Noodles", tag="Work smarter, not harder",
    story="Neon Noodles is a late-night ramen delivery startup. You already write SQL without thinking, so this level is about the tools "
          "that make the code shorter, safer and faster: upserts, CTEs, window functions, views, indexes and triggers. "
          "(The boring basics still show up: you build the tables first.)",
    note="UPSERT:   INSERT ... VALUES (...) ON CONFLICT(col) DO UPDATE SET col = excluded.col;\n"
         "CTE:      WITH name AS (SELECT ...) SELECT ... FROM name;   (a named sub-query you can reuse)\n"
         "WINDOW:   ROW_NUMBER() OVER (PARTITION BY a ORDER BY b DESC)   - ranks rows without collapsing them\n"
         "VIEW / INDEX:  CREATE VIEW v AS ...;  CREATE INDEX idx ON t(col);\n"
         "TRIGGER:  CREATE TRIGGER n AFTER UPDATE OF col ON t BEGIN ...; END;   uses OLD.col and NEW.col",
    tasks=[
        T("3.1", "Customers table", "Create tbl_Customers: Customer_ID (PRIMARY KEY), Email (text, NOT NULL, UNIQUE), Full_Name (text, NOT NULL).",
          "CREATE TABLE tbl_Customers (Customer_ID INTEGER PRIMARY KEY, Email TEXT NOT NULL UNIQUE, Full_Name TEXT NOT NULL);", 'change', "",
          cmp=[PI % 'tbl_Customers'], err=["INSERT INTO tbl_Customers(Email,Full_Name) VALUES('a','b'); INSERT INTO tbl_Customers(Email,Full_Name) VALUES('a','c')"]),
        T("3.2", "Orders table", "Create tbl_Orders: Order_ID (PRIMARY KEY), Customer_ID (NOT NULL, foreign key to tbl_Customers), Total (REAL, NOT NULL, must be > 0), "
          "Status (text, NOT NULL, DEFAULT 'new'), Created_At (text, DEFAULT CURRENT_TIMESTAMP).",
          "CREATE TABLE tbl_Orders (Order_ID INTEGER PRIMARY KEY, Customer_ID INTEGER NOT NULL, Total REAL NOT NULL CHECK (Total>0), Status TEXT NOT NULL DEFAULT 'new', "
          "Created_At TEXT DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (Customer_ID) REFERENCES tbl_Customers(Customer_ID));", 'change', "",
          cmp=[PI % 'tbl_Orders', FK % 'tbl_Orders',
               "INSERT INTO tbl_Customers VALUES(1,'a','b'); INSERT INTO tbl_Orders(Customer_ID,Total) VALUES(1,5); SELECT Status, Created_At IS NOT NULL FROM tbl_Orders"],
          err=["INSERT INTO tbl_Orders(Customer_ID,Total) VALUES(99,5)", "INSERT INTO tbl_Customers VALUES(1,'a','b'); INSERT INTO tbl_Orders(Customer_ID,Total) VALUES(1,-5)"]),
        T("3.3", "Seed the data", "Two INSERT statements (separated by ;).\nCustomers (Customer_ID, Email, Full_Name): 1 neo@mail.test Neo | 2 trin@mail.test Trinity | 3 morph@mail.test Morpheus\n"
          "Orders (Order_ID, Customer_ID, Total, Status): 1 1 40 done | 2 1 25 done | 3 2 60 done | 4 2 15 cancelled | 5 3 30 new | 6 1 55 new | 7 3 20 done",
          "INSERT INTO tbl_Customers (Customer_ID,Email,Full_Name) VALUES (1,'neo@mail.test','Neo'),(2,'trin@mail.test','Trinity'),(3,'morph@mail.test','Morpheus');\n"
          "INSERT INTO tbl_Orders (Order_ID,Customer_ID,Total,Status) VALUES (1,1,40,'done'),(2,1,25,'done'),(3,2,60,'done'),(4,2,15,'cancelled'),(5,3,30,'new'),(6,1,55,'new'),(7,3,20,'done');",
          'change', "Customers first, then orders (the foreign key needs the customer to exist).",
          cmp=["SELECT * FROM tbl_Customers ORDER BY 1", "SELECT Order_ID,Customer_ID,Total,Status FROM tbl_Orders ORDER BY 1"]),
        T("3.4", "Upsert", "Neo changed his name. In ONE statement: insert the customer with Email 'neo@mail.test' and Full_Name 'Thomas Neo'; "
          "if that e-mail already exists, update the name instead of failing.",
          "INSERT INTO tbl_Customers (Email, Full_Name) VALUES ('neo@mail.test','Thomas Neo') ON CONFLICT(Email) DO UPDATE SET Full_Name=excluded.Full_Name;",
          'change', "... ON CONFLICT(Email) DO UPDATE SET Full_Name = excluded.Full_Name;", cmp=["SELECT * FROM tbl_Customers ORDER BY 1"]),
        T("3.5", "Big spenders (CTE)", "Ignoring cancelled orders, find customers whose total spending is ABOVE the average customer spending. Show Full_Name and Spent. "
          "Use a CTE for the per-customer totals so you can reuse it.",
          "WITH spend AS (SELECT Customer_ID, SUM(Total) AS Spent FROM tbl_Orders WHERE Status<>'cancelled' GROUP BY Customer_ID) "
          "SELECT C.Full_Name, S.Spent FROM spend S JOIN tbl_Customers C ON C.Customer_ID=S.Customer_ID WHERE S.Spent > (SELECT AVG(Spent) FROM spend);",
          h="WITH spend AS (SELECT ... GROUP BY Customer_ID) SELECT ... FROM spend ... WHERE Spent > (SELECT AVG(Spent) FROM spend)"),
        T("3.6", "Rank inside a group (window)", "For every order show Order_ID, Customer_ID, Total and Pos: the position of the order among that customer's orders, biggest Total = 1. "
          "Do not collapse rows: use a window function.",
          "SELECT Order_ID, Customer_ID, Total, ROW_NUMBER() OVER (PARTITION BY Customer_ID ORDER BY Total DESC) AS Pos FROM tbl_Orders;",
          h="ROW_NUMBER() OVER (PARTITION BY Customer_ID ORDER BY Total DESC) AS Pos"),
        T("3.7", "Reusable report (VIEW)", "Create view vw_CustomerSpend with Customer_ID, Full_Name and Spent (sum of non-cancelled orders, 0 if none). Every customer must appear.",
          "CREATE VIEW vw_CustomerSpend AS SELECT C.Customer_ID, C.Full_Name, COALESCE(SUM(O.Total),0) AS Spent FROM tbl_Customers C LEFT JOIN tbl_Orders O ON O.Customer_ID=C.Customer_ID AND O.Status<>'cancelled' GROUP BY C.Customer_ID, C.Full_Name;",
          'change', "LEFT JOIN, and put the Status condition in the ON part. COALESCE(x,0) turns NULL into 0.", cmp=["SELECT * FROM vw_CustomerSpend ORDER BY 1"]),
        T("3.8", "Speed it up (INDEX)", "Orders are always searched by customer. Create an index named idx_Orders_Customer on tbl_Orders(Customer_ID).",
          "CREATE INDEX idx_Orders_Customer ON tbl_Orders(Customer_ID);", 'change', "CREATE INDEX name ON table(column);",
          cmp=["SELECT name,tbl_name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%'"]),
        T("3.9", "Audit table", "Create tbl_Order_Log for status changes: Log_ID (PRIMARY KEY), Order_ID (whole number, NOT NULL), Old_Status (text), New_Status (text), "
          "Changed_At (text, DEFAULT CURRENT_TIMESTAMP).",
          "CREATE TABLE tbl_Order_Log (Log_ID INTEGER PRIMARY KEY, Order_ID INTEGER NOT NULL, Old_Status TEXT, New_Status TEXT, Changed_At TEXT DEFAULT CURRENT_TIMESTAMP);",
          'change', "", cmp=[PI % 'tbl_Order_Log']),
        T("3.10", "Automatic audit (TRIGGER)", "Never write log rows by hand again. Create trigger trg_Order_Status: AFTER UPDATE OF Status ON tbl_Orders, "
          "it inserts (Order_ID, Old_Status, New_Status) into tbl_Order_Log using OLD and NEW.",
          "CREATE TRIGGER trg_Order_Status AFTER UPDATE OF Status ON tbl_Orders BEGIN INSERT INTO tbl_Order_Log (Order_ID, Old_Status, New_Status) VALUES (OLD.Order_ID, OLD.Status, NEW.Status); END;",
          'change', "CREATE TRIGGER name AFTER UPDATE OF col ON table BEGIN INSERT ...; END;",
          cmp=["UPDATE tbl_Orders SET Status='done' WHERE Order_ID IN (5,6); SELECT Order_ID,Old_Status,New_Status FROM tbl_Order_Log ORDER BY 1"]),
    ])
