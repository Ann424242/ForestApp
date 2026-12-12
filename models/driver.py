from database.db import fetch_all, fetch_one, execute


_SELECT = """
SELECT d.*, v.plate_number AS vehicle_plate, v.vehicle_type AS vehicle_type
FROM drivers d
LEFT JOIN vehicles v ON v.id = d.vehicle_id
"""


def list_all(only_active: bool = False):
    sql = _SELECT
    if only_active:
        sql += " WHERE d.is_active = 1"
    sql += " ORDER BY d.full_name"
    return fetch_all(sql)


def get(rec_id: int):
    return fetch_one(_SELECT + " WHERE d.id=?", (rec_id,))


def add(full_name: str, employee_number: str = "",
        vehicle_id: int = None, is_active: int = 1) -> int:
    return execute(
        "INSERT INTO drivers (full_name, employee_number, vehicle_id, is_active) "
        "VALUES (?, ?, ?, ?)",
        (full_name.strip(), employee_number.strip() or None,
         vehicle_id, is_active),
    )


def update(rec_id: int, full_name: str, employee_number: str,
           vehicle_id: int, is_active: int) -> None:
    execute(
        "UPDATE drivers SET full_name=?, employee_number=?, vehicle_id=?, is_active=? WHERE id=?",
        (full_name.strip(), employee_number.strip() or None,
         vehicle_id, is_active, rec_id),
    )


def delete(rec_id: int) -> None:
    execute("DELETE FROM drivers WHERE id=?", (rec_id,))