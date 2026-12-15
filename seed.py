"""예시 데이터를 reading.db에 넣는다.

실행: uv run seed.py
데이터가 하나라도 이미 있으면 아무것도 바꾸지 않고 멈춘다.
"""

import db

# (id, name)
GENRES = [
    (1, "소설"),
    (2, "과학"),
    (3, "인문"),
]

# (id, title, author, genre_id, page_count)
BOOKS = [
    (1, "어린 왕자", "생텍쥐페리", 1, 136),
    (2, "코스모스", "칼 세이건", 2, 719),
    (3, "사피엔스", "유발 하라리", 3, 636),
    (4, "데미안", "헤르만 헤세", 1, 248),
]

# (id, book_id, started_on, finished_on, rating)
READINGS = [
    (1, 1, "2026-09-01", "2026-09-14", 5),
    (2, 2, "2026-09-15", "2026-10-03", 4),
    (3, 1, "2026-10-12", "2026-10-20", 4),
    (4, 4, "2026-10-25", "2026-11-08", 3),
    (5, 2, "2026-11-20", None, None),
]

# (id, book_id, page, content, written_on)
MEMOS = [
    (1, 1, 70, "여우와 길들이기 이야기가 인상 깊다.", "2026-09-10"),
    (2, 2, 35, "우주 달력 비유가 이해하기 쉽다.", "2026-09-20"),
    (3, 4, 120, "알을 깨고 나오는 장면을 다시 읽어 보기.", "2026-11-01"),
]


def has_data(conn):
    """네 테이블 중 하나라도 데이터가 있으면 True를 돌려준다."""
    row = conn.execute(
        """
        SELECT EXISTS (SELECT 1 FROM genres)
            OR EXISTS (SELECT 1 FROM books)
            OR EXISTS (SELECT 1 FROM readings)
            OR EXISTS (SELECT 1 FROM memos)
        """
    ).fetchone()
    return bool(row[0])


def main():
    db.create_tables()

    # 한 번의 연결로 모두 넣는다. 중간에 오류가 나면 전부 취소된다.
    with db.connect() as conn:
        if has_data(conn):
            print("이미 데이터가 있습니다")
            return

        # 외래 키가 가리키는 쪽(장르, 책)을 먼저 넣는다.
        conn.executemany("INSERT INTO genres (id, name) VALUES (?, ?)", GENRES)
        conn.executemany(
            "INSERT INTO books (id, title, author, genre_id, page_count) VALUES (?, ?, ?, ?, ?)",
            BOOKS,
        )
        conn.executemany(
            "INSERT INTO readings (id, book_id, started_on, finished_on, rating) VALUES (?, ?, ?, ?, ?)",
            READINGS,
        )
        conn.executemany(
            "INSERT INTO memos (id, book_id, page, content, written_on) VALUES (?, ?, ?, ?, ?)",
            MEMOS,
        )

    print(
        f"데이터를 넣었습니다: 장르 {len(GENRES)}개, 책 {len(BOOKS)}권, "
        f"읽은 기록 {len(READINGS)}개, 메모 {len(MEMOS)}개"
    )


if __name__ == "__main__":
    main()
