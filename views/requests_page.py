import streamlit as st
from config import REQUEST_LABEL, STATUS_ICON
from services import auth_service, request_service
from utils.helpers import safe_call


def _info(r, who_label, who):
    dates = f" · {r['start_date']} → {r['due_date']}" if r.get("start_date") else ""
    st.markdown(f"**{r['items']['title']}** — {REQUEST_LABEL[r['request_type']]}{dates}  \n"
                f"{who_label}: {who or '-'} · {STATUS_ICON[r['status']]} **{r['status']}**")
    if r.get("message"):
        st.caption(f"{r['message']}")


def _act(fn, rid, *args, ok):
    done, _ = safe_call(fn, rid, *args, ok=ok)
    if done:
        st.rerun()


def render():
    uid = auth_service.current_user().id
    st.title("Request")
    t_in, t_out = st.tabs(["Masuk (barang saya)", "Terkirim (pengajuan saya)"])
    with t_in:
        rows = request_service.incoming(uid)
        if not rows:
            st.info("Belum ada request masuk.")
        for r in rows:
            with st.container(border=True):
                _info(r, "Pengaju", (r.get("requester") or {}).get("full_name"))
                if r["status"] == "PENDING":
                    a, b = st.columns(2)
                    if a.button(":material/check: Terima", key=f"a{r['id']}", type="primary", use_container_width=True):
                        _act(request_service.respond, r["id"], True, ok="Request diterima.")
                    if b.button(":material/close: Tolak", key=f"r{r['id']}", use_container_width=True):
                        _act(request_service.respond, r["id"], False, ok="Request ditolak.")
    with t_out:
        rows = request_service.outgoing(uid)
        if not rows:
            st.info("Anda belum mengajukan request.")
        for r in rows:
            with st.container(border=True):
                _info(r, "Pemilik", (r.get("owner") or {}).get("full_name"))
                if r["status"] == "PENDING" and st.button("Batalkan", key=f"c{r['id']}"):
                    _act(request_service.cancel, r["id"], ok="Request dibatalkan.")
