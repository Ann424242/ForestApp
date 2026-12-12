from database.db import fetch_all, fetch_one, execute


_SELECT = """
SELECT ca.*, f.name AS forestry_name,
       COALESCE((SELECT SUM(volume_m3) FROM harvesting WHERE cutting_area_id = ca.id), 0) AS fact_volume
FROM cutting_areas ca
LEFT JOIN forestries f ON f.id = ca.forestry_id
"""


def list_all(forestry_id: int = None, status: str = None):
    sql = _SELECT
    where, params = [], []
    if forestry_id:
        where.append("ca.forestry_id = ?")
        params.append(forestry_id)
    if status:
        where.append("ca.status = ?")
        params.append(status)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY ca.number"
    return fetch_all(sql, tuple(params))


def get(rec_id: int):
    return fetch_one(_SELECT + " WHERE ca.id = ?", (rec_id,))


def add(data: dict) -> int:
    return execute(
        """INSERT INTO cutting_areas
           (number, forestry_id, quarter, plot, area_ha, forest_type,
            composition, planned_volume_m3, completed_volume_m3,
            status, start_date, end_date)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            data["number"], data["forestry_id"],
            data.get("quarter"), data.get("plot"),
            data.get("area_ha"), data.get("forest_type"),
            data.get("composition"),
            data.get("planned_volume_m3"),
            0,
            data.get("status", "плановая"),
            data.get("start_date"), data.get("end_date"),
        ),
    )


def update(rec_id: int, data: dict) -> None:
    execute(
        """UPDATE cutting_areas SET
             number=?, forestry_id=?, quarter=?, plot=?, area_ha=?,
             forest_type=?, composition=?, planned_volume_m3=?,
             status=?, start_date=?, end_date=?
           WHERE id=?""",
        (
            data["number"], data["forestry_id"],
            data.get("quarter"), data.get("plot"),
            data.get("area_ha"), data.get("forest_type"),
            data.get("composition"),
            data.get("planned_volume_m3"),
            data.get("status", "плановая"),
            data.get("start_date"), data.get("end_date"),
            rec_id,
        ),
    )


def delete(rec_id: int) -> None:
    execute("DELETE FROM cutting_areas WHERE id=?", (rec_id,))


def get_planned_by_species(cutting_area_id: int):
    return fetch_all(
        """SELECT pbs.species_id, ts.name AS species, pbs.volume_m3
           FROM planned_by_species pbs
           JOIN tree_species ts ON ts.id = pbs.species_id
           WHERE pbs.cutting_area_id = ?
           ORDER BY ts.name""",
        (cutting_area_id,),
    )


def set_planned_by_species(cutting_area_id: int, rows: list[dict]) -> None:
    execute("DELETE FROM planned_by_species WHERE cutting_area_id = ?",
            (cutting_area_id,))
    for r in rows:
        if r.get("volume_m3") and r["volume_m3"] > 0:
            execute(
                "INSERT INTO planned_by_species (cutting_area_id, species_id, volume_m3) VALUES (?, ?, ?)",
                (cutting_area_id, r["species_id"], r["volume_m3"]),
            )