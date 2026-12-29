"""Reporting stage: analytical SQL over the star schema."""
from __future__ import annotations

from pathlib import Path

from .load import connect

QUERIES: dict[str, str] = {
    "revenue_by_month": """
        SELECT d.year, d.month, d.month_name,
               COUNT(*) AS orders, ROUND(SUM(f.revenue), 2) AS revenue
        FROM fact_sales f JOIN dim_date d ON d.date_key = f.date_key
        GROUP BY d.year, d.month, d.month_name
        ORDER BY d.year, d.month
    """,
    "revenue_by_region": """
        SELECT r.region_name, COUNT(*) AS orders,
               ROUND(SUM(f.revenue), 2) AS revenue
        FROM fact_sales f JOIN dim_region r ON r.region_key = f.region_key
        GROUP BY r.region_name ORDER BY revenue DESC
    """,
    "revenue_by_category": """
        SELECT p.category, COUNT(*) AS orders, SUM(f.quantity) AS units,
               ROUND(SUM(f.revenue), 2) AS revenue
        FROM fact_sales f JOIN dim_product p ON p.product_key = f.product_key
        GROUP BY p.category ORDER BY revenue DESC
    """,
    "top_customers": """
        SELECT c.customer_name, COUNT(*) AS orders,
               ROUND(SUM(f.revenue), 2) AS revenue
        FROM fact_sales f JOIN dim_customer c ON c.customer_key = f.customer_key
        GROUP BY c.customer_name ORDER BY revenue DESC LIMIT 5
    """,
    "repeat_customer_rate": """
        WITH per_customer AS (
            SELECT customer_key, COUNT(*) AS orders
            FROM fact_sales GROUP BY customer_key
        )
        SELECT COUNT(*) AS customers,
               SUM(CASE WHEN orders > 1 THEN 1 ELSE 0 END) AS repeat_customers,
               ROUND(100.0 * SUM(CASE WHEN orders > 1 THEN 1 ELSE 0 END) / COUNT(*), 1)
                   AS repeat_rate_pct
        FROM per_customer
    """,
    "average_order_value": """
        SELECT COUNT(*) AS orders, ROUND(SUM(revenue), 2) AS total_revenue,
               ROUND(AVG(revenue), 2) AS avg_order_value
        FROM fact_sales
    """,
}


CUSTOMER_LIFETIME_VALUE = """
    SELECT c.customer_id, c.customer_name, COUNT(*) AS orders,
           ROUND(SUM(f.revenue), 2) AS lifetime_value
    FROM fact_sales f JOIN dim_customer c ON c.customer_key = f.customer_key
    GROUP BY c.customer_id, c.customer_name
    ORDER BY lifetime_value DESC, c.customer_id
"""


def run_reports(
    db_path: str | Path, *, customer_lifetime_value: bool = False, monthly_only: bool = False
) -> dict[str, list[tuple]]:
    queries = {"customer_lifetime_value": CUSTOMER_LIFETIME_VALUE} if customer_lifetime_value else QUERIES
    if monthly_only and not customer_lifetime_value:
      queries = {"revenue_by_month": QUERIES["revenue_by_month"]}
    conn = connect(db_path)
    try:
        return {name: conn.execute(sql).fetchall() for name, sql in queries.items()}
    finally:
        conn.close()


def format_reports(results: dict[str, list[tuple]]) -> str:
    lines: list[str] = []
    for name, rows in results.items():
        lines.append(f"\n== {name.replace('_', ' ').title()} ==")
        if not rows:
            lines.append("  (no rows)")
        for row in rows:
            lines.append("  " + " | ".join(str(v) for v in row))
    return "\n".join(lines)
