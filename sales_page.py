from datetime import date
import tkinter as tk
from tkinter import ttk, messagebox


class SalesPage(ttk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self._build_ui()
        self.refresh_tree()

    def _build_ui(self):
        title = ttk.Label(self, text="Vendite", style="Title.TLabel")
        title.pack(anchor="w", padx=10, pady=(10, 5))

        form_frame = ttk.LabelFrame(self, text="Nuova vendita")
        form_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(form_frame, text="Data (YYYY-MM-DD):").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.date_var = tk.StringVar(value=date.today().isoformat())
        ttk.Entry(form_frame, textvariable=self.date_var, width=15).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Prodotto:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
        self.product_var = tk.StringVar()
        self.product_combo = ttk.Combobox(form_frame, textvariable=self.product_var, state="readonly", width=25)
        self.product_combo.grid(row=0, column=3, padx=5, pady=5)
        self.product_combo.bind("<<ComboboxSelected>>", self._on_product_selected)

        ttk.Label(form_frame, text="Quantità:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.quantity_var = tk.StringVar(value="1")
        qty_entry = ttk.Entry(form_frame, textvariable=self.quantity_var, width=10)
        qty_entry.grid(row=1, column=1, padx=5, pady=5)
        qty_entry.bind("<KeyRelease>", lambda e: self._update_total())

        ttk.Label(form_frame, text="Prezzo unitario:").grid(row=1, column=2, sticky="e", padx=5, pady=5)
        self.unit_price_var = tk.StringVar(value="0.0")
        unit_entry = ttk.Entry(form_frame, textvariable=self.unit_price_var, width=10)
        unit_entry.grid(row=1, column=3, padx=5, pady=5)
        unit_entry.bind("<KeyRelease>", lambda e: self._update_total())

        ttk.Label(form_frame, text="Totale:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.total_var = tk.StringVar(value="0.0")
        ttk.Entry(form_frame, textvariable=self.total_var, width=10).grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Nota:").grid(row=2, column=2, sticky="e", padx=5, pady=5)
        self.note_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.note_var, width=25).grid(row=2, column=3, padx=5, pady=5)

        ttk.Button(form_frame, text="Salva", command=self.save_sale).grid(row=3, column=3, sticky="e", padx=5, pady=5)

        filter_frame = ttk.LabelFrame(self, text="Filtri")
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Dal:").grid(row=0, column=0, padx=5, pady=5)
        self.filter_from = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.filter_from, width=12).grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(filter_frame, text="Al:").grid(row=0, column=2, padx=5, pady=5)
        self.filter_to = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.filter_to, width=12).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(filter_frame, text="Prodotto:").grid(row=0, column=4, padx=5, pady=5)
        self.filter_product = tk.StringVar()
        self.filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_product, state="readonly", width=20)
        self.filter_combo.grid(row=0, column=5, padx=5, pady=5)
        ttk.Button(filter_frame, text="Applica", command=self.refresh_tree).grid(row=0, column=6, padx=5, pady=5)

        columns = ("date", "product", "quantity", "unit_price", "total", "note")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=12)
        headings = ["Data", "Prodotto", "Quantità", "Prezzo", "Totale", "Nota"]
        widths = [100, 200, 80, 80, 80, 200]
        anchors = ["center", "w", "center", "e", "e", "w"]
        for col, text, width, anchor in zip(columns, headings, widths, anchors):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor=anchor)
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        summary_frame = ttk.Frame(self)
        summary_frame.pack(fill="x", padx=10, pady=5)
        self.summary_total = tk.StringVar(value="Totale vendite: € 0.00")
        self.summary_count = tk.StringVar(value="Numero vendite: 0")
        ttk.Label(summary_frame, textvariable=self.summary_total).pack(side="left", padx=5)
        ttk.Label(summary_frame, textvariable=self.summary_count).pack(side="left", padx=15)

        self._load_products()

    def _load_products(self):
        products = self.db.get_products()
        names = [p["name"] for p in products]
        current_product = self.product_var.get()
        current_filter = self.filter_product.get()
        self.product_combo.configure(values=names)
        self.filter_combo.configure(values=["(Tutti)"] + names)
        if current_product in names:
            self.product_combo.set(current_product)
        elif names:
            self.product_combo.current(0)
        if current_filter in names or current_filter == "(Tutti)":
            if current_filter:
                self.filter_combo.set(current_filter)
        else:
            self.filter_combo.current(0 if names else -1)
        self._on_product_selected()

    def _on_product_selected(self, event=None):
        product_name = self.product_var.get() or (self.product_combo['values'][0] if self.product_combo['values'] else "")
        if not product_name:
            return
        for product in self.db.get_products():
            if product["name"] == product_name:
                self.unit_price_var.set(f"{product['price']:.2f}")
                self._update_total()
                break

    def _update_total(self):
        try:
            qty = int(self.quantity_var.get())
            price = float(self.unit_price_var.get())
            self.total_var.set(f"{qty * price:.2f}")
        except ValueError:
            pass

    def save_sale(self):
        date_str = self.date_var.get().strip()
        product_name = self.product_var.get().strip()
        if not date_str or not product_name:
            messagebox.showerror("Errore", "Compilare data e prodotto")
            return
        try:
            qty = int(self.quantity_var.get())
            price = float(self.unit_price_var.get())
            total = float(self.total_var.get())
        except ValueError:
            messagebox.showerror("Errore", "Inserire valori numerici validi")
            return
        product_id = None
        for product in self.db.get_products():
            if product["name"] == product_name:
                product_id = product["id"]
                break
        if not product_id:
            messagebox.showerror("Errore", "Prodotto non trovato")
            return
        note = self.note_var.get()
        self.db.add_sale(date_str, product_id, qty, price, total, note)
        messagebox.showinfo("Salvato", "Vendita registrata")
        self.refresh_tree()
        self._update_total()

    def refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        start = self.filter_from.get().strip() or None
        end = self.filter_to.get().strip() or None
        product_filter = self.filter_product.get()
        product_id = None
        if product_filter and product_filter != "(Tutti)":
            for product in self.db.get_products():
                if product["name"] == product_filter:
                    product_id = product["id"]
                    break
        sales = self.db.get_sales(start, end, product_id)
        total_amount = 0
        for sale in sales:
            total_amount += sale["total_amount"] or 0
            self.tree.insert(
                "",
                "end",
                values=(
                    sale["date"],
                    sale["product_name"] or "",
                    sale["quantity"],
                    f"{sale['unit_price']:.2f}" if sale["unit_price"] else "",
                    f"{sale['total_amount']:.2f}" if sale["total_amount"] else "",
                    sale["note"] or "",
                ),
            )
        self.summary_total.set(f"Totale vendite: € {total_amount:.2f}")
        self.summary_count.set(f"Numero vendite: {len(sales)}")
        self._load_products()
