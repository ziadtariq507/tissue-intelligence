# Data Ingestion for Tissue Intelligence

## Purpose
These scripts take the text output of your daily automated reports and store structured historical records in the database.

## Files
- `ingest.py` – Main ingestion logic for pulp, energy, shipping, tissue, and CEO reports
- `batch_ingest.py` – Directory watcher for processing multiple report files

## How to use

### Single report
```bash
python ingest.py --type pulp --file /path/to/pulp_report.txt --date 2026-12-13
python ingest.py --type energy --file energy_report.txt
python ingest.py --type shipping --file shipping_report.txt
python ingest.py --type tissue --file tissue_report.txt
python ingest.py --type ceo --file ceo_report.txt
```

### Batch processing
Place report files in an `incoming_reports/` folder using the naming pattern:
- `pulp_2026-12-13.txt`
- `energy_2026-12-13.txt`
- `shipping_2026-12-13.txt`
- `tissue_2026-12-13.txt`
- `ceo_2026-12-13.txt`

Then run:
```bash
python batch_ingest.py
```

## What gets stored
- Full report text in `daily_reports` (with extracted summary and source links)
- Structured pulp prices (when clearly stated in the report)
- Energy prices for Brent, WTI, TTF, NBP
- Shipping rates by route
- Competitor mentions
- Automatic alerts when opportunities are detected in the CEO report

## Important
- Only data that can be reliably extracted is stored as structured records.
- Unparseable sections remain available in the full report text.
- No prices or statistics are invented.
- All records include source attribution and quote date.

## Integration with Automations
You can extend each automation prompt to also save its output and trigger ingestion, or schedule a daily job that processes the latest reports after 08:00 UK time.