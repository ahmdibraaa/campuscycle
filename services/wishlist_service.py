from database.supabase_client import sb

SEL = "item_id, items(*, categories(name,icon))"


def list_wishlist(uid: str) -> list:
    rows = sb().table("wishlist").select(SEL).eq("user_id", uid).execute().data
    return [r["items"] for r in rows if r.get("items")]


def is_wishlisted(uid: str, item_id: str) -> bool:
    r = sb().table("wishlist").select("item_id").eq("user_id", uid).eq("item_id", item_id).execute().data
    return len(r) > 0


def add(uid: str, item_id: str):
    sb().table("wishlist").insert({"user_id": uid, "item_id": item_id}).execute()


def remove(uid: str, item_id: str):
    sb().table("wishlist").delete().eq("user_id", uid).eq("item_id", item_id).execute()