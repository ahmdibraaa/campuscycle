import streamlit as st
from services import auth_service
from utils.helpers import safe_call


def render():
    st.markdown('<div class="hero"><h1>♻️ CampusCycle</h1><p>Marketplace mahasiswa: beli, sewa, dan pinjam barang dengan pencatatan yang rapi.</p></div>',
                unsafe_allow_html=True)
    tab_in, tab_up = st.tabs(["Masuk", "Daftar"])
    with tab_in, st.form("login"):
        email = st.text_input("Email kampus")
        pw = st.text_input("Password", type="password")
        if st.form_submit_button("Masuk", type="primary"):
            if not email or not pw:
                st.error("Email dan password wajib diisi.")
            else:
                ok, _ = safe_call(auth_service.login, email, pw)
                if ok:
                    st.rerun()
    with tab_up, st.form("register"):
        name = st.text_input("Nama lengkap")
        email = st.text_input("Email")
        pw = st.text_input("Password (min. 8 karakter)", type="password")
        if st.form_submit_button("Daftar", type="primary"):
            if not name.strip() or "@" not in email or len(pw) < 8:
                st.error("Isi nama, email valid, dan password minimal 8 karakter.")
            else:
                ok, logged = safe_call(auth_service.register, name, email, pw)
                if ok and logged:
                    st.rerun()
                elif ok:
                    st.success("Akun dibuat. Cek email untuk konfirmasi, lalu masuk.")
