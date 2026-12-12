# reports/analytics.py
"""Отчёты на основе VIEW + функции для дашборда."""
from datetime import date
from database.db import fetch_all


def cutting_balance():
    return fetch_all("SELECT * FROM v_cutting_balance ORDER BY number")


def harvest_by_species():
    return fetch_all("SELECT * FROM v_harvest_by_species")


def removal_by_vehicle():
    return fetch_all("SELECT * FROM v_removal_by_vehicle")


def harvest_by_month():
    return fetch_all("SELECT * FROM v_harvest_by_month")


def top_cutting_areas():
    return fetch_all("SELECT * FROM v_top_cutting_areas")


def removal_by_destination():
    return fetch_all("SELECT * FROM v_removal_by_destination")


def plan_vs_fact_species():
    return fetch_all("SELECT * FROM v_plan_vs_fact_species")


def year_declaration():
    return fetch_all("SELECT * FROM v_year_declaration")


def overdue_areas():
    today = date.today().isoformat()
    return fetch_all(
        """SELECT number, forestry, status, end_date
           FROM v_cutting_balance
           WHERE status != 'закрыта'
             AND end_date IS NOT NULL
             AND end_date < ?
           ORDER BY end_date""",
        (today,),
    )


def harvest_by_month_full():
    """Возвращает 12 месяцев текущего года (с нулями, где нет данных)."""
    year = date.today().year
    rows = fetch_all(
        """SELECT substr(date, 1, 7) AS month,
                  ROUND(SUM(volume_m3), 2) AS total_m3
           FROM harvesting
           WHERE substr(date, 1, 4) = ?
           GROUP BY month""",
        (str(year),),
    )
    by_month = {r["month"]: r["total_m3"] for r in rows}
    result = []
    for m in range(1, 13):
        key = f"{year}-{m:02d}"
        result.append({
            "month": key,
            "total_m3": by_month.get(key, 0),
        })
    return result


def dashboard_summary():
    in_work = fetch_all(
        "SELECT COUNT(*) AS cnt FROM cutting_areas WHERE status='в работе'"
    )[0]["cnt"]

    year = date.today().isoformat()[:4]

    declared_year = fetch_all(
        """SELECT COALESCE(SUM(planned_volume_m3), 0) AS total
           FROM cutting_areas
           WHERE substr(COALESCE(start_date, '1970-01-01'), 1, 4) = ?
              OR substr(COALESCE(end_date,   '1970-01-01'), 1, 4) = ?""",
        (year, year),
    )[0]["total"]

    harvested_year = fetch_all(
        "SELECT COALESCE(SUM(volume_m3), 0) AS total FROM harvesting "
        "WHERE substr(date, 1, 4) = ?", (year,)
    )[0]["total"]

    closed_m3 = fetch_all(
        "SELECT COALESCE(SUM(planned_volume_m3), 0) AS total "
        "FROM cutting_areas WHERE status='закрыта'"
    )[0]["total"]

    return {
        "in_work": in_work,
        "declared_year": round(declared_year, 2),
        "harvested_year": round(harvested_year, 2),
        "closed_m3": round(closed_m3, 2),
    }