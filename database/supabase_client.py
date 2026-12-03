"""Klien Supabase per sesi pengguna (JANGAN di-cache global: token user harus terisolasi agar RLS bekerja)."""
import streamlit as st
from supabase import create_client, Client


def sb() -> Client:
    if "sb" not in st.session_state:
        st.session_state["sb"] = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_ANON_KEY"])
    return st.session_state["sb"]
