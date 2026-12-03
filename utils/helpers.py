import streamlit as st
from config import LISTING_LABEL


def rupiah(n) -> str:
    return "Rp " + f"{int(n):,}".replace(",", ".")


def price_label(item: dict) -> str:
    t, parts = item["listing_type"], []
    if t in ("SALE", "BOTH") and item.get("sale_price") is not None:
        parts.append(f"**{rupiah(item['sale_price'])}**")
    if t in ("RENT", "BOTH") and item.get("rent_price") is not None:
        parts.append(f"{rupiah(item['rent_price'])}/hari")
    return " · ".join(parts) if parts else "**Gratis dipinjam**"


def type_label(item: dict) -> str:
    return LISTING_LABEL.get(item["listing_type"], item["listing_type"])


def flash(msg: str):
    st.session_state["flash"] = msg


def safe_call(fn, *args, ok: str = None, **kwargs):
    """Jalankan operasi DB dengan penanganan error. Return (berhasil, hasil)."""
    try:
        with st.spinner("Memproses..."):
            res = fn(*args, **kwargs)
        if ok:
            flash(ok)
        return True, res
    except Exception as e:  # APIError membawa .message dari RAISE EXCEPTION Postgres
        st.error(getattr(e, "message", None) or str(e))
        return False, None
