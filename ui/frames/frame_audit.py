from tkinter import ttk
from database.db import fetch_all

class AuditFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=8)
        self._build()
        self.refresh()

    def _build(self):
        ttk.Button(self, text="Обновить", command=self.refresh).pack(anchor="w", pady=(0, 6))
        
        cols = ("time", "user", "action", "entity", "details")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        for c, t, w in (
            ("time", "Время", 140), ("user", "Пользователь", 100),
            ("action", "Действие", 180), ("entity", "Объект", 120),
            ("details", "Детали", 250),
        ):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True)

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for r in fetch_all("SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 100"):
            self.tree.insert("", "end", values=(
                r["timestamp"], r["username"] or "—", r["action"],
                r["entity_type"] or "", r["details"] or ""
            ))