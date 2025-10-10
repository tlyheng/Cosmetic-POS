# db.py
import sqlite3
import hashlib
from contextlib import contextmanager
from datetime import datetime

DB_PATH = "pos.db"

class DatabaseManager:
    def __init__(self, path: str = DB_PATH):
        self.path = path
        self._init_database()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.path)
        try:
            conn.execute("PRAGMA foreign_keys = ON;")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_database(self):
        with self.connect() as conn:
            cur = conn.cursor()
            
            # User table for authentication
            cur.execute("""
            CREATE TABLE IF NOT EXISTS User(
                userid INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin','cashier'))
            );""")
            
            # Product table
            cur.execute("""
            CREATE TABLE IF NOT EXISTS Product(
                productid INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT,
                barcode TEXT UNIQUE,
                price REAL NOT NULL,
                stock INTEGER NOT NULL DEFAULT 0
            );""")
            
            # Customer table
            cur.execute("""
            CREATE TABLE IF NOT EXISTS Customer(
                customerid INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                phone TEXT UNIQUE,
                email TEXT
            );""")
            
            # Sale table
            cur.execute("""
            CREATE TABLE IF NOT EXISTS Sale(
                saleid INTEGER PRIMARY KEY,
                saledate TEXT NOT NULL,
                customerid INTEGER,
                total REAL NOT NULL,
                paid REAL NOT NULL,
                change REAL NOT NULL,
                FOREIGN KEY(customerid) REFERENCES Customer(customerid)
                    ON UPDATE CASCADE ON DELETE SET NULL
            );""")
            
            # SaleItem table
            cur.execute("""
            CREATE TABLE IF NOT EXISTS SaleItem(
                saleitemid INTEGER PRIMARY KEY,
                saleid INTEGER NOT NULL,
                productid INTEGER NOT NULL,
                qty INTEGER NOT NULL,
                unitprice REAL NOT NULL,
                line_total REAL NOT NULL,
                FOREIGN KEY(saleid) REFERENCES Sale(saleid)
                    ON UPDATE CASCADE ON DELETE CASCADE,
                FOREIGN KEY(productid) REFERENCES Product(productid)
                    ON UPDATE CASCADE ON DELETE RESTRICT
            );""")
            
            # Create default users if no users exist
            count = cur.execute("SELECT COUNT(*) FROM User;").fetchone()[0]
            if count == 0:
                admin_hash = hashlib.sha256("admin123".encode()).hexdigest()
                cashier_hash = hashlib.sha256("cashier123".encode()).hexdigest()
                cur.execute(
                    "INSERT INTO User(username, password_hash, role) VALUES(?,?,?);",
                    ("admin", admin_hash, "admin")
                )
                cur.execute(
                    "INSERT INTO User(username, password_hash, role) VALUES(?,?,?);",
                    ("cashier", cashier_hash, "cashier")
                )

    def query_all(self, sql: str, params: tuple = ()):
        with self.connect() as conn:
            return conn.execute(sql, params).fetchall()

    def execute(self, sql: str, params: tuple = ()):
        with self.connect() as conn:
            cur = conn.execute(sql, params)
            return cur.lastrowid

    # Auth operations
    def authenticate(self, username: str, password: str):
        """Returns (userid, username, role) if valid, None if invalid"""
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        rows = self.query_all(
            "SELECT userid, username, role FROM User WHERE username=? AND password_hash=?;",
            (username, password_hash)
        )
        return rows[0] if rows else None

    # Product operations
    def list_products(self):
        return self.query_all("SELECT productid, name, category, barcode, price, stock FROM Product ORDER BY productid DESC;")

    def add_product(self, name, category, barcode, price, stock):
        return self.execute(
            "INSERT INTO Product(name, category, barcode, price, stock) VALUES(?,?,?,?,?);",
            (name, category, barcode, price, stock),
        )

    def update_product(self, productid, name, category, barcode, price, stock):
        self.execute(
            "UPDATE Product SET name=?, category=?, barcode=?, price=?, stock=? WHERE productid=?;",
            (name, category, barcode, price, stock, productid),
        )

    def delete_product(self, productid):
        self.execute("DELETE FROM Product WHERE productid=?;", (productid,))

    # Customer operations
    def list_customers(self):
        return self.query_all("SELECT customerid, name, phone, email FROM Customer ORDER BY customerid DESC;")

    def add_customer(self, name, phone, email):
        return self.execute(
            "INSERT INTO Customer(name, phone, email) VALUES(?,?,?);",
            (name, phone, email),
        )

    def update_customer(self, customerid, name, phone, email):
        self.execute(
            "UPDATE Customer SET name=?, phone=?, email=? WHERE customerid=?;",
            (name, phone, email, customerid),
        )

    def delete_customer(self, customerid):
        self.execute("DELETE FROM Customer WHERE customerid=?;", (customerid,))

    # POS operations
    def find_product_by_barcode(self, barcode):
        rows = self.query_all(
            "SELECT productid, name, category, barcode, price, stock FROM Product WHERE barcode=?;",
            (barcode,),
        )
        return rows[0] if rows else None

    def checkout(self, items, customerid, paid):
        with self.connect() as conn:
            cur = conn.cursor()
            # Check stock availability
            for it in items:
                pid, qty = it["productid"], it["qty"]
                row = cur.execute("SELECT stock FROM Product WHERE productid=?;", (pid,)).fetchone()
                if not row or row[0] < qty:
                    raise ValueError("Insufficient stock for product {}".format(pid))
            
            # Calculate totals
            subtotal = sum(it["qty"] * it["unitprice"] for it in items)
            total = round(subtotal, 2)
            if paid < total:
                raise ValueError("Paid amount is less than total")
            change = round(paid - total, 2)

            # Insert sale
            saleid = cur.execute(
                "INSERT INTO Sale(saledate, customerid, total, paid, change) VALUES(?,?,?,?,?);",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), customerid, total, paid, change)
            ).lastrowid

            # Insert sale items and update stock
            for it in items:
                line_total = round(it["qty"] * it["unitprice"], 2)
                cur.execute(
                    "INSERT INTO SaleItem(saleid, productid, qty, unitprice, line_total) VALUES(?,?,?,?,?);",
                    (saleid, it["productid"], it["qty"], it["unitprice"], line_total)
                )
                cur.execute(
                    "UPDATE Product SET stock = stock - ? WHERE productid=?;",
                    (it["qty"], it["productid"])
                )
            return saleid, total, change

    # Dashboard / Report queries
    def dashboard_metrics(self, fromdate: str, todate: str):
        """Returns (total_revenue, total_sales, total_items_sold)"""
        revenue_sales = self.query_all("""
            SELECT 
                COALESCE(SUM(total), 0) as revenue,
                COUNT(*) as sales
            FROM Sale
            WHERE date(saledate) BETWEEN ? AND ?;
        """, (fromdate, todate))
        
        items_sold = self.query_all("""
            SELECT COALESCE(SUM(si.qty), 0) as total_items
            FROM SaleItem si
            JOIN Sale s ON si.saleid = s.saleid
            WHERE date(s.saledate) BETWEEN ? AND ?;
        """, (fromdate, todate))
        
        revenue, sales = revenue_sales[0] if revenue_sales else (0, 0)
        total_items = items_sold[0][0] if items_sold else 0
        
        return (revenue, sales, total_items)

    def dashboard_sales_detail(self, fromdate: str, todate: str):
        """Returns list of (saleid, saledate, total)"""
        return self.query_all("""
            SELECT saleid, saledate, total
            FROM Sale
            WHERE date(saledate) BETWEEN ? AND ?
            ORDER BY saledate DESC;
        """, (fromdate, todate))

    def dashboard_product_breakdown(self, fromdate: str, todate: str):
        """Returns list of (product_name, total_qty_sold)"""
        return self.query_all("""
            SELECT p.name, SUM(si.qty) as qty_sold
            FROM SaleItem si
            JOIN Sale s ON si.saleid = s.saleid
            JOIN Product p ON si.productid = p.productid
            WHERE date(s.saledate) BETWEEN ? AND ?
            GROUP BY p.productid, p.name
            ORDER BY qty_sold DESC;
        """, (fromdate, todate))

    def low_stock(self, threshold: int = 5):
        return self.query_all("""
            SELECT productid, name, stock FROM Product
            WHERE stock <= ?
            ORDER BY stock ASC;
        """, (threshold,))
