"""裝備一：賽事截止日追蹤。純本地計算。"""
from datetime import date


def level(days_left: int) -> str:
    if days_left < 0:
        return "EXPIRED"
    if days_left <= 3:
        return "URGENT"
    if days_left <= 7:
        return "WARN"
    return "OK"


def evaluate(tournaments: list[dict], today: date) -> list[dict]:
    """tournaments: [{name, deadline: 'YYYY-MM-DD'}]；日期無法解析視為 URGENT（fail-safe）。"""
    out = []
    for t in tournaments:
        try:
            days = (date.fromisoformat(t["deadline"]) - today).days
            out.append({"name": t["name"], "days_left": days, "level": level(days)})
        except (KeyError, ValueError, TypeError):
            out.append({"name": t.get("name", "?"), "days_left": None, "level": "URGENT"})
    return out
