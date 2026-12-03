"""Validasi input murni (tanpa Streamlit) agar bisa diuji dengan pytest."""
from datetime import date
from config import ALLOWED_EXT, MAX_IMAGE_MB, LISTING_TYPES


def _pos(v) -> bool:
    try:
        return v is not None and float(v) > 0
    except (TypeError, ValueError):
        return False


def validate_image(filename: str, size_bytes: int):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXT:
        return f"Format foto harus {', '.join(ALLOWED_EXT)}."
    if size_bytes > MAX_IMAGE_MB * 1024 * 1024:
        return f"Ukuran foto maksimal {MAX_IMAGE_MB} MB."
    return None


def validate_listing(d: dict) -> list:
    errs, t = [], d.get("listing_type")
    if not (d.get("title") or "").strip():
        errs.append("Nama barang wajib diisi.")
    if not d.get("category_id"):
        errs.append("Kategori wajib dipilih.")
    if not (d.get("description") or "").strip():
        errs.append("Deskripsi tidak boleh kosong.")
    if t not in LISTING_TYPES:
        errs.append("Tipe transaksi tidak valid.")
    if t in ("SALE", "BOTH") and not _pos(d.get("sale_price")):
        errs.append("Harga jual harus berupa angka lebih dari 0.")
    if t in ("RENT", "BOTH") and not _pos(d.get("rent_price")):
        errs.append("Tarif sewa per hari harus berupa angka lebih dari 0.")
    return errs


def validate_dates(start: date, due: date):
    if due < start:
        return "Tanggal pengembalian tidak boleh sebelum tanggal mulai."
    if start < date.today():
        return "Tanggal mulai tidak boleh di masa lalu."
    return None
