"""독서 기록을 SQLite 파일(reading.db)에 저장하고 조회한다.

테이블 설계는 docs/erd.md에 있다. 날짜는 모두 'YYYY-MM-DD' 글자로 주고받는다.
규칙에 어긋나는 값을 저장하려고 하면 sqlite3.IntegrityError가 발생한다.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).parent / "reading.db"

# STRICT: 열의 타입과 다른 값(예: 별점 4.5)을 거절한다.
# date(x) = x: 실제로 있는 날짜이고 'YYYY-MM-DD' 형식인지 검사한다.
CREATE_TABLES = (
    """
    CREATE TABLE IF NOT EXISTS genres (
        id   INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE CHECK (trim(name) <> '')
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS books (
        id         INTEGER PRIMARY KEY,
        title      TEXT NOT NULL CHECK (trim(title) <> ''),
        author     TEXT NOT NULL CHECK (trim(author) <> ''),
        genre_id   INTEGER NOT NULL REFERENCES genres (id) ON DELETE RESTRICT,
        page_count INTEGER CHECK (page_count >= 1)
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS readings (
        id          INTEGER PRIMARY KEY,
        book_id     INTEGER NOT NULL REFERENCES books (id) ON DELETE RESTRICT,
        started_on  TEXT NOT NULL CHECK (date(started_on) IS started_on),
        finished_on TEXT CHECK (date(finished_on) IS finished_on),
        rating      INTEGER CHECK (rating BETWEEN 1 AND 5),
        CHECK (finished_on >= started_on)
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS memos (
        id         INTEGER PRIMARY KEY,
        book_id    INTEGER NOT NULL REFERENCES books (id) ON DELETE RESTRICT,
        page       INTEGER CHECK (page >= 1),
        content    TEXT NOT NULL CHECK (trim(content) <> ''),
        written_on TEXT NOT NULL CHECK (date(written_on) IS written_on)
    ) STRICT
    """,
)


@contextmanager
def connect():
    """데이터베이스에 연결한다. `with connect() as conn:`으로 사용한다.

    with 안의 작업이 성공하면 커밋하고, 오류가 나면 롤백한다.
    어느 경우든 마지막에 연결을 닫는다.
    """
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.row_factory = sqlite3.Row  # row["title"]처럼 열 이름으로 꺼낼 수 있다
        # 외래 키 설정은 트랜잭션이 시작된 뒤에는 바뀌지 않으므로 BEGIN보다 먼저 실행한다.
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("BEGIN")
        yield conn
        conn.commit()
    except BaseException:
        conn.rollback()
        raise  # 오류를 숨기지 않고 호출한 쪽에 알린다
    finally:
        conn.close()


def create_tables():
    """테이블이 없으면 만든다. 이미 있으면 그대로 두므로 여러 번 실행해도 된다."""
    with connect() as conn:
        for sql in CREATE_TABLES:
            conn.execute(sql)


# ---------- 장르 ----------


def add_genre(name):
    """장르를 저장하고 장르 번호를 돌려준다."""
    with connect() as conn:
        cursor = conn.execute("INSERT INTO genres (name) VALUES (?)", (name.strip(),))
        return cursor.lastrowid


def list_genres():
    """모든 장르를 이름순으로 돌려준다."""
    with connect() as conn:
        return conn.execute("SELECT id, name FROM genres ORDER BY name").fetchall()


# ---------- 책 ----------


def add_book(title, author, genre_id, page_count=None):
    """책을 저장하고 책 번호를 돌려준다."""
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO books (title, author, genre_id, page_count) VALUES (?, ?, ?, ?)",
            (title.strip(), author.strip(), genre_id, page_count),
        )
        return cursor.lastrowid


def list_books():
    """모든 책을 장르 이름(genre)과 함께 제목순으로 돌려준다."""
    with connect() as conn:
        return conn.execute(
            """
            SELECT books.id, books.title, books.author, books.genre_id,
                   genres.name AS genre, books.page_count
            FROM books
            JOIN genres ON genres.id = books.genre_id
            ORDER BY books.title, books.id
            """
        ).fetchall()


# ---------- 읽은 기록 ----------


def add_reading(book_id, started_on, finished_on=None, rating=None):
    """읽은 기록을 저장하고 기록 번호를 돌려준다. finished_on이 None이면 읽는 중이다."""
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO readings (book_id, started_on, finished_on, rating) VALUES (?, ?, ?, ?)",
            (book_id, started_on, finished_on, rating),
        )
        return cursor.lastrowid


def list_readings(book_id):
    """책 한 권의 읽은 기록을 최근에 시작한 순서로 돌려준다."""
    with connect() as conn:
        return conn.execute(
            """
            SELECT id, book_id, started_on, finished_on, rating
            FROM readings
            WHERE book_id = ?
            ORDER BY started_on DESC, id DESC
            """,
            (book_id,),
        ).fetchall()


# ---------- 통계 ----------


def genre_stats():
    """장르별 완독 권수와 평균 별점을 장르 이름순으로 돌려준다.

    - finished_books: 한 번이라도 다 읽은 책의 수. 같은 책을 여러 번 읽어도 1권으로 센다.
    - avg_rating: 다 읽은 기록 중 별점이 있는 기록의 평균. 없으면 None.
    책이 없는 장르도 완독 권수 0으로 나오도록 LEFT JOIN을 쓴다.
    """
    with connect() as conn:
        return conn.execute(
            """
            SELECT genres.name AS genre,
                   COUNT(DISTINCT CASE WHEN readings.finished_on IS NOT NULL
                                       THEN books.id END) AS finished_books,
                   ROUND(AVG(CASE WHEN readings.finished_on IS NOT NULL
                                  THEN readings.rating END), 2) AS avg_rating
            FROM genres
            LEFT JOIN books ON books.genre_id = genres.id
            LEFT JOIN readings ON readings.book_id = books.id
            GROUP BY genres.id
            ORDER BY genres.name
            """
        ).fetchall()


# ---------- 메모 ----------


def add_memo(book_id, content, written_on, page=None):
    """메모를 저장하고 메모 번호를 돌려준다. page가 None이면 책 전체에 대한 메모다."""
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO memos (book_id, page, content, written_on) VALUES (?, ?, ?, ?)",
            (book_id, page, content.strip(), written_on),
        )
        return cursor.lastrowid


def list_memos(book_id):
    """책 한 권의 메모를 최근에 쓴 순서로 돌려준다."""
    with connect() as conn:
        return conn.execute(
            """
            SELECT id, book_id, page, content, written_on
            FROM memos
            WHERE book_id = ?
            ORDER BY written_on DESC, id DESC
            """,
            (book_id,),
        ).fetchall()
