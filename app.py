"""독서 기록 앱 화면. 실행: uv run streamlit run app.py"""

import sqlite3
from datetime import date

import streamlit as st

import db

st.set_page_config(page_title="독서 기록", page_icon="📚")
st.title("📚 독서 기록")

db.create_tables()  # 테이블이 이미 있으면 아무 일도 하지 않는다

tab_shelf, tab_record, tab_memo, tab_stats = st.tabs(["책장", "기록하기", "메모", "통계"])

# 기록하기 탭을 먼저 처리해야, 방금 저장한 내용이 책장 탭 표에 바로 나타난다.
with tab_record:
    genres = db.list_genres()
    books = db.list_books()
    today = date.today()

    st.subheader("새 책 등록")
    st.info("이미 등록한 책을 다시 읽었다면 새로 등록하지 말고, 아래 '다 읽은 책 기록'에서 목록에 있는 책을 골라 주세요.")

    if not genres:
        st.warning("등록된 장르가 없어요. 장르가 있어야 책을 등록할 수 있어요.")
    else:
        with st.form("new_book_form", clear_on_submit=True):
            title = st.text_input("제목")
            author = st.text_input("지은이", help="여러 명이면 쉼표로 구분해 주세요.")
            genre_id = st.selectbox(
                "장르",
                options=[genre["id"] for genre in genres],
                format_func=lambda gid: next(g["name"] for g in genres if g["id"] == gid),
            )
            use_pages = st.checkbox("쪽수를 입력할래요")
            pages = st.number_input("쪽수", min_value=1, value=100, step=1)
            book_submitted = st.form_submit_button("책 등록")

        if book_submitted:
            same_book = [b for b in books if b["title"] == title.strip() and b["author"] == author.strip()]
            if not title.strip() or not author.strip():
                st.error("제목과 지은이를 모두 입력해 주세요.")
            elif same_book:
                st.error("이미 등록된 책이에요. 다시 읽은 책이라면 '다 읽은 책 기록'에서 목록으로 골라 주세요.")
            else:
                try:
                    db.add_book(title, author, genre_id, int(pages) if use_pages else None)
                except sqlite3.IntegrityError as error:
                    st.error(f"책을 저장하지 못했어요: {error}")
                else:
                    st.success(f"'{title.strip()}'을(를) 등록했어요. 이제 '다 읽은 책 기록'에서 고를 수 있어요.")
                    books = db.list_books()  # 방금 등록한 책이 아래 목록에도 보이게 다시 불러온다

    st.divider()
    st.subheader("다 읽은 책 기록")

    if not books:
        st.info("등록된 책이 없어요. 먼저 위에서 책을 등록해 주세요.")
    else:
        with st.form("finished_reading_form", clear_on_submit=True):
            book_id = st.selectbox(
                "책 (등록된 책 목록에서 고르세요)",
                options=[book["id"] for book in books],
                format_func=lambda bid: next(f"{b['title']} - {b['author']}" for b in books if b["id"] == bid),
            )
            started_on = st.date_input("시작한 날", value=today, max_value=today)
            finished_on = st.date_input("다 읽은 날", value=today, max_value=today)
            stars = st.feedback("stars")  # 고르면 0~4, 안 고르면 None
            st.caption("별점은 선택 사항이에요.")
            reading_submitted = st.form_submit_button("읽은 기록 저장")

        if reading_submitted:
            if finished_on < started_on:
                st.error("다 읽은 날은 시작한 날과 같거나 그 이후여야 해요.")
            else:
                try:
                    db.add_reading(
                        book_id,
                        started_on.isoformat(),
                        finished_on.isoformat(),
                        stars + 1 if stars is not None else None,
                    )
                except sqlite3.IntegrityError as error:
                    st.error(f"기록을 저장하지 못했어요: {error}")
                else:
                    st.success("읽은 기록을 저장했어요. '책장' 탭에서 확인해 보세요.")

with tab_memo:
    # 기록하기 탭에서 방금 등록한 책도 보이도록 책 목록을 다시 불러온다.
    memo_books = db.list_books()

    if not memo_books:
        st.info("등록된 책이 없어요. '기록하기' 탭에서 먼저 책을 등록해 주세요.")
    else:
        memo_book_id = st.selectbox(
            "책 고르기",
            options=[book["id"] for book in memo_books],
            format_func=lambda bid: next(f"{b['title']} - {b['author']}" for b in memo_books if b["id"] == bid),
            key="memo_book",
        )
        memo_book = next(b for b in memo_books if b["id"] == memo_book_id)

        # 메모 목록 자리를 먼저 잡아 두고, 아래 폼을 처리한 뒤에 채운다.
        # 그래야 방금 쓴 메모가 목록에 바로 보인다.
        memo_list_area = st.container()

        st.divider()
        st.subheader("새 메모 쓰기")
        with st.form("new_memo_form", clear_on_submit=True):
            content = st.text_area("내용")
            memo_page = st.number_input(
                "쪽 번호 (비워 두면 책 전체에 대한 메모)", min_value=1, value=None, step=1
            )
            memo_submitted = st.form_submit_button("메모 저장")

        if memo_submitted:
            if not content.strip():
                st.error("메모 내용을 입력해 주세요.")
            elif memo_page and memo_book["page_count"] and memo_page > memo_book["page_count"]:
                st.error(f"이 책은 {memo_book['page_count']}쪽까지 있어요. 쪽 번호를 확인해 주세요.")
            else:
                try:
                    db.add_memo(
                        memo_book_id,
                        content,
                        date.today().isoformat(),
                        int(memo_page) if memo_page else None,
                    )
                except sqlite3.IntegrityError as error:
                    st.error(f"메모를 저장하지 못했어요: {error}")
                else:
                    st.success("메모를 저장했어요.")

        with memo_list_area:
            st.subheader(f"'{memo_book['title']}' 메모")
            memos = db.list_memos(memo_book_id)
            if memos:
                st.dataframe(
                    [
                        {
                            "쓴 날": memo["written_on"],
                            "쪽": memo["page"] if memo["page"] else "전체",
                            "내용": memo["content"],
                        }
                        for memo in memos
                    ],
                    hide_index=True,
                    use_container_width=True,
                )
            else:
                st.info("이 책에는 아직 메모가 없어요.")

with tab_stats:
    # 기록하기 탭에서 방금 저장한 내용도 반영되도록 여기서 다시 계산한다.
    stats = db.genre_stats()
    COUNT_COL = "완독 권수 (책 기준)"
    RATING_COL = "평균 별점 (완독 기록 기준)"

    if not any(row["finished_books"] for row in stats):
        st.info("아직 다 읽은 책이 없어요. '기록하기' 탭에서 읽은 기록을 저장해 보세요.")
    else:
        stat_rows = [
            {"장르": row["genre"], COUNT_COL: row["finished_books"], RATING_COL: row["avg_rating"]}
            for row in stats
        ]
        st.dataframe(stat_rows, hide_index=True, use_container_width=True)
        st.caption(
            "완독 권수는 한 번이라도 다 읽은 책을 1권으로 세요(같은 책을 두 번 읽어도 1권). "
            "평균 별점은 다 읽은 기록 중 별점을 매긴 기록만으로 계산해요."
        )

        st.subheader("장르별 완독 권수")
        st.bar_chart(stat_rows, x="장르", y=COUNT_COL)

        st.subheader("장르별 평균 별점")
        rated_rows = [row for row in stat_rows if row[RATING_COL] is not None]
        if rated_rows:
            st.bar_chart(rated_rows, x="장르", y=RATING_COL)
        else:
            st.info("별점이 있는 완독 기록이 아직 없어요.")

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
