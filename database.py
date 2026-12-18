import os
from pathlib import Path
from contextlib import closing

import psycopg2
from psycopg2.extras import DictCursor
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env", override=True, interpolate=False)


def open_db():
    password = os.getenv("DB_PASSWORD")
    if not password or password == "CHANGE_ME":
        raise SystemExit("Copy .env.example to .env and set DB_PASSWORD first.")
    try:
        return psycopg2.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=os.getenv("DB_PORT", "5433"),
            dbname=os.getenv("DB_NAME", "Pocketbook"),
            user=os.getenv("DB_USER", "postgres"), password=password,
            options="-c search_path=public", connect_timeout=5,
            cursor_factory=DictCursor)
    except psycopg2.OperationalError as error:
        raise ConnectionError(f"Check PostgreSQL and .env settings. {error}") from error


def initialize():
    with closing(open_db()) as db, db, db.cursor() as cur:
        cur.execute((ROOT / "schema.sql").read_text(encoding="utf-8"))
        print(f"Connected to {db.info.dbname} on port {db.info.port}")


if __name__ == "__main__":
    initialize()
