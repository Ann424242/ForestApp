from tkinter import ttk, messagebox

from models import forestry
from ui.dialogs import ForestryDialog
from utils.errors import human_error
from database.db import log_action


class ForestriesFrame(ttk.Frame):
    def __init__(self, parent, role="user"):
        super().__init__(parent, padding=8)
        self.role = role
        self.selected_id = None
        self._build()
        self.refresh()

    def _build(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 6))
        
        can_edit = self.role in ("admin", "master")
        can_delete = self.role == "admin"
        
        if can_edit:
            ttk.Button(bar, text="Добавить", style="Accent.TButton",
                       command=self._add).pack(side="left", padx=2)
            ttk.Button(bar, text="Изменить", command=self._edit).pack(side="left", padx=2)
        if can_delete:
            ttk.Button(bar, text="Удалить", command=self._delete).pack(side="left", padx=2)
        ttk.Button(bar, text="Обновить", command=self.refresh).pack(side="left", padx=2)

        cols = ("name", "district", "area")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        for c, t, w in (("name", "Название", 260), ("district", "Район", 220),
                        ("area", "Площадь, га", 140)):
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
        for r in forestry.list_all():
            self.tree.insert("", "end", iid=str(r["id"]), values=(
                r["name"], r["district"] or "", r["area_ha"] or ""))

    def _add(self):
        def save(name, district, area):
            try:
                forestry.add(name, district, area)
                log_action("admin", "Создание лесничества", "forestries", f"Название: {name}")
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        ForestryDialog(self, save)

    def _edit(self):
        if not self.selected_id:
            messagebox.showinfo("Инфо", "Выберите запись")
            return
        cur = forestry.get(self.selected_id)

        def save(name, district, area):
            try:
                forestry.update(self.selected_id, name, district, area)
                log_action("admin", "Редактирование лесничества", "forestries", f"Название: {name}")
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        ForestryDialog(self, save, initial=cur)

    def _delete(self):
        if not self.selected_id:
            return
        if not messagebox.askyesno("Подтверждение", "Удалить лесничество?"):
            return
        try:
            forestry.delete(self.selected_id)
            log_action("admin", "Удаление лесничества", "forestries", f"ID: {self.selected_id}")
        except Exception as e:
            messagebox.showerror("Ошибка", human_error(e))
            return
        self.selected_id = None
        self.refresh()