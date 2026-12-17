# STATUS

## What was built

`unsold-inventory-cli` — a local-first Python CLI for eBay/Amazon resellers that
flags aged listings, tracks price drops, queues relist candidates, and exports
to CSV. Data lives in a local `inventory.json` file. No API keys, no accounts,
no cloud storage, no secrets.

Files:
- `unsold_cli.py` — CLI module (argparse commands: add, list, price, relist, clear-relist, export)
- `tests/test_unsold.py` — 13 tests (age logic, price drops, JSON storage, CSV export)
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `README.md` — polished usage with copy-paste commands, examples, command table, credits Asdale Dynamics, LLC
- `idea.md` — problem framing with VERDICT: BUILD
- `STATUS.md` — this file

## How to run it

```bash
python3 unsold_cli.py add --platform ebay --sku BK-001 --title "Thrifted Novel" --listed-date 2026-01-10 --price 12.99
python3 unsold_cli.py list --today 2026-12-17 --aged-only
python3 unsold_cli.py price --sku BK-001 --price 9.99
python3 unsold_cli.py relist --sku BK-001
python3 unsold_cli.py clear-relist --sku BK-001
python3 unsold_cli.py export --out inventory.csv
```

## Verification results

- `python3 -m pytest tests/` — 13 passed, 0 failed
- `python3 -m unittest discover -s tests -v` — 13 passed
- End-to-end smoke test: add/list/price/relist/clear-relist/export all work; `inventory.csv` produced correctly with relist_queued=False after clear-relist
- `inventory.json` and `inventory.csv` smoke-test artifacts removed; none committed

## Known gaps

- Single-file JSON store; no file locking (single-user local tool by design)
- Age threshold default is 90 days, configurable with `--threshold`
- Price-drop detection is a simple previous-vs-current comparison on the SKU record
- Relist queue is a boolean flag per listing, not a separate ordered queue
- No interactive mode or TUI; pure CLI
- No import from eBay/Amazon APIs (by design — local-first, no keys)
