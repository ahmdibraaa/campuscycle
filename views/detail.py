from datetime import date, timedelta
import streamlit as st
from components.item_card import grid
from components.navbar import go
from config import CONDITIONS, REQUEST_LABEL
from services import auth_service, item_service, request_service
from services import wishlist_service as ws
from utils.helpers import price_label, safe_call, type_label
from utils.validators import validate_dates

CHOICES = {"SALE": ["BUY"], "RENT": ["RENT"], "BOTH": ["BUY", "RENT"], "LEND": ["BORROW"]}


def render():
    uid = auth_service.current_user().id
    ok, item = safe_call(item_service.get_item, st.session_state.get("item_id"))
    if not ok:
        st.button("← Kembali", on_click=go, args=("Explore",))
        return
    st.button("← Kembali ke Explore", on_click=go, args=("Explore",))
    left, right = st.columns([2, 3])
    url = item_service.image_url(item.get("image_path"))
    with left:
        st.image(url, use_container_width=True) if url else st.markdown('<div class="ph">📦</div>', unsafe_allow_html=True)
    with right:
        st.title(item["title"])
        cat = item.get("categories") or {}
        st.markdown(f"<span class='badge'>{type_label(item)}</span> &nbsp;{cat.get('icon','')} {cat.get('name','')} "
                    f"&nbsp;·&nbsp; Kondisi: **{item['condition']}** &nbsp;·&nbsp; Status: **{item['status']}**", unsafe_allow_html=True)
        st.markdown(f"### {price_label(item)}")
        st.write(item["description"])
        st.caption(f"Pemilik: {(item.get('profiles') or {}).get('full_name','-')}"
                   + (f" · Kontak: {item['contact']}" if item.get("contact") else " · Pemilik tidak mencantumkan kontak"))
        if item["owner_id"] != uid:
            liked = ws.is_wishlisted(uid, item["id"])
            label = "Hapus dari Wishlist" if liked else "Tambah ke Wishlist"
            if st.button(label):
                (ws.remove if liked else ws.add)(uid, item["id"])
                st.rerun()

    if item["owner_id"] == uid:
        st.info("Ini listing Anda. Kelola di menu Listing Saya.")
    elif item["status"] != "AVAILABLE":
        st.warning("Barang ini sedang tidak tersedia.")
    else:
        st.subheader("Ajukan transaksi")
        opts = CHOICES[item["listing_type"]]
        if len(opts) > 1:
            rtype = st.radio("Jenis", opts, format_func=REQUEST_LABEL.get, horizontal=True, key=f"req_type_{item['id']}")
        else:
            rtype = opts[0]
            st.write(f"Jenis: **{REQUEST_LABEL[rtype]}**")
        with st.form("req"):
            start = due = None
            if rtype != "BUY":
                c1, c2 = st.columns(2)
                start = c1.date_input("Tanggal mulai (sewa/pinjam)", date.today(), min_value=date.today())
                due = c2.date_input("Jatuh tempo (sewa/pinjam)", date.today() + timedelta(days=7), min_value=date.today())
            msg = st.text_area("Pesan untuk pemilik (opsional)", max_chars=300)
            if st.form_submit_button("Kirim request", type="primary"):
                err = validate_dates(start, due) if rtype != "BUY" else None
                if err:
                    st.error(err)
                else:
                    done, _ = safe_call(request_service.create, uid, item["id"], rtype,
                                        start if rtype != "BUY" else None, due if rtype != "BUY" else None, msg,
                                        ok="Request terkirim! Pantau di menu Request.")
                    if done:
                        go("Requests")
                        st.rerun()

    similar = [i for i in item_service.list_items(category_id=item["category_id"], limit=4) if i["id"] != item["id"]][:3]
    if similar:
        st.subheader("Barang serupa")
        grid(similar, "sim")
