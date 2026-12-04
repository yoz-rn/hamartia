import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "hamartia.db"
SQL_DIR = ROOT / "sql"


def connect(path: Path = DB_PATH) -> sqlite3.Connection:
    con = sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys = ON")
    con.row_factory = sqlite3.Row
    return con


def init_db(path: Path = DB_PATH) -> None:
    if path.exists():
        raise FileExistsError(f"{path} sudah ada. Hapus dulu bila ingin membangun ulang.")
    con = connect(path)
    try:
        for name in ("schema.sql", "seed.sql"):
            con.executescript((SQL_DIR / name).read_text(encoding="utf-8"))
    except Exception:
        con.close()
        path.unlink(missing_ok=True)
        raise
    con.close()