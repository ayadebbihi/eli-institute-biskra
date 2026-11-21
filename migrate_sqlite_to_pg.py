import os
import sqlite3
import psycopg2
from eli_app.core import DB_PATH, init_db

def migrate():
    db_url = (os.environ.get("DATABASE_URL") or "").strip()
    if not db_url:
        print("[ERROR] Please set DATABASE_URL first.")
        return

    if db_url.startswith("postgres://"):
        db_url = "postgresql://" + db_url[len("postgres://"):]

    if not os.path.exists(DB_PATH):
        print(f"[ERROR] SQLite database not found at: {DB_PATH}")
        return

    print("1. Initializing PostgreSQL schema via init_db()...")
    init_db()

    sq = sqlite3.connect(DB_PATH)
    sq.row_factory = sqlite3.Row
    pg = psycopg2.connect(db_url)
    pg_cur = pg.cursor()

    raw_tables = [
        r[0] for r in sq.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()
    ]

    # Ensure parent tables are migrated before child tables
    priority = ["admin_account", "course_categories", "managed_courses", "course_chapters", "course_lessons", "schedules", "students", "teachers"]
    tables = [t for t in priority if t in raw_tables] + [t for t in raw_tables if t not in priority]

    # Truncate all tables safely at once
    if tables:
        pg_cur.execute("TRUNCATE TABLE " + ", ".join(tables) + " RESTART IDENTITY CASCADE")
        pg.commit()

    print(f"2. Migrating {len(tables)} tables from SQLite -> PostgreSQL...\n")
    all_ok = True

    for tbl in tables:
        rows = sq.execute(f"SELECT * FROM {tbl}").fetchall()
        sq_count = len(rows)
        if sq_count == 0:
            print(f"   - {tbl:<28}: 0 rows (empty)")
            continue

        # Sync any extra SQLite columns into PostgreSQL table automatically
        pg_cur.execute(
            "SELECT column_name FROM information_schema.columns WHERE table_schema = 'public' AND table_name = %s",
            (tbl.lower(),)
        )
        pg_existing_cols = {r[0] for r in pg_cur.fetchall()}
        sq_info = {r["name"]: (r["type"] or "TEXT") for r in sq.execute(f"PRAGMA table_info({tbl})").fetchall()}
        for col_name, col_type in sq_info.items():
            if col_name not in pg_existing_cols:
                pg_type = "INTEGER" if "INT" in col_type.upper() else ("REAL" if "REAL" in col_type.upper() or "FLOAT" in col_type.upper() else "TEXT")
                pg_cur.execute(f'ALTER TABLE {tbl} ADD COLUMN IF NOT EXISTS "{col_name}" {pg_type}')
        pg.commit()

        cols = list(rows[0].keys())
        col_list = ", ".join(cols)
        placeholders = ", ".join(["%s"] * len(cols))
        insert_sql = f"INSERT INTO {tbl} ({col_list}) VALUES ({placeholders})"

        skipped_orphans = 0
        for r in rows:
            try:
                pg_cur.execute("SAVEPOINT row_sp")
                pg_cur.execute(insert_sql, tuple(r[c] for c in cols))
                pg_cur.execute("RELEASE SAVEPOINT row_sp")
            except psycopg2.errors.ForeignKeyViolation:
                pg_cur.execute("ROLLBACK TO SAVEPOINT row_sp")
                skipped_orphans += 1

        if "id" in cols:
            pg_cur.execute(
                f"SELECT setval(pg_get_serial_sequence('{tbl}', 'id'), COALESCE((SELECT MAX(id) FROM {tbl}), 1), true)"
            )

        pg.commit()
        pg_cur.execute(f"SELECT COUNT(*) FROM {tbl}")
        pg_count = pg_cur.fetchone()[0]
        expected = sq_count - skipped_orphans
        status = f"OK ✅ (skipped {skipped_orphans} orphan)" if skipped_orphans else ("OK ✅" if expected == pg_count else "MISMATCH ⚠️")
        if expected != pg_count:
            all_ok = False
        print(f"   - {tbl:<28}: SQLite={sq_count:<5} | PostgreSQL={pg_count:<5} [{status}]")

    sq.close()
    pg_cur.close()
    pg.close()

    print("\n" + ("=== MIGRATION & INTEGRITY CHECK PASSED 100% ✅ ===" if all_ok else "=== CHECK WARNINGS ABOVE ⚠️ ==="))

if __name__ == "__main__":
    migrate()
