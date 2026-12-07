import streamlit as st
from services import auth_service, review_service as rs
from utils.helpers import safe_call


def render():
    uid = auth_service.current_user().id
    st.title("Rating & Review")

    st.subheader("Beri review untuk transaksi selesai")
    pending = rs.completed_without_review(uid)
    if not pending:
        st.info("Tidak ada transaksi yang perlu direview saat ini.")
    for r in pending:
        with st.container(border=True):
            st.markdown(f"**{r['items']['title']}**")
            with st.form(f"review_{r['id']}"):
                rating = st.slider("Rating", 1, 5, 5)
                comment = st.text_area("Komentar (opsional)", max_chars=300)
                if st.form_submit_button("Kirim review", type="primary"):
                    ok, _ = safe_call(rs.submit, uid, r["id"], r["owner_id"], rating, comment,
                                      ok="Review terkirim, terima kasih!")
                    if ok:
                        st.rerun()

    st.divider()
    st.subheader("Review untuk Anda")
    avg = rs.average_rating(uid)
    if avg:
        st.markdown(f"### :material/star: {avg} / 5")
    reviews = rs.for_user(uid)
    if not reviews:
        st.info("Belum ada review untuk Anda.")
    for rv in reviews:
        with st.container(border=True):
            st.markdown(f"{'★' * rv['rating']} — {(rv.get('reviewer') or {}).get('full_name','-')}")
            if rv.get("comment"):
                st.caption(rv["comment"])