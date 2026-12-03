import streamlit as st
from components.navbar import go, open_item
from services import auth_service, item_service
from utils.helpers import price_label, safe_call, type_label


def _edit(item):
    st.session_state["edit_item"] = item
    st.session_state["page"] = "Add Listing"


def render():
    uid = auth_service.current_user().id
    st.title("📦 Listing Saya")
    items = item_service.my_items(uid)
    if not items:
        st.info("Anda belum punya listing.")
        st.button("Tambah listing", on_click=go, args=("Add Listing",))
        return
    for it in items:
        with st.container(border=True):
            c_img, c_info, c_act = st.columns([1, 4, 2])
            url = item_service.image_url(it.get("image_path"))
            if url:
                c_img.image(url)
            c_info.markdown(f"**{it['title']}** · {type_label(it)}  \n{price_label(it)}  \nStatus: **{it['status']}**")
            c_act.button("Detail", key=f"d{it['id']}", on_click=open_item, args=(it["id"],), use_container_width=True)
            c_act.button("Edit", key=f"e{it['id']}", on_click=_edit, args=(it,), use_container_width=True)
            if st.session_state.get("del_id") == it["id"]:
                st.warning("Hapus listing ini secara permanen?")
                y, n = st.columns(2)
                if y.button("Ya, hapus", key=f"y{it['id']}", type="primary"):
                    ok, _ = safe_call(item_service.delete_item, uid, it, ok="Listing dihapus.")
                    st.session_state.pop("del_id", None)
                    if ok:
                        st.rerun()
                if n.button("Batal", key=f"n{it['id']}"):
                    st.session_state.pop("del_id", None); st.rerun()
            elif c_act.button("Hapus", key=f"x{it['id']}", use_container_width=True):
                st.session_state["del_id"] = it["id"]; st.rerun()
