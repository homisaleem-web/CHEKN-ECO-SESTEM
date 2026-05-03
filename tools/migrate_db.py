"""
سكريبت ترحيل قاعدة بيانات عنابر الدجاج اللاحم
من: أعمدة تكاليف ثابتة في جدول batches
إلى: جداول مرنة منفصلة

التشغيل: python migrate_db.py
يحتفظ بالبيانات الأصلية كاملاً + ينشئ نسخة احتياطية قبل أي تغيير
"""

import sqlite3
import shutil
import os
from datetime import datetime

# ── إعدادات ──────────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR   = os.path.dirname(SCRIPT_DIR)
DB_PATH    = os.path.join(ROOT_DIR, "poultry_data.db")
BACKUP_PATH = os.path.join(ROOT_DIR, "backups",
              f"pre_migration_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db")

# ── خريطة التكاليف القديمة → الجدول الجديد ──────────────────────
# (عمود_قديم, اسم_عربي, تصنيف, له_كمية, عمود_كمية_قديم, وحدة)
COST_MAP = [
    # المواد الأساسية
    ("chick_val",     "الكتاكيت",          "مواد",      True,  "chicks",      "حبة"),
    ("feed_val",      "العلف",              "مواد",      True,  "feed_qty",    "طن"),
    ("feed_trans",    "أجور نقل علف",       "نقل",       False, None,          None),
    ("sawdust_val",   "النشارة",            "مواد",      True,  "sawdust_qty", "م³"),
    ("water_val",     "الماء",              "مرافق",     False, None,          None),
    ("gas_val",       "الغاز",              "مرافق",     True,  "gas_qty",     "أسطوانة"),
    ("drugs_val",     "علاجات وأدوية",      "صحة",       False, None,          None),
    # مصاريف تشغيلية
    ("wh_expenses",   "مصاريف عنبر",        "تشغيل",     False, None,          None),
    ("house_exp",     "مصاريف بيت",         "تشغيل",     False, None,          None),
    ("breeders_pay",  "أجور مربيين",        "رواتب",     False, None,          None),
    ("qat_pay",       "قات مربيين",         "رواتب",     False, None,          None),
    ("rent_val",      "إيجار عنبر",         "عقارات",    False, None,          None),
    ("light_val",     "إضاءة وكهرباء",      "مرافق",     False, None,          None),
    # إشراف وإدارة
    ("sup_wh_pay",    "مشرف عنبر",          "إشراف",     False, None,          None),
    ("sup_co_pay",    "مشرف شركة",          "إشراف",     False, None,          None),
    ("sup_sale_pay",  "مشرف بيع",           "إشراف",     False, None,          None),
    ("admin_val",     "إدارة وحسابات",      "إدارة",     False, None,          None),
    ("vaccine_pay",   "أجور لقاحات",        "صحة",       False, None,          None),
    # متنوع
    ("delivery_val",  "توصيل خدمات",        "أخرى",      False, None,          None),
    ("mixing_val",    "حمالة وخلط",         "أخرى",      False, None,          None),
    ("wash_val",      "تغسيل عنبر",         "أخرى",      False, None,          None),
    ("other_costs",   "مصاريف أخرى",        "أخرى",      False, None,          None),
]

# خريطة الإيرادات الأخرى (غير مبيعات الطيور)
REVENUE_MAP = [
    # (عمود_قديم, اسم_عربي, تصنيف, له_كمية, عمود_كمية, وحدة)
    ("offal_val",    "مبيعات ذبيل",            "مبيعات",    False, None,               None),
    ("feed_sale",    "مبيعات علف",             "مبيعات",    True,  "feed_sale_qty",    "طن"),
    ("feed_trans_r", "علف منقول لعنابر",       "تحويل",     True,  "feed_trans_r_qty", "طن"),
    ("feed_rem_val", "علف متبقي",              "مخزون",     True,  "feed_rem_qty",     "طن"),
    ("drug_return",  "مرتجع علاجات",           "مرتجعات",   False, None,               None),
    ("gas_return",   "نقل غاز/نشارة",          "مرتجعات",   False, None,               None),
]


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def migrate():
    # ── 1. تحقق من وجود قاعدة البيانات ───────────────────────────
    if not os.path.exists(DB_PATH):
        print(f"❌ لم يُعثر على قاعدة البيانات في: {DB_PATH}")
        print("    ضع هذا الملف في نفس مجلد poultry_data.db")
        return False

    # ── 2. نسخة احتياطية ─────────────────────────────────────────
    os.makedirs(os.path.dirname(BACKUP_PATH), exist_ok=True)
    shutil.copy2(DB_PATH, BACKUP_PATH)
    log(f"✅ نسخة احتياطية: {BACKUP_PATH}")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    cur = conn.cursor()

    try:
        # ── 3. إنشاء الجداول الجديدة ─────────────────────────────

        # أ) جدول تعريف أنواع التكاليف (قاموس مرن)
        cur.executescript("""
        CREATE TABLE IF NOT EXISTS cost_types (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            code        TEXT NOT NULL UNIQUE,   -- مفتاح برمجي مثل: feed_val
            name_ar     TEXT NOT NULL,           -- الاسم العربي المعروض
            category    TEXT DEFAULT 'أخرى',    -- تصنيف: مواد / رواتب / مرافق ...
            has_qty     INTEGER DEFAULT 0,       -- 1=له كمية
            unit        TEXT,                    -- وحدة الكمية: طن / حبة ...
            sort_order  INTEGER DEFAULT 99,      -- ترتيب العرض
            is_active   INTEGER DEFAULT 1        -- 1=نشط
        );

        -- ب) جدول تفاصيل تكاليف كل دفعة (بديل الأعمدة الثابتة)
        CREATE TABLE IF NOT EXISTS batch_costs (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id     INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            cost_type_id INTEGER NOT NULL REFERENCES cost_types(id),
            qty          REAL DEFAULT 0,
            amount       REAL DEFAULT 0,
            notes        TEXT DEFAULT '',
            UNIQUE(batch_id, cost_type_id)
        );

        -- ج) جدول تعريف أنواع الإيرادات الإضافية
        CREATE TABLE IF NOT EXISTS revenue_types (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            code        TEXT NOT NULL UNIQUE,
            name_ar     TEXT NOT NULL,
            category    TEXT DEFAULT 'مبيعات',
            has_qty     INTEGER DEFAULT 0,
            unit        TEXT,
            sort_order  INTEGER DEFAULT 99,
            is_active   INTEGER DEFAULT 1
        );

        -- د) جدول إيرادات إضافية لكل دفعة (ذبيل، علف متبقي ...)
        CREATE TABLE IF NOT EXISTS batch_revenues (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id        INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            revenue_type_id INTEGER NOT NULL REFERENCES revenue_types(id),
            qty             REAL DEFAULT 0,
            amount          REAL DEFAULT 0,
            notes           TEXT DEFAULT '',
            UNIQUE(batch_id, revenue_type_id)
        );
        """)
        log("✅ إنشاء الجداول الجديدة")

        # ── 4. ملء قواميس الأنواع ────────────────────────────────
        for i, (code, name, cat, has_qty, _, unit) in enumerate(COST_MAP, 1):
            cur.execute("""
                INSERT OR IGNORE INTO cost_types
                    (code, name_ar, category, has_qty, unit, sort_order)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (code, name, cat, int(has_qty), unit, i))

        for i, (code, name, cat, has_qty, _, unit) in enumerate(REVENUE_MAP, 1):
            cur.execute("""
                INSERT OR IGNORE INTO revenue_types
                    (code, name_ar, category, has_qty, unit, sort_order)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (code, name, cat, int(has_qty), unit, i))

        log("✅ تعبئة قواميس الأنواع")

        # ── 5. ترحيل البيانات من الأعمدة القديمة ────────────────
        batches = cur.execute("SELECT * FROM batches").fetchall()
        log(f"   ترحيل {len(batches)} دفعة...")

        migrated_costs = 0
        migrated_revs  = 0

        for b in batches:
            b = dict(b)
            bid = b["id"]

            # --- تكاليف ---
            for (col, name, cat, has_qty, qty_col, unit) in COST_MAP:
                amount = b.get(col) or 0
                if amount == 0:
                    continue
                qty = b.get(qty_col) or 0 if qty_col else 0

                ct_row = cur.execute(
                    "SELECT id FROM cost_types WHERE code=?", (col,)
                ).fetchone()
                if not ct_row:
                    continue

                cur.execute("""
                    INSERT OR REPLACE INTO batch_costs
                        (batch_id, cost_type_id, qty, amount)
                    VALUES (?, ?, ?, ?)
                """, (bid, ct_row[0], qty, amount))
                migrated_costs += 1

            # --- إيرادات إضافية ---
            for (col, name, cat, has_qty, qty_col, unit) in REVENUE_MAP:
                amount = b.get(col) or 0
                if amount == 0:
                    continue
                qty = b.get(qty_col) or 0 if qty_col else 0

                rt_row = cur.execute(
                    "SELECT id FROM revenue_types WHERE code=?", (col,)
                ).fetchone()
                if not rt_row:
                    continue

                cur.execute("""
                    INSERT OR REPLACE INTO batch_revenues
                        (batch_id, revenue_type_id, qty, amount)
                    VALUES (?, ?, ?, ?)
                """, (bid, rt_row[0], qty, amount))
                migrated_revs += 1

        log(f"✅ ترحيل التكاليف: {migrated_costs} سجل")
        log(f"✅ ترحيل الإيرادات: {migrated_revs} سجل")

        # ── 6. إنشاء views محدّثة ────────────────────────────────
        cur.executescript("""
        DROP VIEW IF EXISTS v_batches;
        CREATE VIEW v_batches AS
            SELECT b.*, w.name AS warehouse_name
            FROM   batches b
            JOIN   warehouses w ON b.warehouse_id = w.id;

        DROP VIEW IF EXISTS v_batch_costs_summary;
        CREATE VIEW v_batch_costs_summary AS
            SELECT
                bc.batch_id,
                ct.category,
                ct.name_ar,
                ct.code,
                bc.qty,
                bc.amount
            FROM batch_costs bc
            JOIN cost_types ct ON bc.cost_type_id = ct.id;

        DROP VIEW IF EXISTS v_batch_revenues_summary;
        CREATE VIEW v_batch_revenues_summary AS
            SELECT
                br.batch_id,
                rt.category,
                rt.name_ar,
                rt.code,
                br.qty,
                br.amount
            FROM batch_revenues br
            JOIN revenue_types rt ON br.revenue_type_id = rt.id;

        DROP VIEW IF EXISTS v_batch_totals;
        CREATE VIEW v_batch_totals AS
            SELECT
                b.id          AS batch_id,
                b.batch_num,
                w.name        AS warehouse_name,
                b.date_in,
                b.date_out,
                b.days,
                b.chicks,
                b.net_result,
                b.total_cost,
                b.total_rev,
                b.mort_rate,
                b.avg_weight,
                b.fcr,
                COALESCE((SELECT SUM(bc.amount) FROM batch_costs bc WHERE bc.batch_id=b.id), 0)
                    AS costs_from_detail,
                COALESCE((SELECT SUM(br.amount) FROM batch_revenues br WHERE br.batch_id=b.id), 0)
                    AS extra_rev_from_detail
            FROM batches b
            JOIN warehouses w ON b.warehouse_id = w.id;
        """)
        log("✅ تحديث الـ Views")

        # ── 7. فحص تحقق ──────────────────────────────────────────
        total_old = cur.execute("SELECT SUM(total_cost) FROM batches").fetchone()[0] or 0
        total_new = cur.execute(
            "SELECT SUM(amount) FROM batch_costs"
        ).fetchone()[0] or 0

        log(f"\n{'─'*50}")
        log(f"   إجمالي التكاليف (قديم): {total_old:,.2f}")
        log(f"   إجمالي التكاليف (جديد): {total_new:,.2f}")
        if abs(total_old - total_new) < 1:
            log("✅ التحقق: المبالغ متطابقة")
        else:
            log(f"⚠️  فرق: {abs(total_old - total_new):,.2f} — تحقق يدوياً")

        conn.commit()
        log(f"\n{'═'*50}")
        log("✅ الترحيل اكتمل بنجاح!")
        log(f"   النسخة الاحتياطية: {BACKUP_PATH}")
        log(f"{'═'*50}")
        return True

    except Exception as e:
        conn.rollback()
        log(f"❌ خطأ — تم التراجع: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        conn.close()


def show_new_schema():
    """اعرض مثالاً على الاستعلامات الجديدة"""
    if not os.path.exists(DB_PATH):
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    print("\n" + "═"*60)
    print("مثال: تكاليف الدفعة الأولى مُجمَّعة حسب التصنيف")
    print("═"*60)
    rows = conn.execute("""
        SELECT category, SUM(amount) as total
        FROM   v_batch_costs_summary
        WHERE  batch_id = (SELECT MIN(id) FROM batches)
        GROUP BY category
        ORDER BY total DESC
    """).fetchall()
    for r in rows:
        print(f"  {r['category']:<15} {r['total']:>12,.2f}")

    print("\n" + "─"*60)
    print("مثال: إضافة تكلفة جديدة (نوع غير موجود مسبقاً)")
    print("─"*60)
    print("""
  # في main.py — إضافة نوع تكلفة جديد:
  db.execute(
      "INSERT OR IGNORE INTO cost_types (code, name_ar, category) VALUES (?,?,?)",
      ("solar_val", "طاقة شمسية", "مرافق")
  )

  # حفظ قيمة التكلفة للدفعة:
  ct = db.fetch_one("SELECT id FROM cost_types WHERE code='solar_val'")
  db.execute(
      "INSERT OR REPLACE INTO batch_costs (batch_id, cost_type_id, amount) VALUES (?,?,?)",
      (batch_id, ct["id"], 5000)
  )
""")
    conn.close()


if __name__ == "__main__":
    print("═"*60)
    print(" ترحيل قاعدة بيانات عنابر الدجاج اللاحم")
    print("═"*60)
    ok = migrate()
    if ok:
        show_new_schema()
