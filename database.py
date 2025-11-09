import os
import sqlite3
from datetime import date

DB_PATH = os.path.join(os.path.dirname(__file__), "data.db")


class DatabaseManager:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._enable_foreign_keys()
        self._initialize()

    def _enable_foreign_keys(self):
        self.conn.execute("PRAGMA foreign_keys = ON")

    def _initialize(self):
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category_id INTEGER,
                sku TEXT,
                price REAL NOT NULL,
                cost REAL,
                FOREIGN KEY(category_id) REFERENCES categories(id) ON DELETE SET NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0,
                location TEXT,
                min_quantity INTEGER DEFAULT 0,
                FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                product_id INTEGER,
                quantity INTEGER,
                unit_price REAL,
                total_amount REAL,
                note TEXT,
                FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE SET NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT,
                hourly_rate REAL,
                active INTEGER DEFAULT 1
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS work_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER,
                date TEXT,
                hours_worked REAL,
                FOREIGN KEY(employee_id) REFERENCES employees(id) ON DELETE CASCADE
            )
            """
        )
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_inventory_product ON inventory(product_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_sales_product ON sales(product_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_worklogs_employee ON work_logs(employee_id)")
        self.conn.commit()
        self._seed_example_data()

    def _seed_example_data(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM categories")
        if cursor.fetchone()[0] > 0:
            return

        categories = [
            ("Proteine in polvere", "Polveri proteiche per frullati"),
            ("Barrette", "Snack proteici"),
            ("Integratori", "Integratori vari"),
        ]
        cursor.executemany(
            "INSERT INTO categories (name, description) VALUES (?, ?)", categories
        )
        products = [
            ("Proteine Whey Vanilla", 1, "SKU-001", 29.99, 12.0),
            ("Proteine Whey Chocolate", 1, "SKU-002", 31.5, 13.5),
            ("Barretta Proteica Peanut", 2, "SKU-101", 2.5, 1.1),
            ("Creatina Monoidrata", 3, "SKU-201", 19.99, 7.0),
        ]
        cursor.executemany(
            "INSERT INTO products (name, category_id, sku, price, cost) VALUES (?, ?, ?, ?, ?)",
            products,
        )
        inventory = [
            (1, 50, "Magazzino A", 20),
            (2, 35, "Magazzino A", 15),
            (3, 120, "Negozio", 30),
            (4, 15, "Magazzino B", 10),
        ]
        cursor.executemany(
            "INSERT INTO inventory (product_id, quantity, location, min_quantity) VALUES (?, ?, ?, ?)",
            inventory,
        )
        employees = [
            ("Mario Rossi", "Vendite", 15.0, 1),
            ("Luca Bianchi", "Magazziniere", 12.0, 1),
        ]
        cursor.executemany(
            "INSERT INTO employees (name, role, hourly_rate, active) VALUES (?, ?, ?, ?)",
            employees,
        )
        work_logs = [
            (1, str(date.today()), 6.5),
            (2, str(date.today()), 7.0),
        ]
        cursor.executemany(
            "INSERT INTO work_logs (employee_id, date, hours_worked) VALUES (?, ?, ?)",
            work_logs,
        )
        sales = [
            (str(date.today()), 1, 3, 29.99, 89.97, "Vendita in negozio"),
            (str(date.today()), 3, 10, 2.5, 25.0, "Cliente fisso"),
            (str(date.today()), 2, 2, 31.5, 63.0, None),
        ]
        cursor.executemany(
            "INSERT INTO sales (date, product_id, quantity, unit_price, total_amount, note) VALUES (?, ?, ?, ?, ?, ?)",
            sales,
        )
        self.conn.commit()

    def fetchall(self, query: str, params: tuple = ()):  # helper
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchall()

    def fetchone(self, query: str, params: tuple = ()):  # helper
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchone()

    def execute(self, query: str, params: tuple = ()):  # helper
        cur = self.conn.cursor()
        cur.execute(query, params)
        self.conn.commit()
        return cur

    # Category operations
    def get_categories(self, search: str = ""):
        if search:
            return self.fetchall(
                "SELECT * FROM categories WHERE name LIKE ? ORDER BY name",
                (f"%{search}%",),
            )
        return self.fetchall("SELECT * FROM categories ORDER BY name")

    def add_category(self, name: str, description: str = ""):
        self.execute(
            "INSERT INTO categories (name, description) VALUES (?, ?)",
            (name.strip(), description.strip() or None),
        )

    def update_category(self, category_id: int, name: str, description: str = ""):
        self.execute(
            "UPDATE categories SET name = ?, description = ? WHERE id = ?",
            (name.strip(), description.strip() or None, category_id),
        )

    def delete_category(self, category_id: int):
        self.execute("UPDATE products SET category_id = NULL WHERE category_id = ?", (category_id,))
        self.execute("DELETE FROM categories WHERE id = ?", (category_id,))

    # Product operations
    def get_products(self, search: str = ""):
        if search:
            return self.fetchall(
                """
                SELECT p.*, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.name LIKE ? OR IFNULL(p.sku, '') LIKE ?
                ORDER BY p.name
                """,
                (f"%{search}%", f"%{search}%"),
            )
        return self.fetchall(
            """
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            ORDER BY p.name
            """
        )

    def add_product(self, name, category_id, sku, price, cost):
        self.execute(
            "INSERT INTO products (name, category_id, sku, price, cost) VALUES (?, ?, ?, ?, ?)",
            (
                name.strip(),
                category_id if category_id else None,
                sku.strip() or None,
                float(price),
                float(cost) if cost not in ("", None) else None,
            ),
        )

    def update_product(self, product_id, name, category_id, sku, price, cost):
        self.execute(
            "UPDATE products SET name = ?, category_id = ?, sku = ?, price = ?, cost = ? WHERE id = ?",
            (
                name.strip(),
                category_id if category_id else None,
                sku.strip() or None,
                float(price),
                float(cost) if cost not in ("", None) else None,
                product_id,
            ),
        )

    def delete_product(self, product_id):
        self.execute("DELETE FROM products WHERE id = ?", (product_id,))

    def get_product(self, product_id):
        return self.fetchone("SELECT * FROM products WHERE id = ?", (product_id,))

    # Inventory operations
    def get_inventory(self, search: str = ""):
        base_query = (
            """
            SELECT i.*, p.name as product_name
            FROM inventory i
            JOIN products p ON i.product_id = p.id
            """
        )
        params = []
        if search:
            base_query += " WHERE p.name LIKE ?"
            params.append(f"%{search}%")
        base_query += " ORDER BY p.name"
        return self.fetchall(base_query, tuple(params))

    def get_inventory_by_product(self, product_id):
        return self.fetchone("SELECT * FROM inventory WHERE product_id = ?", (product_id,))

    def set_inventory(self, product_id, quantity, location, min_quantity):
        existing = self.get_inventory_by_product(product_id)
        if existing:
            self.execute(
                "UPDATE inventory SET quantity = ?, location = ?, min_quantity = ? WHERE product_id = ?",
                (int(quantity), location.strip() or None, int(min_quantity or 0), product_id),
            )
        else:
            self.execute(
                "INSERT INTO inventory (product_id, quantity, location, min_quantity) VALUES (?, ?, ?, ?)",
                (product_id, int(quantity), location.strip() or None, int(min_quantity or 0)),
            )

    def adjust_inventory(self, product_id, delta):
        existing = self.get_inventory_by_product(product_id)
        if existing:
            new_quantity = (existing["quantity"] or 0) + int(delta)
            if new_quantity < 0:
                new_quantity = 0
            self.execute("UPDATE inventory SET quantity = ? WHERE product_id = ?", (new_quantity, product_id))
        else:
            self.execute(
                "INSERT INTO inventory (product_id, quantity) VALUES (?, ?)",
                (product_id, max(int(delta), 0)),
            )

    # Sales operations
    def add_sale(self, sale_date, product_id, quantity, unit_price, total_amount, note):
        self.execute(
            """
            INSERT INTO sales (date, product_id, quantity, unit_price, total_amount, note)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                sale_date,
                product_id,
                int(quantity),
                float(unit_price),
                float(total_amount),
                note.strip() or None,
            ),
        )
        self.adjust_inventory(product_id, -int(quantity))

    def get_sales(self, start_date=None, end_date=None, product_id=None):
        query = (
            """
            SELECT s.*, p.name as product_name
            FROM sales s
            LEFT JOIN products p ON s.product_id = p.id
            WHERE 1=1
            """
        )
        params = []
        if start_date:
            query += " AND date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND date <= ?"
            params.append(end_date)
        if product_id:
            query += " AND product_id = ?"
            params.append(product_id)
        query += " ORDER BY date DESC"
        return self.fetchall(query, tuple(params))

    def delete_sale(self, sale_id):
        self.execute("DELETE FROM sales WHERE id = ?", (sale_id,))

    # Employee operations
    def get_employees(self, include_inactive=True, search=""):
        query = "SELECT * FROM employees"
        params = []
        conditions = []
        if not include_inactive:
            conditions.append("active = 1")
        if search:
            conditions.append("name LIKE ?")
            params.append(f"%{search}%")
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY name"
        return self.fetchall(query, tuple(params))

    def add_employee(self, name, role, hourly_rate, active=True):
        self.execute(
            "INSERT INTO employees (name, role, hourly_rate, active) VALUES (?, ?, ?, ?)",
            (
                name.strip(),
                role.strip() or None,
                float(hourly_rate) if hourly_rate not in ("", None) else None,
                1 if active else 0,
            ),
        )

    def update_employee(self, employee_id, name, role, hourly_rate, active=True):
        self.execute(
            "UPDATE employees SET name = ?, role = ?, hourly_rate = ?, active = ? WHERE id = ?",
            (
                name.strip(),
                role.strip() or None,
                float(hourly_rate) if hourly_rate not in ("", None) else None,
                1 if active else 0,
                employee_id,
            ),
        )

    def delete_employee(self, employee_id):
        self.execute("DELETE FROM employees WHERE id = ?", (employee_id,))

    def toggle_employee_active(self, employee_id):
        employee = self.fetchone("SELECT active FROM employees WHERE id = ?", (employee_id,))
        if employee:
            new_status = 0 if employee["active"] else 1
            self.execute("UPDATE employees SET active = ? WHERE id = ?", (new_status, employee_id))

    def add_work_log(self, employee_id, date_str, hours):
        self.execute(
            "INSERT INTO work_logs (employee_id, date, hours_worked) VALUES (?, ?, ?)",
            (employee_id, date_str, float(hours)),
        )

    def get_work_logs(self, employee_id=None, start_date=None, end_date=None):
        query = "SELECT wl.*, e.name as employee_name, e.hourly_rate FROM work_logs wl JOIN employees e ON wl.employee_id = e.id WHERE 1=1"
        params = []
        if employee_id:
            query += " AND employee_id = ?"
            params.append(employee_id)
        if start_date:
            query += " AND date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND date <= ?"
            params.append(end_date)
        query += " ORDER BY date DESC"
        return self.fetchall(query, tuple(params))

    # Dashboard metrics
    def get_sales_summary(self, start_date, end_date):
        row = self.fetchone(
            "SELECT IFNULL(SUM(total_amount),0) as total_sales, COUNT(*) as sales_count FROM sales WHERE date BETWEEN ? AND ?",
            (start_date, end_date),
        )
        return row["total_sales"], row["sales_count"]

    def get_sales_over_time(self, start_date, end_date):
        return self.fetchall(
            """
            SELECT date, IFNULL(SUM(total_amount),0) as total
            FROM sales
            WHERE date BETWEEN ? AND ?
            GROUP BY date
            ORDER BY date
            """,
            (start_date, end_date),
        )

    def get_top_products(self, start_date, end_date, limit=5):
        return self.fetchall(
            """
            SELECT p.name, IFNULL(SUM(s.quantity),0) as qty
            FROM sales s
            JOIN products p ON s.product_id = p.id
            WHERE s.date BETWEEN ? AND ?
            GROUP BY p.id
            ORDER BY qty DESC
            LIMIT ?
            """,
            (start_date, end_date, limit),
        )

    def get_low_stock(self):
        return self.fetchall(
            """
            SELECT p.name, i.quantity, i.min_quantity
            FROM inventory i
            JOIN products p ON i.product_id = p.id
            WHERE i.quantity <= IFNULL(i.min_quantity, 0)
            ORDER BY i.quantity ASC
            """
        )

    def get_sales_by_category(self, start_date, end_date):
        return self.fetchall(
            """
            SELECT IFNULL(c.name, 'Senza categoria') as category, IFNULL(SUM(s.total_amount),0) as total
            FROM sales s
            LEFT JOIN products p ON s.product_id = p.id
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE s.date BETWEEN ? AND ?
            GROUP BY category
            ORDER BY total DESC
            """,
            (start_date, end_date),
        )

    def get_margin_summary(self, start_date, end_date):
        row = self.fetchone(
            """
            SELECT IFNULL(SUM((s.unit_price - IFNULL(p.cost,0)) * s.quantity), 0) as margin
            FROM sales s
            LEFT JOIN products p ON s.product_id = p.id
            WHERE s.date BETWEEN ? AND ?
            """,
            (start_date, end_date),
        )
        return row["margin"] if row else 0.0

    def get_employee_costs(self, start_date, end_date):
        row = self.fetchone(
            """
            SELECT IFNULL(SUM(w.hours_worked * IFNULL(e.hourly_rate,0)),0) as total
            FROM work_logs w
            JOIN employees e ON w.employee_id = e.id
            WHERE w.date BETWEEN ? AND ?
            """,
            (start_date, end_date),
        )
        return row["total"] if row else 0.0

    def close(self):
        self.conn.close()
