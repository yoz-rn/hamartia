from __future__ import annotations

import sqlite3

STEP = 10

# The ? symbol is a parameter: its value is sent separately from the SQL, so whatever text you type cannot corrupt the command.

# cur.lastrowid is the ID of the newly created row, the Python equivalent of the last_insert_rowid() used in SQL.
# The function returns it so that it can be used as the next parent.

# ADD FUNCTION
def add_arc(con: sqlite3.Connection, title: str, position: int) -> int:
    cur = con.execute(
        "INSERT INTO arc (title, position) VALUES (?, ?)",
        (title, position),
    )
    return cur.lastrowid


def add_plot(con: sqlite3.Connection, arc_id: int, title: str, position: int) -> int:
    cur = con.execute(
        "INSERT INTO plot (arc_id, title, position) VALUES (?, ?, ?)",
        (arc_id, title, position),
    )
    return cur.lastrowid


def add_subplot(con: sqlite3.Connection, plot_id: int, title: str) -> int:
    cur = con.execute(
        "INSERT INTO subplot (plot_id, title) VALUES (?, ?)",
        (plot_id, title),
    )
    return cur.lastrowid

# READ/VIEW FUNCTION
def list_arcs(con: sqlite3.Connection) -> list[sqlite3.Row]:
    return con.execute("SELECT id, title, position FROM arc ORDER BY position").fetchall()


def list_plots(con: sqlite3.Connection, arc_id: int) -> list[sqlite3.Row]:
    return con.execute(
        "SELECT id, title, position FROM plot WHERE arc_id = ? ORDER BY position",
        (arc_id,),
    ).fetchall()


def list_subplots(con: sqlite3.Connection, plot_id: int) -> list[sqlite3.Row]:
    return con.execute(
        "SELECT id, title FROM subplot WHERE plot_id = ? ORDER BY id",
        (plot_id,),
    ).fetchall()

# next_*_position suggests the next position, which is the current maximum plus 10. 
# In an empty table, MAX is NULL (None in Python), and the OR operator sets it to 0, so the first position is 10.

def next_arc_position(con: sqlite3.Connection) -> int:
    row = con.execute("SELECT MAX(position) FROM arc").fetchone()
    return (row[0] or 0) + STEP


def next_plot_position(con: sqlite3.Connection, arc_id: int) -> int:
    row = con.execute("SELECT MAX(position) FROM plot WHERE arc_id = ?", (arc_id,)).fetchone()
    return (row[0] or 0) + STEP