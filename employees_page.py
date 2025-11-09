import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date


class EmployeesPage(ttk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self._build_ui()
        self.refresh_employees()

    def _build_ui(self):
        title = ttk.Label(self, text="Dipendenti", style="Title.TLabel")
        title.pack(anchor="w", padx=10, pady=(10, 5))

        employees_frame = ttk.LabelFrame(self, text="Elenco dipendenti")
        employees_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("name", "role", "rate", "active")
        self.employees_tree = ttk.Treeview(employees_frame, columns=columns, show="headings", height=8)
        headings = ["Nome", "Ruolo", "Tariffa/h", "Attivo"]
        widths = [180, 160, 90, 70]
        anchors = ["w", "w", "e", "center"]
        for col, text, width, anchor in zip(columns, headings, widths, anchors):
            self.employees_tree.heading(col, text=text)
            self.employees_tree.column(col, width=width, anchor=anchor)
        self.employees_tree.pack(fill="both", expand=True, padx=5, pady=5)
        self.employees_tree.bind("<<TreeviewSelect>>", lambda e: self.refresh_work_logs())

        btn_frame = ttk.Frame(employees_frame)
        btn_frame.pack(fill="x", padx=5, pady=5)
        ttk.Button(btn_frame, text="Aggiungi", command=self.add_employee).pack(side="left")
        ttk.Button(btn_frame, text="Modifica", command=self.edit_employee).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Elimina", command=self.delete_employee).pack(side="left")
        ttk.Button(btn_frame, text="Attiva/Disattiva", command=self.toggle_employee).pack(side="left", padx=5)

        logs_frame = ttk.LabelFrame(self, text="Registri orari")
        logs_frame.pack(fill="both", expand=True, padx=10, pady=5)

        filter_frame = ttk.Frame(logs_frame)
        filter_frame.pack(fill="x", padx=5, pady=5)
        ttk.Label(filter_frame, text="Dal:").pack(side="left")
        self.log_from = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.log_from, width=12).pack(side="left", padx=5)
        ttk.Label(filter_frame, text="Al:").pack(side="left")
        self.log_to = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.log_to, width=12).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Filtra", command=self.refresh_work_logs).pack(side="left", padx=5)

        log_columns = ("date", "hours")
        self.logs_tree = ttk.Treeview(logs_frame, columns=log_columns, show="headings", height=8)
        self.logs_tree.heading("date", text="Data")
        self.logs_tree.heading("hours", text="Ore")
        self.logs_tree.column("date", width=120, anchor="center")
        self.logs_tree.column("hours", width=80, anchor="center")
        self.logs_tree.pack(fill="both", expand=True, padx=5, pady=5)

        add_frame = ttk.Frame(logs_frame)
        add_frame.pack(fill="x", padx=5, pady=5)
        ttk.Label(add_frame, text="Data:").grid(row=0, column=0, padx=5, pady=5)
        self.new_log_date = tk.StringVar(value=date.today().isoformat())
        ttk.Entry(add_frame, textvariable=self.new_log_date, width=12).grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(add_frame, text="Ore lavorate:").grid(row=0, column=2, padx=5, pady=5)
        self.new_log_hours = tk.StringVar(value="8")
        ttk.Entry(add_frame, textvariable=self.new_log_hours, width=8).grid(row=0, column=3, padx=5, pady=5)
        ttk.Button(add_frame, text="Aggiungi registro", command=self.add_work_log).grid(row=0, column=4, padx=5, pady=5)

        summary_frame = ttk.Frame(logs_frame)
        summary_frame.pack(fill="x", padx=5, pady=5)
        self.total_hours_var = tk.StringVar(value="Ore totali: 0")
        self.total_pay_var = tk.StringVar(value="Costo stimato: € 0.00")
        ttk.Label(summary_frame, textvariable=self.total_hours_var).pack(side="left", padx=5)
        ttk.Label(summary_frame, textvariable=self.total_pay_var).pack(side="left", padx=15)

    def refresh_employees(self):
        for item in self.employees_tree.get_children():
            self.employees_tree.delete(item)
        for emp in self.db.get_employees():
            self.employees_tree.insert(
                "",
                "end",
                iid=emp["id"],
                values=(
                    emp["name"],
                    emp["role"] or "",
                    f"{emp['hourly_rate']:.2f}" if emp["hourly_rate"] is not None else "",
                    "Si" if emp["active"] else "No",
                ),
            )
        children = self.employees_tree.get_children()
        if children:
            self.employees_tree.selection_set(children[0])
            self.employees_tree.focus(children[0])
        self.refresh_work_logs()

    def _get_selected_employee(self, silent=False):
        item = self.employees_tree.focus()
        if not item:
            if not silent:
                messagebox.showwarning("Seleziona", "Seleziona un dipendente")
            return None
        return int(item)

    def add_employee(self):
        dialog = EmployeeDialog(self, "Nuovo dipendente")
        self.wait_window(dialog)
        if dialog.result:
            name, role, rate = dialog.result
            try:
                self.db.add_employee(name, role, rate)
                self.refresh_employees()
            except Exception as exc:
                messagebox.showerror("Errore", str(exc))

    def edit_employee(self):
        emp_id = self._get_selected_employee()
        if not emp_id:
            return
        emp = self.db.fetchone("SELECT * FROM employees WHERE id = ?", (emp_id,))
        dialog = EmployeeDialog(
            self,
            "Modifica dipendente",
            name=emp["name"],
            role=emp["role"] or "",
            rate=emp["hourly_rate"] if emp["hourly_rate"] is not None else "",
        )
        self.wait_window(dialog)
        if dialog.result:
            name, role, rate = dialog.result
            try:
                self.db.update_employee(emp_id, name, role, rate, emp["active"])
                self.refresh_employees()
            except Exception as exc:
                messagebox.showerror("Errore", str(exc))

    def delete_employee(self):
        emp_id = self._get_selected_employee()
        if not emp_id:
            return
        if messagebox.askyesno("Conferma", "Eliminare il dipendente selezionato?"):
            self.db.delete_employee(emp_id)
            self.refresh_employees()

    def toggle_employee(self):
        emp_id = self._get_selected_employee()
        if not emp_id:
            return
        self.db.toggle_employee_active(emp_id)
        self.refresh_employees()

    def add_work_log(self):
        emp_id = self._get_selected_employee()
        if not emp_id:
            return
        date_str = self.new_log_date.get().strip()
        hours = self.new_log_hours.get().strip()
        try:
            float(hours)
        except ValueError:
            messagebox.showerror("Errore", "Inserire ore valide")
            return
        self.db.add_work_log(emp_id, date_str, hours)
        self.refresh_work_logs()

    def refresh_work_logs(self):
        for item in self.logs_tree.get_children():
            self.logs_tree.delete(item)
        emp_id = self._get_selected_employee(silent=True)
        start = self.log_from.get().strip() or None
        end = self.log_to.get().strip() or None
        if not emp_id:
            self.total_hours_var.set("Ore totali: 0")
            self.total_pay_var.set("Costo stimato: € 0.00")
            return
        logs = self.db.get_work_logs(emp_id, start, end)
        total_hours = 0.0
        hourly_rate = logs[0]["hourly_rate"] if logs else self.db.fetchone("SELECT hourly_rate FROM employees WHERE id = ?", (emp_id,))["hourly_rate"]
        for log in logs:
            total_hours += log["hours_worked"] or 0
            self.logs_tree.insert("", "end", values=(log["date"], log["hours_worked"]))
        self.total_hours_var.set(f"Ore totali: {total_hours:.2f}")
        pay = (hourly_rate or 0) * total_hours if hourly_rate else 0
        self.total_pay_var.set(f"Costo stimato: € {pay:.2f}")


class EmployeeDialog(tk.Toplevel):
    def __init__(self, parent, title, name="", role="", rate=""):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.result = None
        self.grab_set()

        ttk.Label(self, text="Nome:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.name_var = tk.StringVar(value=name)
        ttk.Entry(self, textvariable=self.name_var).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self, text="Ruolo:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.role_var = tk.StringVar(value=role)
        ttk.Entry(self, textvariable=self.role_var).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self, text="Tariffa oraria:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.rate_var = tk.StringVar(value=str(rate))
        ttk.Entry(self, textvariable=self.rate_var).grid(row=2, column=1, padx=5, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="Annulla", command=self.destroy).pack(side="right", padx=5)
        ttk.Button(btn_frame, text="Salva", command=self._save).pack(side="right")

    def _save(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Errore", "Il nome è obbligatorio")
            return
        rate = self.rate_var.get().strip()
        if rate:
            try:
                float(rate)
            except ValueError:
                messagebox.showerror("Errore", "Inserire una tariffa valida")
                return
        self.result = (name, self.role_var.get().strip(), rate)
        self.destroy()
