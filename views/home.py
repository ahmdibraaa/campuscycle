import streamlit as st
from components.item_card import grid
from components.navbar import go
from services import item_service


def _pick_cat(name):
    st.session_state["f_cat"] = name
    go("Explore")


def render():
    st.markdown('<div class="hero"><h1>Cari, sewa, dan pinjam barang kuliah ♻️</h1>'
                '<p>Satu tempat untuk jual-beli, sewa, dan pinjam antarmahasiswa.</p></div>', unsafe_allow_html=True)
    st.button("Jelajahi Marketplace →", type="primary", on_click=go, args=("Explore",))
    st.subheader("Kategori")
    cats = item_service.categories()
    cols = st.columns(4)
    for i, c in enumerate(cats):
        cols[i % 4].button(f"{c['icon']} {c['name']}", key=f"cat_{c['id']}", on_click=_pick_cat,
                           args=(c["name"],), use_container_width=True)
    st.subheader("Barang terbaru")
    items = item_service.list_items(limit=6)
    if items:
        grid(items, "home")
    else:
        st.info("Belum ada listing. Jadilah yang pertama menawarkan barang!")
        st.button("Tambah listing", on_click=go, args=("Add Listing",))
