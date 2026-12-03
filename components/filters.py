import streamlit as st
from config import TYPE_FILTER, SORTS


def filter_bar(cats: list):
    """Return (search, category_id, type, sort). Nilai kategori disimpan di session ('f_cat') agar bisa diset dari Home."""
    names = ["Semua"] + [c["name"] for c in cats]
    c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
    search = c1.text_input("Cari barang", key="f_search", placeholder="Cari nama barang...", label_visibility="collapsed")
    cat = c2.selectbox("Kategori", names, key="f_cat")
    typ = c3.selectbox("Tipe", list(TYPE_FILTER), key="f_type")
    sort = c4.selectbox("Urutkan", SORTS, key="f_sort")
    cid = next((c["id"] for c in cats if c["name"] == cat), None)
    return search, cid, typ, sort
