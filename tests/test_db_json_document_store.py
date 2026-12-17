import json

from db_json_document_store import DocumentStore
from db_json_document_store.cli import main


def test_crud_and_query_operators():
    with DocumentStore() as store:
        a = store.insert({"name": "Ada", "age": 36, "address": {"city": "London"}})
        store.insert({"name": "Grace", "age": 85, "address": {"city": "NYC"}})
        assert store.get(a)["name"] == "Ada"
        assert [d["name"] for d in store.find({"address.city": "London"})] == ["Ada"]
        assert [d["name"] for d in store.find({"age": {"$gt": 40}})] == ["Grace"]
        assert store.update(a, {"age": 37}) is True
        assert store.get(a)["age"] == 37
        assert store.delete(a) is True
        assert store.get(a) is None


def test_indexes_and_distinct():
    with DocumentStore() as store:
        store.insert({"name": "Ada", "role": "dev"})
        store.insert({"name": "Bob", "role": "dev"})
        store.insert({"name": "Cy", "role": "ops"})
        name = store.create_index("role")
        assert name.startswith("idx_")
        assert store.distinct("role") == ["dev", "ops"]
        assert store.count({"role": "dev"}) == 2


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["count"] == 2
    assert payload["adults"][0]["name"] == "Grace"
