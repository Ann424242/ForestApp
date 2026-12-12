from database.db import fetch_all, fetch_one, execute


_SELECT = """
SELECT h.*, ca.number AS cutting_area_number, ts.name AS species_name
FROM harvesting h
JOIN cutting_areas ca ON ca.id = h.cutting_area_id
JOIN tree_species ts  ON ts.id = h.species_id
"""


def list_all(cutting_area_id: int = None, species_id: int = None):
    sql = _SELECT
    where, params = [], []
    if cutting_area_id:
        where.append("h.cutting_area_id = ?")
        params.append(cutting_area_id)
    if species_id:
        where.append("h.species_id = ?")
        params.append(species_id)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY h.date DESC, h.id DESC"
    return fetch_all(sql, tuple(params))


def get(rec_id: int):
    return fetch_one(_SELECT + " WHERE h.id = ?", (rec_id,))


def add(data: dict) -> int:
    """data: date, cutting_area_id, species_id, volume_m3, notes"""
    return execute(
        """INSERT INTO harvesting
           (date, cutting_area_id, species_id, volume_m3, notes)
           VALUES (?, ?, ?, ?, ?)""",
        (
            data["date"], data["cutting_area_id"], data["species_id"],
            data["volume_m3"], data.get("notes", ""),
        ),
    )


def update(rec_id: int, data: dict) -> None:
    execute(
        """UPDATE harvesting SET
             date=?, cutting_area_id=?, species_id=?, volume_m3=?, notes=?
           WHERE id=?""",
        (
            data["date"], data["cutting_area_id"], data["species_id"],
            data["volume_m3"], data.get("notes", ""),
            rec_id,
        ),
    )


def delete(rec_id: int) -> None:
    execute("DELETE FROM harvesting WHERE id=?", (rec_id,))