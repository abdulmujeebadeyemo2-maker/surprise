"""
build_db.py

Builds a single SQLite file (birthday-data.db) containing all the text
content AND the image/music files for the birthday page. Push this .db
file to GitHub next to index.html — no external image hosting needed.

USAGE:
    1. Fill in data.json (see data.example.json for the format)
    2. Run:  python build_db.py data.json birthday-data.db
    3. Push both index.html and birthday-data.db to your GitHub repo
"""

import sqlite3
import json
import os
import sys
import mimetypes


def build(config_path, output_path):
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    if os.path.exists(output_path):
        os.remove(output_path)

    conn = sqlite3.connect(output_path)
    cur = conn.cursor()
    cur.execute("CREATE TABLE content (key TEXT PRIMARY KEY, value TEXT)")
    cur.execute("CREATE TABLE assets (key TEXT PRIMARY KEY, mime_type TEXT, data BLOB)")

    # ---- text fields ----
    text_fields = ["name", "mem1", "mem2", "mem3",
                   "qz", "qa1", "qa2", "qa3", "qcorrect", "msg"]
    for field in text_fields:
        value = cfg.get(field)
        if value:
            cur.execute(
                "INSERT INTO content (key, value) VALUES (?, ?)",
                (field, str(value))
            )

    # ---- binary assets (image / music) ----
    file_fields = {
        "photo": cfg.get("photo_path"),
        "music": cfg.get("music_path"),
    }
    for key, path in file_fields.items():
        if path and os.path.exists(path):
            mime_type, _ = mimetypes.guess_type(path)
            mime_type = mime_type or "application/octet-stream"
            with open(path, "rb") as f:
                data = f.read()
            cur.execute(
                "INSERT INTO assets (key, mime_type, data) VALUES (?, ?, ?)",
                (key, mime_type, data)
            )
            print(f"  added {key}: {path} ({len(data)} bytes, {mime_type})")
        elif path:
            print(f"  WARNING: {path} not found, skipping '{key}'")

    conn.commit()
    conn.close()
    size = os.path.getsize(output_path)
    print(f"\nBuilt {output_path} ({size:,} bytes)")


if __name__ == "__main__":
    config_path = sys.argv[1] if len(sys.argv) > 1 else "data.json"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "birthday-data.db"
    build(config_path, output_path)
