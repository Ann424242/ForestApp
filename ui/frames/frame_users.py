from tkinter import ttk, messagebox

from models import user
from ui.dialogs import UserDialog
from utils.errors import human_error


ROLE_LABELS = {"user": "Наблюдатель", "master": "Мастер леса", "admin": "Администратор"}


class UsersFrame(ttk.Frame):
    def __init__(self, parent, current_user=None):
        super().__init__(parent, padding=8)
        self.current_user = current_user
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

        self.tree = ttk.Treeview(self, columns=("username", "role"),
                                 show="headings")
        for c, t, w in (("username", "Логин", 260), ("role", "Роль", 200)):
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
        for r in user.list_all():
            self.tree.insert("", "end", iid=str(r["id"]), values=(
                r["username"], ROLE_LABELS.get(r["role"], r["role"])))

    def _add(self):
        def save(username, password, role):
            try:
                user.add(username, password, role)
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        UserDialog(self, save)

    def _edit(self):
        if not self.selected_id:
            messagebox.showinfo("Инфо", "Выберите запись")
            return
        cur = user.get(self.selected_id)

        def save(username, password, role):
            try:
                user.update(self.selected_id, username, role, password or None)
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        UserDialog(self, save, initial=cur)

    def _delete(self):
        if not self.selected_id:
            return
        if self.current_user and self.current_user["id"] == self.selected_id:
            messagebox.showerror("Ошибка", "Нельзя удалить текущего пользователя")
            return
        if not messagebox.askyesno("Подтверждение", "Удалить пользователя?"):
            return
        try:
            user.delete(self.selected_id)
        except Exception as e:
            messagebox.showerror("Ошибка", human_error(e))
            return
        self.selected_id = None
        self.refresh()