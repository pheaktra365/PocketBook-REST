"""One-time, read-only import from the original PocketBook database."""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path
from database import initialize, open_db


def migrate(path):
    uri = Path(path).resolve(strict=True).as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as source:
        source.execute("BEGIN")
        rows = source.execute("SELECT id,day,kind,category,cents FROM entries ORDER BY id").fetchall()
        limits = source.execute("SELECT month,cents FROM budgets").fetchall()

    initialize()
    with closing(open_db()) as db, db, db.cursor() as cur:
        cur.execute("LOCK TABLE entries, budgets IN ACCESS EXCLUSIVE MODE")
        cur.execute("SELECT EXISTS(SELECT FROM entries) OR EXISTS(SELECT FROM budgets)")
        if cur.fetchone()[0]:
            raise SystemExit("Import stopped. Destination already has data. Nothing was overwritten.")
        cur.executemany("INSERT INTO entries(id,day,kind,category,cents) VALUES (%s,%s,%s,%s,%s)", rows)
        cur.executemany("INSERT INTO budgets(month,cents) VALUES (%s,%s)", limits)
        if rows:
            cur.execute("SELECT setval(pg_get_serial_sequence('entries','id'), max(id)) FROM entries")
    print(f"Imported {len(rows)} entries and {len(limits)} budgets. Original SQLite file untouched.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", default="pocket.sqlite3")
    migrate(parser.parse_args().source)
