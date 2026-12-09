import uuid
from config import BUCKET, TYPE_FILTER
from database.supabase_client import sb
from utils.validators import validate_image

SEL = "*, categories(name,icon), profiles!items_owner_id_fkey(full_name)"


def categories() -> list:
    return sb().table("categories").select("*").order("name").execute().data


def image_url(path):
    return sb().storage.from_(BUCKET).get_public_url(path) if path else None

def _display_price(item: dict) -> float:
    """Harga yang tampil di kartu, dipakai untuk pengurutan. Barang gratis dianggap 0."""
    t = item["listing_type"]
    if t == "LEND":
        return 0
    if t in ("SALE", "BOTH") and item.get("sale_price") is not None:
        return item["sale_price"]
    if t == "RENT" and item.get("rent_price") is not None:
        return item["rent_price"]
    return float("inf")

def list_items(search="", category_id=None, ltype="Semua", sort="Terbaru", limit=None) -> list:
    q = sb().table("items").select(SEL).eq("status", "AVAILABLE")
    s = search.strip().replace("%", "").replace(",", "")
    if s:
        q = q.ilike("title", f"%{s}%")
    if category_id:
        q = q.eq("category_id", category_id)
    if TYPE_FILTER.get(ltype):
        q = q.in_("listing_type", TYPE_FILTER[ltype])
    q = q.order("created_at", desc=True)  # urutan dasar, juga dipakai sebagai tie-breaker
    if limit and sort != "Harga terendah":
        q = q.limit(limit)
    rows = q.execute().data
    if sort == "Harga terendah":
        rows = sorted(rows, key=_display_price)  # sorted() bersifat stabil, jadi urutan terbaru tetap dipertahankan saat harga sama
        if limit:
            rows = rows[:limit]
    return rows


def get_item(item_id: str) -> dict:
    return sb().table("items").select(SEL).eq("id", item_id).single().execute().data


def my_items(uid: str) -> list:
    return sb().table("items").select(SEL).eq("owner_id", uid).order("created_at", desc=True).execute().data


def _upload(uid: str, file) -> str:
    err = validate_image(file.name, file.size)
    if err:
        raise ValueError(err)
    path = f"{uid}/{uuid.uuid4().hex}.{file.name.rsplit('.', 1)[-1].lower()}"
    sb().storage.from_(BUCKET).upload(path, file.getvalue(), {"content-type": file.type})
    return path


def _clean(data: dict) -> dict:
    t = data["listing_type"]
    return {**data,
            "sale_price": data.get("sale_price") if t in ("SALE", "BOTH") else None,
            "rent_price": data.get("rent_price") if t in ("RENT", "BOTH") else None}


def create_item(uid: str, data: dict, file=None):
    row = {**_clean(data), "owner_id": uid, "image_path": _upload(uid, file) if file else None}
    return sb().table("items").insert(row).execute().data[0]


def update_item(uid: str, item: dict, data: dict, file=None):
    row = _clean(data)
    if file:
        row["image_path"] = _upload(uid, file)
    # filter owner_id = pertahanan berlapis; RLS tetap penjaga utama
    sb().table("items").update(row).eq("id", item["id"]).eq("owner_id", uid).execute()
    if file and item.get("image_path"):
        sb().storage.from_(BUCKET).remove([item["image_path"]])


def delete_item(uid: str, item: dict):
    if item["status"] == "LOANED":
        raise ValueError("Barang sedang dipinjam/disewa, tidak bisa dihapus.")
    sb().table("items").delete().eq("id", item["id"]).eq("owner_id", uid).execute()
    if item.get("image_path"):
        sb().storage.from_(BUCKET).remove([item["image_path"]])
