from tkinter import ttk, messagebox

from models import vehicle
from ui.dialogs import VehicleDialog
from utils.errors import human_error
from database.db import log_action


class VehiclesFrame(ttk.Frame):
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
                                 columns=("plate", "type", "activity", "active"),
                                 show="headings")
        for c, t, w in (("plate", "Госномер", 180), ("type", "Тип", 160),
                        ("activity", "Занята", 220), ("active", "Активна", 100)):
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
        for r in vehicle.list_all():
            self.tree.insert("", "end", iid=str(r["id"]), values=(
                r["plate_number"], r["vehicle_type"] or "",
                r.get("activity") or "",
                "Да" if r["is_active"] else "Нет"))

    def _add(self):
        def save(plate, vtype, activity, active):
            try:
                vehicle.add(plate, vtype, activity, active)
                log_action("admin", "Создание техники", "vehicles", f"Госномер: {plate}")
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        VehicleDialog(self, save)

    def _edit(self):
        if not self.selected_id:
            messagebox.showinfo("Инфо", "Выберите запись")
            return
        cur = vehicle.get(self.selected_id)

        def save(plate, vtype, activity, active):
            try:
                vehicle.update(self.selected_id, plate, vtype, activity, active)
                log_action("admin", "Редактирование техники", "vehicles", f"Госномер: {plate}")
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        VehicleDialog(self, save, initial=cur)

    def _delete(self):
        if not self.selected_id:
            return
        if not messagebox.askyesno("Подтверждение", "Удалить технику?"):
            return
        try:
            vehicle.delete(self.selected_id)
            log_action("admin", "Удаление техники", "vehicles", f"ID: {self.selected_id}")
        except Exception as e:
            messagebox.showerror("Ошибка", human_error(e))
            return
        self.selected_id = None
        self.refresh()