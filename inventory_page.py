import tkinter as tk
from tkinter import ttk, messagebox, simpledialog


class InventoryPage(ttk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self._build_ui()
        self.refresh_tree()

    def _build_ui(self):
        title = ttk.Label(self, text="Magazzino", style="Title.TLabel")
        title.pack(anchor="w", padx=10, pady=(10, 5))

        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(top_frame, text="Ricerca prodotto:").pack(side="left")
        self.search_var = tk.StringVar()
        entry = ttk.Entry(top_frame, textvariable=self.search_var)
        entry.pack(side="left", fill="x", expand=True, padx=5)
        entry.bind("<KeyRelease>", lambda e: self.refresh_tree())

        columns = ("product", "quantity", "min_quantity", "location")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=12)
        headings = ["Prodotto", "Quantità", "Minimo", "Posizione"]
        widths = [220, 100, 100, 180]
        for col, text, width in zip(columns, headings, widths):
            self.tree.heading(col, text=text)
            anchor = "center" if col in ("quantity", "min_quantity") else "w"
            self.tree.column(col, width=width, anchor=anchor)
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)
        self.tree.tag_configure("low", background="#f8d7da")

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(btn_frame, text="Aggiungi/Imposta", command=self.set_inventory).pack(side="left")
        ttk.Button(btn_frame, text="Incrementa", command=lambda: self.adjust_stock(1)).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Decrementa", command=lambda: self.adjust_stock(-1)).pack(side="left")

    def refresh_tree(self):
        search = self.search_var.get().strip()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in self.db.get_inventory(search):
            tag = "low" if row["quantity"] <= (row["min_quantity"] or 0) else ""
            self.tree.insert(
                "",
                "end",
                values=(row["product_name"], row["quantity"], row["min_quantity"], row["location"] or ""),
                iid=row["product_id"],
                tags=(tag,) if tag else (),
            )

    def _get_selected_product(self):
        item = self.tree.focus()
        if not item:
            messagebox.showwarning("Seleziona", "Seleziona una riga")
            return None
        return int(item)

    def set_inventory(self):
        item = self.tree.focus()
        product_id = int(item) if item else None
        dialog = InventoryDialog(self, self.db, "Imposta scorte", product_id=product_id)
        self.wait_window(dialog)
        self.refresh_tree()

    def adjust_stock(self, direction):
        product_id = self._get_selected_product()
        if not product_id:
            return
        quantity = simpledialog.askinteger(
            "Aggiorna scorte", "Quantità da {}".format("aggiungere" if direction > 0 else "rimuovere"), minvalue=1
        )
        if quantity is None:
            return
        delta = quantity if direction > 0 else -quantity
        self.db.adjust_inventory(product_id, delta)
        self.refresh_tree()


class InventoryDialog(tk.Toplevel):
    def __init__(self, parent, db, title, product_id=None):
        super().__init__(parent)
        self.db = db
        self.title(title)
        self.resizable(False, False)
        self.grab_set()

        ttk.Label(self, text="Prodotto:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.product_var = tk.StringVar()
        products = self.db.get_products()
        self.products = [(str(p["id"]), p["name"]) for p in products]
        combo = ttk.Combobox(self, textvariable=self.product_var, values=[p[1] for p in self.products], state="readonly")
        combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self, text="Quantità:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.qty_var = tk.StringVar(value="0")
        ttk.Entry(self, textvariable=self.qty_var).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self, text="Minimo:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.min_var = tk.StringVar(value="0")
        ttk.Entry(self, textvariable=self.min_var).grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(self, text="Posizione:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.loc_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.loc_var).grid(row=3, column=1, padx=5, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="Annulla", command=self.destroy).pack(side="right", padx=5)
        ttk.Button(btn_frame, text="Salva", command=self._save).pack(side="right")

        if product_id:
            for idx, p in enumerate(self.products):
                if p[0] == str(product_id):
                    combo.current(idx)
                    inv = self.db.get_inventory_by_product(product_id)
                    if inv:
                        self.qty_var.set(str(inv["quantity"]))
                        self.min_var.set(str(inv["min_quantity"]))
                        self.loc_var.set(inv["location"] or "")
                    break
        elif self.products:
            combo.current(0)

    def _save(self):
        product_name = self.product_var.get()
        if not product_name:
            messagebox.showerror("Errore", "Selezionare un prodotto")
            return
        quantity = self.qty_var.get().strip()
        min_quantity = self.min_var.get().strip() or "0"
        try:
            quantity_val = int(quantity)
            min_val = int(min_quantity)
        except ValueError:
            messagebox.showerror("Errore", "Inserire valori numerici validi")
            return
        product_id = None
        for pid, name in self.products:
            if name == product_name:
                product_id = int(pid)
                break
        if product_id is None:
            messagebox.showerror("Errore", "Prodotto non trovato")
            return
        self.db.set_inventory(product_id, quantity_val, self.loc_var.get().strip(), min_val)
        self.destroy()
