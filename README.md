# db-json-document-store

Mongo-like local document store on SQLite JSON1 with nested-field queries, comparison operators, and expression indexes. Written in Python for storage engines, SQLite internals, and caching, it runs locally and its test suite is fully testable offline.

## Problem

Document data wants schemaless storage with relational durability. This store persists JSON docs in SQLite, queries nested paths and `$gt/$lt` operators, and indexes `json_extract` expressions.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo documents:

```bash
db-json-document-store --json
```

3. Python API:

```bash
python3 -c "from db_json_document_store import DocumentStore; s=DocumentStore(); s.insert({'a':1}); print(s.find({'a':1}))"
```

## Architecture

Documents store as JSON text keyed by `_id`. Finds evaluate dotted paths plus `$gt/$lt` in Python over JSON1 rows; indexes accelerate `json_extract(doc, path)` equality lookups in SQL.

## Usage

```python
from db_json_document_store import DocumentStore

with DocumentStore("docs.db") as store:
    store.insert({"name": "Ada", "age": 36})
    print(store.find({"age": {"$gt": 30}}))
```

CLI flags: `--db PATH` and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
