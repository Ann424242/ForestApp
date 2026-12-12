#Глобальные настройки приложения.
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "forest.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")

APP_TITLE = "Учёт лесосек и вывозки древесины"
APP_VERSION = "2.0"

STATUSES = ["плановая", "в работе", "закрыта"]

ROLES = ["user", "master", "admin"]

VEHICLE_TYPES = ["Лесовоз", "Сортиментовоз", "Трактор", "Погрузчик", "Другое"]

FOREST_TYPES = ["Сосновый", "Еловый", "Берёзовый", "Смешанный", "Осиновый"]

PRODUCT_TYPES = ["Хлыст", "Сортимент", "Дрова"]