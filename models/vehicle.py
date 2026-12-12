from database.db import fetch_all, fetch_one, execute


def list_all(only_active: bool = False):
    sql = "SELECT * FROM vehicles"
    if only_active:
        sql += " WHERE is_active = 1"
    sql += " ORDER BY plate_number"
    return fetch_all(sql)


def get(rec_id: int):
    return fetch_one("SELECT * FROM vehicles WHERE id=?", (rec_id,))


def add(plate_number: str, vehicle_type: str, activity: str,
        is_active: int = 1) -> int:
    return execute(
        "INSERT INTO vehicles (plate_number, vehicle_type, activity, is_active) "
        "VALUES (?, ?, ?, ?)",
        (plate_number.strip(), vehicle_type.strip(),
         (activity or "").strip(), is_active),
    )



def update(rec_id: int, plate_number: str, vehicle_type: str,
           activity: str, is_active: int) -> None:
    execute(
        "UPDATE vehicles SET plate_number=?, vehicle_type=?, activity=?, is_active=? WHERE id=?",
        (plate_number.strip(), vehicle_type.strip(),
         (activity or "").strip(), is_active, rec_id),
    )

def delete(rec_id: int) -> None:
    execute("DELETE FROM vehicles WHERE id=?", (rec_id,))