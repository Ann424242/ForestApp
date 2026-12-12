import csv
from tkinter import filedialog, messagebox


def export_rows_to_csv(rows: list[dict], suggested_name: str = "report.csv"):
    if not rows:
        messagebox.showinfo("Экспорт", "Нет данных для экспорта")
        return None

    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        initialfile=suggested_name,
        filetypes=[("CSV файлы", "*.csv"), ("Все файлы", "*.*")],
    )
    if not path:
        return None

    headers = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=headers, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)

    messagebox.showinfo("Экспорт", f"Сохранено:\n{path}")
    return path