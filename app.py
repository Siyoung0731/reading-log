"""독서 기록 앱 화면. 실행: uv run streamlit run app.py"""

import streamlit as st

import db

st.set_page_config(page_title="독서 기록", page_icon="📚")
st.title("📚 독서 기록")

db.create_tables()  # 테이블이 이미 있으면 아무 일도 하지 않는다

(tab_shelf,) = st.tabs(["책장"])

with tab_shelf:
    # 책마다 읽은 기록을 가져와서 한 줄씩 표에 담는다. 같은 책을 두 번 읽었으면 두 줄이 된다.
    rows = []
    for book in db.list_books():
        for reading in db.list_readings(book["id"]):
            rows.append(
                {
                    "제목": book["title"],
                    "지은이": book["author"],
                    "시작한 날": reading["started_on"],
                    "다 읽은 날": reading["finished_on"] or "읽는 중",
                    "별점": "⭐" * reading["rating"] if reading["rating"] else "",
                }
            )

    if rows:
        rows.sort(key=lambda row: row["시작한 날"], reverse=True)  # 최근에 시작한 순서
        st.dataframe(rows, hide_index=True, use_container_width=True)
    else:
        st.info("아직 읽은 기록이 없어요.")
