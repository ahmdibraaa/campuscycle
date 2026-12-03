from datetime import date
from database.supabase_client import sb

SEL = ("*, items(title,image_path), borrower:profiles!borrowings_borrower_id_fkey(full_name), "
       "owner:profiles!borrowings_owner_id_fkey(full_name)")


def refresh():
    sb().rpc("refresh_overdue").execute()


def effective_status(b: dict) -> str:
    """Tampilkan OVERDUE walau refresh DB belum jalan."""
    if b["status"] == "ONGOING" and date.fromisoformat(b["due_date"]) < date.today():
        return "OVERDUE"
    return b["status"]


def _q(col, uid):
    return sb().table("borrowings").select(SEL).eq(col, uid).order("due_date").execute().data


def as_borrower(uid):
    return _q("borrower_id", uid)


def as_owner(uid):
    return _q("owner_id", uid)


def mark_returned(borrowing_id):
    sb().rpc("return_item", {"p_borrowing": borrowing_id}).execute()
