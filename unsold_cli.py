import argparse
import csv
import json
import os
import sys
from datetime import date, datetime

DEFAULT_THRESHOLD = 90
STORE_FILE = "inventory.json"


def parse_date(value):
    return datetime.strptime(value, "%Y-%m-%d").date()


def age_days(listed_date, today=None):
    listed = parse_date(listed_date)
    if today is None:
        today = date.today()
    elif isinstance(today, str):
        today = parse_date(today)
    return (today - listed).days


def is_aged(listing, threshold=DEFAULT_THRESHOLD, today=None):
    return age_days(listing["listed_date"], today) >= threshold


def price_dropped(previous, current):
    return current is not None and previous is not None and current < previous


class Store:
    def __init__(self, path=STORE_FILE):
        self.path = path
        self.data = self._load()

    def _load(self):
        if not os.path.exists(self.path):
            return {"listings": []}
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)

    def add(self, listing):
        if self.find(listing["sku"]) is not None:
            return False
        self.data["listings"].append(listing)
        self.save()
        return True

    def find(self, sku):
        for listing in self.data["listings"]:
            if listing["sku"] == sku:
                return listing
        return None

    def update(self, sku, fields):
        listing = self.find(sku)
        if listing is None:
            return False
        listing.update(fields)
        self.save()
        return True

    def all(self):
        return list(self.data["listings"])


def new_listing(platform, sku, title, listed_date, price, condition="", notes=""):
    return {
        "platform": platform,
        "sku": sku,
        "title": title,
        "listed_date": listed_date,
        "price": price,
        "condition": condition,
        "notes": notes,
        "previous_price": None,
        "price_dropped": False,
        "relist_queued": False,
    }


def cmd_add(args, store):
    listing = new_listing(
        args.platform, args.sku, args.title, args.listed_date, args.price,
        args.condition, args.notes,
    )
    if not store.add(listing):
        print(f"SKU already exists: {args.sku}")
        return 1
    print(f"Added {args.sku}")
    return 0


def cmd_list(args, store):
    threshold = args.threshold
    today = parse_date(args.today) if args.today else None
    found = False
    for listing in store.all():
        aged = is_aged(listing, threshold, today)
        if args.aged_only and not aged:
            continue
        found = True
        flag = " AGED" if aged else ""
        drop = " PRICE-DROPPED" if listing.get("price_dropped") else ""
        queue = " RELIST-QUEUED" if listing.get("relist_queued") else ""
        print(
            f"{listing['sku']} | {listing['platform']} | {listing['title']} | "
            f"listed {listing['listed_date']} | ${listing['price']} | "
            f"{age_days(listing['listed_date'], today)} days old{flag}{drop}{queue}"
        )
    if not found:
        print("No listings.")
    return 0


def cmd_price(args, store):
    listing = store.find(args.sku)
    if listing is None:
        print(f"SKU not found: {args.sku}")
        return 1
    previous = listing.get("price")
    fields = {"price": args.price, "previous_price": previous}
    if price_dropped(previous, args.price):
        fields["price_dropped"] = True
    store.update(args.sku, fields)
    action = "dropped" if price_dropped(previous, args.price) else "recorded"
    print(f"Price {action} for {args.sku}: ${previous} -> ${args.price}")
    return 0


def cmd_relist(args, store):
    if not store.update(args.sku, {"relist_queued": True}):
        print(f"SKU not found: {args.sku}")
        return 1
    print(f"Queued for relist: {args.sku}")
    return 0


def cmd_clear_relist(args, store):
    if not store.update(args.sku, {"relist_queued": False}):
        print(f"SKU not found: {args.sku}")
        return 1
    print(f"Cleared relist flag: {args.sku}")
    return 0


def cmd_export(args, store):
    listings = store.all()
    fields = [
        "platform", "sku", "title", "listed_date", "price", "condition",
        "notes", "previous_price", "price_dropped", "relist_queued",
    ]
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for listing in listings:
            writer.writerow({k: listing.get(k, "") for k in fields})
    print(f"Exported {len(listings)} listings to {args.out}")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="unsold",
        description="Flag aged eBay/Amazon listings, track price drops, queue relists.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a listing")
    p_add.add_argument("--platform", required=True)
    p_add.add_argument("--sku", required=True)
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--listed-date", required=True, dest="listed_date")
    p_add.add_argument("--price", required=True, type=float)
    p_add.add_argument("--condition", default="")
    p_add.add_argument("--notes", default="")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List listings and flag aged ones")
    p_list.add_argument("--threshold", type=int, default=DEFAULT_THRESHOLD)
    p_list.add_argument("--today", help="Reference date YYYY-MM-DD for age math")
    p_list.add_argument("--aged-only", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_price = sub.add_parser("price", help="Record a price and detect drops")
    p_price.add_argument("--sku", required=True)
    p_price.add_argument("--price", required=True, type=float)
    p_price.set_defaults(func=cmd_price)

    p_relist = sub.add_parser("relist", help="Queue a listing for relist")
    p_relist.add_argument("--sku", required=True)
    p_relist.set_defaults(func=cmd_relist)

    p_clear = sub.add_parser("clear-relist", help="Clear the relist flag for a listing")
    p_clear.add_argument("--sku", required=True)
    p_clear.set_defaults(func=cmd_clear_relist)

    p_export = sub.add_parser("export", help="Export listings to CSV")
    p_export.add_argument("--out", required=True)
    p_export.set_defaults(func=cmd_export)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    store = Store()
    return args.func(args, store)


if __name__ == "__main__":
    sys.exit(main())
