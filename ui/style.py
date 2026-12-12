import tkinter as tk
from tkinter import ttk

BG          = "#F5F1E8" 
BG_ALT      = "#EDE6D6"
FG          = "#1B3B1F"
GREEN       = "#2E7D32"
GREEN_DARK  = "#1B5E20"
GREEN_LIGHT = "#A5D6A7"
BORDER      = "#C8BFA8"


def apply_style(root):
    """Применяет стили ко всему приложению."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    # Базовые
    style.configure(".", background=BG, foreground=FG, font=("Segoe UI", 10))
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=FG)
    style.configure("TLabelframe", background=BG, bordercolor=BORDER)
    style.configure("TLabelframe.Label", background=BG, foreground=GREEN_DARK,
                    font=("Segoe UI", 10, "bold"))
    style.configure("TSeparator", background=BORDER)

    # Заголовки
    style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"),
                    foreground=GREEN_DARK, background=BG)
    style.configure("Subheader.TLabel", font=("Segoe UI", 11, "bold"),
                    foreground=GREEN_DARK, background=BG)

    # Кнопки
    style.configure("TButton", padding=(10, 4), font=("Segoe UI", 10))
    style.configure("Accent.TButton", background=GREEN, foreground="white",
                    font=("Segoe UI", 10, "bold"), padding=(12, 6))
    style.map("Accent.TButton",
              background=[("active", GREEN_DARK), ("pressed", GREEN_DARK)])

    style.configure("Menu.TButton", anchor="w", padding=(12, 8),
                    background=BG_ALT, foreground=FG,
                    font=("Segoe UI", 10))
    style.map("Menu.TButton",
              background=[("active", GREEN_LIGHT)],
              foreground=[("active", GREEN_DARK)])

    # Таблицы
    style.configure("Treeview",
                    background="white", fieldbackground="white",
                    foreground=FG, rowheight=26,
                    bordercolor=BORDER, font=("Segoe UI", 10))
    style.configure("Treeview.Heading",
                    background=GREEN, foreground="white",
                    font=("Segoe UI", 10, "bold"), padding=(6, 4))
    style.map("Treeview.Heading", background=[("active", GREEN_DARK)])
    style.map("Treeview", background=[("selected", GREEN_LIGHT)],
              foreground=[("selected", GREEN_DARK)])

    # Поля ввода
    style.configure("TEntry", fieldbackground="white", bordercolor=BORDER,
                    padding=4)
    style.configure("TCombobox", fieldbackground="white", padding=4)

    # Карточки дашборда
    style.configure("Card.TLabelframe", background=BG, bordercolor=BORDER)
    style.configure("Card.TLabelframe.Label", background=BG, foreground=GREEN_DARK,
                    font=("Segoe UI", 10, "bold"))