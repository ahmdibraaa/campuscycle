from datetime import date
import streamlit as st
from config import STATUS_ICON
from services import auth_service, borrowing_service as bs
from utils.helpers import safe_call
from services import reminder_service as rem

def _row(b, who_label, who, owner_view):
    status = bs.effective_status(b)
    days = (date.fromisoformat(b["due_date"]) - date.today()).days
    note = "" if status == "RETURNED" else (f" · terlambat {-days} hari" if days < 0 else f" · sisa {days} hari")
    with st.container(border=True):
        st.markdown(f"**{b['items']['title']}** · {who_label}: {who or '-'}  \n"
                    f"{b['start_date']} → **{b['due_date']}**{note}  \n{STATUS_ICON[status]} **{status}**")
        if owner_view and status != "RETURNED":
            if st.button("Konfirmasi dikembalikan", key=f"ret{b['id']}", type="primary"):
                ok, _ = safe_call(bs.mark_returned, b["id"], ok="Pengembalian dikonfirmasi.")
                if ok:
                    st.rerun()


def render():
    uid = auth_service.current_user().id
    st.title("🔁 Peminjaman & Sewa")
    safe_call(bs.refresh)  
    upcoming = rem.upcoming_due(uid)
    if upcoming:
     for b in upcoming:
        days = b["days_left"]
        msg = "jatuh tempo hari ini!" if days == 0 else f"jatuh tempo {days} hari lagi"
        st.warning(f"⏰ Pengingat: **{b['items']['title']}** {msg} ({b['due_date']})")

    t1, t2 = st.tabs(["Barang yang saya pinjam/sewa", "Barang yang saya pinjamkan/sewakan"])
    with t1:
        rows = bs.as_borrower(uid)
        for b in rows:
            _row(b, "Pemilik", (b.get("owner") or {}).get("full_name"), False)
        if not rows:
            st.info("Belum ada peminjaman.")
    with t2:
        rows = bs.as_owner(uid)
        for b in rows:
            _row(b, "Peminjam", (b.get("borrower") or {}).get("full_name"), True)
        if not rows:
            st.info("Belum ada barang yang dipinjamkan.")
