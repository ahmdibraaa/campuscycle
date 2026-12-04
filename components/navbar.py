import streamlit as st
from services import auth_service

NAV = [("🏠 Home", "Home"), ("🔎 Explore", "Explore"), ("❤️ Wishlist", "Wishlist"),
       ("➕ Tambah Listing", "Add Listing"), ("📦 Listing Saya", "My Listings"),
       ("📨 Request", "Requests"), ("🔁 Peminjaman", "My Borrowings"),
       ("⭐ Rating & Review", "Reviews"), ("👤 Profil", "Profile")]


def go(page: str):
    st.session_state["page"] = page
    if page != "Add Listing":
        st.session_state.pop("edit_item", None)


def open_item(item_id: str):
    st.session_state["item_id"] = item_id
    st.session_state["page"] = "Detail"


def navbar():
    with st.sidebar:
        st.markdown("## ♻️ CampusCycle")
        st.caption("Jual · Sewa · Pinjam antarmahasiswa")
        cur = st.session_state.get("page", "Home")
        for label, page in NAV:
            st.button(label, key=f"nav_{page}", on_click=go, args=(page,), use_container_width=True,
                      type="primary" if cur == page else "secondary")
        st.divider()
        st.button("Keluar", on_click=auth_service.logout, use_container_width=True)
