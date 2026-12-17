# Unsold Inventory CLI

A friendly, local-first Python CLI for eBay and Amazon resellers. Flag aged
listings, track price drops, queue relist candidates, and export to CSV — no
API keys, no accounts, no cloud storage. Your data lives in a local
`inventory.json` file.

Built by **Asdale Dynamics, LLC** — practical tools for resellers, authors, and
small businesses. Credit: Asdale Dynamics, LLC (Indiana, formed Oct 2026).

---

## Quick Start

Run directly with Python 3. Nothing to install.

```bash
# Add your first listing
python3 unsold_cli.py add --platform ebay --sku BK-001 --title "Thrifted Novel" --listed-date 2026-01-10 --price 12.99 --condition good

# See everything, with aged items flagged (default: 90+ days)
python3 unsold_cli.py list --today 2026-12-17

# Show only aged listings
python3 unsold_cli.py list --today 2026-12-17 --aged-only

# Record a price drop
python3 unsold_cli.py price --sku BK-001 --price 9.99

# Queue it for relisting
python3 unsold_cli.py relist --sku BK-001

# Clear the relist flag later if needed
python3 unsold_cli.py clear-relist --sku BK-001

# Export to CSV for spreadsheets
python3 unsold_cli.py export --out inventory.csv
```

---

## Commands

| Command | Purpose | Key Options |
|---------|---------|-------------|
| `add` | Add a new listing | `--platform` (ebay/amazon), `--sku`, `--title`, `--listed-date` (YYYY-MM-DD), `--price`, `--condition`, `--notes` |
| `list` | Show all listings, flag aged ones | `--threshold` (days, default 90), `--today` (YYYY-MM-DD), `--aged-only` |
| `price` | Update price & detect drops | `--sku`, `--price` |
| `relist` | Mark a listing for relist | `--sku` |
| `clear-relist` | Remove relist flag | `--sku` |
| `export` | Write all listings to CSV | `--out` (filename) |

### Example Workflow

```bash
# 1. Add a few listings from your inventory
python3 unsold_cli.py add --platform ebay --sku SHIRT-01 --title "Vintage Band Tee" --listed-date 2026-03-15 --price 24.99 --condition "good"
python3 unsold_cli.py add --platform amazon --sku BOOK-42 --title "Python for Beginners" --listed-date 2026-08-01 --price 14.50 --condition "like-new"

# 2. Check what's aged (using today's date, or override with --today)
python3 unsold_cli.py list --aged-only

# 3. You lowered the price on the shirt — record it
python3 unsold_cli.py price --sku SHIRT-01 --price 19.99
# Output: Price dropped for SHIRT-01: $24.99 -> $19.99

# 4. Queue aged items for relisting
python3 unsold_cli.py relist --sku SHIRT-01

# 5. Export for your spreadsheet or tax records
python3 unsold_cli.py export --out my-inventory.csv
```

---

## How It Works

- **Local-first**: All data stored in `inventory.json` in your current folder. No network calls, no accounts, no telemetry.
- **Age flagging**: `--threshold` controls what counts as "aged" (default 90 days). Use `--today` to simulate a different date for testing.
- **Price drops**: The `price` command compares the new price against the current price. If lower, it sets `price_dropped: true` and stores the previous price.
- **Relist queue**: A simple boolean flag per listing. Use `relist` to set it, `clear-relist` to unset.
- **CSV export**: Exports all fields for easy import into Excel, Google Sheets, or accounting tools.

---

## Running Tests

The test suite runs completely offline:

```bash
# With pytest (recommended)
python3 -m pytest tests/

# With stdlib only
python3 -m unittest discover -s tests -v
```

Tests cover age logic, price-drop detection, JSON storage, and CSV export.

---

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See [LICENSE](LICENSE).

---

## About Asdale Dynamics

Asdale Dynamics, LLC is a beginner-friendly AI education and practical tools company founded by Dylan Asdale, a registered nurse turned AI author. The LLC publishes books, guides, and open-source tools including local-first utilities for resellers and small businesses. Learn more at [dylanasdale.github.io](https://dylanasdale.github.io).
