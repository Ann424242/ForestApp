from database.db import fetch_all, fetch_one, execute


def list_all():
    return fetch_all("SELECT * FROM tree_species ORDER BY name")


def get(rec_id: int):
    return fetch_one("SELECT * FROM tree_species WHERE id=?", (rec_id,))



def add(name: str, code: str = "") -> int:
    return execute(
        "INSERT INTO tree_species (name, code) VALUES (?, ?)",
        (name.strip(), code.strip() or None),
    )


def update(rec_id: int, name: str, code: str) -> None:
    execute(
        "UPDATE tree_species SET name=?, code=? WHERE id=?",
        (name.strip(), code.strip() or None, rec_id),
    )

def delete(rec_id: int) -> None:
    execute("DELETE FROM tree_species WHERE id=?", (rec_id,))
