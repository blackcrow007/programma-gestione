import tkinter as tk
from tkinter import ttk, messagebox


class CategoriesPage(ttk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self._build_ui()
        self.refresh_tree()

    def _build_ui(self):
        title = ttk.Label(self, text="Categorie", style="Title.TLabel")
        title.pack(anchor="w", padx=10, pady=(10, 5))

        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(top_frame, text="Ricerca:").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(top_frame, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True, padx=5)
        search_entry.bind("<KeyRelease>", lambda e: self.refresh_tree())

        columns = ("id", "name", "description")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=12)
        for col, text, width in (
            ("id", "ID", 50),
            ("name", "Nome", 200),
            ("description", "Descrizione", 300),
        ):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(btn_frame, text="Aggiungi", command=self.add_category).pack(side="left")
        ttk.Button(btn_frame, text="Modifica", command=self.edit_category).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Elimina", command=self.delete_category).pack(side="left")

    def refresh_tree(self):
        search = self.search_var.get().strip()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in self.db.get_categories(search):
            self.tree.insert("", "end", values=(row["id"], row["name"], row["description"] or ""))

    def _get_selected_id(self):
        item = self.tree.focus()
        if not item:
            messagebox.showwarning("Seleziona", "Seleziona una categoria")
            return None
        return self.tree.item(item, "values")[0]

    def add_category(self):
        dialog = CategoryDialog(self, "Nuova categoria")
        self.wait_window(dialog)
        if dialog.result:
            name, description = dialog.result
            try:
                self.db.add_category(name, description)
                self.refresh_tree()
            except Exception as exc:
                messagebox.showerror("Errore", str(exc))

    def edit_category(self):
        category_id = self._get_selected_id()
        if not category_id:
            return
        values = self.tree.item(self.tree.focus(), "values")
        dialog = CategoryDialog(self, "Modifica categoria", name=values[1], description=values[2])
        self.wait_window(dialog)
        if dialog.result:
            name, description = dialog.result
            try:
                self.db.update_category(int(category_id), name, description)
                self.refresh_tree()
            except Exception as exc:
                messagebox.showerror("Errore", str(exc))

    def delete_category(self):
        category_id = self._get_selected_id()
        if not category_id:
            return
        confirm = messagebox.askyesno(
            "Conferma", "Eliminando la categoria i prodotti collegati resteranno senza categoria. Continuare?"
        )
        if confirm:
            self.db.delete_category(int(category_id))
            self.refresh_tree()


class CategoryDialog(tk.Toplevel):
    def __init__(self, parent, title, name="", description=""):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.result = None
        self.grab_set()

        ttk.Label(self, text="Nome:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.name_var = tk.StringVar(value=name)
        ttk.Entry(self, textvariable=self.name_var).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self, text="Descrizione:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.desc_var = tk.StringVar(value=description)
        ttk.Entry(self, textvariable=self.desc_var).grid(row=1, column=1, padx=5, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="Annulla", command=self.destroy).pack(side="right", padx=5)
        ttk.Button(btn_frame, text="Salva", command=self._on_save).pack(side="right")

    def _on_save(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Valore mancante", "Il nome è obbligatorio")
            return
        description = self.desc_var.get().strip()
        self.result = (name, description)
        self.destroy()
