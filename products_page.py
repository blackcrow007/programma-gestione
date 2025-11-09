import tkinter as tk
from tkinter import ttk, messagebox


class ProductsPage(ttk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self._build_ui()
        self.refresh_tree()

    def _build_ui(self):
        title = ttk.Label(self, text="Prodotti", style="Title.TLabel")
        title.pack(anchor="w", padx=10, pady=(10, 5))

        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(top_frame, text="Ricerca:").pack(side="left")
        self.search_var = tk.StringVar()
        entry = ttk.Entry(top_frame, textvariable=self.search_var)
        entry.pack(side="left", fill="x", expand=True, padx=5)
        entry.bind("<KeyRelease>", lambda e: self.refresh_tree())

        columns = ("name", "category", "sku", "price", "cost")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=12)
        headings = ["Nome", "Categoria", "SKU", "Prezzo", "Costo"]
        widths = [200, 160, 120, 80, 80]
        anchors = ["w", "w", "center", "e", "e"]
        for col, text, width, anchor in zip(columns, headings, widths, anchors):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor=anchor)
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(btn_frame, text="Aggiungi", command=self.add_product).pack(side="left")
        ttk.Button(btn_frame, text="Modifica", command=self.edit_product).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Elimina", command=self.delete_product).pack(side="left")

    def refresh_tree(self):
        search = self.search_var.get().strip()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in self.db.get_products(search):
            self.tree.insert(
                "",
                "end",
                values=(
                    row["name"],
                    row["category_name"] or "",
                    row["sku"] or "",
                    f"{row['price']:.2f}",
                    f"{row['cost']:.2f}" if row["cost"] is not None else "",
                ),
                iid=row["id"],
            )

    def _get_selected_id(self):
        item = self.tree.focus()
        if not item:
            messagebox.showwarning("Seleziona", "Seleziona un prodotto")
            return None
        return int(item)

    def add_product(self):
        dialog = ProductDialog(self, self.db, "Nuovo prodotto")
        self.wait_window(dialog)
        if dialog.result:
            try:
                self.db.add_product(*dialog.result)
                self.refresh_tree()
            except Exception as exc:
                messagebox.showerror("Errore", str(exc))

    def edit_product(self):
        product_id = self._get_selected_id()
        if not product_id:
            return
        product = self.db.get_product(product_id)
        dialog = ProductDialog(
            self,
            self.db,
            "Modifica prodotto",
            name=product["name"],
            category_id=product["category_id"],
            sku=product["sku"] or "",
            price=product["price"],
            cost=product["cost"] if product["cost"] is not None else "",
        )
        self.wait_window(dialog)
        if dialog.result:
            try:
                self.db.update_product(product_id, *dialog.result)
                self.refresh_tree()
            except Exception as exc:
                messagebox.showerror("Errore", str(exc))

    def delete_product(self):
        product_id = self._get_selected_id()
        if not product_id:
            return
        if messagebox.askyesno("Conferma", "Eliminare il prodotto selezionato?"):
            self.db.delete_product(product_id)
            self.refresh_tree()


class ProductDialog(tk.Toplevel):
    def __init__(self, parent, db, title, name="", category_id=None, sku="", price="", cost=""):
        super().__init__(parent)
        self.db = db
        self.title(title)
        self.resizable(False, False)
        self.result = None
        self.grab_set()

        ttk.Label(self, text="Nome:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.name_var = tk.StringVar(value=name)
        ttk.Entry(self, textvariable=self.name_var).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self, text="Categoria:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.category_var = tk.StringVar()
        self.categories = [("", "(Nessuna)")]
        for cat in self.db.get_categories():
            self.categories.append((str(cat["id"]), cat["name"]))
        category_combo = ttk.Combobox(self, textvariable=self.category_var, values=[c[1] for c in self.categories], state="readonly")
        category_combo.grid(row=1, column=1, padx=5, pady=5)
        if category_id:
            for idx, cat in enumerate(self.categories):
                if cat[0] == str(category_id):
                    category_combo.current(idx)
                    break
        else:
            category_combo.current(0)

        ttk.Label(self, text="SKU:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.sku_var = tk.StringVar(value=sku)
        ttk.Entry(self, textvariable=self.sku_var).grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(self, text="Prezzo (€):").grid(row=3, column=0, sticky="e", padx=5, pady=5)
        self.price_var = tk.StringVar(value=str(price))
        ttk.Entry(self, textvariable=self.price_var).grid(row=3, column=1, padx=5, pady=5)

        ttk.Label(self, text="Costo (€):").grid(row=4, column=0, sticky="e", padx=5, pady=5)
        self.cost_var = tk.StringVar(value=str(cost))
        ttk.Entry(self, textvariable=self.cost_var).grid(row=4, column=1, padx=5, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="Annulla", command=self.destroy).pack(side="right", padx=5)
        ttk.Button(btn_frame, text="Salva", command=self._on_save).pack(side="right")

    def _on_save(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Errore", "Il nome è obbligatorio")
            return
        price = self.price_var.get().strip()
        cost = self.cost_var.get().strip()
        try:
            price_val = float(price)
            if price_val < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Errore", "Inserire un prezzo valido")
            return
        if cost:
            try:
                float(cost)
            except ValueError:
                messagebox.showerror("Errore", "Inserire un costo valido")
                return
        category_value = self.category_var.get()
        category_id = None
        for idx, cat in enumerate(self.categories):
            if cat[1] == category_value:
                category_id = cat[0]
                break
        if category_id == "":
            category_id = None
        self.result = (name, category_id, self.sku_var.get().strip(), price, cost)
        self.destroy()
