import streamlit as st
from components.navbar import go
from config import CONDITIONS, LISTING_LABEL, LISTING_TYPES, ALLOWED_EXT, MAX_IMAGE_MB
from services import auth_service, item_service
from utils.helpers import safe_call
from utils.validators import validate_image, validate_listing


def render():
    uid = auth_service.current_user().id
    edit = st.session_state.get("edit_item")  # dict jika mode edit
    st.title("✏️ Edit Listing" if edit else "➕ Tambah Listing")
    cats = item_service.categories()
    cmap = {c["id"]: f"{c['icon']} {c['name']}" for c in cats}
    e = edit or {}
    with st.form("listing"):
        title = st.text_input("Nama barang *", e.get("title", ""))
        cid = st.selectbox("Kategori *", list(cmap), format_func=cmap.get,
                           index=list(cmap).index(e["category_id"]) if e.get("category_id") in cmap else 0)
        cond = st.selectbox("Kondisi", CONDITIONS, index=CONDITIONS.index(e["condition"]) if e.get("condition") in CONDITIONS else 2)
        desc = st.text_area("Deskripsi / spesifikasi *", e.get("description", ""))
        ltype = st.selectbox("Tipe transaksi *", LISTING_TYPES, format_func=LISTING_LABEL.get,
                             index=LISTING_TYPES.index(e["listing_type"]) if e.get("listing_type") else 0)
        c1, c2 = st.columns(2)
        sale = c1.number_input("Harga jual (Rp) — untuk Dijual / Dijual & Disewakan", min_value=0, step=1000,
                               value=int(e.get("sale_price") or 0))
        rent = c2.number_input("Tarif sewa per hari (Rp) — untuk Disewakan / Dijual & Disewakan", min_value=0, step=500,
                               value=int(e.get("rent_price") or 0))
        contact = st.text_input("Kontak (opsional, tampil ke pengguna lain)", e.get("contact") or "")
        file = st.file_uploader(f"Foto ({', '.join(ALLOWED_EXT)}, maks {MAX_IMAGE_MB} MB)" + (" — kosongkan untuk mempertahankan foto lama" if edit else ""),
                                type=list(ALLOWED_EXT))
        if st.form_submit_button("Simpan", type="primary"):
            data = {"title": title.strip(), "category_id": cid, "condition": cond, "description": desc.strip(),
                    "listing_type": ltype, "sale_price": sale, "rent_price": rent, "contact": contact.strip() or None}
            errs = validate_listing(data)
            if file and (ferr := validate_image(file.name, file.size)):
                errs.append(ferr)
            if errs:
                for m in errs:
                    st.error(m)
            elif edit:
                ok, _ = safe_call(item_service.update_item, uid, edit, data, file, ok="Listing diperbarui.")
                if ok:
                    go("My Listings"); st.rerun()
            else:
                ok, _ = safe_call(item_service.create_item, uid, data, file, ok="Listing berhasil dibuat!")
                if ok:
                    go("My Listings"); st.rerun()
    if edit:
        st.button("Batal", on_click=go, args=("My Listings",))
