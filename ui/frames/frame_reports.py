from tkinter import ttk, messagebox

from reports import analytics
from utils.csv_export import export_rows_to_csv

HEADER_LABELS = {
    "cutting_area_id": "ID лесосеки",
    "number": "Лесосека",
    "status": "Статус",
    "forestry": "Лесничество",
    "quarter": "Квартал",
    "plot": "Выдел",
    "planned_m3": "План, м³",
    "completed_m3": "Выполнено, м³",
    "harvested_m3": "Заготовлено, м³",
    "removed_m3": "Вывезено, м³",
    "balance_m3": "Остаток, м³",
    "percent_plan": "% плана",
    "percent_completed": "% выполнено",
    "species": "Порода",
    "total_m3": "Всего, м³",
    "diff_m3": "Отклонение, м³",
    "gos_number": "Госномер",
    "vehicle_type": "Тип техники",
    "activity": "Занята",
    "trips": "Рейсов",
    "month": "Месяц",
    "destination": "Пункт назначения",
    "year": "Год",
    "declared_m3": "Задекларировано, м³",
    "harvested_year_m3": "Заготовлено за год, м³",
    "end_date": "Срок окончания",
}


class ReportsFrame(ttk.Frame):
    REPORTS = [
        ("balance",   "Остаток на лесосеке",
         analytics.cutting_balance, "balance.csv"),
        ("plan_fact", "План/факт по породам",
         analytics.plan_vs_fact_species, "plan_vs_fact.csv"),
        ("species",   "Заготовка по породам",
         analytics.harvest_by_species, "harvest_by_species.csv"),
        ("vehicles",  "Вывозка по машинам",
         analytics.removal_by_vehicle, "removal_by_vehicle.csv"),
        ("months",    "Заготовка по месяцам",
         analytics.harvest_by_month, "harvest_by_month.csv"),
        ("top",       "Топ-5 лесосек по заготовке",
         analytics.top_cutting_areas, "top_areas.csv"),
        ("dest",      "Вывозка по пунктам",
         analytics.removal_by_destination, "removal_by_destination.csv"),
        ("year",      "Сводка за год (декларация)",
         analytics.year_declaration, "year_declaration.csv"),
        ("overdue",   "Просроченные лесосеки",
         analytics.overdue_areas, "overdue.csv"),
    ]

    def __init__(self, parent):
        super().__init__(parent, padding=8)
        self._rows_cache = []
        self._headers_cache = []
        self._current_name = "report.csv"
        self._build()

    def _build(self):
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 6))

        ttk.Label(top, text="Отчёт:").pack(side="left")
        self._names = [r[1] for r in self.REPORTS]
        self._map = {r[1]: r for r in self.REPORTS}
        self.cb = ttk.Combobox(top, values=self._names,
                               state="readonly", width=40)
        self.cb.current(0)
        self.cb.pack(side="left", padx=6)
        self.cb.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Button(top, text="Обновить",
                   command=self.refresh).pack(side="left", padx=2)
        ttk.Button(top, text="Экспорт в CSV", style="Accent.TButton",
                   command=self._export).pack(side="left", padx=2)

        self.tree = ttk.Treeview(self, show="headings")
        self.tree.pack(fill="both", expand=True)

        self.refresh()

    def refresh(self):
        name = self.cb.get()
        _, _, fn, fname = self._map[name]
        self._current_name = fname
        try:
            rows = fn()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить отчёт: {e}")
            return
        self._rows_cache = rows

        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = []
        if not rows:
            return
        keys = list(rows[0].keys())
        labels = [HEADER_LABELS.get(k, k) for k in keys]
        self._headers_cache = labels

        self.tree["columns"] = keys
        for key, label in zip(keys, labels):
            self.tree.heading(key, text=label)
            self.tree.column(key, width=140, anchor="w")

        for r in rows:
            self.tree.insert("", "end", values=[r[k] for k in keys])

    def _export(self):
        if not self._rows_cache:
            messagebox.showinfo("Экспорт", "Нет данных")
            return
        translated = [
            {label: row[key] for key, label in zip(row.keys(), self._headers_cache)}
            for row in self._rows_cache
        ]
        export_rows_to_csv(translated, self._current_name)