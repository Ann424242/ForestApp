import tkinter as tk
from tkinter import ttk, messagebox

from config import APP_TITLE
from models import user
from ui.style import apply_style, BG, GREEN_DARK


class LoginWindow(tk.Tk):
    def __init__(self, on_success):
        super().__init__()
        self.title(APP_TITLE + " — Вход")
        self.geometry("400x280")
        self.resizable(False, False)
        self.configure(bg=BG)
        apply_style(self)
        self.on_success = on_success
        self._build()

    def _build(self):
        frm = ttk.Frame(self, padding=24)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="🌲 Вход в систему",
                  style="Header.TLabel").pack(pady=(0, 6))
        ttk.Label(frm, text=APP_TITLE,
                  foreground=GREEN_DARK).pack(pady=(0, 16))

        ttk.Label(frm, text="Логин:").pack(anchor="w")
        self.e_user = ttk.Entry(frm)
        self.e_user.pack(fill="x", pady=(2, 8))

        ttk.Label(frm, text="Пароль:").pack(anchor="w")
        self.e_pass = ttk.Entry(frm, show="*")
        self.e_pass.pack(fill="x", pady=(2, 12))

        self.e_user.bind("<Return>", lambda _e: self._login())
        self.e_pass.bind("<Return>", lambda _e: self._login())

        ttk.Button(frm, text="Войти", style="Accent.TButton",
                   command=self._login).pack(fill="x")

        self.after(100, lambda: self.e_user.focus_set())

    def _login(self):
        u = self.e_user.get().strip()
        p = self.e_pass.get()
        
        if not u or not p:
            messagebox.showerror("Ошибка", "Введите логин и пароль")
            return
            
        rec = user.authenticate(u, p)
        if not rec:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")
            return
        self.destroy()
        self.on_success(rec)