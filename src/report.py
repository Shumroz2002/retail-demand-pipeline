"""Command-line report tool.

Examples:
    python -m src.report --db instacart.db
    python -m src.report --db instacart.db --department produce --top 20
    python -m src.report --db instacart.db --view leaders --top 3
    python -m src.report --db instacart.db --view hours --charts reports/charts
"""
import argparse
import sqlite3
import sys
from pathlib import Path

from src.features import product_features, run_sql

VIEWS = ("products", "leaders", "hours")


def _positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise ValueError(text)
    return value


def save_charts(conn, products, label: str, folder, top: int) -> list:
    """Draw the three charts and return their paths."""
    # Imported here so the text reports stay fast and do not need matplotlib
    from src.charts import bar_chart, hour_heatmap

    folder = Path(folder)
    return [
        bar_chart(run_sql(conn, "department_summary"), "department", "total_lines",
                  "Items ordered by department", folder / "departments.png"),
        bar_chart(products.head(top), "product_name", "priority_score",
                  f"Products to keep in stock: {label} (priority score, top = 100)",
                  folder / "top_products.png", fmt="{:.1f}"),
        hour_heatmap(run_sql(conn, "demand_by_hour"), folder / "orders_by_hour.png"),
    ]


def main(argv=None) -> int:
    """Print one view, and optionally save a CSV or charts. Returns an exit code."""
    parser = argparse.ArgumentParser(description="Retail demand report")
    parser.add_argument("--db", default="instacart.db", help="SQLite database path")
    parser.add_argument("--view", choices=VIEWS, default="products",
                        help="products: stock priority; leaders: best sellers in each "
                             "department; hours: busiest times")
    parser.add_argument("--department", help="Only this department (products view and charts)")
    parser.add_argument("--top", type=_positive, default=10, help="Rows to show (default 10)")
    parser.add_argument("--out", help="Save the full product table to this CSV")
    parser.add_argument("--charts", metavar="FOLDER", help="Save charts as PNG files here")
    args = parser.parse_args(argv)

    # sqlite3.connect would silently create an empty database for a mistyped path
    if not Path(args.db).is_file():
        print(f"Error: no database at {args.db}. Run src.build_db first.", file=sys.stderr)
        return 2

    conn = sqlite3.connect(args.db)
    try:
        label = args.department or "all departments"
        products = None
        if args.view == "products" or args.out or args.charts:
            products = product_features(conn, args.department)
            if products.empty:
                print(f"Error: no products found for {label}", file=sys.stderr)
                return 2

        if args.view == "products":
            print("\n=== Departments by demand ===")
            print(run_sql(conn, "department_summary").to_string(index=False))
            print(f"\n=== Top {args.top} products to keep stocked ({label}) ===")
            cols = ["product_name", "department", "times_ordered", "reorder_rate",
                    "priority_score"]
            print(products[cols].head(args.top).to_string(index=False))
        elif args.view == "leaders":
            print(f"\n=== Top {args.top} products in each department ===")
            leaders = run_sql(conn, "top_products_per_department", {"n": args.top})
            print(leaders.to_string(index=False))
        else:
            print(f"\n=== {args.top} busiest day and hour slots (day code 0-6) ===")
            hours = run_sql(conn, "demand_by_hour").sort_values("orders", ascending=False)
            print(hours.head(args.top).to_string(index=False))

        if args.out:
            products.to_csv(args.out, index=False)
            print(f"\nSaved {len(products):,} rows to {args.out}")
        if args.charts:
            for path in save_charts(conn, products, label, args.charts, args.top):
                print(f"Saved {path}")
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
