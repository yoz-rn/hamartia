from __future__ import annotations

import sqlite3


# Render the (whole) timeline


def render_story(con: sqlite3.Connection) -> str:
    lines: list[str] = []
    categories = con.execute(
        "SELECT id, name, holds_subplots FROM labov_category ORDER BY id"
    ).fetchall()

    # The loop follows Labov’s category sequence: for each category,
    # if `holds_subplots` is set to 1, display the subplot along with its segments;
    # otherwise, display the plot-level segments. 
    # This is why the `holds_subplots` column is useful outside the trigger.
    for arc in con.execute("SELECT id, title FROM arc ORDER BY position").fetchall():
        lines.append(arc["title"])
        plots = con.execute(
            "SELECT id, title FROM plot WHERE arc_id = ? ORDER BY position",
            (arc["id"],),
        ).fetchall()
        for plot in plots:
            lines.append(f"  {plot['title']}")
            for cat in categories:
                if cat["holds_subplots"]:
                    subplots = con.execute(
                        "SELECT id, title FROM subplot WHERE plot_id = ? ORDER BY id",
                        (plot["id"],),
                    ).fetchall()
                    for sub in subplots:
                        lines.append(f"    Subplot: {sub['title']}")
                        segs = con.execute(
                            "SELECT position, content FROM segment "
                            "WHERE subplot_id = ? AND category_id = ? ORDER BY position",
                            (sub["id"], cat["id"]),
                        ).fetchall()
                        for seg in segs:
                            lines.append(f"      {seg['position']:>3} [{cat['name']}] {seg['content']}")
                else:
                    segs = con.execute(
                        "SELECT content FROM segment WHERE plot_id = ? AND category_id = ?",
                        (plot["id"], cat["id"]),
                    ).fetchall()
                    for seg in segs:
                        lines.append(f"    [{cat['name']}] {seg['content']}")
    return "\n".join(lines)


# Checks and Evaluate

# Each check produces a pair (name, list of issues).
# An empty list means it has passed. All four are queries from queries.sql and the How-to guide.

def run_checks(con: sqlite3.Connection) -> list[tuple[str, list[str]]]:
    results: list[tuple[str, list[str]]] = []

    rows = [r[0] for r in con.execute("PRAGMA integrity_check").fetchall()]
    results.append(("Database integrity", [] if rows == ["ok"] else rows))

    rows = con.execute("PRAGMA foreign_key_check").fetchall()
    results.append((
        "Orphaned data/entry (foreign key)",
        [f"{r['table']} entry {r['rowid']} points to unavalailable {r['parent']}" for r in rows],
    ))

    rows = con.execute(
        "SELECT plot_id, category_id, COUNT(*) AS jumlah FROM segment "
        "WHERE plot_id IS NOT NULL GROUP BY plot_id, category_id HAVING COUNT(*) > 1"
    ).fetchall()
    results.append((
        "More than one category in a single plot",
        [f"{r['plot_id']} plot has {r['jumlah']} category segment {r['category_id']}" for r in rows],
    ))

    rows = con.execute(
        "SELECT evaluation.id, evaluation.segment_id, evaluation.excerpt "
        "FROM evaluation JOIN segment ON segment.id = evaluation.segment_id "
        "WHERE instr(segment.content, evaluation.excerpt) = 0"
    ).fetchall()
    results.append((
        "Excerpt not compatible",
        [f"evaluation {r['id']} (segmen {r['segment_id']}): '{r['excerpt']}' didn't exist" for r in rows],
    ))
    return results