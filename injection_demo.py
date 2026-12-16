"""SQL 인젝션 연습용 파일 (커밋하지 않는다).

demo.db(reading.db를 복사한 연습용 DB)에서 제목으로 책을 찾는 함수를 두 가지로 만들었다.
- find_books_unsafe: f-string으로 SQL을 만든다. 위험하다! (나쁜 예)
- find_books_safe:   ? 자리 표시자를 쓴다. 안전하다. (좋은 예)

실행: uv run injection_demo.py

이렇게 입력해서 두 결과를 비교해 보자.
1) Charlotte's Web      -> 안전한 쪽은 찾고, 위험한 쪽은 따옴표(') 때문에 오류가 난다.
2) ' OR '1'='1          -> 위험한 쪽은 모든 책이 나오고, 안전한 쪽은 아무것도 안 나온다.
3) 어린 왕자            -> 둘 다 똑같이 잘 찾는다. (평소에는 차이가 없다)
"""

import sqlite3
from pathlib import Path

DEMO_DB = Path(__file__).parent / "demo.db"


def connect():
    conn = sqlite3.connect(DEMO_DB)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def find_books_unsafe(title):
    """위험한 방법: 입력한 글자를 SQL 문장 안에 그대로 끼워 넣는다."""
    sql = f"SELECT id, title, author FROM books WHERE title = '{title}'"
    print(f"  [위험] 실제로 실행되는 SQL: {sql}")
    with connect() as conn:
        return conn.execute(sql).fetchall()


def find_books_safe(title):
    """안전한 방법: ? 자리에 값을 따로 넘기면 항상 '그냥 글자'로만 취급된다."""
    sql = "SELECT id, title, author FROM books WHERE title = ?"
    print(f"  [안전] 실제로 실행되는 SQL: {sql}   값: {title!r}")
    with connect() as conn:
        return conn.execute(sql, (title,)).fetchall()


def show(label, search, title):
    print(f"\n=== {label} ===")
    try:
        rows = search(title)
    except sqlite3.Error as e:
        print(f"  오류가 났어요: {e}")
        return
    print(f"  결과: {len(rows)}권")
    for row in rows:
        print(f"    {row}")


def main():
    title = input("찾을 책 제목을 입력하세요: ")
    show("위험한 함수 (f-string)", find_books_unsafe, title)
    show("안전한 함수 (? 자리 표시자)", find_books_safe, title)


if __name__ == "__main__":
    main()
