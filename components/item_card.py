import streamlit as st
from components.navbar import open_item
from services import item_service
from utils.helpers import price_label, type_label


def item_card(item: dict, key: str):
    with st.container(border=True):
        url = item_service.image_url(item.get("image_path"))
        if url:
            st.image(url, use_container_width=True)
        else:
            st.markdown('<div class="ph">📦</div>', unsafe_allow_html=True)
        st.markdown(f"**{item['title']}**")
        cat = item.get("categories") or {}
        st.markdown(f"<span class='badge'>{type_label(item)}</span> &nbsp;{cat.get('icon','')} {cat.get('name','')}",
                    unsafe_allow_html=True)
        st.markdown(price_label(item))
        st.button("Lihat detail", key=key, on_click=open_item, args=(item["id"],), use_container_width=True)


def grid(items: list, prefix: str, cols: int = 3):
    for i in range(0, len(items), cols):
        row = st.columns(cols)
        for col, it in zip(row, items[i:i + cols]):
            with col:
                item_card(it, f"{prefix}_{it['id']}")
