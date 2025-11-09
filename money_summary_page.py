from datetime import date
import tkinter as tk
from tkinter import ttk, messagebox


class MoneySummaryPage(ttk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self._build_ui()
        self.refresh_summary()

    def _build_ui(self):
        title = ttk.Label(self, text="Gestione Monetaria", style="Title.TLabel")
        title.pack(anchor="w", padx=10, pady=(10, 5))

        filter_frame = ttk.Frame(self)
        filter_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(filter_frame, text="Dal:").pack(side="left")
        self.from_var = tk.StringVar(value=date.today().replace(day=1).isoformat())
        ttk.Entry(filter_frame, textvariable=self.from_var, width=12).pack(side="left", padx=5)
        ttk.Label(filter_frame, text="Al:").pack(side="left")
        self.to_var = tk.StringVar(value=date.today().isoformat())
        ttk.Entry(filter_frame, textvariable=self.to_var, width=12).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Aggiorna", command=self.refresh_summary).pack(side="left", padx=5)

        summary_frame = ttk.LabelFrame(self, text="Riepilogo")
        summary_frame.pack(fill="x", padx=10, pady=5)

        self.sales_var = tk.StringVar()
        self.margin_var = tk.StringVar()
        self.employees_var = tk.StringVar()
        self.profit_var = tk.StringVar()

        ttk.Label(summary_frame, textvariable=self.sales_var, font=("Segoe UI", 12)).pack(anchor="w", padx=10, pady=5)
        ttk.Label(summary_frame, textvariable=self.margin_var, font=("Segoe UI", 12)).pack(anchor="w", padx=10, pady=5)
        ttk.Label(summary_frame, textvariable=self.employees_var, font=("Segoe UI", 12)).pack(anchor="w", padx=10, pady=5)
        ttk.Label(summary_frame, textvariable=self.profit_var, font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=10, pady=5)

    def refresh_summary(self):
        start = self.from_var.get().strip()
        end = self.to_var.get().strip()
        if not start or not end:
            messagebox.showerror("Errore", "Inserire date valide")
            return
        total_sales, _ = self.db.get_sales_summary(start, end)
        margin = self.db.get_margin_summary(start, end)
        employees_cost = self.db.get_employee_costs(start, end)
        profit = margin - employees_cost
        self.sales_var.set(f"Totale vendite: € {total_sales:.2f}")
        self.margin_var.set(f"Margine lordo stimato: € {margin:.2f}")
        self.employees_var.set(f"Costo dipendenti: € {employees_cost:.2f}")
        self.profit_var.set(f"Profitto stimato: € {profit:.2f}")
