import tkinter as tk
from tkinter import ttk, messagebox

from config import STATUSES, VEHICLE_TYPES, FOREST_TYPES
from utils.validators import is_valid_date, parse_float
from utils.date_mask import DateEntry
from models import (forestry, tree_species, vehicle, driver,
                    cutting_area, user as user_model)

# Каркас диалога
class BaseDialog(tk.Toplevel):

    def __init__(self, parent, title, size="480x600"):
        super().__init__(parent)
        self.title(title)
        self.geometry(size)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self._centered = False

        self.bind("<Escape>", lambda _e: self.destroy())

    def _center(self):
        if self._centered:
            return
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        pw = self.master.winfo_width()
        ph = self.master.winfo_height()
        px = self.master.winfo_rootx()
        py = self.master.winfo_rooty()
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        self._centered = True

    def _buttons(self, parent, on_save):
        """Кнопки Сохранить/Отмена"""
        btns = ttk.Frame(parent)
        btns.grid(row=99, column=0, columnspan=2, sticky="ew", pady=12)
        ttk.Button(btns, text="Сохранить", style="Accent.TButton",
                   command=on_save).pack(side="left", padx=6)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side="left", padx=6)

        self.bind("<Return>", lambda _e: on_save())
        self.bind("<KP_Enter>", lambda _e: on_save())
        self.bind("<Control-s>", lambda _e: on_save())


def _row(parent, label, widget, r, pady=4):
    ttk.Label(parent, text=label).grid(row=r, column=0, sticky="w", pady=pady)
    widget.grid(row=r, column=1, sticky="ew", pady=pady)
    return widget

# Лесничество
class ForestryDialog(BaseDialog):
    def __init__(self, parent, on_save, initial=None):
        super().__init__(parent, "Лесничество", "440x300")
        self.on_save = on_save
        initial = initial or {}

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        self.e_name = _row(frm, "Название*:", ttk.Entry(frm), 0)
        self.e_district = _row(frm, "Район:", ttk.Entry(frm), 1)
        self.e_area = _row(frm, "Площадь, га:", ttk.Entry(frm), 2)

        if initial:
            self.e_name.insert(0, initial.get("name", ""))
            self.e_district.insert(0, initial.get("district") or "")
            if initial.get("area_ha") is not None:
                self.e_area.insert(0, str(initial["area_ha"]))

        self._buttons(frm, self._save)
        self._center()

    def _save(self):
        name = self.e_name.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Укажите название")
            return
        area = parse_float(self.e_area.get())
        self.on_save(name, self.e_district.get().strip(), area)
        self.destroy()

# Порода
class SpeciesDialog(BaseDialog):
    def __init__(self, parent, on_save, initial=None):
        super().__init__(parent, "Порода", "400x220")
        self.on_save = on_save
        initial = initial or {}

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        self.e_name = _row(frm, "Название*:", ttk.Entry(frm), 0)
        self.e_code = _row(frm, "Код:", ttk.Entry(frm), 1)

        if initial:
            self.e_name.insert(0, initial.get("name", ""))
            self.e_code.insert(0, initial.get("code") or "")

        self._buttons(frm, self._save)
        self._center()

    def _save(self):
        name = self.e_name.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Укажите название")
            return
        self.on_save(name, self.e_code.get().strip())
        self.destroy()


# Техника

class VehicleDialog(BaseDialog):
    def __init__(self, parent, on_save, initial=None):
        super().__init__(parent, "Техника", "440x320")
        self.on_save = on_save
        initial = initial or {}

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        self.e_plate = _row(frm, "Госномер*:", ttk.Entry(frm), 0)
        self.cb_type = _row(frm, "Тип:",
                            ttk.Combobox(frm, values=VEHICLE_TYPES,
                                         state="readonly"), 1)
        self.cb_type.current(0)
        self.e_activity = _row(frm, "Занята:", ttk.Entry(frm), 2)

        self.var_active = tk.IntVar(value=1)
        ttk.Checkbutton(frm, text="Активна", variable=self.var_active).grid(
            row=3, column=1, sticky="w", pady=4)

        if initial:
            self.e_plate.insert(0, initial.get("plate_number", ""))
            if initial.get("vehicle_type"):
                self.cb_type.set(initial["vehicle_type"])
            self.e_activity.insert(0, initial.get("activity") or "")
            self.var_active.set(initial.get("is_active", 1))

        self._buttons(frm, self._save)
        self._center()

    def _save(self):
        plate = self.e_plate.get().strip()
        if not plate:
            messagebox.showerror("Ошибка", "Укажите госномер")
            return
        self.on_save(plate, self.cb_type.get(),
                     self.e_activity.get().strip(),
                     self.var_active.get())
        self.destroy()

# Водитель
class DriverDialog(BaseDialog):
    def __init__(self, parent, on_save, initial=None):
        super().__init__(parent, "Водитель", "460x340")
        self.on_save = on_save
        initial = initial or {}

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        self.e_fio = _row(frm, "ФИО*:", ttk.Entry(frm), 0)
        self.e_emp = _row(frm, "Табельный №:", ttk.Entry(frm), 1)

        vehicles = vehicle.list_all()
        self._veh_map = {"— не закреплена —": None}
        for v in vehicles:
            label = f"{v['plate_number']} ({v.get('vehicle_type') or '—'})"
            self._veh_map[label] = v["id"]
        self.cb_vehicle = _row(frm, "Техника:",
                               ttk.Combobox(frm, values=list(self._veh_map),
                                            state="readonly"), 2)
        self.cb_vehicle.current(0)

        self.var_active = tk.IntVar(value=1)
        ttk.Checkbutton(frm, text="Активен", variable=self.var_active).grid(
            row=3, column=1, sticky="w", pady=4)

        if initial:
            self.e_fio.insert(0, initial.get("full_name", ""))
            self.e_emp.insert(0, initial.get("employee_number") or "")
            vid = initial.get("vehicle_id")
            if vid:
                for label, ident in self._veh_map.items():
                    if ident == vid:
                        self.cb_vehicle.set(label)
                        break
            self.var_active.set(initial.get("is_active", 1))

        self._buttons(frm, self._save)
        self._center()

    def _save(self):
        fio = self.e_fio.get().strip()
        if not fio:
            messagebox.showerror("Ошибка", "Укажите ФИО")
            return
        self.on_save(fio, self.e_emp.get().strip(),
                     self._veh_map.get(self.cb_vehicle.get()),
                     self.var_active.get())
        self.destroy()

# Лесосека с попородной кубатурой

class CuttingAreaDialog(BaseDialog):
    def __init__(self, parent, on_save, initial=None):
        super().__init__(parent, "Лесосека", "640x850")
        self.on_save = on_save
        initial = initial or {}

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        self.e_number = _row(frm, "Номер*:", ttk.Entry(frm), 0)

        forestries = forestry.list_all()
        self._fr_map = {f["name"]: f["id"] for f in forestries}
        self.cb_forestry = _row(frm, "Лесничество*:",
                                ttk.Combobox(frm, values=list(self._fr_map),
                                             state="readonly"), 1)
        if self._fr_map:
            self.cb_forestry.current(0)

        self.e_quarter = _row(frm, "Квартал:", ttk.Entry(frm), 2)
        self.e_plot = _row(frm, "Выдел:", ttk.Entry(frm), 3)
        self.e_area = _row(frm, "Площадь, га:", ttk.Entry(frm), 4)
        self.cb_forest = _row(frm, "Тип леса:",
                              ttk.Combobox(frm, values=FOREST_TYPES), 5)
        self.e_composition = _row(frm, "Состав:", ttk.Entry(frm), 6)
        self.e_plan = _row(frm, "План, м³:", ttk.Entry(frm), 7)
        
        self.cb_status = _row(frm, "Статус:",
                              ttk.Combobox(frm, values=STATUSES,
                                           state="readonly"), 8)
        self.cb_status.current(0)
        self.e_start = _row(frm, "Дата начала:", DateEntry(frm), 9)
        self.e_end = _row(frm, "Дата окончания:", DateEntry(frm), 10)

        ttk.Label(frm, text="Плановая кубатура по породам:",
                  font=("Segoe UI", 10, "bold")).grid(
            row=11, column=0, columnspan=2, sticky="w", pady=(12, 4))

        spec_frame = ttk.Frame(frm)
        spec_frame.grid(row=12, column=0, columnspan=2, sticky="ew")
        for col in range(6):
            spec_frame.columnconfigure(col, weight=1)

        self._species = tree_species.list_all()
        self._spec_entries = {}
        for i, sp in enumerate(self._species):
            r = i // 3
            c = (i % 3) * 2
            ttk.Label(spec_frame, text=sp["name"] + ":").grid(
                row=r, column=c, sticky="w", padx=(0, 4), pady=2)
            ent = ttk.Entry(spec_frame, width=8)
            ent.grid(row=r, column=c + 1, sticky="w", padx=(0, 12), pady=2)
            self._spec_entries[sp["id"]] = ent

        if initial and initial.get("id"):
            for row in cutting_area.get_planned_by_species(initial["id"]):
                ent = self._spec_entries.get(row["species_id"])
                if ent and row["volume_m3"]:
                    ent.insert(0, str(row["volume_m3"]))

        if initial:
            self.e_number.insert(0, initial.get("number", ""))
            if initial.get("forestry_name") in self._fr_map:
                self.cb_forestry.set(initial["forestry_name"])
            self.e_quarter.insert(0, initial.get("quarter") or "")
            self.e_plot.insert(0, initial.get("plot") or "")
            if initial.get("area_ha") is not None:
                self.e_area.insert(0, str(initial["area_ha"]))
            if initial.get("forest_type"):
                self.cb_forest.set(initial["forest_type"])
            self.e_composition.insert(0, initial.get("composition") or "")
            if initial.get("planned_volume_m3") is not None:
                self.e_plan.insert(0, str(initial["planned_volume_m3"]))
            if initial.get("status") in STATUSES:
                self.cb_status.set(initial["status"])
            if initial.get("start_date"):
                self.e_start.insert(0, initial["start_date"])
            if initial.get("end_date"):
                self.e_end.insert(0, initial["end_date"])

        self._buttons(frm, self._save)
        self._center()

    def _save(self):
        number = self.e_number.get().strip()
        if not number:
            messagebox.showerror("Ошибка", "Укажите номер")
            return
        fr_id = self._fr_map.get(self.cb_forestry.get())
        if not fr_id:
            messagebox.showerror("Ошибка", "Выберите лесничество")
            return

        start = self.e_start.get().strip() or None
        end = self.e_end.get().strip() or None
        if start and not is_valid_date(start):
            messagebox.showerror("Ошибка", "Дата начала — формат ГГГГ-ММ-ДД")
            return
        if end and not is_valid_date(end):
            messagebox.showerror("Ошибка", "Дата окончания — формат ГГГГ-ММ-ДД")
            return

        data = {
            "number": number,
            "forestry_id": fr_id,
            "quarter": self.e_quarter.get().strip() or None,
            "plot": self.e_plot.get().strip() or None,
            "area_ha": parse_float(self.e_area.get()),
            "forest_type": self.cb_forest.get().strip() or None,
            "composition": self.e_composition.get().strip() or None,
            "planned_volume_m3": parse_float(self.e_plan.get()),
            "status": self.cb_status.get(),
            "start_date": start,
            "end_date": end,
        }

        spec_rows = []
        for sp in self._species:
            ent = self._spec_entries[sp["id"]]
            val = parse_float(ent.get())
            if val and val > 0:
                spec_rows.append({"species_id": sp["id"], "volume_m3": val})

        self.on_save(data, spec_rows)
        self.destroy()


# Заготовка
class HarvestingDialog(BaseDialog):
    def __init__(self, parent, on_save, initial=None):
        super().__init__(parent, "Заготовка", "480x460")
        self.on_save = on_save
        initial = initial or {}

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        self.e_date = _row(frm, "Дата*:", DateEntry(frm), 0)

        areas = cutting_area.list_all()
        self._ca_map = {a["number"]: a["id"] for a in areas}
        self.cb_area = _row(frm, "Лесосека*:",
                            ttk.Combobox(frm, values=list(self._ca_map),
                                         state="readonly"), 1)
        if self._ca_map:
            self.cb_area.current(0)

        species = tree_species.list_all()
        self._sp_map = {s["name"]: s["id"] for s in species}
        self.cb_species = _row(frm, "Порода*:",
                               ttk.Combobox(frm, values=list(self._sp_map),
                                            state="readonly"), 2)
        if self._sp_map:
            self.cb_species.current(0)

        self.e_vol = _row(frm, "Объём, м³*:", ttk.Entry(frm), 3)

        ttk.Label(frm, text="Примечание:").grid(row=4, column=0, sticky="nw", pady=4)
        self.t_notes = tk.Text(frm, height=4, width=30)
        self.t_notes.grid(row=4, column=1, sticky="ew", pady=4)

        self.t_notes.bind("<Return>", lambda _e: None)

        if initial:
            self.e_date.insert(0, initial.get("date", ""))
            if initial.get("cutting_area_number") in self._ca_map:
                self.cb_area.set(initial["cutting_area_number"])
            if initial.get("species_name") in self._sp_map:
                self.cb_species.set(initial["species_name"])
            if initial.get("volume_m3") is not None:
                self.e_vol.insert(0, str(initial["volume_m3"]))
            if initial.get("notes"):
                self.t_notes.insert("1.0", initial["notes"])

        self._buttons(frm, self._save)
        self._center()

    def _save(self):
        d = self.e_date.get().strip()
        if not is_valid_date(d):
            messagebox.showerror("Ошибка", "Дата — формат ГГГГ-ММ-ДД")
            return
        ca = self._ca_map.get(self.cb_area.get())
        sp = self._sp_map.get(self.cb_species.get())
        vol = parse_float(self.e_vol.get())
        if not ca or not sp:
            messagebox.showerror("Ошибка", "Выберите лесосеку и породу")
            return
        if vol is None or vol <= 0:
            messagebox.showerror("Ошибка", "Объём — положительное число")
            return
        self.on_save({
            "date": d,
            "cutting_area_id": ca,
            "species_id": sp,
            "volume_m3": vol,
            "notes": self.t_notes.get("1.0", "end").strip(),
        })
        self.destroy()


# Вывозка
class RemovalDialog(BaseDialog):
    def __init__(self, parent, on_save, initial=None):
        super().__init__(parent, "Вывозка", "500x660")
        self.on_save = on_save
        initial = initial or {}

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        self.e_date = _row(frm, "Дата*:", DateEntry(frm), 0)

        forestries = forestry.list_all()
        self._fr_map = {"— не указано —": None}
        for f in forestries:
            self._fr_map[f["name"]] = f["id"]
        self.cb_forestry = _row(frm, "Лесничество:",
                                ttk.Combobox(frm, values=list(self._fr_map),
                                             state="readonly"), 1)
        self.cb_forestry.current(0)

        areas = cutting_area.list_all()
        self._ca_map = {a["number"]: a["id"] for a in areas}
        self.cb_area = _row(frm, "Лесосека*:",
                            ttk.Combobox(frm, values=list(self._ca_map),
                                         state="readonly"), 2)
        if self._ca_map:
            self.cb_area.current(0)

        self.e_quarter = _row(frm, "Квартал:", ttk.Entry(frm), 3)

        species = tree_species.list_all()
        self._sp_map = {s["name"]: s["id"] for s in species}
        self.cb_species = _row(frm, "Порода*:",
                               ttk.Combobox(frm, values=list(self._sp_map),
                                            state="readonly"), 4)
        if self._sp_map:
            self.cb_species.current(0)

        self.e_vol = _row(frm, "Объём, м³*:", ttk.Entry(frm), 5)
        self.e_dest = _row(frm, "Пункт назначения:", ttk.Entry(frm), 6)

        vehicles = vehicle.list_all(only_active=True)
        self._veh_map = {"—": None}
        for v in vehicles:
            self._veh_map[f"{v['plate_number']} ({v.get('vehicle_type') or '—'})"] = v["id"]
        self.cb_vehicle = _row(frm, "Техника:",
                               ttk.Combobox(frm, values=list(self._veh_map),
                                            state="readonly"), 7)
        self.cb_vehicle.current(0)

        drivers = driver.list_all(only_active=True)
        self._drv_map = {"—": None}
        for d in drivers:
            self._drv_map[d["full_name"]] = d["id"]
        self.cb_driver = _row(frm, "Водитель:",
                              ttk.Combobox(frm, values=list(self._drv_map),
                                           state="readonly"), 8)
        self.cb_driver.current(0)

        self.e_dist = _row(frm, "Расстояние, км:", ttk.Entry(frm), 9)

        if initial:
            self.e_date.insert(0, initial.get("date", ""))
            if initial.get("forestry_name") in self._fr_map:
                self.cb_forestry.set(initial["forestry_name"])
            if initial.get("cutting_area_number") in self._ca_map:
                self.cb_area.set(initial["cutting_area_number"])
            self.e_quarter.insert(0, initial.get("quarter") or "")
            if initial.get("species_name") in self._sp_map:
                self.cb_species.set(initial["species_name"])
            if initial.get("volume_m3") is not None:
                self.e_vol.insert(0, str(initial["volume_m3"]))
            self.e_dest.insert(0, initial.get("destination") or "")
            if initial.get("vehicle_id"):
                for label, vid in self._veh_map.items():
                    if vid == initial["vehicle_id"]:
                        self.cb_vehicle.set(label)
                        break
            if initial.get("driver_id"):
                for label, did in self._drv_map.items():
                    if did == initial["driver_id"]:
                        self.cb_driver.set(label)
                        break
            if initial.get("distance_km") is not None:
                self.e_dist.insert(0, str(initial["distance_km"]))

        self._buttons(frm, self._save)
        self._center()

    def _save(self):
        d = self.e_date.get().strip()
        if not is_valid_date(d):
            messagebox.showerror("Ошибка", "Дата — формат ГГГГ-ММ-ДД")
            return
        ca = self._ca_map.get(self.cb_area.get())
        sp = self._sp_map.get(self.cb_species.get())
        vol = parse_float(self.e_vol.get())
        if not ca or not sp:
            messagebox.showerror("Ошибка", "Выберите лесосеку и породу")
            return
        if vol is None or vol <= 0:
            messagebox.showerror("Ошибка", "Объём — положительное число")
            return
        self.on_save({
            "date": d,
            "cutting_area_id": ca,
            "species_id": sp,
            "volume_m3": vol,
            "destination": self.e_dest.get().strip() or None,
            "vehicle_id": self._veh_map.get(self.cb_vehicle.get()),
            "driver_id": self._drv_map.get(self.cb_driver.get()),
            "distance_km": parse_float(self.e_dist.get()),
            "quarter": self.e_quarter.get().strip() or None,
            "forestry_id": self._fr_map.get(self.cb_forestry.get()),
        })
        self.destroy()


# Пользователь
class UserDialog(BaseDialog):
    def __init__(self, parent, on_save, initial=None):
        super().__init__(parent, "Пользователь", "420x320")
        self.on_save = on_save
        initial = initial or {}
        self._is_edit = bool(initial)

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        self.e_username = _row(frm, "Логин*:", ttk.Entry(frm), 0)
        self.e_pass = _row(frm, "Пароль" + ("" if self._is_edit else "*") + ":",
                           ttk.Entry(frm, show="*"), 1)
        self.var_show_pass = tk.IntVar()
        ttk.Checkbutton(frm, text="Показать пароль", 
                        variable=self.var_show_pass,
                        command=lambda: self.e_pass.config(show="" if self.var_show_pass.get() else "*")
                        ).grid(row=2, column=1, sticky="w", pady=(0, 4))
        self._roles = ["user", "master", "admin"]
        self.cb_role = _row(frm, "Роль:",
                            ttk.Combobox(frm, values=self._roles,
                                         state="readonly"), 2)
        self.cb_role.current(0)

        if self._is_edit:
            self.e_username.insert(0, initial.get("username", ""))
            if initial.get("role") in self._roles:
                self.cb_role.set(initial["role"])
            ttk.Label(frm, text="(пусто — пароль не меняется)",
                      foreground="gray").grid(row=3, column=1, sticky="w")

        self._buttons(frm, self._save)
        self._center()

    def _save(self):
        username = self.e_username.get().strip()
        if not username:
            messagebox.showerror("Ошибка", "Укажите логин")
            return
        
        password = self.e_pass.get()
        if not self._is_edit and not password:
            messagebox.showerror("Ошибка", "Укажите пароль")
            return
            
        if password and len(password) < 5:
            messagebox.showerror("Ошибка", "Пароль должен содержать минимум 5 символов")
            return
            
        self.on_save(username, password, self.cb_role.get())
        self.destroy()
        