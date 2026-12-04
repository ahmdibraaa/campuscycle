import streamlit as st
from components.item_card import grid
from services import auth_service, wishlist_service as ws


def render():
    uid = auth_service.current_user().id
    st.title("❤️ Wishlist Saya")
    items = ws.list_wishlist(uid)
    if items:
        grid(items, "wl")
    else:
        st.info("Belum ada barang di wishlist. Tandai barang favorit dari halaman Detail.")