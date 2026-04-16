import logging
import sqlite3
from datetime import datetime

from .models import Cat

logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS matched_cats (
    id TEXT PRIMARY KEY,
    annons_id TEXT NOT NULL,
    namn TEXT NOT NULL,
    ras TEXT,
    ras_namn TEXT,
    farg TEXT,
    ems TEXT,
    kon TEXT,
    fodd TEXT,
    rubrik TEXT,
    status INTEGER,
    statustext TEXT,
    longtext TEXT,
    pris INTEGER,
    uppfodare_fornamn TEXT,
    uppfodare_efternamn TEXT,
    ort TEXT,
    notified INTEGER DEFAULT 0,
    first_seen TEXT NOT NULL,
    last_seen TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS filtered_cats (
    id TEXT PRIMARY KEY,
    annons_id TEXT NOT NULL,
    namn TEXT NOT NULL,
    ras TEXT,
    ras_namn TEXT,
    farg TEXT,
    ems TEXT,
    kon TEXT,
    fodd TEXT,
    rubrik TEXT,
    status INTEGER,
    statustext TEXT,
    longtext TEXT,
    pris INTEGER,
    uppfodare_fornamn TEXT,
    uppfodare_efternamn TEXT,
    ort TEXT,
    first_seen TEXT NOT NULL,
    last_seen TEXT NOT NULL
);
"""


def _cat_id(cat: Cat) -> str:
    return f"{cat.annons_id}:{cat.namn}"


def init_db(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def upsert_cat(conn: sqlite3.Connection, cat: Cat, matched: bool) -> bool:
    """Insert or update a cat. Returns True if the cat is newly inserted."""
    table = "matched_cats" if matched else "filtered_cats"
    cat_id = _cat_id(cat)
    now = datetime.now().isoformat()

    cursor = conn.execute(f"SELECT id FROM {table} WHERE id = ?", (cat_id,))
    exists = cursor.fetchone() is not None

    if exists:
        conn.execute(
            f"UPDATE {table} SET last_seen = ?, status = ?, statustext = ?, "
            f"pris = ?, longtext = ? WHERE id = ?",
            (now, cat.status, cat.statustext, cat.pris, cat.longtext, cat_id),
        )
        return False
    else:
        extra_cols = ", notified" if matched else ""
        extra_vals = ", 0" if matched else ""
        conn.execute(
            f"INSERT INTO {table} (id, annons_id, namn, ras, ras_namn, farg, ems, kon, "
            f"fodd, rubrik, status, statustext, longtext, pris, "
            f"uppfodare_fornamn, uppfodare_efternamn, ort, "
            f"first_seen, last_seen{extra_cols}) "
            f"VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?{extra_vals})",
            (cat_id, cat.annons_id, cat.namn, cat.ras,
             cat.rasnamn.namn, cat.farg, cat.ems, cat.kon,
             cat.fodd.isoformat() if cat.fodd else None,
             cat.rubrik, cat.status, cat.statustext, cat.longtext, cat.pris,
             cat.uppfodare_fornamn, cat.uppfodare_efternamn, cat.ort,
             now, now),
        )
        return True


def get_unnotified_cats(conn: sqlite3.Connection) -> list[dict]:
    cursor = conn.execute(
        "SELECT id, namn, ras, ras_namn, farg, kon, fodd, rubrik, statustext, "
        "pris, uppfodare_fornamn, uppfodare_efternamn, ort "
        "FROM matched_cats WHERE notified = 0"
    )
    columns = [desc[0] for desc in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def mark_notified(conn: sqlite3.Connection, cat_ids: list[str]):
    if not cat_ids:
        return
    placeholders = ",".join("?" for _ in cat_ids)
    conn.execute(
        f"UPDATE matched_cats SET notified = 1 WHERE id IN ({placeholders})",
        cat_ids,
    )
    conn.commit()
