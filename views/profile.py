import streamlit as st
from services import auth_service
from utils.helpers import safe_call


def render():
    user = auth_service.current_user()
    st.title("👤 Profil")
    prof = auth_service.get_profile(user.id)
    st.caption(f"Email: {user.email}")
    with st.form("profile"):
        name = st.text_input("Nama lengkap", prof["full_name"])
        if st.form_submit_button("Simpan", type="primary"):
            if not name.strip():
                st.error("Nama tidak boleh kosong.")
            elif safe_call(auth_service.update_name, user.id, name, ok="Profil diperbarui.")[0]:
                st.rerun()
