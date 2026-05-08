import logging
import os
import sqlite3
from datetime import datetime


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "poultry_data.db")

logger = logging.getLogger("poultry_app")


def _parse_iso_date(value, field_name="التاريخ"):
    value = (value or "").strip()
    if not value:
        raise ValueError(f"{field_name} مطلوب")
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"{field_name} يجب أن يكون بصيغة YYYY-MM-DD") from exc


class DBManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def execute_script(self, script):
        with self.get_conn() as conn:
            conn.executescript(script)

    def fetch_all(self, query, params=()):
        with self.get_conn() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]

    def fetch_one(self, query, params=()):
        with self.get_conn() as conn:
            row = conn.execute(query, params).fetchone()
            return dict(row) if row else None

    def execute(self, query, params=()):
        with self.get_conn() as conn:
            cursor = conn.execute(query, params)
            conn.commit()
            return cursor.lastrowid

    def get_setting(self, key, default=""):
        row = self.fetch_one("SELECT value FROM system_settings WHERE key=?", (key,))
        return row["value"] if row else default

    def set_setting(self, key, value):
        self.execute(
            """INSERT INTO system_settings (key, value)
               VALUES (?, ?)
               ON CONFLICT(key) DO UPDATE SET value=excluded.value""",
            (key, value),
        )

    def _init_db(self):
        self.execute_script(
            """PRAGMA journal_mode=WAL;

        CREATE TABLE IF NOT EXISTS system_settings (
            key TEXT PRIMARY KEY,
            value TEXT
        );

        CREATE TABLE IF NOT EXISTS warehouses (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name  TEXT NOT NULL UNIQUE,
            notes TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS batches (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            warehouse_id   INTEGER NOT NULL REFERENCES warehouses(id),
            batch_num      TEXT    DEFAULT '',
            date_in        TEXT    NOT NULL,
            date_out       TEXT    NOT NULL,
            days           INTEGER DEFAULT 0,
            chicks         INTEGER NOT NULL,
            chick_price    REAL    DEFAULT 0,
            chick_val      REAL    DEFAULT 0,
            feed_qty       REAL    DEFAULT 0,
            feed_val       REAL    DEFAULT 0,
            feed_trans     REAL    DEFAULT 0,
            sawdust_qty    REAL    DEFAULT 0,
            sawdust_val    REAL    DEFAULT 0,
            water_val      REAL    DEFAULT 0,
            gas_qty        REAL    DEFAULT 0,
            gas_val        REAL    DEFAULT 0,
            drugs_val      REAL    DEFAULT 0,
            wh_expenses    REAL    DEFAULT 0,
            house_exp      REAL    DEFAULT 0,
            breeders_pay   REAL    DEFAULT 0,
            qat_pay        REAL    DEFAULT 0,
            rent_val       REAL    DEFAULT 0,
            light_val      REAL    DEFAULT 0,
            sup_wh_pay     REAL    DEFAULT 0,
            sup_co_pay     REAL    DEFAULT 0,
            sup_sale_pay   REAL    DEFAULT 0,
            admin_val      REAL    DEFAULT 0,
            vaccine_pay    REAL    DEFAULT 0,
            delivery_val   REAL    DEFAULT 0,
            mixing_val     REAL    DEFAULT 0,
            wash_val       REAL    DEFAULT 0,
            other_costs    REAL    DEFAULT 0,
            total_cost     REAL    DEFAULT 0,
            cust_qty       INTEGER DEFAULT 0,
            cust_val       REAL    DEFAULT 0,
            mkt_qty        INTEGER DEFAULT 0,
            mkt_val        REAL    DEFAULT 0,
            offal_val      REAL    DEFAULT 0,
            feed_sale      REAL    DEFAULT 0,
            feed_trans_r   REAL    DEFAULT 0,
            drug_return    REAL    DEFAULT 0,
            gas_return     REAL    DEFAULT 0,
            total_rev      REAL    DEFAULT 0,
            total_sold     INTEGER DEFAULT 0,
            total_dead     INTEGER DEFAULT 0,
            mort_rate      REAL    DEFAULT 0,
            avg_weight     REAL    DEFAULT 0,
            fcr            REAL    DEFAULT 0,
            avg_price      REAL    DEFAULT 0,
            net_result     REAL    DEFAULT 0,
            share_pct      REAL    DEFAULT 65,
            share_val      REAL    DEFAULT 0,
            notes          TEXT    DEFAULT '',
            created_at     TEXT,
            consumed_birds INTEGER DEFAULT 0,
            partner_name   TEXT    DEFAULT '',
            feed_sale_qty  REAL    DEFAULT 0,
            feed_trans_r_qty REAL  DEFAULT 0,
            feed_rem_qty   REAL    DEFAULT 0,
            feed_rem_val   REAL    DEFAULT 0,
            is_closed      INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS daily_records (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id    INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            rec_date    TEXT    NOT NULL,
            day_num     INTEGER DEFAULT 0,
            temperature REAL    DEFAULT 0,
            dead_count  INTEGER DEFAULT 0,
            feed_kg     REAL    DEFAULT 0,
            water_ltr   REAL    DEFAULT 0,
            notes       TEXT    DEFAULT '',
            UNIQUE(batch_id, rec_date)
        );

        CREATE TABLE IF NOT EXISTS farm_sales (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id  INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            sale_date TEXT    DEFAULT '',
            sale_type TEXT    DEFAULT 'آجل',
            customer  TEXT,
            qty       INTEGER DEFAULT 0,
            price     REAL    DEFAULT 0,
            total_val REAL    DEFAULT 0,
            inv_num   TEXT    DEFAULT '',
            deliv_num TEXT    DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS market_sales (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id  INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            sale_date TEXT    DEFAULT '',
            office    TEXT,
            qty_sent  INTEGER DEFAULT 0,
            deaths    INTEGER DEFAULT 0,
            qty_sold  INTEGER DEFAULT 0,
            net_val   REAL    DEFAULT 0,
            inv_num   TEXT
        );

        CREATE TABLE IF NOT EXISTS batch_standards (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id    INTEGER NOT NULL UNIQUE REFERENCES batches(id) ON DELETE CASCADE,
            target_fcr  REAL DEFAULT 1.8,
            mort_w1 REAL DEFAULT 0.15, mort_w2 REAL DEFAULT 0.08, mort_w3 REAL DEFAULT 0.06,
            mort_w4 REAL DEFAULT 0.05, mort_w5 REAL DEFAULT 0.05, mort_w6 REAL DEFAULT 0.05,
            mort_w7 REAL DEFAULT 0.05, mort_w8 REAL DEFAULT 0.05,
            feed_w1 REAL DEFAULT 20,  feed_w2 REAL DEFAULT 45,  feed_w3 REAL DEFAULT 80,
            feed_w4 REAL DEFAULT 115, feed_w5 REAL DEFAULT 145, feed_w6 REAL DEFAULT 165,
            feed_w7 REAL DEFAULT 175, feed_w8 REAL DEFAULT 180
        );

        CREATE TABLE IF NOT EXISTS batch_daily_standards (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id    INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            day_num     INTEGER NOT NULL,
            mort_std    REAL DEFAULT 0.05,
            feed_std    REAL DEFAULT 100,
            temp_std    REAL DEFAULT 0,
            water_std   REAL DEFAULT 0,
            UNIQUE(batch_id, day_num)
        );

        CREATE TABLE IF NOT EXISTS global_growth_standards (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            day_num     INTEGER NOT NULL UNIQUE,
            temp_std    REAL DEFAULT 0,
            feed_std    REAL DEFAULT 0,
            water_std   REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS batch_vaccines (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id     INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            day_num      INTEGER NOT NULL,
            vaccine_name TEXT NOT NULL,
            is_done      INTEGER DEFAULT 0,
            done_date    TEXT,
            notes        TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS cost_types (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            code       TEXT    NOT NULL UNIQUE,
            name_ar    TEXT    NOT NULL,
            category   TEXT    DEFAULT 'أخرى',
            has_qty    INTEGER DEFAULT 0,
            unit       TEXT,
            sort_order INTEGER DEFAULT 99,
            is_active  INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS batch_costs (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id     INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            cost_type_id INTEGER NOT NULL REFERENCES cost_types(id),
            qty          REAL    DEFAULT 0,
            amount       REAL    DEFAULT 0,
            notes        TEXT    DEFAULT '',
            UNIQUE(batch_id, cost_type_id)
        );

        CREATE TABLE IF NOT EXISTS revenue_types (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            code       TEXT    NOT NULL UNIQUE,
            name_ar    TEXT    NOT NULL,
            category   TEXT    DEFAULT 'مبيعات',
            has_qty    INTEGER DEFAULT 0,
            unit       TEXT,
            sort_order INTEGER DEFAULT 99,
            is_active  INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS batch_revenues (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id        INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            revenue_type_id INTEGER NOT NULL REFERENCES revenue_types(id),
            qty             REAL    DEFAULT 0,
            amount          REAL    DEFAULT 0,
            notes           TEXT    DEFAULT '',
            UNIQUE(batch_id, revenue_type_id)
        );

        CREATE TABLE IF NOT EXISTS partner_contracts (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            partner_name  TEXT    NOT NULL,
            warehouse_id  INTEGER NOT NULL REFERENCES warehouses(id) ON DELETE CASCADE,
            contract_name TEXT    DEFAULT '',
            date_from     TEXT    DEFAULT '',
            date_to       TEXT    DEFAULT '',
            total_limit   REAL    DEFAULT 0,
            feed_trans_ton_rate REAL DEFAULT 0,
            rent_mode     TEXT    DEFAULT '',
            rent_amount   REAL    DEFAULT 0,
            partner_id_no TEXT    DEFAULT '',
            company_profit_percent REAL DEFAULT 50,
            partner_profit_percent REAL DEFAULT 50,
            archived_file_path TEXT DEFAULT '',
            notes         TEXT    DEFAULT '',
            is_active     INTEGER DEFAULT 1,
            created_at    TEXT    DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS partner_contract_items (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            contract_id  INTEGER NOT NULL REFERENCES partner_contracts(id) ON DELETE CASCADE,
            cost_code    TEXT    NOT NULL,
            limit_amount REAL    DEFAULT 0,
            UNIQUE(contract_id, cost_code)
        );

        -- ═══════════════════════════════════════════════
        -- نظام مخازن العنابر (علف / نشارة / غاز)
        -- ═══════════════════════════════════════════════

        -- أنواع المواد المخزنية
        CREATE TABLE IF NOT EXISTS supply_items (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            code    TEXT NOT NULL UNIQUE,  -- 'feed' / 'sawdust' / 'gas'
            name_ar TEXT NOT NULL,          -- علف / نشارة / غاز
            unit    TEXT NOT NULL,          -- كيس / م³ / دبة
            feed_kg_per_unit REAL DEFAULT 0 -- وزن الوحدة بالكجم (للعلف: 50 كجم/كيس)
        );

        -- سجل التوريد الوارد للعنابر
        CREATE TABLE IF NOT EXISTS barn_supply_in (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            warehouse_id INTEGER NOT NULL REFERENCES warehouses(id) ON DELETE CASCADE,
            batch_id     INTEGER REFERENCES batches(id) ON DELETE SET NULL,
            item_code    TEXT    NOT NULL,   -- 'feed' / 'sawdust' / 'gas'
            supply_date  TEXT    NOT NULL,   -- YYYY-MM-DD
            qty          REAL    NOT NULL DEFAULT 0,
            notes        TEXT    DEFAULT '',
            created_at   TEXT    DEFAULT CURRENT_TIMESTAMP
        );

        -- سجل الصرف اليدوي للنشارة والغاز فقط
        CREATE TABLE IF NOT EXISTS barn_supply_out (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            warehouse_id INTEGER NOT NULL REFERENCES warehouses(id) ON DELETE CASCADE,
            batch_id     INTEGER REFERENCES batches(id) ON DELETE SET NULL,
            item_code    TEXT    NOT NULL,   -- 'sawdust' / 'gas'
            out_date     TEXT    NOT NULL,   -- YYYY-MM-DD
            qty          REAL    NOT NULL DEFAULT 0,
            order_num    TEXT    DEFAULT '', -- رقم أمر الصرف
            notes        TEXT    DEFAULT '',
            created_at   TEXT    DEFAULT CURRENT_TIMESTAMP
        );
        """
        )

        for col_name, col_type in [
            ("fcr", "REAL DEFAULT 0"),
            ("avg_weight", "REAL DEFAULT 0"),
            ("batch_num", "TEXT DEFAULT ''"),
            ("consumed_birds", "INTEGER DEFAULT 0"),
            ("partner_name", "TEXT DEFAULT ''"),
            ("feed_sale_qty", "REAL DEFAULT 0"),
            ("feed_trans_r_qty", "REAL DEFAULT 0"),
            ("feed_rem_qty", "REAL DEFAULT 0"),
            ("feed_rem_val", "REAL DEFAULT 0"),
            ("is_closed", "INTEGER DEFAULT 0"),
        ]:
            try:
                self.execute(f"ALTER TABLE batches ADD COLUMN {col_name} {col_type}")
            except Exception as e:
                if "duplicate column name" not in str(e).lower():
                    logger.warning("Failed to add column %s to batches: %s", col_name, e)

        # Update daily_records table
        for col_name, col_type in [
            ("temperature", "REAL DEFAULT 0"),
            ("water_ltr", "REAL DEFAULT 0"),
        ]:
            try:
                self.execute(f"ALTER TABLE daily_records ADD COLUMN {col_name} {col_type}")
            except Exception as e:
                if "duplicate column name" not in str(e).lower():
                    logger.warning("Failed to add column %s to daily_records: %s", col_name, e)

        # Update batch_daily_standards table
        for col_name, col_type in [
            ("temp_std", "REAL DEFAULT 0"),
            ("water_std", "REAL DEFAULT 0"),
        ]:
            try:
                self.execute(f"ALTER TABLE batch_daily_standards ADD COLUMN {col_name} {col_type}")
            except Exception as e:
                if "duplicate column name" not in str(e).lower():
                    logger.warning("Failed to add column %s to batch_daily_standards: %s", col_name, e)

        for stmt, column_name in [
            ("ALTER TABLE farm_sales ADD COLUMN sale_type TEXT DEFAULT 'آجل'", "farm_sales.sale_type"),
            ("ALTER TABLE farm_sales ADD COLUMN sale_date TEXT DEFAULT ''", "farm_sales.sale_date"),
            ("ALTER TABLE farm_sales ADD COLUMN inv_num TEXT DEFAULT ''", "farm_sales.inv_num"),
            ("ALTER TABLE farm_sales ADD COLUMN deliv_num TEXT DEFAULT ''", "farm_sales.deliv_num"),
            ("ALTER TABLE market_sales ADD COLUMN sale_date TEXT DEFAULT ''", "market_sales.sale_date"),
            ("ALTER TABLE batches ADD COLUMN fiscal_year INTEGER DEFAULT 0", "batches.fiscal_year"),
            ("ALTER TABLE warehouses ADD COLUMN capacity INTEGER DEFAULT 0", "warehouses.capacity"),
            ("ALTER TABLE warehouses ADD COLUMN location TEXT DEFAULT ''", "warehouses.location"),
            ("ALTER TABLE partner_contracts ADD COLUMN date_from TEXT DEFAULT ''", "partner_contracts.date_from"),
            ("ALTER TABLE partner_contracts ADD COLUMN date_to TEXT DEFAULT ''", "partner_contracts.date_to"),
            ("ALTER TABLE partner_contracts ADD COLUMN feed_trans_ton_rate REAL DEFAULT 0", "partner_contracts.feed_trans_ton_rate"),
            ("ALTER TABLE partner_contracts ADD COLUMN rent_mode TEXT DEFAULT ''", "partner_contracts.rent_mode"),
            ("ALTER TABLE partner_contracts ADD COLUMN rent_amount REAL DEFAULT 0", "partner_contracts.rent_amount"),
            ("ALTER TABLE partner_contracts ADD COLUMN partner_id_no TEXT DEFAULT ''", "partner_contracts.partner_id_no"),
            ("ALTER TABLE partner_contracts ADD COLUMN company_profit_percent REAL DEFAULT 50", "partner_contracts.company_profit_percent"),
            ("ALTER TABLE partner_contracts ADD COLUMN partner_profit_percent REAL DEFAULT 50", "partner_contracts.partner_profit_percent"),
            ("ALTER TABLE partner_contracts ADD COLUMN archived_file_path TEXT DEFAULT ''", "partner_contracts.archived_file_path"),
        ]:
            try:
                self.execute(stmt)
            except Exception as e:
                if "duplicate column name" not in str(e).lower():
                    logger.warning("Failed to add column %s: %s", column_name, e)

        # إضافة حقل batch_id لجداول المخازن في حال كانت موجودة مسبقاً
        for tbl in ["barn_supply_in", "barn_supply_out"]:
            try:
                self.execute(f"ALTER TABLE {tbl} ADD COLUMN batch_id INTEGER REFERENCES batches(id) ON DELETE SET NULL")
            except: pass

        self._seed_cost_types()
        self._seed_revenue_types()
        self._create_views()
        self._seed_supply_items()
        self._seed_global_standards()

    def _seed_cost_types(self):
        defaults = [
            ("chick_val", "الكتاكيت", "مواد", 1, "حبة", 1),
            ("feed_val", "العلف", "مواد", 1, "طن", 2),
            ("feed_trans", "أجور نقل علف", "نقل", 0, None, 3),
            ("sawdust_val", "النشارة", "مواد", 1, "م³", 4),
            ("water_val", "الماء", "مرافق", 0, None, 5),
            ("gas_val", "الغاز", "مرافق", 1, "أسطوانة", 6),
            ("drugs_val", "علاجات وأدوية", "صحة", 0, None, 7),
            ("wh_expenses", "مصاريف عنبر", "تشغيل", 0, None, 8),
            ("house_exp", "مصاريف بيت", "تشغيل", 0, None, 9),
            ("breeders_pay", "أجور مربيين", "رواتب", 0, None, 10),
            ("qat_pay", "قات مربيين", "رواتب", 0, None, 11),
            ("rent_val", "إيجار عنبر", "عقارات", 0, None, 12),
            ("light_val", "إضاءة وكهرباء", "مرافق", 0, None, 13),
            ("sup_wh_pay", "مشرف عنبر", "إشراف", 0, None, 14),
            ("sup_co_pay", "مشرف شركة", "إشراف", 0, None, 15),
            ("sup_sale_pay", "مشرف بيع", "إشراف", 0, None, 16),
            ("admin_val", "إدارة وحسابات", "إدارة", 0, None, 17),
            ("vaccine_pay", "أجور لقاحات", "صحة", 0, None, 18),
            ("delivery_val", "توصيل خدمات", "أخرى", 0, None, 19),
            ("mixing_val", "حمالة وخلط", "أخرى", 0, None, 20),
            ("wash_val", "تغسيل عنبر", "أخرى", 0, None, 21),
            ("other_costs", "مصاريف أخرى", "أخرى", 0, None, 22),
        ]
        with self.get_conn() as conn:
            conn.executemany(
                """INSERT OR IGNORE INTO cost_types
                   (code, name_ar, category, has_qty, unit, sort_order)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                defaults,
            )
            conn.commit()

    def _seed_revenue_types(self):
        defaults = [
            ("offal_val", "مبيعات ذبيل", "مبيعات", 0, None, 1),
            ("feed_sale", "مبيعات علف", "مبيعات", 1, "كيس", 2),
            ("feed_trans_r", "علف منقول لعنابر", "تحويل", 1, "كيس", 3),
            ("feed_rem_val", "علف متبقي", "مخزون", 1, "كيس", 4),
            ("drug_return", "مرتجع علاجات", "مرتجعات", 0, None, 5),
            ("gas_return", "نقل غاز/نشارة", "مرتجعات", 0, None, 6),
        ]
        with self.get_conn() as conn:
            conn.executemany(
                """INSERT OR IGNORE INTO revenue_types
                   (code, name_ar, category, has_qty, unit, sort_order)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                defaults,
            )
            conn.commit()

    def _create_views(self):
        self.execute_script(
            """DROP VIEW IF EXISTS v_batches;
        CREATE VIEW v_batches AS
            SELECT b.*, w.name AS warehouse_name,
                   COALESCE(b.fiscal_year, CAST(strftime('%Y', b.date_in) AS INTEGER)) AS fy
            FROM   batches b
            JOIN   warehouses w ON b.warehouse_id = w.id;

        DROP VIEW IF EXISTS v_batch_costs_summary;
        CREATE VIEW v_batch_costs_summary AS
            SELECT bc.batch_id, ct.code, ct.name_ar, ct.category,
                   ct.has_qty, ct.unit, bc.qty, bc.amount, ct.sort_order
            FROM   batch_costs bc
            JOIN   cost_types ct ON bc.cost_type_id = ct.id;

        DROP VIEW IF EXISTS v_batch_revenues_summary;
        CREATE VIEW v_batch_revenues_summary AS
            SELECT br.batch_id, rt.code, rt.name_ar, rt.category,
                   rt.has_qty, rt.unit, br.qty, br.amount, rt.sort_order
            FROM   batch_revenues br
            JOIN   revenue_types rt ON br.revenue_type_id = rt.id;
        """
        )

    def get_cost_types(self, active_only=True):
        q = "SELECT * FROM cost_types"
        if active_only:
            q += " WHERE is_active=1"
        return self.fetch_all(q + " ORDER BY sort_order")

    def get_revenue_types(self, active_only=True):
        q = "SELECT * FROM revenue_types"
        if active_only:
            q += " WHERE is_active=1"
        return self.fetch_all(q + " ORDER BY sort_order")

    def get_batch_costs(self, batch_id):
        rows = self.fetch_all(
            """SELECT ct.code, ct.name_ar, ct.category, ct.has_qty, ct.unit,
                   COALESCE(bc.qty, 0) AS qty,
                   COALESCE(bc.amount, 0) AS amount
            FROM   cost_types ct
            LEFT JOIN batch_costs bc
                   ON bc.cost_type_id = ct.id AND bc.batch_id = ?
            WHERE  ct.is_active = 1
            ORDER BY ct.sort_order""",
            (batch_id,),
        )
        return {r["code"]: dict(r) for r in rows}

    def get_batch_revenues(self, batch_id):
        rows = self.fetch_all(
            """SELECT rt.code, rt.name_ar, rt.category, rt.has_qty, rt.unit,
                   COALESCE(br.qty, 0) AS qty,
                   COALESCE(br.amount, 0) AS amount
            FROM   revenue_types rt
            LEFT JOIN batch_revenues br
                   ON br.revenue_type_id = rt.id AND br.batch_id = ?
            WHERE  rt.is_active = 1
            ORDER BY rt.sort_order""",
            (batch_id,),
        )
        return {r["code"]: dict(r) for r in rows}

    def save_batch_costs(self, batch_id, costs_dict, conn=None):
        owns_conn = conn is None
        if owns_conn:
            with self.get_conn() as local_conn:
                self.save_batch_costs(batch_id, costs_dict, conn=local_conn)
                local_conn.commit()
            return
        for code, data in costs_dict.items():
            amount = float(data.get("amount") or 0)
            qty = float(data.get("qty") or 0)
            ct = conn.execute("SELECT id FROM cost_types WHERE code=?", (code,)).fetchone()
            if not ct:
                continue
            if amount == 0 and qty == 0:
                conn.execute("DELETE FROM batch_costs WHERE batch_id=? AND cost_type_id=?", (batch_id, ct["id"]))
            else:
                conn.execute(
                    """INSERT INTO batch_costs (batch_id, cost_type_id, qty, amount)
                       VALUES (?, ?, ?, ?)
                       ON CONFLICT(batch_id, cost_type_id)
                       DO UPDATE SET qty=excluded.qty, amount=excluded.amount""",
                    (batch_id, ct["id"], qty, amount),
                )

    def save_batch_revenues(self, batch_id, revenues_dict, conn=None):
        owns_conn = conn is None
        if owns_conn:
            with self.get_conn() as local_conn:
                self.save_batch_revenues(batch_id, revenues_dict, conn=local_conn)
                local_conn.commit()
            return
        for code, data in revenues_dict.items():
            amount = float(data.get("amount") or 0)
            qty = float(data.get("qty") or 0)
            rt = conn.execute("SELECT id FROM revenue_types WHERE code=?", (code,)).fetchone()
            if not rt:
                continue
            if amount == 0 and qty == 0:
                conn.execute("DELETE FROM batch_revenues WHERE batch_id=? AND revenue_type_id=?", (batch_id, rt["id"]))
            else:
                conn.execute(
                    """INSERT INTO batch_revenues (batch_id, revenue_type_id, qty, amount)
                       VALUES (?, ?, ?, ?)
                       ON CONFLICT(batch_id, revenue_type_id)
                       DO UPDATE SET qty=excluded.qty, amount=excluded.amount""",
                    (batch_id, rt["id"], qty, amount),
                )

    def get_partner_contracts(self, active_only=False):
        q = """SELECT pc.*, w.name AS warehouse_name
               FROM partner_contracts pc
               JOIN warehouses w ON pc.warehouse_id = w.id"""
        if active_only:
            q += " WHERE pc.is_active=1"
        q += " ORDER BY pc.partner_name, w.name, pc.id DESC"
        return self.fetch_all(q)

    def get_contract_items(self, contract_id):
        rows = self.fetch_all(
            """SELECT pci.cost_code, pci.limit_amount, ct.name_ar
               FROM partner_contract_items pci
               LEFT JOIN cost_types ct ON ct.code = pci.cost_code
               WHERE pci.contract_id=?
               ORDER BY pci.cost_code""",
            (contract_id,),
        )
        return {r["cost_code"]: dict(r) for r in rows}

    def save_partner_contract(self, contract_id, partner_name, warehouse_id, contract_name, date_from, date_to, total_limit, feed_trans_ton_rate, rent_mode, rent_amount, partner_id_no, company_profit_percent, partner_profit_percent, archived_file_path, notes, is_active, item_limits):
        with self.get_conn() as conn:
            if contract_id:
                conn.execute(
                    """UPDATE partner_contracts
                       SET partner_name=?, warehouse_id=?, contract_name=?, date_from=?, date_to=?, total_limit=?, feed_trans_ton_rate=?, rent_mode=?, rent_amount=?, partner_id_no=?, company_profit_percent=?, partner_profit_percent=?, archived_file_path=?, notes=?, is_active=?
                       WHERE id=?""",
                    (partner_name, warehouse_id, contract_name, date_from, date_to, float(total_limit or 0), float(feed_trans_ton_rate or 0), rent_mode, float(rent_amount or 0), partner_id_no, float(company_profit_percent or 50), float(partner_profit_percent or 50), archived_file_path, notes, int(bool(is_active)), contract_id),
                )
                cid = contract_id
            else:
                cur = conn.execute(
                    """INSERT INTO partner_contracts
                       (partner_name, warehouse_id, contract_name, date_from, date_to, total_limit, feed_trans_ton_rate, rent_mode, rent_amount, partner_id_no, company_profit_percent, partner_profit_percent, archived_file_path, notes, is_active)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (partner_name, warehouse_id, contract_name, date_from, date_to, float(total_limit or 0), float(feed_trans_ton_rate or 0), rent_mode, float(rent_amount or 0), partner_id_no, float(company_profit_percent or 50), float(partner_profit_percent or 50), archived_file_path, notes, int(bool(is_active))),
                )
                cid = cur.lastrowid

            conn.execute("DELETE FROM partner_contract_items WHERE contract_id=?", (cid,))
            for cost_code, limit_amount in item_limits.items():
                amount = float(limit_amount or 0)
                if amount <= 0:
                    continue
                conn.execute(
                    """INSERT INTO partner_contract_items (contract_id, cost_code, limit_amount)
                       VALUES (?, ?, ?)""",
                    (cid, cost_code, amount),
                )
            conn.commit()
        return cid

    def delete_partner_contract(self, contract_id):
        self.execute("DELETE FROM partner_contracts WHERE id=?", (contract_id,))

    def toggle_partner_contract_active(self, contract_id):
        row = self.fetch_one("SELECT is_active FROM partner_contracts WHERE id=?", (contract_id,))
        if row:
            self.execute("UPDATE partner_contracts SET is_active=? WHERE id=?", (0 if row["is_active"] else 1, contract_id))

    def get_active_contract_for_partner(self, warehouse_name, partner_name, ref_date=""):
        warehouse_name = (warehouse_name or "").strip()
        partner_name = (partner_name or "").strip()
        if not warehouse_name or not partner_name:
            return None
        rows = self.fetch_all(
            """SELECT pc.*, w.name AS warehouse_name
               FROM partner_contracts pc
               JOIN warehouses w ON pc.warehouse_id = w.id
               WHERE pc.is_active=1 AND w.name=? AND pc.partner_name=?
               ORDER BY pc.id DESC""",
            (warehouse_name, partner_name),
        )
        if not ref_date:
            return rows[0] if rows else None
        try:
            ref_dt = _parse_iso_date(ref_date, "تاريخ الدفعة")
        except ValueError:
            return rows[0] if rows else None
        for row in rows:
            try:
                if row.get("date_from") and ref_dt < _parse_iso_date(row["date_from"], "من تاريخ العقد"):
                    continue
                if row.get("date_to") and ref_dt > _parse_iso_date(row["date_to"], "إلى تاريخ العقد"):
                    continue
                return row
            except ValueError:
                continue
        return None

    def get_contract_report_rows(self, active_only=False):
        rows = self.get_partner_contracts(active_only=active_only)
        report_rows = []
        for contract in rows:
            params = [contract["warehouse_id"], contract["partner_name"]]
            query = "SELECT * FROM v_batches WHERE warehouse_id=? AND partner_name=?"
            if contract.get("date_from"):
                query += " AND date_in>=?"
                params.append(contract["date_from"])
            if contract.get("date_to"):
                query += " AND date_in<=?"
                params.append(contract["date_to"])
            query += " ORDER BY date_in"
            batches = self.fetch_all(query, tuple(params))

            operational_used = 0.0
            feed_qty_total = 0.0
            feed_trans_actual = 0.0
            rent_actual = 0.0
            for batch in batches:
                costs = self.get_batch_costs(batch["id"])
                operational_used += sum(float(item.get("amount", 0) or 0) for code, item in costs.items() if code != "chick_val")
                feed_qty_total += float(batch.get("feed_qty", 0) or 0)
                feed_trans_actual += float(batch.get("feed_trans", 0) or 0)
                rent_actual += float(batch.get("rent_val", 0) or 0)

            total_limit = float(contract.get("total_limit", 0) or 0)
            total_balance = total_limit - operational_used if total_limit > 0 else None

            feed_trans_rate = float(contract.get("feed_trans_ton_rate", 0) or 0)
            feed_trans_allowed = feed_trans_rate * feed_qty_total if feed_trans_rate > 0 else None
            feed_trans_balance = (feed_trans_allowed - feed_trans_actual) if feed_trans_allowed is not None else None

            rent_mode = contract.get("rent_mode") or ""
            rent_amount = float(contract.get("rent_amount", 0) or 0)
            if rent_mode == "per_batch" and rent_amount > 0:
                rent_allowed = rent_amount * len(batches)
            elif rent_mode == "contract_period" and rent_amount > 0:
                rent_allowed = rent_amount
            else:
                rent_allowed = None
            rent_balance = (rent_allowed - rent_actual) if rent_allowed is not None else None

            is_over = any(
                balance is not None and balance < 0
                for balance in (total_balance, feed_trans_balance, rent_balance)
            )

            report_rows.append(
                {
                    "contract_id": contract["id"],
                    "partner_name": contract["partner_name"],
                    "contract_name": contract.get("contract_name") or "",
                    "warehouse_name": contract["warehouse_name"],
                    "date_from": contract.get("date_from") or "",
                    "date_to": contract.get("date_to") or "",
                    "batch_count": len(batches),
                    "total_limit": total_limit,
                    "operational_used": operational_used,
                    "total_balance": total_balance,
                    "feed_trans_ton_rate": feed_trans_rate,
                    "feed_qty_total": feed_qty_total,
                    "feed_trans_actual": feed_trans_actual,
                    "feed_trans_allowed": feed_trans_allowed,
                    "feed_trans_balance": feed_trans_balance,
                    "rent_mode": rent_mode,
                    "rent_amount": rent_amount,
                    "rent_actual": rent_actual,
                    "rent_allowed": rent_allowed,
                    "rent_balance": rent_balance,
                    "is_active": bool(contract.get("is_active")),
                    "is_over": is_over,
                    "notes": contract.get("notes") or "",
                }
            )
        return report_rows

    def add_cost_type(self, code, name_ar, category="أخرى", has_qty=False, unit=None):
        max_sort = self.fetch_one("SELECT COALESCE(MAX(sort_order),0)+1 AS s FROM cost_types")["s"]
        return self.execute(
            """INSERT OR IGNORE INTO cost_types
               (code, name_ar, category, has_qty, unit, sort_order)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (code, name_ar, category, int(has_qty), unit, max_sort),
        )

    def add_revenue_type(self, code, name_ar, category="مبيعات", has_qty=False, unit=None):
        max_sort = self.fetch_one("SELECT COALESCE(MAX(sort_order),0)+1 AS s FROM revenue_types")["s"]
        return self.execute(
            """INSERT OR IGNORE INTO revenue_types
               (code, name_ar, category, has_qty, unit, sort_order)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (code, name_ar, category, int(has_qty), unit, max_sort),
        )

    # ═══════════════════════════════════════════════════════════════
    # نظام مخازن العنابر — دوال الاستعلام والإدارة
    # ═══════════════════════════════════════════════════════════════

    def _seed_supply_items(self):
        """إنشاء أنواع المواد الافتراضية (علف / نشارة / غاز)"""
        defaults = [
            ("feed",    "العلف",   "كيس", 50.0),   # 50 كجم/كيس
            ("sawdust", "النشارة", "كيس",  0.0),
            ("gas",     "الغاز",   "دبة",  0.0),
        ]
        with self.get_conn() as conn:
            conn.executemany(
                """INSERT OR IGNORE INTO supply_items (code, name_ar, unit, feed_kg_per_unit)
                   VALUES (?, ?, ?, ?)""",
                defaults,
            )
            # تحديث الوحدات في حال كانت موجودة مسبقاً
            conn.execute("UPDATE supply_items SET unit='كيس' WHERE code IN ('feed', 'sawdust')")
            conn.execute("UPDATE supply_items SET unit='دبة' WHERE code='gas'")
            conn.commit()

    def get_supply_items(self):
        """جلب كل أنواع المواد المخزنية"""
        return self.fetch_all("SELECT * FROM supply_items ORDER BY id")

    def get_supply_item(self, code):
        """جلب نوع مادة معين بالكود"""
        return self.fetch_one("SELECT * FROM supply_items WHERE code=?", (code,))

    def get_warehouse_batches(self, warehouse_id):
        """جلب كل الدفعات المرتبطة بعنبر معين"""
        return self.fetch_all("SELECT id, batch_num, date_in, is_closed FROM batches WHERE warehouse_id=? ORDER BY date_in DESC", (warehouse_id,))

    def close_batch(self, batch_id):
        """إقفال الدفعة ومنع التعديل عليها"""
        from datetime import date as _date
        today = _date.today().isoformat()
        # تحديث تاريخ الخروج إذا كان فارغاً
        self.execute("UPDATE batches SET is_closed=1, date_out=CASE WHEN date_out='' THEN ? ELSE date_out END WHERE id=?", (today, batch_id))

    def reopen_batch(self, batch_id):
        """إعادة فتح الدفعة"""
        self.execute("UPDATE batches SET is_closed=0 WHERE id=?", (batch_id,))

    # ─── التوريد الوارد ───────────────────────────────────────────

    def add_supply_in(self, warehouse_id, item_code, supply_date, qty, notes="", batch_id=None, record_id=None):
        """إضافة أو تحديث توريد وارد للعنبر"""
        if record_id:
            return self.execute(
                """UPDATE barn_supply_in SET warehouse_id=?, batch_id=?, item_code=?, supply_date=?, qty=?, notes=?
                   WHERE id=?""",
                (warehouse_id, batch_id, item_code, supply_date, float(qty), notes, record_id),
            )
        return self.execute(
            """INSERT INTO barn_supply_in (warehouse_id, batch_id, item_code, supply_date, qty, notes)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (warehouse_id, batch_id, item_code, supply_date, float(qty), notes),
        )

    def delete_supply_in(self, record_id):
        """حذف سجل توريد"""
        self.execute("DELETE FROM barn_supply_in WHERE id=?", (record_id,))

    def _seed_global_standards(self):
        """بذر المعايير العالمية الافتراضية إذا كان الجدول فارغاً"""
        count = self.fetch_one("SELECT COUNT(*) AS c FROM global_growth_standards")["c"]
        if count > 0:
            return

        from poultry_app.core import ROSS_DAILY_T, ROSS_DAILY_F, ROSS_DAILY_W
        data = []
        for d in range(1, 66):
            data.append((d, ROSS_DAILY_T.get(d, 0), ROSS_DAILY_F.get(d, 0), ROSS_DAILY_W.get(d, 0)))

        with self.get_conn() as conn:
            conn.executemany(
                "INSERT INTO global_growth_standards (day_num, temp_std, feed_std, water_std) VALUES (?, ?, ?, ?)",
                data
            )
            conn.commit()

    def get_global_standards(self):
        """جلب المعايير العالمية"""
        return self.fetch_all("SELECT * FROM global_growth_standards ORDER BY day_num")

    def save_global_standards(self, data_list):
        """حفظ قائمة المعايير العالمية (مسح القديم وإضافة الجديد)"""
        with self.get_conn() as conn:
            conn.execute("DELETE FROM global_growth_standards")
            conn.executemany(
                "INSERT INTO global_growth_standards (day_num, temp_std, feed_std, water_std) VALUES (?, ?, ?, ?)",
                data_list
            )
            conn.commit()

    def get_supply_in_records(self, warehouse_id=None, item_code=None, limit=200):
        """جلب سجلات التوريد الوارد مع اسم العنبر ورقم الدفعة"""
        q = """SELECT si.*, w.name AS warehouse_name, b.batch_num
               FROM barn_supply_in si
               JOIN warehouses w ON w.id = si.warehouse_id
               LEFT JOIN batches b ON b.id = si.batch_id
               WHERE 1=1"""
        params = []
        if warehouse_id:
            q += " AND si.warehouse_id=?"
            params.append(warehouse_id)
        if item_code:
            q += " AND si.item_code=?"
            params.append(item_code)
        q += " ORDER BY si.supply_date DESC, si.id DESC LIMIT ?"
        params.append(limit)
        return self.fetch_all(q, tuple(params))

    # ─── الصرف اليدوي (نشارة / غاز) ──────────────────────────────

    def add_supply_out(self, warehouse_id, item_code, out_date, qty, order_num="", notes="", batch_id=None, record_id=None):
        """إضافة أو تحديث صرف يدوي للنشارة أو الغاز"""
        if record_id:
            return self.execute(
                """UPDATE barn_supply_out SET warehouse_id=?, batch_id=?, item_code=?, out_date=?, qty=?, order_num=?, notes=?
                   WHERE id=?""",
                (warehouse_id, batch_id, item_code, out_date, float(qty), order_num, notes, record_id),
            )
        return self.execute(
            """INSERT INTO barn_supply_out (warehouse_id, batch_id, item_code, out_date, qty, order_num, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (warehouse_id, batch_id, item_code, out_date, float(qty), order_num, notes),
        )

    def delete_supply_out(self, record_id):
        """حذف سجل صرف"""
        self.execute("DELETE FROM barn_supply_out WHERE id=?", (record_id,))

    def get_supply_out_records(self, warehouse_id=None, item_code=None, limit=200):
        """جلب سجلات الصرف اليدوي مع رقم الدفعة"""
        q = """SELECT so.*, w.name AS warehouse_name, b.batch_num
               FROM barn_supply_out so
               JOIN warehouses w ON w.id = so.warehouse_id
               LEFT JOIN batches b ON b.id = so.batch_id
               WHERE 1=1"""
        params = []
        if warehouse_id:
            q += " AND so.warehouse_id=?"
            params.append(warehouse_id)
        if item_code:
            q += " AND so.item_code=?"
            params.append(item_code)
        q += " ORDER BY so.out_date DESC, so.id DESC LIMIT ?"
        params.append(limit)
        return self.fetch_all(q, tuple(params))

    # ─── تقرير الأرصدة ────────────────────────────────────────────

    def get_supply_balance(self, as_of_date=None):
        """حساب الأرصدة المتبقية لكل مادة في كل عنبر/دفعة حتى تاريخ معين"""
        if not as_of_date:
            from datetime import date
            as_of_date = date.today().isoformat()
        
        # 1. إجمالي الوارد (مجمع حسب العنبر والدفعة والصنف)
        in_data = self.fetch_all(
            """SELECT warehouse_id, batch_id, item_code, SUM(qty) as total_in 
               FROM barn_supply_in WHERE supply_date <= ? 
               GROUP BY warehouse_id, batch_id, item_code""", (as_of_date,))
        
        # 2. إجمالي المنصرف اليدوي (نشارة/غاز)
        out_manual = self.fetch_all(
            """SELECT warehouse_id, batch_id, item_code, SUM(qty) as total_out 
               FROM barn_supply_out WHERE out_date <= ? 
               GROUP BY warehouse_id, batch_id, item_code""", (as_of_date,))
        
        # 3. استهلاك العلف التلقائي
        feed_item = self.get_supply_item('feed')
        kg_per_bag = float(feed_item['feed_kg_per_unit'] or 50)
        
        feed_auto = self.fetch_all(
            """SELECT b.warehouse_id, dr.batch_id, 'feed' as item_code, SUM(dr.feed_kg)/? as total_out
               FROM daily_records dr
               JOIN batches b ON b.id = dr.batch_id
               WHERE dr.rec_date <= ?
               GROUP BY b.warehouse_id, dr.batch_id""", (kg_per_bag, as_of_date))
        
        balances = {}
        def get_entry(wid, bid, icode):
            key = (wid, bid, icode)
            if key not in balances: balances[key] = {"total_in": 0, "total_out": 0}
            return balances[key]

        for r in in_data: get_entry(r["warehouse_id"], r["batch_id"], r["item_code"])["total_in"] = r["total_in"]
        for r in out_manual: get_entry(r["warehouse_id"], r["batch_id"], r["item_code"])["total_out"] += r["total_out"]
        for r in feed_auto: get_entry(r["warehouse_id"], r["batch_id"], r["item_code"])["total_out"] += r["total_out"]
            
        # جلب تفاصيل الأسماء والوحدات
        warehouses = {w["id"]: w["name"] for w in self.fetch_all("SELECT id, name FROM warehouses")}
        batches = {b["id"]: b["batch_num"] for b in self.fetch_all("SELECT id, batch_num FROM batches")}
        items = {i["code"]: i for i in self.get_supply_items()}
        
        result = []
        for (wid, bid, icode), vals in balances.items():
            item = items.get(icode, {})
            bal = vals["total_in"] - vals["total_out"]
            if vals["total_in"] == 0 and vals["total_out"] == 0: continue
            result.append({
                "warehouse_name": warehouses.get(wid, "؟"),
                "batch_num": batches.get(bid, "عام"),
                "item_name": item.get("name_ar", icode),
                "total_in": vals["total_in"],
                "total_out": vals["total_out"],
                "balance": bal,
                "unit": item.get("unit", "")
            })
            
        return sorted(result, key=lambda x: (x["warehouse_name"], str(x["batch_num"])))

    def get_feed_kg_per_bag(self):
        """جلب وزن الكيس الواحد من إعدادات المواد (افتراضي 50 كجم)"""
        row = self.fetch_one("SELECT feed_kg_per_unit FROM supply_items WHERE code='feed'")
        return float(row["feed_kg_per_unit"]) if row and row["feed_kg_per_unit"] else 50.0

    def set_feed_kg_per_bag(self, kg):
        """تحديث وزن كيس العلف"""
        self.execute(
            "UPDATE supply_items SET feed_kg_per_unit=? WHERE code='feed'",
            (float(kg),),
        )


db = DBManager(DB_PATH)
