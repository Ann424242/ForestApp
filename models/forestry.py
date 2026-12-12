from database.db import fetch_all, fetch_one, execute


def list_all():
    return fetch_all("SELECT * FROM forestries ORDER BY name")


def get(rec_id: int):
    return fetch_one("SELECT * FROM forestries WHERE id=?", (rec_id,))

def add(name: str, district: str = "", area_ha: float = None) -> int:
    return execute(
        "INSERT INTO forestries (name, district, area_ha) VALUES (?, ?, ?)",
        (name.strip(), district.strip(), area_ha),
    )

def update(rec_id: int, name: str, district: str, area_ha: float) -> None:
    execute(
        "UPDATE forestries SET name=?, district=?, area_ha=? WHERE id=?",
        (name.strip(), district.strip(), area_ha, rec_id),
    )


def delete(rec_id: int) -> None:
    execute("DELETE FROM forestries WHERE id=?", (rec_id,))
    