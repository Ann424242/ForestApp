from datetime import datetime


def is_valid_date(s: str) -> bool:
    if not s:
        return False
    try:
        datetime.strptime(s, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def parse_float(s: str):
    if s is None:
        return None
    try:
        return float(str(s).replace(",", ".").strip())
    except (ValueError, TypeError):
        return None


def parse_int(s: str):
    if s is None or str(s).strip() == "":
        return None
    try:
        return int(str(s).strip())
    except (ValueError, TypeError):
        return None