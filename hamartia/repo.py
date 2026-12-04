from __future__ import annotations

import sqlite3

STEP = 10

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


def next_arc_position(con: sqlite3.Connection) -> int:
    row = con.execute("SELECT MAX(position) FROM arc").fetchone()
    return (row[0] or 0) + STEP


def next_plot_position(con: sqlite3.Connection, arc_id: int) -> int:
    row = con.execute("SELECT MAX(position) FROM plot WHERE arc_id = ?", (arc_id,)).fetchone()
    return (row[0] or 0) + STEP