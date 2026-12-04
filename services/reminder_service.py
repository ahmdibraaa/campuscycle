from datetime import date, timedelta
from services import borrowing_service as bs


def upcoming_due(uid: str, days: int = 2) -> list:
    """Barang yang dipinjam/sewa Indira dan jatuh tempo dalam `days` hari ke depan."""
    soon = date.today() + timedelta(days=days)
    result = []
    for b in bs.as_borrower(uid):
        if bs.effective_status(b) != "ONGOING":
            continue
        due = date.fromisoformat(b["due_date"])
        if due <= soon:
            result.append({**b, "days_left": (due - date.today()).days})
    return result