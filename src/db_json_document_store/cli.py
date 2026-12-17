"""CLI for db-json-document-store."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import DocumentStore


def build_parser():
    p = argparse.ArgumentParser(
        prog="db-json-document-store", description="JSON document store demo."
    )
    p.add_argument("--db", default=":memory:")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    with DocumentStore(args.db) as store:
        store.insert({"name": "Ada", "age": 36, "tags": ["math"]})
        store.insert({"name": "Grace", "age": 85, "tags": ["code"]})
        store.create_index("age")
        result = {"adults": store.find({"age": {"$gt": 40}}), "count": store.count()}
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
