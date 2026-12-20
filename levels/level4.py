import sqlite3
from .base import T, PI, FK


def _json_ok():
    try:
        sqlite3.connect(':memory:').execute("SELECT json_extract('{\"a\":1}','$.a')")
        return True
    except Exception:
        return False


LEVEL = dict(
    name="Pixel Market", tag="Your first real job",
    story="You got the job! Pixel Market is an online shop and today is your first day. Real databases are messy: customers are duplicated, "
          "stock must never go wrong, nobody deletes data for good and the boss wants monthly reports yesterday. "
          "This level is the SQL a hired developer or analyst really uses every week: a 4-table shop schema, soft deletes, reports with dates, "
          "top-N-per-group, data cleaning, transactions, pagination, hierarchies and JSON.",
    note="SCHEMA:  many-to-many = a table in the middle (tbl_Order_Items) with PRIMARY KEY (Order_ID, Product_ID) - a key made of TWO columns.\n"
         "SOFT DELETE: ALTER TABLE t ADD Is_Active INTEGER NOT NULL DEFAULT 1;  then UPDATE ... SET Is_Active = 0 (real shops almost never DELETE).\n"
         "DATES:   YEAR(d), MONTH(d)   (or strftime('%Y', d)).     MONEY: SUM(Qty * Unit_Price).\n"
         "TOP-N PER GROUP: WITH ranked AS (SELECT ..., ROW_NUMBER() OVER (PARTITION BY g ORDER BY x DESC) AS rn FROM ...) SELECT ... WHERE rn = 1\n"
         "CLEANING: LOWER(TRIM(x)); find copies with GROUP BY ... HAVING COUNT(*) > 1;  DELETE ... WHERE id NOT IN (SELECT MIN(id) ... GROUP BY ...)\n"
         "TRANSACTION: BEGIN TRANSACTION; ...several commands...; COMMIT;   (ROLLBACK; would undo them all)    INSERT INTO t (cols) SELECT ... FROM ...;\n"
         "PAGES:   ORDER BY name LIMIT 2 OFFSET 2    (page 2 with 2 rows per page)\n"
         "TREE:    WITH RECURSIVE org AS (SELECT ... WHERE Manager_ID IS NULL  UNION ALL  SELECT ... FROM tbl_Staff S JOIN org O ON S.Manager_ID = O.Staff_ID) SELECT ... FROM org;\n"
         "JSON:    json_extract(Payload, '$.key')",
    tasks=[
        T("4.1", "BUILD: the shop schema (4 tables)",
          "Design the shop database with ONE script. Parents first:\n"
          "1) tbl_Customers: Customer_ID (PRIMARY KEY), Email (text, NOT NULL, UNIQUE), Full_Name (text, NOT NULL), Country (text, NOT NULL, DEFAULT 'TR')\n"
          "2) tbl_Products: Product_ID (PRIMARY KEY), Product_Name (text, NOT NULL), Category (text, NOT NULL), Price (REAL, NOT NULL, must be > 0), Stock (whole number, NOT NULL, DEFAULT 0, never below 0)\n"
          "3) tbl_Orders: Order_ID (PRIMARY KEY), Customer_ID (NOT NULL, foreign key to tbl_Customers), Order_Date (text, NOT NULL), Status (text, NOT NULL, DEFAULT 'paid')\n"
          "4) tbl_Order_Items: Order_ID (NOT NULL, foreign key to tbl_Orders), Product_ID (NOT NULL, foreign key to tbl_Products), Qty (whole number, NOT NULL, must be > 0), "
          "Unit_Price (REAL, NOT NULL), and the PRIMARY KEY is the PAIR (Order_ID, Product_ID): the same product cannot appear twice in one order.",
          "CREATE TABLE tbl_Customers (Customer_ID INTEGER PRIMARY KEY, Email TEXT NOT NULL UNIQUE, Full_Name TEXT NOT NULL, Country TEXT NOT NULL DEFAULT 'TR');\n"
          "CREATE TABLE tbl_Products (Product_ID INTEGER PRIMARY KEY, Product_Name TEXT NOT NULL, Category TEXT NOT NULL, Price REAL NOT NULL CHECK (Price>0), Stock INTEGER NOT NULL DEFAULT 0 CHECK (Stock>=0));\n"
          "CREATE TABLE tbl_Orders (Order_ID INTEGER PRIMARY KEY, Customer_ID INTEGER NOT NULL, Order_Date TEXT NOT NULL, Status TEXT NOT NULL DEFAULT 'paid', FOREIGN KEY (Customer_ID) REFERENCES tbl_Customers(Customer_ID));\n"
          "CREATE TABLE tbl_Order_Items (Order_ID INTEGER NOT NULL, Product_ID INTEGER NOT NULL, Qty INTEGER NOT NULL CHECK (Qty>0), Unit_Price REAL NOT NULL, PRIMARY KEY (Order_ID, Product_ID), "
          "FOREIGN KEY (Order_ID) REFERENCES tbl_Orders(Order_ID), FOREIGN KEY (Product_ID) REFERENCES tbl_Products(Product_ID));",
          'change', "tbl_Order_Items ends with:  PRIMARY KEY (Order_ID, Product_ID), FOREIGN KEY (...) REFERENCES ..., FOREIGN KEY (...) REFERENCES ...   |   CHECK (Price > 0), CHECK (Stock >= 0), CHECK (Qty > 0)",
          cmp=[PI % 'tbl_Customers', PI % 'tbl_Products', PI % 'tbl_Orders', PI % 'tbl_Order_Items', FK % 'tbl_Orders', FK % 'tbl_Order_Items',
               "INSERT INTO tbl_Customers(Email,Full_Name) VALUES('x','y'); INSERT INTO tbl_Products(Product_Name,Category,Price) VALUES('p','c',5); "
               "INSERT INTO tbl_Orders(Customer_ID,Order_Date) VALUES(1,'2026-01-01'); SELECT C.Country, P.Stock, O.Status FROM tbl_Customers C, tbl_Products P, tbl_Orders O"],
          err=["INSERT INTO tbl_Customers(Email,Full_Name) VALUES('e1','a'); INSERT INTO tbl_Customers(Email,Full_Name) VALUES('e1','b')",
               "INSERT INTO tbl_Products(Product_Name,Category,Price) VALUES('p','c',0)",
               "INSERT INTO tbl_Products(Product_Name,Category,Price,Stock) VALUES('p','c',5,-1)",
               "INSERT INTO tbl_Orders(Customer_ID,Order_Date) VALUES(99,'2026-01-01')",
               "INSERT INTO tbl_Customers(Customer_ID,Email,Full_Name) VALUES(901,'e2','a'); INSERT INTO tbl_Products(Product_ID,Product_Name,Category,Price) VALUES(901,'p','c',5); "
               "INSERT INTO tbl_Orders(Order_ID,Customer_ID,Order_Date) VALUES(901,901,'2026-01-01'); INSERT INTO tbl_Order_Items(Order_ID,Product_ID,Qty,Unit_Price) VALUES(901,901,0,5)",
               "INSERT INTO tbl_Customers(Customer_ID,Email,Full_Name) VALUES(900,'e3','a'); INSERT INTO tbl_Products(Product_ID,Product_Name,Category,Price) VALUES(900,'p','c',5); "
               "INSERT INTO tbl_Orders(Order_ID,Customer_ID,Order_Date) VALUES(900,900,'2026-01-01'); INSERT INTO tbl_Order_Items(Order_ID,Product_ID,Qty,Unit_Price) VALUES(900,900,1,5); "
               "INSERT INTO tbl_Order_Items(Order_ID,Product_ID,Qty,Unit_Price) VALUES(900,900,1,5)"]),
        T("4.2", "SEED: the first real data (4 INSERTs)",
          "Four INSERT statements, parents first. Real data is messy: type customer 5's e-mail EXACTLY, with capital letters and a space at the end: 'Mia@Pixel.test '\n"
          "Customers (Customer_ID, Email, Full_Name, Country):\n1 ayse@pixel.test Ayse Yildiz TR | 2 mehmet@pixel.test Mehmet Kaya TR | 3 sara@pixel.test Sara Lopez ES | 4 john@pixel.test John Miller US | "
          "5 'Mia@Pixel.test ' Mia Chen CN | 6 mia@pixel.test Mia Chen CN | 7 old@pixel.test Old Timer TR\n"
          "Products (Product_ID, Product_Name, Category, Price, Stock):\n1 Pixel Mouse Accessories 25 40 | 2 Pixel Keyboard Accessories 60 15 | 3 Pixel Monitor Displays 300 5 | "
          "4 Retro Game Pack Games 20 100 | 5 Space Quest Games 35 50 | 6 Desk Lamp Home 18 0\n"
          "Orders (Order_ID, Customer_ID, Order_Date, Status):\n1 1 2026-01-05 paid | 2 1 2026-02-10 paid | 3 2 2026-01-20 paid | 4 3 2026-02-14 cancelled | 5 3 2026-03-02 paid | "
          "6 4 2026-03-15 paid | 7 2 2026-03-20 paid | 8 5 2026-03-28 paid\n"
          "Order_Items (Order_ID, Product_ID, Qty, Unit_Price):\n1 1 2 25 | 1 4 1 20 | 2 3 1 300 | 3 2 1 60 | 3 5 2 35 | 4 4 3 20 | 5 5 1 35 | 5 1 1 25 | 6 3 1 300 | 6 2 1 60 | 7 4 2 20 | 7 5 1 35 | 8 1 3 25",
          "INSERT INTO tbl_Customers (Customer_ID,Email,Full_Name,Country) VALUES (1,'ayse@pixel.test','Ayse Yildiz','TR'),(2,'mehmet@pixel.test','Mehmet Kaya','TR'),(3,'sara@pixel.test','Sara Lopez','ES'),"
          "(4,'john@pixel.test','John Miller','US'),(5,'Mia@Pixel.test ','Mia Chen','CN'),(6,'mia@pixel.test','Mia Chen','CN'),(7,'old@pixel.test','Old Timer','TR');\n"
          "INSERT INTO tbl_Products (Product_ID,Product_Name,Category,Price,Stock) VALUES (1,'Pixel Mouse','Accessories',25,40),(2,'Pixel Keyboard','Accessories',60,15),(3,'Pixel Monitor','Displays',300,5),"
          "(4,'Retro Game Pack','Games',20,100),(5,'Space Quest','Games',35,50),(6,'Desk Lamp','Home',18,0);\n"
          "INSERT INTO tbl_Orders (Order_ID,Customer_ID,Order_Date,Status) VALUES (1,1,'2026-01-05','paid'),(2,1,'2026-02-10','paid'),(3,2,'2026-01-20','paid'),(4,3,'2026-02-14','cancelled'),"
          "(5,3,'2026-03-02','paid'),(6,4,'2026-03-15','paid'),(7,2,'2026-03-20','paid'),(8,5,'2026-03-28','paid');\n"
          "INSERT INTO tbl_Order_Items (Order_ID,Product_ID,Qty,Unit_Price) VALUES (1,1,2,25),(1,4,1,20),(2,3,1,300),(3,2,1,60),(3,5,2,35),(4,4,3,20),(5,5,1,35),(5,1,1,25),(6,3,1,300),(6,2,1,60),"
          "(7,4,2,20),(7,5,1,35),(8,1,3,25);",
          'change', "Order matters: customers + products, then orders, then order items (foreign keys).",
          cmp=["SELECT * FROM tbl_Customers ORDER BY 1", "SELECT * FROM tbl_Products ORDER BY 1", "SELECT * FROM tbl_Orders ORDER BY 1", "SELECT * FROM tbl_Order_Items ORDER BY 1,2"]),
        T("4.3", "EDIT: soft delete and restock",
          "Three edits:\n1) Add a column Is_Active (whole number, NOT NULL, DEFAULT 1) to tbl_Customers.\n"
          "2) Customer 7 (Old Timer) left the shop. Do NOT delete the row (old reports need it): set Is_Active to 0.\n"
          "3) The Games category sold well: add 50 to the Stock of every product in the 'Games' category.",
          "ALTER TABLE tbl_Customers ADD Is_Active INTEGER NOT NULL DEFAULT 1;\nUPDATE tbl_Customers SET Is_Active=0 WHERE Customer_ID=7;\nUPDATE tbl_Products SET Stock=Stock+50 WHERE Category='Games';",
          'change', "ALTER TABLE ... ADD col type NOT NULL DEFAULT 1;   UPDATE ... SET Is_Active = 0 WHERE ...;   UPDATE ... SET Stock = Stock + 50 WHERE Category = 'Games';",
          cmp=[PI % 'tbl_Customers', "SELECT Customer_ID,Is_Active FROM tbl_Customers ORDER BY 1", "SELECT Product_ID,Stock FROM tbl_Products ORDER BY 1"]),
        T("4.4", "Order totals (money = Qty x Price)", "For every order show Order_ID and Total: the sum of Qty * Unit_Price of its items. Order by Order_ID.",
          "SELECT Order_ID, SUM(Qty*Unit_Price) AS Total FROM tbl_Order_Items GROUP BY Order_ID ORDER BY Order_ID;", ord=True, h="SUM(Qty * Unit_Price) ... GROUP BY Order_ID"),
        T("4.5", "Monthly revenue (dates)", "Revenue per month, ignoring CANCELLED orders: Yr, Mo and Revenue (sum of Qty * Unit_Price). Oldest month first.",
          "SELECT YEAR(O.Order_Date) AS Yr, MONTH(O.Order_Date) AS Mo, SUM(I.Qty*I.Unit_Price) AS Revenue FROM tbl_Orders O JOIN tbl_Order_Items I ON I.Order_ID=O.Order_ID "
          "WHERE O.Status<>'cancelled' GROUP BY YEAR(O.Order_Date), MONTH(O.Order_Date) ORDER BY Yr, Mo;", ord=True,
          h="JOIN orders with items, WHERE Status <> 'cancelled', GROUP BY YEAR(Order_Date), MONTH(Order_Date)"),
        T("4.6", "Best product per category (top-N per group)", "For every category show its best product by revenue (cancelled orders ignored): Category, Product_Name and Revenue. "
          "Use a CTE and ROW_NUMBER() OVER (PARTITION BY Category ORDER BY Revenue DESC), then keep position 1.",
          "WITH rev AS (SELECT P.Category, P.Product_Name, SUM(I.Qty*I.Unit_Price) AS Revenue FROM tbl_Products P JOIN tbl_Order_Items I ON I.Product_ID=P.Product_ID "
          "JOIN tbl_Orders O ON O.Order_ID=I.Order_ID WHERE O.Status<>'cancelled' GROUP BY P.Category, P.Product_Name), "
          "ranked AS (SELECT Category, Product_Name, Revenue, ROW_NUMBER() OVER (PARTITION BY Category ORDER BY Revenue DESC) AS rn FROM rev) "
          "SELECT Category, Product_Name, Revenue FROM ranked WHERE rn=1;",
          h="Step 1 (CTE rev): revenue per product. Step 2 (CTE ranked): add ROW_NUMBER. Step 3: WHERE rn = 1"),
        T("4.7", "Customer value (LEFT JOIN + COALESCE)", "For every ACTIVE customer (Is_Active = 1) show Customer_ID, Full_Name and Spent (sum of Qty * Unit_Price of non-cancelled orders, 0 if none). "
          "Biggest spender first. Customers without orders must still appear.",
          "SELECT C.Customer_ID, C.Full_Name, COALESCE(SUM(I.Qty*I.Unit_Price),0) AS Spent FROM tbl_Customers C LEFT JOIN tbl_Orders O ON O.Customer_ID=C.Customer_ID AND O.Status<>'cancelled' "
          "LEFT JOIN tbl_Order_Items I ON I.Order_ID=O.Order_ID WHERE C.Is_Active=1 GROUP BY C.Customer_ID, C.Full_Name ORDER BY Spent DESC;", ord=True,
          h="Two LEFT JOINs (customers -> orders -> items). The Status condition goes into the ON part of the first one."),
        T("4.8", "Find the duplicates", "Real data is dirty. List the e-mails that exist more than once when you ignore capital letters and spaces: Email (cleaned with LOWER and TRIM) and Copies (how many rows).",
          "SELECT LOWER(TRIM(Email)) AS Email, COUNT(*) AS Copies FROM tbl_Customers GROUP BY LOWER(TRIM(Email)) HAVING COUNT(*)>1;",
          h="GROUP BY LOWER(TRIM(Email)) HAVING COUNT(*) > 1"),
        T("4.9", "CLEAN: remove duplicates, normalize e-mails",
          "Two steps, in this order:\n1) Delete the duplicate customers: keep only the row with the LOWEST Customer_ID of every cleaned e-mail (LOWER + TRIM). The deleted rows have no orders, so the foreign key is fine.\n"
          "2) Then rewrite every e-mail as LOWER(TRIM(Email)).\n(If you do step 2 first the UNIQUE rule will stop you: that is why the order matters.)",
          "DELETE FROM tbl_Customers WHERE Customer_ID NOT IN (SELECT MIN(Customer_ID) FROM tbl_Customers GROUP BY LOWER(TRIM(Email)));\nUPDATE tbl_Customers SET Email=LOWER(TRIM(Email));",
          'change', "DELETE FROM tbl_Customers WHERE Customer_ID NOT IN (SELECT MIN(Customer_ID) FROM tbl_Customers GROUP BY LOWER(TRIM(Email)));  then  UPDATE tbl_Customers SET Email = LOWER(TRIM(Email));",
          cmp=["SELECT Customer_ID, Email FROM tbl_Customers ORDER BY 1"]),
        T("4.10", "Sell safely (TRANSACTION)", "Customer 2 buys 2 x Space Quest (Product 5). Do it in ONE transaction, so that either everything happens or nothing does:\n"
          "BEGIN TRANSACTION, then 1) insert order 9 for customer 2 (date '2026-04-01', status 'paid'), 2) insert its item: Order 9, Product 5, Qty 2 and the product's CURRENT Price as Unit_Price "
          "(use INSERT ... SELECT, do not type the number), 3) reduce the Stock of product 5 by 2, then COMMIT.",
          "BEGIN TRANSACTION;\nINSERT INTO tbl_Orders (Order_ID, Customer_ID, Order_Date, Status) VALUES (9, 2, '2026-04-01', 'paid');\n"
          "INSERT INTO tbl_Order_Items (Order_ID, Product_ID, Qty, Unit_Price) SELECT 9, Product_ID, 2, Price FROM tbl_Products WHERE Product_ID=5;\n"
          "UPDATE tbl_Products SET Stock=Stock-2 WHERE Product_ID=5;\nCOMMIT;",
          'change', "BEGIN TRANSACTION; ... ; COMMIT;     INSERT INTO t (cols) SELECT 9, Product_ID, 2, Price FROM tbl_Products WHERE Product_ID = 5;",
          cmp=["SELECT * FROM tbl_Orders WHERE Order_ID=9", "SELECT * FROM tbl_Order_Items WHERE Order_ID=9", "SELECT Product_ID, Stock FROM tbl_Products ORDER BY 1"],
          must=[(r'\bBEGIN\b', "Start with BEGIN TRANSACTION; so the three steps belong together."), (r'\bCOMMIT\b', "Finish with COMMIT; to save the transaction.")]),
        T("4.11", "Page 2 (pagination)", "The admin screen shows 2 active customers per page, sorted by Full_Name. Show PAGE 2: Full_Name of the 3rd and 4th active customer (Is_Active = 1) in alphabetical order.",
          "SELECT Full_Name FROM tbl_Customers WHERE Is_Active=1 ORDER BY Full_Name LIMIT 2 OFFSET 2;", ord=True, h="ORDER BY Full_Name LIMIT 2 OFFSET 2   (skip 2 rows, then take 2)"),
        T("4.12", "Who reports to whom? (recursive CTE)", "tbl_Staff (Staff_ID, Staff_Name, Manager_ID) is a company tree. The CEO has Manager_ID NULL. "
          "Show Staff_Name and Level of every person: CEO = level 1, people reporting to the CEO = 2, and so on. Use WITH RECURSIVE.",
          "WITH RECURSIVE org AS (SELECT Staff_ID, Staff_Name, 1 AS Level FROM tbl_Staff WHERE Manager_ID IS NULL UNION ALL "
          "SELECT S.Staff_ID, S.Staff_Name, O.Level+1 FROM tbl_Staff S JOIN org O ON S.Manager_ID=O.Staff_ID) SELECT Staff_Name, Level FROM org;",
          setup="CREATE TABLE tbl_Staff (Staff_ID INTEGER PRIMARY KEY, Staff_Name TEXT NOT NULL, Manager_ID INTEGER); "
                "INSERT INTO tbl_Staff VALUES (1,'Dana',NULL),(2,'Eli',1),(3,'Fay',1),(4,'Gus',2),(5,'Hana',2),(6,'Ivo',4);",
          h="Anchor: WHERE Manager_ID IS NULL (level 1). Recursive part: JOIN tbl_Staff S with org O ON S.Manager_ID = O.Staff_ID, Level + 1."),
    ] + ([T("4.13", "Data inside a column (JSON)", "tbl_Events keeps a JSON text in Payload, like {\"user\":\"ayse\",\"action\":\"login\",\"ms\":120}. "
          "Show Who (the user) and Ms of every event whose action is 'buy'. Use json_extract(Payload, '$.key').",
          "SELECT json_extract(Payload,'$.user') AS Who, json_extract(Payload,'$.ms') AS Ms FROM tbl_Events WHERE json_extract(Payload,'$.action')='buy';",
          setup="CREATE TABLE tbl_Events (Event_ID INTEGER PRIMARY KEY, Payload TEXT); "
                "INSERT INTO tbl_Events VALUES (1,'{\"user\":\"ayse\",\"action\":\"login\",\"ms\":120}'),(2,'{\"user\":\"john\",\"action\":\"buy\",\"ms\":340}'),(3,'{\"user\":\"ayse\",\"action\":\"buy\",\"ms\":95}');",
          h="json_extract(Payload, '$.action') = 'buy'")] if _json_ok() else []))
