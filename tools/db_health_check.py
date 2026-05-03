import os
import sqlite3
import sys


ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT_DIR, "poultry_data.db")
SECONDARY_DB_PATH = os.path.join(ROOT_DIR, "poultry_app", "poultry_data.db")

REQUIRED_TABLES = {
    "system_settings": {"key", "value"},
    "warehouses": {"id", "name", "notes", "capacity", "location"},
    "batches": {
        "id",
        "warehouse_id",
        "batch_num",
        "date_in",
        "date_out",
        "chicks",
        "total_cost",
        "total_rev",
        "total_dead",
        "mort_rate",
        "net_result",
        "fcr",
        "avg_weight",
        "consumed_birds",
        "partner_name",
        "fiscal_year",
    },
    "daily_records": {
        "id",
        "batch_id",
        "rec_date",
        "day_num",
        "dead_count",
        "feed_kg",
        "water_ltr",
        "notes",
    },
    "farm_sales": {
        "id",
        "batch_id",
        "sale_date",
        "sale_type",
        "customer",
        "qty",
        "price",
        "total_val",
        "inv_num",
        "deliv_num",
    },
    "market_sales": {
        "id",
        "batch_id",
        "sale_date",
        "office",
        "qty_sent",
        "deaths",
        "qty_sold",
        "net_val",
        "inv_num",
    },
    "cost_types": {"id", "code", "name_ar", "category", "has_qty", "unit", "sort_order", "is_active"},
    "batch_costs": {"id", "batch_id", "cost_type_id", "qty", "amount", "notes"},
    "revenue_types": {"id", "code", "name_ar", "category", "has_qty", "unit", "sort_order", "is_active"},
    "batch_revenues": {"id", "batch_id", "revenue_type_id", "qty", "amount", "notes"},
    "partner_contracts": {
        "id",
        "partner_name",
        "warehouse_id",
        "contract_name",
        "date_from",
        "date_to",
        "total_limit",
        "feed_trans_ton_rate",
        "rent_mode",
        "rent_amount",
        "notes",
        "is_active",
    },
    "partner_contract_items": {"id", "contract_id", "cost_code", "limit_amount"},
    "users": {"id", "username", "full_name", "password", "role", "is_active"},
    "user_warehouses": {"user_id", "warehouse_id"},
}

REQUIRED_VIEWS = {
    "v_batches",
    "v_batch_costs_summary",
    "v_batch_revenues_summary",
}


def print_status(label, message):
    print(f"[{label}] {message}")


def get_columns(conn, table_name):
    rows = conn.execute(f'PRAGMA table_info("{table_name}")').fetchall()
    return {row["name"] for row in rows}


def count_rows(conn, table_name):
    try:
        return conn.execute(f'SELECT COUNT(*) AS c FROM "{table_name}"').fetchone()["c"]
    except sqlite3.Error:
        return None


def query_scalar(conn, query):
    row = conn.execute(query).fetchone()
    if row is None:
        return 0
    return list(dict(row).values())[0] or 0


def run_check():
    errors = []
    warnings = []

    print_status("INFO", f"Root: {ROOT_DIR}")
    print_status("INFO", f"Database: {DB_PATH}")

    if not os.path.exists(DB_PATH):
        errors.append("Root poultry_data.db was not found.")
        return errors, warnings

    print_status("INFO", f"Database size: {os.path.getsize(DB_PATH):,} bytes")

    if os.path.exists(SECONDARY_DB_PATH):
        warnings.append(
            "Secondary database exists at poultry_app/poultry_data.db. "
            "It should not be used as the official database."
        )

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys=ON")
        print_status("INFO", f"Journal mode: {conn.execute('PRAGMA journal_mode').fetchone()[0]}")

        tables = {
            row["name"]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        views = {
            row["name"]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='view'")
        }

        for table_name, required_columns in REQUIRED_TABLES.items():
            if table_name not in tables:
                warnings.append(f"Missing table: {table_name}")
                continue
            missing_columns = sorted(required_columns - get_columns(conn, table_name))
            if missing_columns:
                warnings.append(f"{table_name} missing columns: {', '.join(missing_columns)}")

        for view_name in sorted(REQUIRED_VIEWS):
            if view_name not in views:
                warnings.append(f"Missing view: {view_name}")

        print_status("INFO", "Row counts:")
        for table_name in sorted(tables):
            if table_name.startswith("sqlite_"):
                continue
            count = count_rows(conn, table_name)
            print(f"  {table_name}: {count}")

        fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
        if fk_errors:
            errors.append(f"Foreign key check failed: {len(fk_errors)} issue(s)")

        orphan_batches = query_scalar(
            conn,
            """
            SELECT COUNT(*) AS c
            FROM batches b
            LEFT JOIN warehouses w ON w.id = b.warehouse_id
            WHERE w.id IS NULL
            """,
        )
        if orphan_batches:
            errors.append(f"Batches without a valid warehouse: {orphan_batches}")

        duplicate_daily = query_scalar(
            conn,
            """
            SELECT COUNT(*) AS c FROM (
                SELECT batch_id, rec_date, COUNT(*) AS n
                FROM daily_records
                GROUP BY batch_id, rec_date
                HAVING n > 1
            )
            """,
        )
        if duplicate_daily:
            errors.append(f"Duplicate daily records by batch/date: {duplicate_daily}")

        negative_values = query_scalar(
            conn,
            """
            SELECT COUNT(*) AS c
            FROM batches
            WHERE chicks < 0 OR total_dead < 0 OR total_cost < 0 OR total_rev < 0
            """,
        )
        if negative_values:
            warnings.append(f"Batches with negative core totals: {negative_values}")

        print_status("INFO", "Health check completed.")
    finally:
        conn.close()

    return errors, warnings


def main():
    errors, warnings = run_check()

    for warning in warnings:
        print_status("WARN", warning)
    for error in errors:
        print_status("ERROR", error)

    if errors:
        print_status("FAIL", "Database health check failed.")
        return 1
    if warnings:
        print_status("OK", "Database health check passed with warnings.")
        return 0
    print_status("OK", "Database health check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
