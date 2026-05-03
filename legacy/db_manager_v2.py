"""
db_manager_v2.py
مدير قاعدة البيانات المحدّث — يدعم جداول التكاليف والإيرادات المرنة
استبدل class DBManager في main.py بهذا الملف
"""

import sqlite3
import os
import shutil
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, "poultry_data.db")


class DBManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    # ─── اتصال ───────────────────────────────────────────────────
    def get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    # ─── عمليات عامة ─────────────────────────────────────────────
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
            cur = conn.execute(query, params)
            conn.commit()
            return cur.lastrowid

    # ─── تهيئة قاعدة البيانات ────────────────────────────────────
    def _init_db(self):
        self.execute_script("""
        PRAGMA journal_mode=WAL;

        -- العنابر
        CREATE TABLE IF NOT EXISTS warehouses (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name  TEXT NOT NULL UNIQUE,
            notes TEXT DEFAULT ''
        );

        -- الدفعات (بدون أعمدة التكاليف الثابتة — تُحسب من batch_costs)
        CREATE TABLE IF NOT EXISTS batches (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            warehouse_id  INTEGER NOT NULL REFERENCES warehouses(id),
            batch_num     TEXT    DEFAULT '',
            date_in       TEXT    NOT NULL,
            date_out      TEXT    NOT NULL,
            days          INTEGER DEFAULT 0,
            chicks        INTEGER NOT NULL,
            chick_price   REAL    DEFAULT 0,
            -- نتائج محسوبة (تُخزَّن للتقارير السريعة)
            total_cost    REAL    DEFAULT 0,
            total_rev     REAL    DEFAULT 0,
            total_sold    INTEGER DEFAULT 0,
            total_dead    INTEGER DEFAULT 0,
            consumed_birds INTEGER DEFAULT 0,
            mort_rate     REAL    DEFAULT 0,
            avg_weight    REAL    DEFAULT 0,
            fcr           REAL    DEFAULT 0,
            avg_price     REAL    DEFAULT 0,
            net_result    REAL    DEFAULT 0,
            share_pct     REAL    DEFAULT 65,
            share_val     REAL    DEFAULT 0,
            partner_name  TEXT    DEFAULT '',
            notes         TEXT    DEFAULT '',
            created_at    TEXT    DEFAULT (datetime('now'))
        );

        -- أنواع التكاليف (قاموس مرن — يمكن إضافة أنواع جديدة بدون ALTER TABLE)
        CREATE TABLE IF NOT EXISTS cost_types (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            code        TEXT    NOT NULL UNIQUE,
            name_ar     TEXT    NOT NULL,
            category    TEXT    DEFAULT 'أخرى',
            has_qty     INTEGER DEFAULT 0,
            unit        TEXT,
            sort_order  INTEGER DEFAULT 99,
            is_active   INTEGER DEFAULT 1
        );

        -- تكاليف كل دفعة
        CREATE TABLE IF NOT EXISTS batch_costs (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id     INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            cost_type_id INTEGER NOT NULL REFERENCES cost_types(id),
            qty          REAL    DEFAULT 0,
            amount       REAL    DEFAULT 0,
            notes        TEXT    DEFAULT '',
            UNIQUE(batch_id, cost_type_id)
        );

        -- أنواع الإيرادات الإضافية
        CREATE TABLE IF NOT EXISTS revenue_types (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            code        TEXT    NOT NULL UNIQUE,
            name_ar     TEXT    NOT NULL,
            category    TEXT    DEFAULT 'مبيعات',
            has_qty     INTEGER DEFAULT 0,
            unit        TEXT,
            sort_order  INTEGER DEFAULT 99,
            is_active   INTEGER DEFAULT 1
        );

        -- إيرادات إضافية لكل دفعة (ذبيل، علف متبقي ...)
        CREATE TABLE IF NOT EXISTS batch_revenues (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id        INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            revenue_type_id INTEGER NOT NULL REFERENCES revenue_types(id),
            qty             REAL    DEFAULT 0,
            amount          REAL    DEFAULT 0,
            notes           TEXT    DEFAULT '',
            UNIQUE(batch_id, revenue_type_id)
        );

        -- مبيعات العنبر (عملاء مباشرون)
        CREATE TABLE IF NOT EXISTS farm_sales (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id  INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            sale_type TEXT    DEFAULT 'آجل',
            customer  TEXT,
            qty       INTEGER DEFAULT 0,
            price     REAL    DEFAULT 0,
            total_val REAL    DEFAULT 0
        );

        -- مبيعات السوق (مكاتب تسويق)
        CREATE TABLE IF NOT EXISTS market_sales (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id  INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            office    TEXT,
            qty_sent  INTEGER DEFAULT 0,
            deaths    INTEGER DEFAULT 0,
            qty_sold  INTEGER DEFAULT 0,
            net_val   REAL    DEFAULT 0,
            inv_num   TEXT
        );

        -- السجلات اليومية
        CREATE TABLE IF NOT EXISTS daily_records (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id    INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            rec_date    TEXT    NOT NULL,
            day_num     INTEGER DEFAULT 0,
            dead_count  INTEGER DEFAULT 0,
            feed_kg     REAL    DEFAULT 0,
            water_ltr   REAL    DEFAULT 0,
            notes       TEXT    DEFAULT '',
            UNIQUE(batch_id, rec_date)
        );
        """)

        # تعبئة القواميس الافتراضية إن لم تكن موجودة
        self._seed_cost_types()
        self._seed_revenue_types()
        self._create_views()

    def _seed_cost_types(self):
        """أنواع التكاليف الافتراضية"""
        defaults = [
            # (code, name_ar, category, has_qty, unit, sort)
            ("chick_val",    "الكتاكيت",          "مواد",    1, "حبة",       1),
            ("feed_val",     "العلف",              "مواد",    1, "طن",        2),
            ("feed_trans",   "أجور نقل علف",       "نقل",     0, None,        3),
            ("sawdust_val",  "النشارة",            "مواد",    1, "م³",        4),
            ("water_val",    "الماء",              "مرافق",   0, None,        5),
            ("gas_val",      "الغاز",              "مرافق",   1, "أسطوانة",   6),
            ("drugs_val",    "علاجات وأدوية",      "صحة",     0, None,        7),
            ("wh_expenses",  "مصاريف عنبر",        "تشغيل",   0, None,        8),
            ("house_exp",    "مصاريف بيت",         "تشغيل",   0, None,        9),
            ("breeders_pay", "أجور مربيين",        "رواتب",   0, None,       10),
            ("qat_pay",      "قات مربيين",         "رواتب",   0, None,       11),
            ("rent_val",     "إيجار عنبر",         "عقارات",  0, None,       12),
            ("light_val",    "إضاءة وكهرباء",      "مرافق",   0, None,       13),
            ("sup_wh_pay",   "مشرف عنبر",          "إشراف",   0, None,       14),
            ("sup_co_pay",   "مشرف شركة",          "إشراف",   0, None,       15),
            ("sup_sale_pay", "مشرف بيع",           "إشراف",   0, None,       16),
            ("admin_val",    "إدارة وحسابات",      "إدارة",   0, None,       17),
            ("vaccine_pay",  "أجور لقاحات",        "صحة",     0, None,       18),
            ("delivery_val", "توصيل خدمات",        "أخرى",    0, None,       19),
            ("mixing_val",   "حمالة وخلط",         "أخرى",    0, None,       20),
            ("wash_val",     "تغسيل عنبر",         "أخرى",    0, None,       21),
            ("other_costs",  "مصاريف أخرى",        "أخرى",    0, None,       22),
        ]
        with self.get_conn() as conn:
            conn.executemany("""
                INSERT OR IGNORE INTO cost_types
                    (code, name_ar, category, has_qty, unit, sort_order)
                VALUES (?, ?, ?, ?, ?, ?)
            """, defaults)
            conn.commit()

    def _seed_revenue_types(self):
        """أنواع الإيرادات الافتراضية"""
        defaults = [
            ("offal_val",    "مبيعات ذبيل",      "مبيعات",  0, None,    1),
            ("feed_sale",    "مبيعات علف",        "مبيعات",  1, "طن",    2),
            ("feed_trans_r", "علف منقول لعنابر",  "تحويل",   1, "طن",    3),
            ("feed_rem_val", "علف متبقي",         "مخزون",   1, "طن",    4),
            ("drug_return",  "مرتجع علاجات",      "مرتجعات", 0, None,    5),
            ("gas_return",   "نقل غاز/نشارة",     "مرتجعات", 0, None,    6),
        ]
        with self.get_conn() as conn:
            conn.executemany("""
                INSERT OR IGNORE INTO revenue_types
                    (code, name_ar, category, has_qty, unit, sort_order)
                VALUES (?, ?, ?, ?, ?, ?)
            """, defaults)
            conn.commit()

    def _create_views(self):
        self.execute_script("""
        DROP VIEW IF EXISTS v_batches;
        CREATE VIEW v_batches AS
            SELECT b.*, w.name AS warehouse_name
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
        """)

    # ─── واجهات التكاليف والإيرادات ──────────────────────────────

    def get_cost_types(self, active_only=True):
        """إرجاع كل أنواع التكاليف مرتبة"""
        q = "SELECT * FROM cost_types"
        if active_only:
            q += " WHERE is_active=1"
        q += " ORDER BY sort_order"
        return self.fetch_all(q)

    def get_revenue_types(self, active_only=True):
        """إرجاع كل أنواع الإيرادات الإضافية"""
        q = "SELECT * FROM revenue_types"
        if active_only:
            q += " WHERE is_active=1"
        q += " ORDER BY sort_order"
        return self.fetch_all(q)

    def get_batch_costs(self, batch_id):
        """
        إرجاع dict: {code: {"amount": x, "qty": y, "name_ar": z, ...}}
        """
        rows = self.fetch_all("""
            SELECT ct.code, ct.name_ar, ct.category, ct.has_qty, ct.unit,
                   COALESCE(bc.qty, 0) AS qty,
                   COALESCE(bc.amount, 0) AS amount
            FROM   cost_types ct
            LEFT JOIN batch_costs bc
                   ON bc.cost_type_id = ct.id AND bc.batch_id = ?
            WHERE  ct.is_active = 1
            ORDER BY ct.sort_order
        """, (batch_id,))
        return {r["code"]: dict(r) for r in rows}

    def get_batch_revenues(self, batch_id):
        """
        إرجاع dict: {code: {"amount": x, "qty": y, ...}}
        """
        rows = self.fetch_all("""
            SELECT rt.code, rt.name_ar, rt.category, rt.has_qty, rt.unit,
                   COALESCE(br.qty, 0) AS qty,
                   COALESCE(br.amount, 0) AS amount
            FROM   revenue_types rt
            LEFT JOIN batch_revenues br
                   ON br.revenue_type_id = rt.id AND br.batch_id = ?
            WHERE  rt.is_active = 1
            ORDER BY rt.sort_order
        """, (batch_id,))
        return {r["code"]: dict(r) for r in rows}

    def save_batch_costs(self, batch_id, costs_dict):
        """
        costs_dict = {"feed_val": {"amount": 5000, "qty": 10}, ...}
        يحذف القيم الصفرية ويحفظ فقط ما فيه قيمة
        """
        with self.get_conn() as conn:
            for code, data in costs_dict.items():
                amount = float(data.get("amount") or 0)
                qty    = float(data.get("qty") or 0)
                ct = conn.execute(
                    "SELECT id FROM cost_types WHERE code=?", (code,)
                ).fetchone()
                if not ct:
                    continue
                if amount == 0 and qty == 0:
                    conn.execute(
                        "DELETE FROM batch_costs WHERE batch_id=? AND cost_type_id=?",
                        (batch_id, ct["id"])
                    )
                else:
                    conn.execute("""
                        INSERT INTO batch_costs (batch_id, cost_type_id, qty, amount)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT(batch_id, cost_type_id)
                        DO UPDATE SET qty=excluded.qty, amount=excluded.amount
                    """, (batch_id, ct["id"], qty, amount))
            conn.commit()

    def save_batch_revenues(self, batch_id, revenues_dict):
        """
        revenues_dict = {"offal_val": {"amount": 1200, "qty": 0}, ...}
        """
        with self.get_conn() as conn:
            for code, data in revenues_dict.items():
                amount = float(data.get("amount") or 0)
                qty    = float(data.get("qty") or 0)
                rt = conn.execute(
                    "SELECT id FROM revenue_types WHERE code=?", (code,)
                ).fetchone()
                if not rt:
                    continue
                if amount == 0 and qty == 0:
                    conn.execute(
                        "DELETE FROM batch_revenues WHERE batch_id=? AND revenue_type_id=?",
                        (batch_id, rt["id"])
                    )
                else:
                    conn.execute("""
                        INSERT INTO batch_revenues (batch_id, revenue_type_id, qty, amount)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT(batch_id, revenue_type_id)
                        DO UPDATE SET qty=excluded.qty, amount=excluded.amount
                    """, (batch_id, rt["id"], qty, amount))
            conn.commit()

    def calc_batch_totals(self, batch_id):
        """
        احسب إجمالي التكاليف والإيرادات من الجداول المرنة
        (لا تشمل مبيعات الطيور — تُحسب منفصلاً)
        """
        cost_row = self.fetch_one(
            "SELECT COALESCE(SUM(amount),0) AS total FROM batch_costs WHERE batch_id=?",
            (batch_id,)
        )
        rev_row = self.fetch_one(
            "SELECT COALESCE(SUM(amount),0) AS total FROM batch_revenues WHERE batch_id=?",
            (batch_id,)
        )
        return {
            "costs_total":   cost_row["total"] if cost_row else 0,
            "extra_rev_total": rev_row["total"] if rev_row else 0,
        }

    def add_cost_type(self, code, name_ar, category="أخرى",
                      has_qty=False, unit=None):
        """إضافة نوع تكلفة جديد ديناميكياً بدون ALTER TABLE"""
        max_sort = self.fetch_one(
            "SELECT COALESCE(MAX(sort_order),0)+1 AS s FROM cost_types"
        )["s"]
        return self.execute("""
            INSERT OR IGNORE INTO cost_types
                (code, name_ar, category, has_qty, unit, sort_order)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (code, name_ar, category, int(has_qty), unit, max_sort))

    def add_revenue_type(self, code, name_ar, category="مبيعات",
                         has_qty=False, unit=None):
        """إضافة نوع إيراد جديد ديناميكياً"""
        max_sort = self.fetch_one(
            "SELECT COALESCE(MAX(sort_order),0)+1 AS s FROM revenue_types"
        )["s"]
        return self.execute("""
            INSERT OR IGNORE INTO revenue_types
                (code, name_ar, category, has_qty, unit, sort_order)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (code, name_ar, category, int(has_qty), unit, max_sort))

    # ─── نسخة احتياطية ────────────────────────────────────────────
    def make_backup(self):
        bk_dir = os.path.join(BASE_DIR, "backups")
        os.makedirs(bk_dir, exist_ok=True)
        ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = os.path.join(bk_dir, f"poultry_data_{ts}.db")
        shutil.copy2(self.db_path, dest)
        files = sorted(
            f for f in os.listdir(bk_dir)
            if f.startswith("poultry_data_") and f.endswith(".db")
        )
        while len(files) > 10:
            os.remove(os.path.join(bk_dir, files.pop(0)))
        return dest


# ─── مثال الاستخدام في main.py ────────────────────────────────────
"""
from db_manager_v2 import DBManager
db = DBManager()

# --- تحميل نموذج التكاليف لدفعة موجودة ---
costs = db.get_batch_costs(batch_id=3)
# costs["feed_val"]["amount"] → 45000
# costs["feed_val"]["qty"]    → 12.5  (طن)

# --- حفظ التكاليف بعد تعديل المستخدم ---
db.save_batch_costs(batch_id=3, costs_dict={
    "feed_val":    {"amount": 48000, "qty": 13.0},
    "breeders_pay":{"amount": 5000,  "qty": 0},
    "solar_val":   {"amount": 2500,  "qty": 0},   # نوع جديد
})

# --- إضافة نوع تكلفة جديد في أي وقت ---
db.add_cost_type(
    code="solar_val",
    name_ar="طاقة شمسية",
    category="مرافق"
)

# --- إجماليات الدفعة ---
totals = db.calc_batch_totals(3)
print(totals["costs_total"])      # مجموع التكاليف
print(totals["extra_rev_total"])  # مجموع الإيرادات الإضافية
"""
