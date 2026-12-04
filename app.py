import streamlit as st

st.set_page_config(page_title="CampusCycle", page_icon="♻️", layout="wide")

from components.navbar import navbar            # noqa: E402
from components.style import inject_css          # noqa: E402
from services import auth_service                # noqa: E402
from views import (add_listing, auth, detail, explore, home, my_borrowings,
                   my_listings, profile, requests_page, reviews, wishlist)

ROUTES = {"Home": home.render, "Explore": explore.render, "Detail": detail.render,
          "Add Listing": add_listing.render, "My Listings": my_listings.render,
          "Requests": requests_page.render, "My Borrowings": my_borrowings.render,
          "Profile": profile.render, "Wishlist": wishlist.render, "Reviews": reviews.render}

inject_css()
if "SUPABASE_URL" not in st.secrets or "SUPABASE_ANON_KEY" not in st.secrets:
    st.error("Secrets belum dikonfigurasi. Lihat .streamlit/secrets.toml.example dan README.md.")
    st.stop()

if not auth_service.current_user():
    auth.render()
    st.stop()

navbar()
if msg := st.session_state.pop("flash", None):
    st.success(msg)
try:
    ROUTES.get(st.session_state.get("page", "Home"), home.render)()
except Exception as e:  # jaring pengaman terakhir; error spesifik ditangani di tiap view
    st.error(f"Terjadi kesalahan: {getattr(e, 'message', None) or e}")
