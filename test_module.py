import os
import unittest
import sqlite3

from database import db as db_module
from database.db import get_connection, init_db
from models import (
    cutting_area,
    harvesting,
    removal,
    forestry,
    tree_species,
    vehicle,
    driver,
    user,
)


def _user_tables(cur):
    return [
        row[0] for row in cur.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
    ]


def _db_path():
    for attr in ("DB_PATH", "DATABASE", "DB_FILE", "DB_NAME"):
        value = getattr(db_module, attr, None)
        if isinstance(value, str):
            return value
    return os.path.join(os.path.dirname(db_module.__file__), "..", "forest.db")


_DELETE_ORDER = [
    "audit_log",
    "removal",
    "harvesting",
    "planned_by_species",
    "cutting_areas",
    "drivers",
    "vehicles",
    "forestries",
    "tree_species",
    "users",
]


def reset_database():
    conn = get_connection()
    try:
        cur = conn.cursor()
        conn.commit()
        cur.execute("PRAGMA foreign_keys = OFF")

        existing = set(_user_tables(cur))

        for table in _DELETE_ORDER:
            if table in existing:
                cur.execute(f'DELETE FROM "{table}"')

        for table in existing - set(_DELETE_ORDER):
            cur.execute(f'DELETE FROM "{table}"')

        if cur.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='sqlite_sequence'"
        ).fetchone():
            cur.execute("DELETE FROM sqlite_sequence")

        cur.execute("PRAGMA foreign_keys = ON")
        conn.commit()
    finally:
        conn.close()


def _seed_reference_data():
    conn = get_connection()
    try:
        cur = conn.cursor()
        tables = set(_user_tables(cur))

        if "forestries" in tables:
            cur.execute(
                "INSERT OR IGNORE INTO forestries (id, name) VALUES (1, ?)",
                ("Лесничество (тест)",),
            )
        if "tree_species" in tables:
            cur.execute(
                "INSERT OR IGNORE INTO tree_species (id, name) VALUES (1, ?)",
                ("Сосна",),
            )
        conn.commit()
    finally:
        conn.close()


class TestForestApp(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        path = _db_path()
        if os.path.exists(path):
            os.remove(path)
        init_db()

    def setUp(self):
        reset_database()
        _seed_reference_data()

        self.ca_id = cutting_area.add({
            "number": "TEST-01",
            "forestry_id": 1,
            "planned_volume_m3": 1000.0,
            "status": "плановая",
        })

    def tearDown(self):
        try:
            get_connection().close()
        except Exception:
            pass

    def test_add_cutting_area(self):
        """Проверка добавления лесосеки."""
        ca = cutting_area.get(self.ca_id)
        self.assertIsNotNone(ca)
        self.assertEqual(ca["number"], "TEST-01")
        self.assertEqual(ca["planned_volume_m3"], 1000.0)

    def test_trigger_removal_check(self):
        """Проверка запрета вывозки больше, чем заготовлено."""
        harvesting.add({
            "date": "2026-01-01",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 100.0,
        })
        with self.assertRaises(sqlite3.IntegrityError) as context:
            removal.add({
                "date": "2026-01-02",
                "cutting_area_id": self.ca_id,
                "species_id": 1,
                "volume_m3": 150.0,
            })
        self.assertIn("Нельзя вывезти больше", str(context.exception))

    def test_auto_close_on_harvest(self):
        """Проверка автозакрытия лесосеки при выполнении плана."""
        harvesting.add({
            "date": "2026-01-01",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 1000.0,
        })
        ca = cutting_area.get(self.ca_id)
        self.assertEqual(ca["status"], "закрыта")

    def test_update_cutting_area(self):
        """Обновление лесосеки меняет данные в БД."""
        cutting_area.update(self.ca_id, {
            "number": "TEST-01-UPD",
            "forestry_id": 1,
            "planned_volume_m3": 1500.0,
            "status": "в работе",
        })
        ca = cutting_area.get(self.ca_id)
        self.assertEqual(ca["number"], "TEST-01-UPD")
        self.assertEqual(ca["planned_volume_m3"], 1500.0)
        self.assertEqual(ca["status"], "в работе")

    def test_delete_cutting_area_without_dependencies(self):
        """Лесосеку без заготовки/вывозки можно удалить."""
        ca_id = cutting_area.add({
            "number": "TEST-DEL",
            "forestry_id": 1,
            "planned_volume_m3": 100.0,
            "status": "плановая",
        })
        cutting_area.delete(ca_id)
        self.assertIsNone(cutting_area.get(ca_id))

    def test_duplicate_cutting_area_number(self):
        """Повторный номер лесосеки вызывает IntegrityError."""
        with self.assertRaises(sqlite3.IntegrityError):
            cutting_area.add({
                "number": "TEST-01",
                "forestry_id": 1,
                "planned_volume_m3": 500.0,
                "status": "плановая",
            })

    def test_invalid_status_rejected(self):
        """Статус вне CHECK-списка отклоняется."""
        with self.assertRaises(sqlite3.IntegrityError):
            cutting_area.add({
                "number": "TEST-BAD",
                "forestry_id": 1,
                "planned_volume_m3": 100.0,
                "status": "неизвестный",
            })

    def test_planned_by_species_saved_and_loaded(self):
        """Плановая кубатура по породам сохраняется и читается."""
        cutting_area.set_planned_by_species(self.ca_id, [
            {"species_id": 1, "volume_m3": 700.0},
        ])
        rows = cutting_area.get_planned_by_species(self.ca_id)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["species_id"], 1)
        self.assertEqual(rows[0]["volume_m3"], 700.0)

    def test_update_harvesting(self):
        """Обновление записи заготовки меняет объём."""
        h_id = harvesting.add({
            "date": "2026-02-01",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 100.0,
        })
        harvesting.update(h_id, {
            "date": "2026-02-01",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 250.0,
            "notes": "исправлено",
        })
        h = harvesting.get(h_id)
        self.assertEqual(h["volume_m3"], 250.0)
        self.assertEqual(h["notes"], "исправлено")

    def test_delete_harvesting_without_removal(self):
        """Заготовку без вывозки можно удалить."""
        h_id = harvesting.add({
            "date": "2026-02-01",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 100.0,
        })
        harvesting.delete(h_id)
        self.assertIsNone(harvesting.get(h_id))

    def test_delete_harvesting_blocked_if_removed(self):
        """Нельзя удалить заготовку, если она уже вывезена."""
        harvesting.add({
            "date": "2026-02-01",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 100.0,
        })
        h = harvesting.list_all(cutting_area_id=self.ca_id)[0]
        removal.add({
            "date": "2026-02-02",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 80.0,
        })
        with self.assertRaises(sqlite3.IntegrityError):
            harvesting.delete(h["id"])

    def test_removal_within_balance_allowed(self):
        """Вывозка в пределах заготовки сохраняется."""
        harvesting.add({
            "date": "2026-02-01",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 200.0,
        })
        r_id = removal.add({
            "date": "2026-02-02",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 150.0,
        })
        self.assertIsNotNone(removal.get(r_id))

    def test_forestry_crud(self):
        """CRUD лесничества."""
        fr_id = forestry.add("Новое лесничество", "Район", 100.0)
        self.assertIsNotNone(forestry.get(fr_id))
        forestry.update(fr_id, "Новое лесничество (изм.)", "Район", 150.0)
        self.assertEqual(forestry.get(fr_id)["area_ha"], 150.0)
        forestry.delete(fr_id)
        self.assertIsNone(forestry.get(fr_id))

    def test_tree_species_crud(self):
        """CRUD породы."""
        sp_id = tree_species.add("Дуб", "QUE")
        self.assertIsNotNone(tree_species.get(sp_id))
        tree_species.update(sp_id, "Дуб черешчатый", "QUE")
        self.assertEqual(tree_species.get(sp_id)["name"], "Дуб черешчатый")
        tree_species.delete(sp_id)
        self.assertIsNone(tree_species.get(sp_id))

    def test_vehicle_crud(self):
        """CRUD техники."""
        v_id = vehicle.add("Т999ТТ99", "Лесовоз", "Вывозка", 1)
        self.assertIsNotNone(vehicle.get(v_id))
        vehicle.update(v_id, "Т999ТТ99", "Сортиментовоз", "Вывозка", 0)
        self.assertEqual(vehicle.get(v_id)["vehicle_type"], "Сортиментовоз")
        vehicle.delete(v_id)
        self.assertIsNone(vehicle.get(v_id))

    def test_driver_crud(self):
        """CRUD водителя с привязкой к технике."""
        v_id = vehicle.add("Т888ТТ88", "Лесовоз", "Вывозка", 1)
        d_id = driver.add("Тестов Тест Тестович", "T-999", v_id, 1)
        self.assertIsNotNone(driver.get(d_id))
        driver.update(d_id, "Тестов Тест Тестович", "T-999", None, 0)
        self.assertEqual(driver.get(d_id)["is_active"], 0)
        driver.delete(d_id)
        vehicle.delete(v_id)
        self.assertIsNone(driver.get(d_id))


    def test_user_add_and_authenticate(self):
        """Созданный пользователь успешно проходит авторизацию."""
        user.add("test_user", "secret123", "master")
        rec = user.authenticate("test_user", "secret123")
        self.assertIsNotNone(rec)
        self.assertEqual(rec["role"], "master")

    def test_user_wrong_password(self):
        """Неверный пароль не проходит авторизацию."""
        user.add("test_user2", "secret123", "user")
        self.assertIsNone(user.authenticate("test_user2", "wrong"))

    def test_user_update_password(self):
        """Смена пароля меняет хеш и старый пароль перестаёт работать."""
        u_id = user.add("test_user3", "old_pass", "user")
        user.update(u_id, "test_user3", "user", "new_pass")
        self.assertIsNone(user.authenticate("test_user3", "old_pass"))
        self.assertIsNotNone(user.authenticate("test_user3", "new_pass"))

    def test_user_delete(self):
        """Удаление пользователя."""
        u_id = user.add("test_user4", "pass", "user")
        user.delete(u_id)
        self.assertIsNone(user.get(u_id))

    def test_delete_cutting_area_blocked_with_harvest(self):
        """Нельзя удалить лесосеку, если по ней есть заготовка."""
        harvesting.add({
            "date": "2026-02-01",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 100.0,
        })
        with self.assertRaises(sqlite3.IntegrityError):
            cutting_area.delete(self.ca_id)

    def test_delete_driver_blocked_with_removal(self):
        """Нельзя удалить водителя, если он есть в записях вывозки."""
        v_id = vehicle.add("Т777ТТ77", "Лесовоз", "Вывозка", 1)
        d_id = driver.add("Петров Пётр", "T-777", v_id, 1)
        harvesting.add({
            "date": "2026-02-01",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 100.0,
        })
        removal.add({
            "date": "2026-02-02",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 50.0,
            "driver_id": d_id,
            "vehicle_id": v_id,
        })
        with self.assertRaises(sqlite3.IntegrityError):
            driver.delete(d_id)

    def test_delete_vehicle_blocked_with_removal(self):
        """Нельзя удалить технику, если она есть в записях вывозки."""
        v_id = vehicle.add("Т666ТТ66", "Лесовоз", "Вывозка", 1)
        harvesting.add({
            "date": "2026-02-01",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 100.0,
        })
        removal.add({
            "date": "2026-02-02",
            "cutting_area_id": self.ca_id,
            "species_id": 1,
            "volume_m3": 50.0,
            "vehicle_id": v_id,
        })
        with self.assertRaises(sqlite3.IntegrityError):
            vehicle.delete(v_id)


if __name__ == "__main__":
    unittest.main()