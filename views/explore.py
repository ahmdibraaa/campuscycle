import streamlit as st
from components.filters import filter_bar
from components.item_card import grid
from services import item_service


def render():
    st.title("🔎 Explore")
    search, cid, typ, sort = filter_bar(item_service.categories())
    items = item_service.list_items(search, cid, typ, sort)
    st.caption(f"{len(items)} barang tersedia")
    if items:
        grid(items, "ex")
    else:
        st.info("Tidak ada barang yang cocok. Coba ubah kata kunci atau filter.")
