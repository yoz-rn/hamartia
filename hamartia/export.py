from __future__ import annotations

import json
import sqlite3
from collections import defaultdict

FORMAT_VERSION = 1

# convert the query results into a standard dictionary list, 
# which can be converted directly into JSON.
def _rows(con: sqlite3.Connection, sql: str) -> list[dict]:
    return [dict(r) for r in con.execute(sql).fetchall()]

# group rows by a column, for example, 
# all evaluations belonging to the same segment.
def _group(rows: list[dict], key: str) -> dict:
    grouped = defaultdict(list)
    for row in rows:
        grouped[row[key]].append(row)
    return grouped

# Remove the grouping column from the final result, 
# so that the JSON does not contain duplicate segment_ids.
def _without(rows: list[dict], key: str) -> list[dict]:
    return [{k: v for k, v in row.items() if k != key} for row in rows]


def build_export(con: sqlite3.Connection) -> dict:
    categories = _rows(
        con, "SELECT id, name, question, holds_subplots FROM labov_category ORDER BY id"
    )
    for cat in categories:
        cat["holds_subplots"] = bool(cat["holds_subplots"])
    devices = _rows(con, "SELECT id, name FROM evaluation_device ORDER BY id")

    evaluations = _group(_rows(con, """
        SELECT evaluation.segment_id, evaluation_device.name AS device, evaluation.excerpt
        FROM evaluation
        JOIN evaluation_device ON evaluation_device.id = evaluation.device_id
        ORDER BY evaluation.id"""), "segment_id")
    soundtracks = _group(_rows(con, """
        SELECT segment_soundtrack.segment_id, soundtrack.title,
               artist.name AS artist, segment_soundtrack.association
        FROM segment_soundtrack
        JOIN soundtrack ON soundtrack.id = segment_soundtrack.soundtrack_id
        JOIN artist     ON artist.id     = soundtrack.artist_id
        ORDER BY soundtrack.id"""), "segment_id")
    characters = _group(_rows(con, """
        SELECT segment_character.segment_id, character.name, character.note
        FROM segment_character
        JOIN character ON character.id = segment_character.character_id
        ORDER BY character.id"""), "segment_id")
    images = _group(_rows(con, """
        SELECT segment_id, file_path AS path, caption FROM image ORDER BY id"""), "segment_id")

    def segment_dict(row: dict) -> dict:
        sid = row["id"]
        return {
            "id": sid,
            "category_id": row["category_id"],
            "category": row["category"],
            "position": row["position"],
            "content": row["content"],
            "evaluations": _without(evaluations.get(sid, []), "segment_id"),
            "soundtracks": _without(soundtracks.get(sid, []), "segment_id"),
            "characters": _without(characters.get(sid, []), "segment_id"),
            "images": _without(images.get(sid, []), "segment_id"),
        }

    segment_rows = _rows(con, """
            SELECT segment.id, segment.category_id, labov_category.name AS category,
            segment.plot_id, segment.subplot_id, segment.position, segment.content
            FROM segment
            JOIN labov_category ON labov_category.id = segment.category_id
            ORDER BY segment.category_id, COALESCE(segment.position, 0), segment.id""")
    by_plot = _group(segment_rows, "plot_id")
    by_subplot = _group(segment_rows, "subplot_id")
    subplots_by_plot = _group(_rows(con, "SELECT id, plot_id, title FROM subplot ORDER BY id"), "plot_id")
    plots_by_arc = _group(
        _rows(con, "SELECT id, arc_id, title, position FROM plot ORDER BY position"), "arc_id"
    )

    arcs = []
    for arc in _rows(con, "SELECT id, title, position FROM arc ORDER BY position"):
        plots = []
        for plot in plots_by_arc.get(arc["id"], []):
            subplots = [
                {
                    "id": sp["id"],
                    "title": sp["title"],
                    "segments": [segment_dict(s) for s in by_subplot.get(sp["id"], [])],
                }
                for sp in subplots_by_plot.get(plot["id"], [])
            ]
            plots.append({
                "id": plot["id"],
                "title": plot["title"],
                "position": plot["position"],
                "segments": [segment_dict(s) for s in by_plot.get(plot["id"], [])],
                "subplots": subplots,
            })
        arcs.append({"id": arc["id"], "title": arc["title"], "position": arc["position"], "plots": plots})

    return {
        "format_version": FORMAT_VERSION,
        "categories": categories,
        "evaluation_devices": devices,
        "arcs": arcs,
    }


def dumps(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)