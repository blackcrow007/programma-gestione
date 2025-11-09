import os
import csv
import tkinter as tk
from tkinter import ttk, messagebox

from database import DatabaseManager
from dashboard_page import DashboardPage
from categories_page import CategoriesPage
from products_page import ProductsPage
from inventory_page import InventoryPage
from sales_page import SalesPage
from employees_page import EmployeesPage
from money_summary_page import MoneySummaryPage


class ProteinManagerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Protein Business Manager")
        self.geometry("1200x750")
        self.db = DatabaseManager()
        self._configure_style()
        self._create_menu()
        self._create_notebook()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _configure_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def _create_menu(self):
        menubar = tk.Menu(self)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Esporta dati", command=self.export_all_to_csv)
        file_menu.add_separator()
        file_menu.add_command(label="Esci", command=self.on_close)
        menubar.add_cascade(label="File", menu=file_menu)

        export_menu = tk.Menu(menubar, tearoff=0)
        export_menu.add_command(label="Esporta tutto", command=self.export_all_to_csv)
        menubar.add_cascade(label="Export", menu=export_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Informazioni", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.config(menu=menubar)

    def _create_notebook(self):
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        self.dashboard_page = DashboardPage(notebook, self.db)
        notebook.add(self.dashboard_page, text="Dashboard")

        self.categories_page = CategoriesPage(notebook, self.db)
        notebook.add(self.categories_page, text="Categorie")

        self.products_page = ProductsPage(notebook, self.db)
        notebook.add(self.products_page, text="Prodotti")

        self.inventory_page = InventoryPage(notebook, self.db)
        notebook.add(self.inventory_page, text="Magazzino")

        self.sales_page = SalesPage(notebook, self.db)
        notebook.add(self.sales_page, text="Vendite")

        self.employees_page = EmployeesPage(notebook, self.db)
        notebook.add(self.employees_page, text="Dipendenti")

        self.money_summary_page = MoneySummaryPage(notebook, self.db)
        notebook.add(self.money_summary_page, text="Monetario")

    def export_all_to_csv(self):
        exports_dir = os.path.join(os.path.dirname(__file__), "exports")
        os.makedirs(exports_dir, exist_ok=True)
        tables = {
            "categories": ["id", "name", "description"],
            "products": ["id", "name", "category_id", "sku", "price", "cost"],
            "inventory": ["id", "product_id", "quantity", "location", "min_quantity"],
            "sales": ["id", "date", "product_id", "quantity", "unit_price", "total_amount", "note"],
            "employees": ["id", "name", "role", "hourly_rate", "active"],
            "work_logs": ["id", "employee_id", "date", "hours_worked"],
        }
        for table, headers in tables.items():
            rows = self.db.fetchall(f"SELECT {', '.join(headers)} FROM {table}")
            file_path = os.path.join(exports_dir, f"{table}.csv")
            with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(headers)
                for row in rows:
                    writer.writerow([row[h] for h in headers])
        messagebox.showinfo("Esportazione completata", f"File salvati in {exports_dir}")

    def show_about(self):
        messagebox.showinfo(
            "Protein Business Manager",
            "Gestione completa per piccoli negozi di integratori.\nVersione 1.0",
        )

    def on_close(self):
        if messagebox.askokcancel("Chiudi", "Vuoi uscire dall'applicazione?"):
            self.db.close()
            self.destroy()


def main():
    app = ProteinManagerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
