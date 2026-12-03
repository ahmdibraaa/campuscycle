import streamlit as st
from database.supabase_client import sb


def current_user():
    return st.session_state.get("user")


def login(email: str, password: str):
    res = sb().auth.sign_in_with_password({"email": email.strip(), "password": password})
    st.session_state["user"] = res.user


def register(name: str, email: str, password: str) -> bool:
    """True jika langsung login; False jika perlu konfirmasi email."""
    res = sb().auth.sign_up({"email": email.strip(), "password": password,
                             "options": {"data": {"full_name": name.strip()}}})
    if res.session is not None:
        st.session_state["user"] = res.user
        return True
    return False


def logout():
    try:
        sb().auth.sign_out()
    finally:
        st.session_state.clear()


def get_profile(uid: str) -> dict:
    return sb().table("profiles").select("*").eq("id", uid).single().execute().data


def update_name(uid: str, name: str):
    sb().table("profiles").update({"full_name": name.strip()}).eq("id", uid).execute()
