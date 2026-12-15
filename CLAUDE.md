# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 현재 상태

Python 3.13과 Streamlit을 쓰는 uv 프로젝트(`--no-package`, 즉 빌드하지 않는 앱)다. 지금은 `uv init`이 만든 예제 `main.py`만 있고, Streamlit 앱, `reading.db`, `docs/erd.md`, 테스트·린트 도구는 아직 없다.

## 명령어

- `uv sync`: `uv.lock`에 맞춰 패키지 설치
- `uv add <패키지>`: 패키지 추가
- `uv run <파일>.py`: 파이썬 파일 실행
- `uv run streamlit run <파일>.py`: Streamlit 앱 실행 (사용자가 직접 실행)

## 규칙

### 소통과 실행

- 나는 코딩 초보자야. 설명은 쉬운 한국어로 해 줘.
- 파이썬 실행은 `uv run`을, 패키지 설치는 `uv add`를 사용해.
- Streamlit 앱과 사용자 입력을 받는 프로그램은 네가 실행하지 말고, 내가 실행할 명령만 알려 줘.

### 데이터베이스

- 데이터는 SQLite(파이썬 `sqlite3` 모듈)로 `reading.db` 파일에 저장해. 연결할 때마다 `PRAGMA foreign_keys = ON`을 실행해.
- SQL에 값을 넣을 때는 반드시 `?` 자리 표시자(파라미터 바인딩)를 사용해. SQL 문장을 f-string, `+`, `format()`으로 만들지 마.
- 열 이름처럼 `?`를 쓸 수 없는 곳은 미리 정한 허용 목록에서만 골라.
- UPDATE와 DELETE 문에는 반드시 WHERE 조건을 넣어.
- 테이블 구조를 바꾸기 전에는 먼저 커밋하고 `reading.db`를 `backups` 폴더에 복사해. 테이블을 지우고 다시 만드는 방법은 쓰지 마.
- 테이블 설계는 `docs/erd.md`에 mermaid ERD로 기록하고, 구조가 바뀌면 함께 고쳐.
