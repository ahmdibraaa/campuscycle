import streamlit as st
from services import auth_service

NAV = [(":material/home: Home", "Home"), 
       (":material/search: Explore", "Explore"), 
       (":material/favorite: Wishlist", "Wishlist"),
       (":material/add_circle: Tambah Listing", "Add Listing"), 
       (":material/inventory_2: Listing Saya", "My Listings"),
       (":material/inbox: Request", "Requests"), 
       (":material/repeat: Peminjaman", "My Borrowings"),
       (":material/star: Rating & Review", "Reviews"), 
       (":material/person: Profil", "Profile")]


def go(page: str):
    st.session_state["page"] = page
    if page != "Add Listing":
        st.session_state.pop("edit_item", None)


def open_item(item_id: str):
    st.session_state["item_id"] = item_id
    st.session_state["page"] = "Detail"


def navbar():
    with st.sidebar:
        st.markdown("## CampusCycle")
        st.caption("Jual · Sewa · Pinjam antarmahasiswa")
        cur = st.session_state.get("page", "Home")
        for label, page in NAV:
            st.button(label, key=f"nav_{page}", on_click=go, args=(page,), use_container_width=True,
                      type="primary" if cur == page else "secondary")
        st.divider()
        st.button(":material/logout: Keluar", on_click=auth_service.logout, use_container_width=True)
