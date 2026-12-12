from tkinter import ttk, messagebox

from config import STATUSES
from models import cutting_area, forestry, harvesting, tree_species
from ui.dialogs import CuttingAreaDialog, HarvestingDialog
from utils.errors import human_error
from database.db import log_action

class CuttingAreasFrame(ttk.Frame):
    def __init__(self, parent, role="user"):
        super().__init__(parent, padding=8)
        self.role = role
        self.selected_id = None
        self._selected_harvest_id = None
        self._build()
        self.refresh()

    def _build(self):
        #Фильтры
        filt = ttk.Frame(self)
        filt.pack(fill="x", pady=(0, 4))
        ttk.Label(filt, text="Лесничество:").pack(side="left")
        self._fr_map = {"— все —": None}
        for f in forestry.list_all():
            self._fr_map[f["name"]] = f["id"]
        self.cb_forestry = ttk.Combobox(filt, values=list(self._fr_map),
                                        state="readonly", width=22)
        self.cb_forestry.current(0)
        self.cb_forestry.pack(side="left", padx=4)
        self.cb_forestry.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Label(filt, text="Статус:").pack(side="left", padx=(10, 0))
        self.cb_status = ttk.Combobox(filt, values=["— все —"] + STATUSES,
                                      state="readonly", width=14)
        self.cb_status.current(0)
        self.cb_status.pack(side="left", padx=4)
        self.cb_status.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)

        left = ttk.Frame(body)
        left.pack(side="left", fill="both", expand=True)

        bar = ttk.Frame(left)
        bar.pack(fill="x", pady=(0, 4))
        editable = self.role in ("admin", "master")
        if editable:
            ttk.Button(bar, text="Добавить лесосеку", style="Accent.TButton",
                       command=self._add).pack(side="left", padx=2)
            ttk.Button(bar, text="Изменить", command=self._edit).pack(side="left", padx=2)
            ttk.Button(bar, text="Удалить", command=self._delete).pack(side="left", padx=2)
        ttk.Button(bar, text="Обновить", command=self._hard_refresh).pack(side="left", padx=2)

        table_frame = ttk.Frame(left)
        table_frame.pack(fill="both", expand=True)

        yscroll = ttk.Scrollbar(table_frame, orient="vertical")
        xscroll = ttk.Scrollbar(table_frame, orient="horizontal")
        
        cols = ("number", "forestry", "quarter", "plot", "area",
                "plan", "completed", "status", "end_date")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings",
                                 yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        
        yscroll.config(command=self.tree.yview)
        xscroll.config(command=self.tree.xview)
        yscroll.pack(side="right", fill="y")
        xscroll.pack(side="bottom", fill="x")
        
        for c, t, w in (
            ("number", "Номер", 85), ("forestry", "Лесничество", 140),
            ("quarter", "Кв.", 40), ("plot", "Выд.", 40),
            ("area", "Площадь, га", 90), ("plan", "План, м³", 85),
            ("completed", "Факт, м³", 105), ("status", "Статус", 85),
            ("end_date", "Окончание", 95),
        ):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, minwidth=w, anchor="w")
            
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda _e: self._edit())

        right = ttk.Frame(body, width=450)
        right.pack(side="left", fill="y", padx=(8, 0))
        right.pack_propagate(False)

        self.detail = ttk.LabelFrame(right, text="Выбранная лесосека", padding=8)
        self.detail.pack(fill="x")

        self.lbl_info = ttk.Label(self.detail, text="— выберите лесосеку —",
                                  foreground="#1B5E20")
        self.lbl_info.pack(anchor="w")

        ttk.Label(self.detail, text="Плановая кубатура по породам:",
                  style="Subheader.TLabel").pack(anchor="w", pady=(6, 2))
        
        plan_frame = ttk.Frame(self.detail)
        plan_frame.pack(fill="x")
        
        self.tree_plan = ttk.Treeview(plan_frame,
                                      columns=("species", "plan", "fact", "diff"),
                                      show="headings", height=5)
        for c, t, w in (("species", "Порода", 100),
                        ("plan", "План", 75),
                        ("fact", "Факт", 75),
                        ("diff", "Откл.", 75)):
            self.tree_plan.heading(c, text=t)
            self.tree_plan.column(c, width=w, minwidth=w, anchor="w", stretch=True)
        
        p_scroll = ttk.Scrollbar(plan_frame, orient="horizontal", command=self.tree_plan.xview)
        self.tree_plan.configure(xscrollcommand=p_scroll.set)
        p_scroll.pack(side="bottom", fill="x")
        self.tree_plan.pack(side="top", fill="x")

        ttk.Label(self.detail, text="Журнал заготовки:",
                  style="Subheader.TLabel").pack(anchor="w", pady=(8, 2))
                  
        harv_frame = ttk.Frame(self.detail)
        harv_frame.pack(fill="x")
        
        self.tree_harvest = ttk.Treeview(harv_frame,
                                         columns=("date", "species", "volume", "notes"),
                                         show="headings", height=6)
        for c, t, w in (("date", "Дата", 85), ("species", "Порода", 85),
                        ("volume", "Объём", 75), ("notes", "Прим.", 100)):
            self.tree_harvest.heading(c, text=t)
            self.tree_harvest.column(c, width=w, minwidth=w, anchor="w", stretch=True)
            
        h_scroll = ttk.Scrollbar(harv_frame, orient="horizontal", command=self.tree_harvest.xview)
        self.tree_harvest.configure(xscrollcommand=h_scroll.set)
        h_scroll.pack(side="bottom", fill="x")
        self.tree_harvest.pack(side="top", fill="x")

        self.tree_harvest.bind("<<TreeviewSelect>>", self._on_select_harvest)
        self.tree_harvest.bind("<Double-1>", lambda _e: self._edit_harvest())

        if editable:
            hbar = ttk.Frame(self.detail)
            hbar.pack(fill="x", pady=(8, 0))
            ttk.Button(hbar, text="+ Заготовка", style="Accent.TButton",
                       command=self._add_harvest).pack(side="left", padx=2)
            ttk.Button(hbar, text="Изменить", command=self._edit_harvest).pack(side="left", padx=2)
            ttk.Button(hbar, text="Удалить", command=self._delete_harvest).pack(side="left", padx=2)

    def _on_select(self, _e):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = int(sel[0])
        self._show_details()

    def _on_select_harvest(self, _e):
        sel = self.tree_harvest.selection()
        if sel:
            self._selected_harvest_id = int(sel[0])

    def _hard_refresh(self):
        cur_f = self.cb_forestry.get()
        self._fr_map = {"— все —": None}
        for f in forestry.list_all():
            self._fr_map[f["name"]] = f["id"]
        self.cb_forestry["values"] = list(self._fr_map)
        self.cb_forestry.set(cur_f if cur_f in self._fr_map else "— все —")
        self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        fr = self._fr_map.get(self.cb_forestry.get())
        st = self.cb_status.get()
        status = None if st in ("", "— все —") else st
        for r in cutting_area.list_all(forestry_id=fr, status=status):
            self.tree.insert("", "end", iid=str(r["id"]), values=(
                r["number"], r["forestry_name"] or "",
                r["quarter"] or "", r.get("plot") or "",
                r["area_ha"] or "",
                r["planned_volume_m3"] or "",
                r.get("fact_volume") or 0,
                r["status"],
                r.get("end_date") or "",
            ))
        if self.selected_id:
            self._show_details()

    def _show_details(self):
        if not self.selected_id:
            return
        cur = cutting_area.get(self.selected_id)
        if not cur:
            return
        self.lbl_info.config(text=(
            f"№ {cur['number']} · {cur['forestry_name'] or '—'}\n"
            f"Кв. {cur.get('quarter') or '—'} · Выд. {cur.get('plot') or '—'}\n"
            f"Состав: {cur.get('composition') or '—'}\n"
            f"План: {cur.get('planned_volume_m3') or 0} м³ · "
            f"Факт: {cur.get('fact_volume') or 0} м³"
        ))

        self.tree_plan.delete(*self.tree_plan.get_children())
        plan_rows = {r["species_id"]: r for r in
                     cutting_area.get_planned_by_species(self.selected_id)}
        fact_rows = {}
        for h in harvesting.list_all(cutting_area_id=self.selected_id):
            fact_rows[h["species_id"]] = fact_rows.get(h["species_id"], 0) + (h["volume_m3"] or 0)

        for sp in tree_species.list_all():
            plan = plan_rows.get(sp["id"], {}).get("volume_m3", 0) or 0
            fact = fact_rows.get(sp["id"], 0) or 0
            if plan or fact:
                self.tree_plan.insert("", "end", values=(
                    sp["name"], round(plan, 2), round(fact, 2),
                    round(fact - plan, 2),
                ))

        self.tree_harvest.delete(*self.tree_harvest.get_children())
        for h in harvesting.list_all(cutting_area_id=self.selected_id):
            self.tree_harvest.insert("", "end", iid=str(h["id"]), values=(
                h["date"], h["species_name"], h["volume_m3"],
                (h["notes"] or "")[:30],
            ))

    def _add(self):
        if not forestry.list_all():
            messagebox.showinfo("Инфо", "Сначала добавьте лесничество")
            return

        def save(data, spec_rows):
            try:
                ca_id = cutting_area.add(data)
                cutting_area.set_planned_by_species(ca_id, spec_rows)
                log_action("admin", "Создание лесосеки", "cutting_areas", f"Номер: {data['number']}")
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        CuttingAreaDialog(self, save)

    def _edit(self):
        if not self.selected_id:
            messagebox.showinfo("Инфо", "Выберите запись")
            return
        cur = cutting_area.get(self.selected_id)

        def save(data, spec_rows):
            try:
                cutting_area.update(self.selected_id, data)
                cutting_area.set_planned_by_species(self.selected_id, spec_rows)
                log_action("admin", "Редактирование лесосеки", "cutting_areas", f"Номер: {data['number']}")
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        CuttingAreaDialog(self, save, initial=cur)

    def _delete(self):
        if not self.selected_id:
            return
        if not messagebox.askyesno("Подтверждение", "Удалить лесосеку?"):
            return
        try:
            cutting_area.delete(self.selected_id)
            log_action("admin", "Удаление лесосеки", "cutting_areas", f"ID: {self.selected_id}")
        except Exception as e:
            messagebox.showerror("Ошибка", human_error(e))
            return
        self.selected_id = None
        self.refresh()

    def _add_harvest(self):
        if not self.selected_id:
            messagebox.showinfo("Инфо", "Сначала выберите лесосеку")
            return
        cur = cutting_area.get(self.selected_id)

        def save(data):
            try:
                harvesting.add(data)
                log_action("admin", "Добавление заготовки", "harvesting", f"Объём: {data['volume_m3']}")
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self._show_details()
        HarvestingDialog(self, save, initial={
            "cutting_area_number": cur["number"], "date": "",
        })

    def _edit_harvest(self):
        if not self._selected_harvest_id:
            messagebox.showinfo("Инфо", "Выберите запись в журнале")
            return
        cur = harvesting.get(self._selected_harvest_id)

        def save(data):
            try:
                harvesting.update(self._selected_harvest_id, data)
                log_action("admin", "Редактирование заготовки", "harvesting", f"Объём: {data['volume_m3']}")
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self._show_details()
        HarvestingDialog(self, save, initial=cur)

    def _delete_harvest(self):
        if not self._selected_harvest_id:
            return
        if not messagebox.askyesno("Подтверждение", "Удалить запись заготовки?"):
            return
        try:
            harvesting.delete(self._selected_harvest_id)
            log_action("admin", "Удаление заготовки", "harvesting", f"ID: {self._selected_harvest_id}")
        except Exception as e:
            messagebox.showerror("Ошибка", human_error(e))
            return
        self._selected_harvest_id = None
        self._show_details()