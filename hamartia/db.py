import sqlite3
from pathlib import Path

# ROOT is calculated relative to the location of this file, not the folder from which you are running the command. 
# This means the application will locate the ‘sql/’ directory regardless of where it is called from.

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "hamartia.db"
SQL_DIR = ROOT / "sql"

# The `create` parameter is keyword-only (marked with *), so the caller must explicitly specify `create=True`.
# Creating a new database file is now an intentional action.

def connect(path: Path = DB_PATH, *, create: bool = False) -> sqlite3.Connection:
    if not create and not Path(path).exists():
        raise FileNotFoundError(f"{path} tidak ditemukan. Jalankan: python3 -m hamartia init")
    con = sqlite3.connect(path)

    # PRAGMA foreign_keys = ON is included within the connect() statement because this setting applies per connection.
    # This is an application of principle "no connection is allowed without a foreign key".
    con.execute("PRAGMA foreign_keys = ON")

    # row_factory = sqlite3.Row allows the query results to be accessed by column name (row["name"]), rather than just by row number.
    con.row_factory = sqlite3.Row
    return con


def init_db(path: Path = DB_PATH) -> None:
    con = connect(path, create=True)
    if path.exists():
        raise FileExistsError(f"{path} sudah ada. Hapus dulu bila ingin membangun ulang.")
    
    # executescript runs the entire contents of the SQL file and stops at the first error, just like -bail. 
    # The order is schema.sql first, followed by seed.sql.
    try:
        for name in ("schema.sql", "seed.sql"):
            con.executescript((SQL_DIR / name).read_text(encoding="utf-8"))

    # This sequence delete the incomplete database if any part fails.
    except Exception:
        con.close()
        path.unlink(missing_ok=True)
        
        # pass on the original error, so that the cause of the failure remains visible.
        raise
    con.close()
    