import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime
import shutil

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from config import APP_TITLE, DB_PATH
from reports import analytics
from ui.style import apply_style, BG, GREEN, GREEN_DARK

from ui.frames.frame_forestries import ForestriesFrame
from ui.frames.frame_cutting_areas import CuttingAreasFrame
from ui.frames.frame_species import SpeciesFrame
from ui.frames.frame_vehicles import VehiclesFrame
from ui.frames.frame_drivers import DriversFrame
from ui.frames.frame_removal import RemovalFrame
from ui.frames.frame_reports import ReportsFrame
from ui.frames.frame_users import UsersFrame
from ui.frames.frame_audit import AuditFrame


ROLE_LABELS = {"admin": "Администратор", "master": "Мастер леса", "user": "Наблюдатель"}


class MainWindow(tk.Tk):
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.role = current_user["role"]
        self.title(f"{APP_TITLE} — {current_user['username']} ({ROLE_LABELS.get(self.role, self.role)})")
        self.geometry("1280x760")
        self.minsize(1100, 640)
        self.configure(bg=BG)
        apply_style(self)
        self._frames_cache = {}
        self._build()
        self.show("dashboard")

    def _build(self):
        # Верхняя панель
        top = ttk.Frame(self, padding=(12, 8))
        top.pack(side="top", fill="x")
        ttk.Label(top, text="🌲 " + APP_TITLE,
                  style="Header.TLabel").pack(side="left")
        ttk.Label(top, text=f"  {self.current_user['username']} · "
                            f"{ROLE_LABELS.get(self.role, self.role)}",
                  foreground=GREEN_DARK).pack(side="right")

        ttk.Separator(self).pack(fill="x")

        # Левое меню
        left = ttk.Frame(self, width=210)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        ttk.Label(left, text="Меню", style="Subheader.TLabel").pack(
            anchor="w", padx=14, pady=(14, 8))

        items = [("dashboard", "🏠  Дашборд")]
        if self.role in ("admin", "master"):
            items += [
                ("forestries", "🏢  Лесничества"),
                ("cutting_areas", "🌳  Лесосеки и заготовка"),
                ("removal", "🚛  Вывозка"),
            ]
        if self.role == "admin":
            items += [
                ("species", "🌲  Породы"),
                ("vehicles", "🚜  Техника"),
                ("drivers", "👤  Водители"),
                ("users", "🔑  Пользователи"),
                ("audit", "📜  Журнал действий"),
            ]
        items += [("reports", "📊  Отчёты")]

        for key, title in items:
            ttk.Button(left, text=title, style="Menu.TButton",
                       command=lambda k=key: self.show(k)).pack(
                fill="x", padx=8, pady=2)

        ttk.Separator(left).pack(fill="x", pady=8, padx=8)
        
        if self.role in ("admin", "master"):
            ttk.Button(left, text="💾 Резервная копия",
                       style="Menu.TButton",
                       command=self._backup_db).pack(side="bottom",
                                                    fill="x", padx=8,
                                                    pady=(0, 4))
            ttk.Button(left, text="📂 Восстановить из копии",
                       style="Menu.TButton",
                       command=self._restore_db).pack(side="bottom",
                                                      fill="x", padx=8,
                                                      pady=(0, 4))

        ttk.Button(left, text="Выход", style="Menu.TButton",
                   command=self._logout).pack(side="bottom", fill="x",
                                              padx=8, pady=(0, 10))

        ttk.Separator(self, orient="vertical").pack(side="left", fill="y")

        # Рабочая область
        self.work = ttk.Frame(self, padding=10)
        self.work.pack(side="left", fill="both", expand=True)

    def _hide_all(self):
        for w in self.work.winfo_children():
            w.pack_forget()

    def show(self, key):
        self._hide_all()

        if key == "dashboard":
            self._show_dashboard()
            return

        if key not in self._frames_cache:
            if key == "forestries":
                self._frames_cache[key] = ForestriesFrame(self.work, self.role)
            elif key == "cutting_areas":
                self._frames_cache[key] = CuttingAreasFrame(self.work, self.role)
            elif key == "removal":
                self._frames_cache[key] = RemovalFrame(self.work, self.role)
            elif key == "species":
                self._frames_cache[key] = SpeciesFrame(self.work, self.role)
            elif key == "vehicles":
                self._frames_cache[key] = VehiclesFrame(self.work)
            elif key == "drivers":
                self._frames_cache[key] = DriversFrame(self.work)
            elif key == "reports":
                self._frames_cache[key] = ReportsFrame(self.work)
            elif key == "users":
                self._frames_cache[key] = UsersFrame(self.work, self.current_user)
            elif key == "audit":
                self._frames_cache[key] = AuditFrame(self.work)
            else:
                return

        frame = self._frames_cache[key]
        if hasattr(frame, "refresh"):
            try:
                frame.refresh()
            except Exception as e:
                print("refresh error:", e)
        frame.pack(fill="both", expand=True)

    #дашборд
    def _show_dashboard(self):
        if "dashboard" in self._frames_cache:
            self._frames_cache["dashboard"].destroy()
            del self._frames_cache["dashboard"]

        frm = ttk.Frame(self.work, padding=16)
        self._frames_cache["dashboard"] = frm
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Дашборд", style="Header.TLabel").pack(anchor="w")

        s = analytics.dashboard_summary()

        cards = ttk.Frame(frm)
        cards.pack(fill="x", pady=16)

        def card(parent, title, value, hint=""):
            box = ttk.LabelFrame(parent, text=title, padding=14,
                                 style="Card.TLabelframe")
            box.pack(side="left", padx=6, fill="both", expand=True)
            ttk.Label(box, text=str(value),
                      font=("Segoe UI", 20, "bold"),
                      foreground=GREEN_DARK).pack(anchor="w")
            if hint:
                ttk.Label(box, text=hint, foreground=GREEN).pack(anchor="w")

        card(cards, "Лесосек в работе", s["in_work"],
             "статус «в работе»")
        card(cards, "Задекларировано на год, м³", s["declared_year"],
             "сумма планов по лесосекам текущего года")
        card(cards, "Заготовлено за год, м³", s["harvested_year"],
             "по журналу заготовки")
        card(cards, "Закрыто лесосек, м³", s["closed_m3"],
             "объём закрытых лесосек")

        # График по месяцам
        ttk.Label(frm, text="Заготовка по месяцам (текущий год)",
                  style="Subheader.TLabel").pack(anchor="w", pady=(10, 4))
        
        months_data = analytics.harvest_by_month_full()
        if months_data:
            labels = [m["month"] for m in months_data]
            values = [m["total_m3"] for m in months_data]
            
            fig = Figure(figsize=(6, 3), dpi=100, facecolor=BG)
            ax = fig.add_subplot(111)
            
            ax.set_facecolor(BG)
            
            ax.bar(labels, values, color=GREEN, edgecolor=GREEN_DARK)
            
            ax.set_ylabel("Объём, м³", color=GREEN_DARK)
            ax.tick_params(axis='x', colors=GREEN_DARK)
            ax.tick_params(axis='y', colors=GREEN_DARK)
            
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.spines['bottom'].set_color(GREEN_DARK)
            ax.spines['left'].set_color(GREEN_DARK)
            
            fig.autofmt_xdate(rotation=45)
            
            canvas = FigureCanvasTkAgg(fig, master=frm)
            canvas.draw()
            
            canvas_widget = canvas.get_tk_widget()
            canvas_widget.configure(bg=BG, highlightthickness=0)
            canvas_widget.pack(fill="both", expand=True, pady=10)

        ttk.Label(frm, text=f"Сегодня: {date.today().isoformat()}",
                  foreground=GREEN).pack(anchor="w", pady=(16, 0))

    #резервное копирование и восстановление
    def _backup_db(self):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        backup_name = f"forest_backup_{timestamp}.db"
        try:
            shutil.copy(DB_PATH, backup_name)
            messagebox.showinfo("Успех", f"Резервная копия создана:\n{backup_name}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать копию: {e}")

    def _restore_db(self):
        file_path = filedialog.askopenfilename(
            title="Выберите файл резервной копии",
            filetypes=[("SQLite база данных", "*.db"), ("Все файлы", "*.*")]
        )
        if not file_path:
            return

        if not messagebox.askyesno("Подтверждение", 
                                   "Текущие данные будут заменены данными из копии. Продолжить?"):
            return

        try:
            shutil.copy(file_path, DB_PATH)
            messagebox.showinfo("Успех", "База данных успешно восстановлена.\nТребуется перезапуск.")
            
            self.destroy()
            from ui.login_window import LoginWindow
            def on_success(user_rec):
                MainWindow(user_rec).mainloop()
            LoginWindow(on_success).mainloop()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось восстановить базу: {e}")

    # выход
    def _logout(self):
        if not messagebox.askyesno("Выход", "Выйти из системы?"):
            return
        self.destroy()
        from ui.login_window import LoginWindow

        def on_success(user_rec):
            MainWindow(user_rec).mainloop()

        LoginWindow(on_success).mainloop()
        