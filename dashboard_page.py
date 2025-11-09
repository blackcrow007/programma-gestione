from datetime import date, timedelta
import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class DashboardPage(ttk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self._build_ui()
        self.refresh_dashboard()

    def _build_ui(self):
        title = ttk.Label(self, text="Dashboard", style="Title.TLabel")
        title.pack(anchor="w", padx=10, pady=(10, 5))

        filter_frame = ttk.Frame(self)
        filter_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(filter_frame, text="Dal").pack(side="left")
        self.from_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.from_var, width=12).pack(side="left", padx=5)
        ttk.Label(filter_frame, text="Al").pack(side="left")
        self.to_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.to_var, width=12).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Aggiorna", command=self.refresh_dashboard).pack(side="left", padx=5)

        default_start, default_end = self._default_range()
        self.from_var.set(default_start)
        self.to_var.set(default_end)

        metrics_frame = ttk.LabelFrame(self, text="Metriche")
        metrics_frame.pack(fill="x", padx=10, pady=5)
        self.total_sales_var = tk.StringVar()
        self.sales_count_var = tk.StringVar()
        ttk.Label(metrics_frame, textvariable=self.total_sales_var, font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        ttk.Label(metrics_frame, textvariable=self.sales_count_var, font=("Segoe UI", 12, "bold")).grid(row=0, column=1, sticky="w", padx=10, pady=5)

        top_frame = ttk.Frame(self)
        top_frame.pack(fill="both", expand=True, padx=10, pady=5)

        left_frame = ttk.Frame(top_frame)
        left_frame.pack(side="left", fill="both", expand=True)

        charts_notebook = ttk.Notebook(left_frame)
        charts_notebook.pack(fill="both", expand=True)

        self.sales_figure = Figure(figsize=(5, 3), dpi=100)
        self.sales_ax = self.sales_figure.add_subplot(111)
        self.sales_canvas = FigureCanvasTkAgg(self.sales_figure, master=charts_notebook)
        sales_frame = ttk.Frame(charts_notebook)
        self.sales_canvas.get_tk_widget().pack(fill="both", expand=True)
        charts_notebook.add(sales_frame, text="Vendite nel tempo")
        self.sales_canvas.get_tk_widget().pack(in_=sales_frame, fill="both", expand=True)

        self.category_figure = Figure(figsize=(5, 3), dpi=100)
        self.category_ax = self.category_figure.add_subplot(111)
        self.category_canvas = FigureCanvasTkAgg(self.category_figure, master=charts_notebook)
        category_frame = ttk.Frame(charts_notebook)
        self.category_canvas.get_tk_widget().pack(in_=category_frame, fill="both", expand=True)
        charts_notebook.add(category_frame, text="Vendite per categoria")

        right_frame = ttk.Frame(top_frame)
        right_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))

        low_stock_frame = ttk.LabelFrame(right_frame, text="Allerta scorte")
        low_stock_frame.pack(fill="both", expand=True, pady=(0, 5))
        columns = ("product", "qty", "min")
        self.low_stock_tree = ttk.Treeview(low_stock_frame, columns=columns, show="headings", height=6)
        for col, text in zip(columns, ["Prodotto", "Disponibili", "Minimo"]):
            self.low_stock_tree.heading(col, text=text)
            self.low_stock_tree.column(col, width=110, anchor="center")
        self.low_stock_tree.pack(fill="both", expand=True)

        top_products_frame = ttk.LabelFrame(right_frame, text="Top Prodotti")
        top_products_frame.pack(fill="both", expand=True)
        self.top_products_tree = ttk.Treeview(top_products_frame, columns=("name", "qty"), show="headings", height=5)
        self.top_products_tree.heading("name", text="Prodotto")
        self.top_products_tree.heading("qty", text="Qt vendute")
        self.top_products_tree.column("name", width=150)
        self.top_products_tree.column("qty", width=80, anchor="center")
        self.top_products_tree.pack(fill="both", expand=True)

        suggestion_frame = ttk.LabelFrame(self, text="Suggerimenti")
        suggestion_frame.pack(fill="x", padx=10, pady=5)
        self.suggestion_text = tk.Text(suggestion_frame, height=3, wrap="word")
        self.suggestion_text.pack(fill="x", padx=5, pady=5)
        self.suggestion_text.configure(state="disabled")

    def _default_range(self):
        today = date.today()
        start = today.replace(day=1)
        return start.isoformat(), today.isoformat()

    def _parse_dates(self):
        start = self.from_var.get().strip()
        end = self.to_var.get().strip()
        if not start or not end:
            messagebox.showerror("Intervallo non valido", "Inserire date valide (YYYY-MM-DD)")
            return None, None
        return start, end

    def refresh_dashboard(self):
        start, end = self._parse_dates()
        if not start or not end:
            return
        total_sales, sales_count = self.db.get_sales_summary(start, end)
        self.total_sales_var.set(f"Totale vendite: € {total_sales:.2f}")
        self.sales_count_var.set(f"Numero vendite: {sales_count}")

        self._update_sales_chart(start, end)
        self._update_category_chart(start, end)
        self._update_low_stock()
        self._update_top_products(start, end)
        self._update_suggestions()

    def _update_sales_chart(self, start, end):
        self.sales_ax.clear()
        data = self.db.get_sales_over_time(start, end)
        if data:
            dates = [row["date"] for row in data]
            totals = [row["total"] for row in data]
            self.sales_ax.bar(dates, totals, color="#4e79a7")
            self.sales_ax.set_ylabel("Vendite (€)")
            self.sales_ax.set_xticklabels(dates, rotation=45, ha="right")
        else:
            self.sales_ax.text(0.5, 0.5, "Nessun dato", ha="center", va="center")
        self.sales_ax.set_title("Vendite giornaliere")
        self.sales_figure.tight_layout()
        self.sales_canvas.draw()

    def _update_category_chart(self, start, end):
        self.category_ax.clear()
        data = self.db.get_sales_by_category(start, end)
        if data:
            labels = [row["category"] for row in data]
            totals = [row["total"] for row in data]
            self.category_ax.pie(totals, labels=labels, autopct="%1.1f%%")
        else:
            self.category_ax.text(0.5, 0.5, "Nessun dato", ha="center", va="center")
        self.category_ax.set_title("Vendite per categoria")
        self.category_figure.tight_layout()
        self.category_canvas.draw()

    def _update_low_stock(self):
        for item in self.low_stock_tree.get_children():
            self.low_stock_tree.delete(item)
        for row in self.db.get_low_stock():
            self.low_stock_tree.insert("", "end", values=(row["name"], row["quantity"], row["min_quantity"]))

    def _update_top_products(self, start, end):
        for item in self.top_products_tree.get_children():
            self.top_products_tree.delete(item)
        for row in self.db.get_top_products(start, end):
            self.top_products_tree.insert("", "end", values=(row["name"], row["qty"]))

    def _update_suggestions(self):
        suggestions = []
        low_stock = list(self.db.get_low_stock())
        if low_stock:
            suggestions.append(
                "Attenzione: scorte basse per "
                + ", ".join(f"{row['name']} ({row['quantity']})" for row in low_stock[:3])
            )
        top_categories = self.db.get_sales_by_category(self.from_var.get(), self.to_var.get())
        if top_categories:
            best = top_categories[0]
            suggestions.append(f"Le vendite maggiori sono nella categoria {best['category']}. Considera promozioni mirate.")
        top_products = self.db.get_top_products(self.from_var.get(), self.to_var.get(), limit=1)
        if top_products and low_stock:
            top_name = top_products[0]["name"]
            for row in low_stock:
                if row["name"] == top_name:
                    suggestions.append(f"{top_name} vende bene ma ha scorte basse: riordina subito!")
                    break
        if not suggestions:
            suggestions.append("Tutto sotto controllo. Continua così!")

        self.suggestion_text.configure(state="normal")
        self.suggestion_text.delete("1.0", tk.END)
        self.suggestion_text.insert(tk.END, "\n".join(suggestions))
        self.suggestion_text.configure(state="disabled")
