# Unsold Inventory CLI

A local-first Python CLI for eBay and Amazon resellers. Flag aged listings, track
price drops, queue relist candidates, and export to CSV. No API keys, no
accounts, no cloud storage. Your data stays in a local `inventory.json` file.

Built by Asdale Dynamics, LLC — practical tools for resellers, authors, and
small businesses. Credit: Asdale Dynamics, LLC (Indiana, formed Oct 2026).

## Usage

Run directly with Python 3. Nothing to install.

Add a listing:

```bash
python3 unsold_cli.py add --platform ebay --sku BK-001 --title "Thrifted Novel" --listed-date 2026-01-10 --price 12.99 --condition good
```

List all listings and see which are aged (default 90-day threshold):

```bash
python3 unsold_cli.py list --today 2026-12-17
```

Show only aged listings:

```bash
python3 unsold_cli.py list --today 2026-12-17 --aged-only
```

Record a new price and detect drops:

```bash
python3 unsold_cli.py price --sku BK-001 --price 9.99
```

Queue a listing for relist:

```bash
python3 unsold_cli.py relist --sku BK-001
```

Export all listings to CSV:

```bash
python3 unsold_cli.py export --out inventory.csv
```

## Commands

- `add` — add a listing (platform, sku, title, listed-date, price, condition, notes)
- `list` — print listings; aged ones are flagged (`--threshold`, `--today`, `--aged-only`)
- `price` — record a price for a SKU; detects price drops versus the previous price
- `relist` — mark a listing as queued for relist
- `export` — write all listings to a CSV file

## Storage

Data is stored locally in `inventory.json` in the current folder. There is no
server, no cloud sync, and no personal data collected.

## Tests

Run the test suite offline:

```bash
python3 -m pytest tests/
```

or with the standard library runner:

```bash
python3 -m unittest discover -s tests -v
```

Tests cover age-listing logic, price-drop detection, JSON storage, and CSV
export.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## About

Asdale Dynamics, LLC is a beginner-friendly AI education and practical tools
company founded by Dylan Asdale, a registered nurse turned AI author. The LLC
publishes books, guides, and open-source tools including local-first utilities
for resellers and small businesses.
