from database.db import fetch_all, fetch_one, execute

_SELECT = """
SELECT r.*,
       ca.number       AS cutting_area_number,
       ts.name         AS species_name,
       v.plate_number  AS vehicle_plate,
       d.full_name     AS driver_name,
       f.name          AS forestry_name
FROM removal r
JOIN cutting_areas ca ON ca.id = r.cutting_area_id
JOIN tree_species ts  ON ts.id = r.species_id
LEFT JOIN vehicles v  ON v.id = r.vehicle_id
LEFT JOIN drivers  d  ON d.id = r.driver_id
LEFT JOIN forestries f ON f.id = r.forestry_id
"""


def list_all(cutting_area_id: int = None, vehicle_id: int = None,
             forestry_id: int = None):
    sql = _SELECT
    where, params = [], []
    if cutting_area_id:
        where.append("r.cutting_area_id = ?")
        params.append(cutting_area_id)
    if vehicle_id:
        where.append("r.vehicle_id = ?")
        params.append(vehicle_id)
    if forestry_id:
        where.append("r.forestry_id = ?")
        params.append(forestry_id)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY r.date DESC, r.id DESC"
    return fetch_all(sql, tuple(params))



def get(rec_id: int):
    return fetch_one(_SELECT + " WHERE r.id = ?", (rec_id,))

def add(data: dict) -> int:
    return execute(
        """INSERT INTO removal
           (date, cutting_area_id, species_id, volume_m3, destination,
            vehicle_id, driver_id, distance_km, quarter, forestry_id)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            data["date"], data["cutting_area_id"], data["species_id"],
            data["volume_m3"], data.get("destination"),
            data.get("vehicle_id"), data.get("driver_id"),
            data.get("distance_km"), data.get("quarter"),
            data.get("forestry_id"),
        ),
    )


def update(rec_id: int, data: dict) -> None:
    execute(
        """UPDATE removal SET
             date=?, cutting_area_id=?, species_id=?, volume_m3=?,
             destination=?, vehicle_id=?, driver_id=?, distance_km=?,
             quarter=?, forestry_id=?
           WHERE id=?""",
        (
            data["date"], data["cutting_area_id"], data["species_id"],
            data["volume_m3"], data.get("destination"),
            data.get("vehicle_id"), data.get("driver_id"),
            data.get("distance_km"), data.get("quarter"),
            data.get("forestry_id"),
            rec_id,
        ),
    )


def delete(rec_id: int) -> None:
    execute("DELETE FROM removal WHERE id=?", (rec_id,))