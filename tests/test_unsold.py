import csv
import os
import tempfile

from unsold_cli import (
    DEFAULT_THRESHOLD,
    Store,
    age_days,
    is_aged,
    new_listing,
    price_dropped,
)


def test_age_days_known_date():
    assert age_days("2026-01-01", today="2026-01-10") == 9


def test_age_days_exact_threshold():
    assert age_days("2026-01-01", today="2026-04-01") == 90


def test_age_days_future_date_negative():
    assert age_days("2026-12-31", today="2026-01-01") == -364


def test_is_aged_at_threshold():
    listing = new_listing("ebay", "SKU1", "Item", "2026-01-01", 10.0)
    assert is_aged(listing, threshold=90, today="2026-04-01") is True


def test_is_aged_below_threshold():
    listing = new_listing("ebay", "SKU1", "Item", "2026-01-01", 10.0)
    assert is_aged(listing, threshold=90, today="2026-03-31") is False


def test_is_aged_default_threshold():
    listing = new_listing("ebay", "SKU1", "Item", "2026-01-01", 10.0)
    assert is_aged(listing, today="2026-04-01") is True


def test_price_dropped_true():
    assert price_dropped(20.0, 15.0) is True


def test_price_dropped_false_same():
    assert price_dropped(20.0, 20.0) is False


def test_price_dropped_false_increase():
    assert price_dropped(20.0, 25.0) is False


def test_price_dropped_none_previous():
    assert price_dropped(None, 15.0) is False


def test_store_add_and_find(tmp_path):
    store = Store(path=str(tmp_path / "inventory.json"))
    listing = new_listing("ebay", "SKU1", "Item", "2026-01-01", 10.0)
    assert store.add(listing) is True
    assert store.find("SKU1")["title"] == "Item"
    assert store.add(listing) is False


def test_store_update_price_drop(tmp_path):
    path = str(tmp_path / "inventory.json")
    store = Store(path=path)
    store.add(new_listing("ebay", "SKU1", "Item", "2026-01-01", 20.0))
    store.update("SKU1", {"price": 15.0, "previous_price": 20.0, "price_dropped": True})
    listing = store.find("SKU1")
    assert listing["price"] == 15.0
    assert listing["price_dropped"] is True
    assert listing["previous_price"] == 20.0


def test_export_csv(tmp_path):
    path = str(tmp_path / "inventory.json")
    out = str(tmp_path / "export.csv")
    store = Store(path=path)
    store.add(new_listing("ebay", "SKU1", "Item One", "2026-01-01", 10.0))
    store.add(new_listing("amazon", "SKU2", "Item Two", "2026-02-01", 20.0))

    store.data["listings"][0]["relist_queued"] = True
    store.save()

    from unsold_cli import cmd_export

    class Args:
        pass

    Args.out = out

    cmd_export(Args(), store)
    assert os.path.exists(out)
    with open(out, newline="", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
    assert len(reader) == 2
    assert reader[0]["sku"] == "SKU1"
    assert reader[0]["relist_queued"] == "True"
    assert reader[1]["sku"] == "SKU2"
    assert reader[1]["platform"] == "amazon"
