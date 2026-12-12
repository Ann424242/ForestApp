from tkinter import ttk, messagebox

from models import tree_species
from ui.dialogs import SpeciesDialog
from utils.errors import human_error


class SpeciesFrame(ttk.Frame):
    def __init__(self, parent, role="admin"):
        super().__init__(parent, padding=8)
        self.role = role
        self.selected_id = None
        self._build()
        self.refresh()

    def _build(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 6))
        editable = self.role == "admin"
        if editable:
            ttk.Button(bar, text="Добавить", style="Accent.TButton",
                       command=self._add).pack(side="left", padx=2)
            ttk.Button(bar, text="Изменить", command=self._edit).pack(side="left", padx=2)
            ttk.Button(bar, text="Удалить", command=self._delete).pack(side="left", padx=2)
        ttk.Button(bar, text="Обновить", command=self.refresh).pack(side="left", padx=2)

        self.tree = ttk.Treeview(self, columns=("name", "code"), show="headings")
        for c, t, w in (("name", "Название", 260), ("code", "Код", 160)):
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
        for r in tree_species.list_all():
            self.tree.insert("", "end", iid=str(r["id"]), values=(
                r["name"], r["code"] or ""))

    def _add(self):
        def save(name, code):
            try:
                tree_species.add(name, code)
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        SpeciesDialog(self, save)

    def _edit(self):
        if not self.selected_id:
            messagebox.showinfo("Инфо", "Выберите запись")
            return
        cur = tree_species.get(self.selected_id)

        def save(name, code):
            try:
                tree_species.update(self.selected_id, name, code)
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        SpeciesDialog(self, save, initial=cur)

    def _delete(self):
        if not self.selected_id:
            return
        if not messagebox.askyesno("Подтверждение", "Удалить породу?"):
            return
        try:
            tree_species.delete(self.selected_id)
        except Exception as e:
            messagebox.showerror("Ошибка", human_error(e))
            return
        self.selected_id = None
        self.refresh()