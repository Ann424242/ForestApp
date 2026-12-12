import sqlite3


def human_error(e: Exception) -> str:
    if isinstance(e, sqlite3.IntegrityError):
        msg = str(e).lower()
        
        if "нельзя вывезти больше" in msg:
            return "Нельзя вывезти больше, чем заготовлено по этой породе на лесосеке. Сначала добавьте заготовку."
        if "нельзя удалить лесосеку" in msg:
            return "Нельзя удалить лесосеку, так как по ней уже есть данные заготовки или вывозки."
            
        if "foreign key" in msg:
            return "Нельзя удалить: на эту запись ссылаются другие таблицы."
        if "unique" in msg:
            return "Такая запись уже существует (дубликат уникального поля)."
        if "check constraint" in msg:
            return "Нарушено ограничение данных (проверьте статус, объём и т.п.)."
        return "Нарушение целостности данных. Проверьте связанные записи."
    if isinstance(e, sqlite3.OperationalError):
        return "Ошибка базы данных: " + str(e)
    return "Ошибка: " + str(e)