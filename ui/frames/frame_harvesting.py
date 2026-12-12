from tkinter import ttk, messagebox

from models import harvesting, cutting_area, tree_species
from ui.dialogs import HarvestingDialog


class HarvestingFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=8)
        self.selected_id = None
        self._build()
        self.refresh()

    def _build(self):
        filt = ttk.Frame(self)
        filt.pack(fill="x", pady=(0, 4))

        ttk.Label(filt, text="Лесосека:").pack(side="left")
        self._ca_map = {"— все —": None}
        for a in cutting_area.list_all():
            self._ca_map[a["number"]] = a["id"]
        self.cb_area = ttk.Combobox(filt, values=list(self._ca_map),
                                    state="readonly", width=20)
        self.cb_area.current(0)
        self.cb_area.pack(side="left", padx=4)
        self.cb_area.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Label(filt, text="Порода:").pack(side="left", padx=(10, 0))
        self._sp_map = {"— все —": None}
        for s in tree_species.list_all():
            self._sp_map[s["name"]] = s["id"]
        self.cb_species = ttk.Combobox(filt, values=list(self._sp_map),
                                       state="readonly", width=16)
        self.cb_species.current(0)
        self.cb_species.pack(side="left", padx=4)
        self.cb_species.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 6))
        ttk.Button(bar, text="Добавить", command=self._add).pack(side="left", padx=2)
        ttk.Button(bar, text="Изменить", command=self._edit).pack(side="left", padx=2)
        ttk.Button(bar, text="Удалить", command=self._delete).pack(side="left", padx=2)
        ttk.Button(bar, text="Обновить", command=self._hard_refresh).pack(side="left", padx=2)

        cols = ("id", "date", "area", "species", "volume", "notes")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        for c, t, w in (("id", "ID", 45), ("date", "Дата", 100),
                        ("area", "Лесосека", 150), ("species", "Порода", 130),
                        ("volume", "Объём, м³", 110), ("notes", "Примечание", 260)):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def _on_select(self, _e):
        sel = self.tree.selection()
        if sel:
            self.selected_id = int(sel[0])

    def _hard_refresh(self):
        cur_a = self.cb_area.get()
        cur_s = self.cb_species.get()
        self._ca_map = {"— все —": None}
        for a in cutting_area.list_all():
            self._ca_map[a["number"]] = a["id"]
        self.cb_area["values"] = list(self._ca_map)
        self.cb_area.set(cur_a if cur_a in self._ca_map else "— все —")

        self._sp_map = {"— все —": None}
        for s in tree_species.list_all():
            self._sp_map[s["name"]] = s["id"]
        self.cb_species["values"] = list(self._sp_map)
        self.cb_species.set(cur_s if cur_s in self._sp_map else "— все —")
        self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        ca = self._ca_map.get(self.cb_area.get())
        sp = self._sp_map.get(self.cb_species.get())
        for r in harvesting.list_all(cutting_area_id=ca, species_id=sp):
            self.tree.insert("", "end", iid=str(r["id"]), values=(
                r["id"], r["date"], r["cutting_area_number"],
                r["species_name"], r["volume_m3"], r["notes"] or ""))

    def _add(self):
        if not cutting_area.list_all():
            messagebox.showinfo("Инфо", "Сначала добавьте лесосеку")
            return

        def save(data):
            try:
                harvesting.add(data)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить: {e}")
                return
            self.refresh()
        HarvestingDialog(self, save)

    def _edit(self):
        if not self.selected_id:
            messagebox.showinfo("Инфо", "Выберите запись")
            return
        cur = harvesting.get(self.selected_id)

        def save(data):
            try:
                harvesting.update(self.selected_id, data)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось изменить: {e}")
                return
            self.refresh()
        HarvestingDialog(self, save, initial=cur)

    def _delete(self):
        if not self.selected_id:
            return
        if not messagebox.askyesno("Подтверждение", "Удалить запись?"):
            return
        try:
            harvesting.delete(self.selected_id)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Нельзя удалить: {e}")
            return
        self.selected_id = None
        self.refresh()