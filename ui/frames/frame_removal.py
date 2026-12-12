from tkinter import ttk, messagebox

from models import removal, cutting_area, vehicle, forestry
from ui.dialogs import RemovalDialog
from utils.errors import human_error
from database.db import log_action


class RemovalFrame(ttk.Frame):
    def __init__(self, parent, role="user"):
        super().__init__(parent, padding=8)
        self.role = role
        self.selected_id = None
        self._build()
        self.refresh()

    def _build(self):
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

        ttk.Label(filt, text="Техника:").pack(side="left", padx=(10, 0))
        self._veh_map = {"— все —": None}
        for v in vehicle.list_all():
            self._veh_map[v["plate_number"]] = v["id"]
        self.cb_vehicle = ttk.Combobox(filt, values=list(self._veh_map),
                                       state="readonly", width=16)
        self.cb_vehicle.current(0)
        self.cb_vehicle.pack(side="left", padx=4)
        self.cb_vehicle.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 6))
        editable = self.role in ("admin", "master")
        if editable:
            ttk.Button(bar, text="Добавить", style="Accent.TButton",
                       command=self._add).pack(side="left", padx=2)
            ttk.Button(bar, text="Изменить", command=self._edit).pack(side="left", padx=2)
            ttk.Button(bar, text="Удалить", command=self._delete).pack(side="left", padx=2)
        ttk.Button(bar, text="Обновить", command=self._hard_refresh).pack(side="left", padx=2)

        cols = ("date", "forestry", "quarter", "area", "species",
                "volume", "dest", "vehicle", "driver", "dist")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        for c, t, w in (
            ("date", "Дата", 95), ("forestry", "Лесничество", 160),
            ("quarter", "Кв.", 60), ("area", "Лесосека", 100),
            ("species", "Порода", 100), ("volume", "Объём, м³", 100),
            ("dest", "Куда", 150), ("vehicle", "Техника", 110),
            ("driver", "Водитель", 170), ("dist", "Км", 60),
        ):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda _e: self._edit())

    def _on_select(self, _e):
        sel = self.tree.selection()
        if sel:
            self.selected_id = int(sel[0])

    def _hard_refresh(self):
        cur_f = self.cb_forestry.get()
        cur_v = self.cb_vehicle.get()

        self._fr_map = {"— все —": None}
        for f in forestry.list_all():
            self._fr_map[f["name"]] = f["id"]
        self.cb_forestry["values"] = list(self._fr_map)
        self.cb_forestry.set(cur_f if cur_f in self._fr_map else "— все —")

        self._veh_map = {"— все —": None}
        for v in vehicle.list_all():
            self._veh_map[v["plate_number"]] = v["id"]
        self.cb_vehicle["values"] = list(self._veh_map)
        self.cb_vehicle.set(cur_v if cur_v in self._veh_map else "— все —")

        self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        fr = self._fr_map.get(self.cb_forestry.get())
        veh = self._veh_map.get(self.cb_vehicle.get())
        for r in removal.list_all(forestry_id=fr, vehicle_id=veh):
            self.tree.insert("", "end", iid=str(r["id"]), values=(
                r["date"], r.get("forestry_name") or "",
                r.get("quarter") or "", r["cutting_area_number"],
                r["species_name"], r["volume_m3"],
                r["destination"] or "", r["vehicle_plate"] or "",
                r["driver_name"] or "",
                r["distance_km"] if r["distance_km"] is not None else "",
            ))

    def _add(self):
        if not cutting_area.list_all():
            messagebox.showinfo("Инфо", "Сначала добавьте лесосеку")
            return

        def save(data):
            try:
                removal.add(data)
                log_action("admin", "Добавление вывозки", "removal", f"Объём: {data['volume_m3']}")
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        RemovalDialog(self, save)

    def _edit(self):
        if not self.selected_id:
            messagebox.showinfo("Инфо", "Выберите запись")
            return
        cur = removal.get(self.selected_id)

        def save(data):
            try:
                removal.update(self.selected_id, data)
                log_action("admin", "Редактирование вывозки", "removal", f"Объём: {data['volume_m3']}")
            except Exception as e:
                messagebox.showerror("Ошибка", human_error(e))
                return
            self.refresh()
        RemovalDialog(self, save, initial=cur)

    def _delete(self):
        if not self.selected_id:
            return
        if not messagebox.askyesno("Подтверждение", "Удалить запись?"):
            return
        try:
            removal.delete(self.selected_id)
            log_action("admin", "Удаление вывозки", "removal", f"ID: {self.selected_id}")
        except Exception as e:
            messagebox.showerror("Ошибка", human_error(e))
            return
        self.selected_id = None
        self.refresh()