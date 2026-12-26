# Retail Demand Pipeline

A small, tested data pipeline that turns the Instacart Market Basket data (3.4M orders, 30M+ order lines) into a SQLite database, answers demand questions in SQL, and produces a product **replenishment priority** report from the command line.

![Top produce to keep in stock, from the full dataset](reports/top_produce.png)

## What it does
```
CSV files ──► build_db.py ──► SQLite ──► sql/*.sql ──► features.py (Pandas) ──► report.py (CLI / CSV / charts)
 (validated,     (chunked load,          JOINs, CTEs,     priority score
  schema check)   indexes)               window functions
```

- **ETL** (`src/build_db.py`): validates columns and primary keys, streams the 30M-row table in chunks, builds indexes.
- **SQL** (`sql/`): multi-table JOINs, CTEs, `RANK()`, `ROW_NUMBER() OVER (PARTITION BY ...)`, `SUM() OVER ()`.
- **Features** (`src/features.py`): product reorder rate and a replenishment priority score.
- **CLI** (`src/report.py`): three views, a department filter and CSV export.
- **Charts** (`src/charts.py`): department demand, top products and an hour-by-day heatmap, saved as PNG.
- **Tests** (`tests/`): pytest on a handcrafted sample whose expected numbers are checked by hand; runs in GitHub Actions.

## Quick start (no download needed)
```bash
pip install -r requirements.txt
pytest -q
python -m src.build_db --data-dir data/sample --db sample.db
python -m src.report --db sample.db --top 5
```

## Run on the real data
1. Download the Instacart dataset from Kaggle and put the CSVs in `data/raw/` (not committed).
2. ```bash
   python -m src.build_db --data-dir data/raw --db instacart.db
   python -m src.report --db instacart.db --department produce --top 20 --out reports/produce.csv
   ```

## Reports

| Command | What it shows |
|---|---|
| `python -m src.report --db instacart.db` | Demand by department and products to keep in stock |
| `... --department produce --top 20` | The same product list for one department |
| `... --view leaders --top 3` | Best sellers inside each department |
| `... --view hours` | Busiest day and hour slots |
| `... --charts reports/charts` | Also saves three PNG charts |
| `... --out products.csv` | Also saves the full product table |

## Priority score
`priority_score = reorder_rate * log(1 + times_ordered)`, scaled so the top product = 100.
It is a transparent heuristic (frequently bought AND repeatedly bought), **not** a trained model or forecast.

## Limitations
The dataset has no dates, prices or stock levels, so this measures demand and repeat-purchase behaviour, not inventory or revenue. `order_dow` is 0-6 with no documented start day.

## Results (full Instacart dataset)

Loaded 3,421,083 orders and 32,434,489 order lines into SQLite and ran the SQL + Pandas report.

- Produce is 29.2% of all order lines (9.5M); dairy & eggs is next at 16.7%.
- Dairy & eggs has the highest reorder rate (67.0%), then beverages (65.4%) and produce (65.0%). Pantry (34.7%) and personal care (32.1%) are lowest.
- Highest replenishment priority in produce: Banana (472,565 orders, 84.4% reorder rate), then Bag of Organic Bananas and Organic Hass Avocado.

Full produce table: `reports/produce.csv` (1,684 products).
