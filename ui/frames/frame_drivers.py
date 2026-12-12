from tkinter import ttk, messagebox

from models import driver
from ui.dialogs import DriverDialog
from utils.errors import human_error


class DriversFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=8)
        self.selected_id = None
        self._build()
        self.refresh()

    def _build(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 6))
        ttk.Button(bar, text="Добавить", style="Accent.TButton",
                   command=self._add).pack(side="left", padx=2)
        ttk.Button(bar, text="Изменить", command=self._edit).pack(side="left", padx=2)
        ttk.Button(bar, text="Удалить", command=self._delete).pack(side="left", padx=2)
        ttk.Button(bar, text="Обновить", command=self.refresh).pack(side="left", padx=2)

        self.tree = ttk.Treeview(self,
                                 columns=("fio", "emp", "vehicle", "active"),
                                 show="headings")
        for c, t, w in (("fio", "ФИО", 260), ("emp", "Табельный №", 140),
                        ("vehicle", "Закреплённая техника", 220),
                        ("active", "Активен", 100)):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda _e: self._edit())

    def _on_select(self, _e):
        sel = self.tree.selection()
        if sel:
            self.selected_id = int(sel[0])

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for r in driver.list_all():
            vehicle_str = ""
            if r.get("vehicle_plate"):
                vehicle_str = r["vehicle_plate"]
                if r.get("vehicle_type"):
                    vehicle_str += f" ({r['vehicle_type']})"
            self.tree.insert("", "end", iid=str(r["id"]), values=(
                r["full_name"], r["employee_number"] or "",
                vehicle_str, "Да" if r["is_active"] else "Нет"))

    def _add(self):
        def save(fio, emp, vehicle_id, active):
            try:
                driver.add(fio, emp, vehicle_id, active)
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        DriverDialog(self, save)

    def _edit(self):
        if not self.selected_id:
            messagebox.showinfo("Инфо", "Выберите запись")
            return
        cur = driver.get(self.selected_id)

        def save(fio, emp, vehicle_id, active):
            try:
                driver.update(self.selected_id, fio, emp, vehicle_id, active)
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        DriverDialog(self, save, initial=cur)

    def _delete(self):
        if not self.selected_id:
            return
        if not messagebox.askyesno("Подтверждение", "Удалить водителя?"):
            return
        try:
            driver.delete(self.selected_id)
        except Exception as e:
            messagebox.showerror("Ошибка", human_error(e))
            return
        self.selected_id = None
        self.refresh()