"""Mongo-like local document store on SQLite JSON1 with expression indexes."""

from __future__ import annotations

import json
import sqlite3
import uuid


def _quote(name):
    return '"' + str(name).replace('"', '""') + '"'


def _json_path(field):
    parts = str(field).split(".")
    path = "$"
    for part in parts:
        path += f".{_quote(part)}" if False else f".{part}"
    return path


def _matches(doc, query):
    for field, expected in (query or {}).items():
        current = doc
        for part in str(field).split("."):
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                current = None
                break
        if (
            isinstance(expected, dict)
            and "$gt" in expected
            or isinstance(expected, dict)
            and "$lt" in expected
        ):
            if "$gt" in expected and not (current is not None and current > expected["$gt"]):
                return False
            if "$lt" in expected and not (current is not None and current < expected["$lt"]):
                return False
            continue
        if current != expected:
            return False
    return True


class DocumentStore:
    def __init__(self, path=":memory:", collection="documents"):
        self.conn = sqlite3.connect(str(path))
        self.conn.row_factory = sqlite3.Row
        self.collection = str(collection)
        self.conn.execute(
            f"CREATE TABLE IF NOT EXISTS {_quote(self.collection)} "
            "(id TEXT PRIMARY KEY, doc TEXT NOT NULL)"
        )
        self.conn.commit()

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def insert(self, doc):
        doc = dict(doc)
        doc.setdefault("_id", uuid.uuid4().hex[:12])
        with self.conn:
            self.conn.execute(
                f"INSERT OR REPLACE INTO {_quote(self.collection)} VALUES (?, ?)",
                (str(doc["_id"]), json.dumps(doc)),
            )
        return doc["_id"]

    def get(self, doc_id):
        row = self.conn.execute(
            f"SELECT doc FROM {_quote(self.collection)} WHERE id = ?", (str(doc_id),)
        ).fetchone()
        return json.loads(row["doc"]) if row else None

    def find(self, query=None):
        rows = self.conn.execute(
            f"SELECT doc FROM {_quote(self.collection)} ORDER BY id"
        ).fetchall()
        docs = [json.loads(r["doc"]) for r in rows]
        return [d for d in docs if _matches(d, query or {})]

    def find_one(self, query=None):
        results = self.find(query)
        return results[0] if results else None

    def update(self, doc_id, changes):
        doc = self.get(doc_id)
        if doc is None:
            return False
        doc.update(changes)
        with self.conn:
            self.conn.execute(
                f"UPDATE {_quote(self.collection)} SET doc = ? WHERE id = ?",
                (json.dumps(doc), str(doc_id)),
            )
        return True

    def delete(self, doc_id):
        with self.conn:
            cursor = self.conn.execute(
                f"DELETE FROM {_quote(self.collection)} WHERE id = ?", (str(doc_id),)
            )
        return (cursor.rowcount or 0) > 0

    def create_index(self, field):
        path = _json_path(field)
        index_name = f"idx_{self.collection}_{field.replace('.', '_')}"
        safe_path = path.replace("'", "''")
        self.conn.execute(
            f"CREATE INDEX IF NOT EXISTS {_quote(index_name)} ON "
            f"{_quote(self.collection)} (json_extract(doc, '{safe_path}'))"
        )
        self.conn.commit()
        return index_name

    def count(self, query=None):
        return len(self.find(query))

    def distinct(self, field):
        values = set()
        for doc in self.find():
            current = doc
            ok = True
            for part in str(field).split("."):
                if isinstance(current, dict) and part in current:
                    current = current[part]
                else:
                    ok = False
                    break
            if ok:
                values.add(json.dumps(current, sort_keys=True))
        return sorted(json.loads(v) for v in values)
