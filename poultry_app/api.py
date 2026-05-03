"""
Poultry Farm API — Backend للتطبيق الموبايل
تشغيل: uvicorn api:app --host 0.0.0.0 --port 8000 --reload
"""
import os, sqlite3, hashlib
from datetime import datetime, date, timedelta
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from jose import JWTError, jwt
from passlib.context import CryptContext

# ── إعدادات ──────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, "..", "poultry_data.db")


def _build_secret_key():
    env_key = os.getenv("POULTRY_API_SECRET_KEY", "").strip()
    if env_key:
        return env_key
    seed = f"{os.path.abspath(__file__)}|{os.path.abspath(DB_PATH)}|{os.getenv('COMPUTERNAME', '')}|poultry-api"
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()


SECRET_KEY = _build_secret_key()
ALGORITHM  = "HS256"
TOKEN_EXPIRE_HOURS = 24

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2  = OAuth2PasswordBearer(tokenUrl="/auth/login")

app = FastAPI(title="Poultry Farm API", version="1.0", docs_url="/docs")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── قاعدة البيانات ───────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def db_fetch_all(query, params=()):
    conn = get_db()
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def db_fetch_one(query, params=()):
    conn = get_db()
    row = conn.execute(query, params).fetchone()
    conn.close()
    return dict(row) if row else None

def db_execute(query, params=()):
    conn = get_db()
    cur = conn.execute(query, params)
    conn.commit()
    lid = cur.lastrowid
    conn.close()
    return lid

# ── إنشاء جدول المستخدمين عند أول تشغيل ────────────────────────
def init_users_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT NOT NULL UNIQUE,
            full_name  TEXT NOT NULL,
            password   TEXT NOT NULL,
            role       TEXT DEFAULT 'supervisor',  -- supervisor | admin
            is_active  INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_warehouses (
            user_id      INTEGER REFERENCES users(id) ON DELETE CASCADE,
            warehouse_id INTEGER REFERENCES warehouses(id) ON DELETE CASCADE,
            PRIMARY KEY (user_id, warehouse_id)
        )
    """)
    # مدير افتراضي
    existing = conn.execute("SELECT id FROM users WHERE username='admin'").fetchone()
    if not existing:
        hashed = pwd_ctx.hash("admin123")
        conn.execute(
            "INSERT INTO users (username, full_name, password, role) VALUES (?,?,?,?)",
            ("admin", "المدير العام", hashed, "admin"))
    conn.commit()
    conn.close()

init_users_table()

# ── JWT ──────────────────────────────────────────────────────────
def create_token(data: dict):
    expire = datetime.utcnow() + timedelta(hours=TOKEN_EXPIRE_HOURS)
    return jwt.encode({**data, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username: raise HTTPException(status_code=401, detail="توكن غير صالح")
    except JWTError:
        raise HTTPException(status_code=401, detail="توكن غير صالح أو منتهي")
    user = db_fetch_one("SELECT * FROM users WHERE username=? AND is_active=1", (username,))
    if not user: raise HTTPException(status_code=401, detail="المستخدم غير موجود")
    return user

def require_admin(user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="صلاحية المدير مطلوبة")
    return user


def get_accessible_batch(batch_id: int, user):
    if user["role"] == "admin":
        batch = db_fetch_one(
            """
            SELECT b.*, w.name AS warehouse_name
            FROM batches b
            JOIN warehouses w ON b.warehouse_id = w.id
            WHERE b.id=?
            """,
            (batch_id,),
        )
    else:
        batch = db_fetch_one(
            """
            SELECT b.*, w.name AS warehouse_name
            FROM batches b
            JOIN warehouses w ON b.warehouse_id = w.id
            JOIN user_warehouses uw ON uw.warehouse_id = w.id
            WHERE b.id=? AND uw.user_id=?
            """,
            (batch_id, user["id"]),
        )
    if not batch:
        raise HTTPException(status_code=404, detail="الدفعة غير موجودة أو غير مصرح بها")
    return batch


def ensure_admin_integrity(target_user_id: int = None):
    admins = db_fetch_all("SELECT id FROM users WHERE role='admin' AND is_active=1")
    if not admins:
        raise HTTPException(status_code=400, detail="يجب أن يبقى في النظام مدير نشط واحد على الأقل")
    if target_user_id is not None and len(admins) == 1 and admins[0]["id"] == target_user_id:
        raise HTTPException(status_code=400, detail="لا يمكن حذف أو تعطيل آخر مدير في النظام")

# ── Pydantic Models ──────────────────────────────────────────────
class DailyRecordIn(BaseModel):
    batch_id:    int
    rec_date:    str           # YYYY-MM-DD
    dead_count:  int = 0
    feed_kg:     float = 0.0
    water_ltr:   float = 0.0
    notes:       str = ""

class SaleIn(BaseModel):
    batch_id:   int
    sale_date:  str
    sale_type:  str = "آجل"   # آجل | نقداً
    customer:   str = ""
    qty:        int
    price:      float
    total_val:  float

class MarketSaleIn(BaseModel):
    batch_id:   int
    sale_date:  str
    office:     str
    qty_sent:   int
    deaths:     int = 0
    net_val:    float
    inv_num:    Optional[str] = ""

class ExpenseIn(BaseModel):
    batch_id:     int
    cost_code:    str
    amount:       float
    qty:          float = 0
    notes:        str = ""

class UserCreate(BaseModel):
    username:     str
    full_name:    str
    password:     str
    role:         str = "supervisor"
    warehouse_ids: List[int] = []

class UserUpdate(BaseModel):
    full_name:    Optional[str] = None
    password:     Optional[str] = None
    is_active:    Optional[int] = None
    warehouse_ids: Optional[List[int]] = None

# ════════════════════════════════════════════════════════════════
# Auth
# ════════════════════════════════════════════════════════════════
@app.post("/auth/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    user = db_fetch_one("SELECT * FROM users WHERE username=? AND is_active=1", (form.username,))
    if not user or not pwd_ctx.verify(form.password, user["password"]):
        raise HTTPException(status_code=401, detail="اسم المستخدم أو كلمة المرور غير صحيحة")
    token = create_token({"sub": user["username"], "role": user["role"]})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id":        user["id"],
            "username":  user["username"],
            "full_name": user["full_name"],
            "role":      user["role"],
        }
    }

@app.get("/auth/me")
def me(user=Depends(get_current_user)):
    return {k: user[k] for k in ["id","username","full_name","role"]}

# ════════════════════════════════════════════════════════════════
# العنابر والدفعات النشطة
# ════════════════════════════════════════════════════════════════
@app.get("/warehouses")
def get_warehouses(user=Depends(get_current_user)):
    """العنابر المسموح للمشرف برؤيتها"""
    if user["role"] == "admin":
        return db_fetch_all("SELECT * FROM warehouses ORDER BY name")
    return db_fetch_all("""
        SELECT w.* FROM warehouses w
        JOIN user_warehouses uw ON w.id=uw.warehouse_id
        WHERE uw.user_id=?
        ORDER BY w.name
    """, (user["id"],))

@app.get("/batches/active")
def get_active_batches(user=Depends(get_current_user)):
    """الدفعات النشطة اليوم للمشرف"""
    today = date.today().isoformat()
    if user["role"] == "admin":
        rows = db_fetch_all("""
            SELECT b.id, b.batch_num, b.date_in, b.date_out,
                   b.chicks, w.name AS warehouse_name,
                   CAST(julianday('now') - julianday(b.date_in) AS INTEGER)+1 AS day_num
            FROM batches b JOIN warehouses w ON b.warehouse_id=w.id
            WHERE b.date_in <= ? AND (b.date_out='' OR b.date_out IS NULL OR b.date_out >= ?)
            ORDER BY w.name
        """, (today, today))
    else:
        rows = db_fetch_all("""
            SELECT b.id, b.batch_num, b.date_in, b.date_out,
                   b.chicks, w.name AS warehouse_name,
                   CAST(julianday('now') - julianday(b.date_in) AS INTEGER)+1 AS day_num
            FROM batches b
            JOIN warehouses w ON b.warehouse_id=w.id
            JOIN user_warehouses uw ON w.id=uw.warehouse_id
            WHERE uw.user_id=? AND b.date_in<=?
              AND (b.date_out='' OR b.date_out IS NULL OR b.date_out>=?)
            ORDER BY w.name
        """, (user["id"], today, today))

    # أضف الكتل النشطة والسجل اليومي لكل دفعة
    for b in rows:
        bid = b["id"]
        fs  = db_fetch_one("SELECT COALESCE(SUM(qty),0) AS q FROM farm_sales WHERE batch_id=?", (bid,))
        ms  = db_fetch_one("SELECT COALESCE(SUM(qty_sold),0) AS q, COALESCE(SUM(deaths),0) AS d FROM market_sales WHERE batch_id=?", (bid,))
        dr  = db_fetch_one("SELECT COALESCE(SUM(dead_count),0) AS d FROM daily_records WHERE batch_id=?", (bid,))
        con = db_fetch_one("SELECT COALESCE(consumed_birds,0) AS c FROM batches WHERE id=?", (bid,))
        b["active_birds"] = max(0,
            (b["chicks"] or 0)
            - (fs["q"] if fs else 0)
            - (ms["q"]  if ms else 0)
            - (dr["d"]  if dr else 0)
            - (ms["d"]  if ms else 0)
            - (con["c"] if con else 0))
        # هل سُجّل اليوم؟
        rec = db_fetch_one(
            "SELECT id, dead_count, feed_kg, water_ltr, notes FROM daily_records WHERE batch_id=? AND rec_date=?",
            (bid, today))
        b["today_record"] = rec
    return rows

@app.get("/batches/{bid}/summary")
def get_batch_summary(bid: int, user=Depends(get_current_user)):
    """جلب ملخص مالي وفني سريع للدفعة"""
    get_accessible_batch(bid, user)
    b = db_fetch_one("SELECT * FROM v_batches WHERE id=?", (bid,))
    if not b: raise HTTPException(404, "الدفعة غير موجودة")
    
    # حساب الكتل النشطة بدقة (بما أن v_batches قد يحتوي على قيم قديمة)
    fs  = db_fetch_one("SELECT COALESCE(SUM(qty),0) AS q FROM farm_sales WHERE batch_id=?", (bid,))
    ms  = db_fetch_one("SELECT COALESCE(SUM(qty_sold),0) AS q, COALESCE(SUM(deaths),0) AS d FROM market_sales WHERE batch_id=?", (bid,))
    dr  = db_fetch_one("SELECT COALESCE(SUM(dead_count),0) AS d FROM daily_records WHERE batch_id=?", (bid,))
    
    return {
        "warehouse": b["warehouse_name"],
        "batch_num": b["batch_num"] or str(bid),
        "chicks": b["chicks"],
        "active": max(0, (b["chicks"] or 0) - dr["d"] - fs["q"] - ms["q"] - ms["d"] - (b["consumed_birds"] or 0)),
        "dead": dr["d"],
        "mkt_dead": ms["d"],
        "mort_rate": b["mort_rate"],
        "total_cost": b["total_cost"] or 0,
        "total_rev": b["total_rev"] or 0,
        "net_result": b["net_result"] or 0,
        "days": b["days"] or 0
    }


# ════════════════════════════════════════════════════════════════
# السجل اليومي
# ════════════════════════════════════════════════════════════════
@app.post("/daily", status_code=201)
def add_daily_record(data: DailyRecordIn, user=Depends(get_current_user)):
    """إضافة أو تحديث سجل يومي"""
    b = get_accessible_batch(data.batch_id, user)
    existing = db_fetch_one(
        "SELECT id FROM daily_records WHERE batch_id=? AND rec_date=?",
        (data.batch_id, data.rec_date))
    if existing:
        db_execute("""
            UPDATE daily_records SET dead_count=?, feed_kg=?, water_ltr=?, notes=?
            WHERE batch_id=? AND rec_date=?
        """, (data.dead_count, data.feed_kg, data.water_ltr, data.notes,
              data.batch_id, data.rec_date))
        
        # التزامن مع جدول الدفعات
        total_dead = db_fetch_one("SELECT SUM(dead_count) FROM daily_records WHERE batch_id=?", (data.batch_id,))[0] or 0
        chicks = db_fetch_one("SELECT chicks FROM batches WHERE id=?", (data.batch_id,))[0] or 1
        db_execute("UPDATE batches SET total_dead=?, mort_rate=? WHERE id=?", (total_dead, round(total_dead/chicks*100,2), data.batch_id))
        
        return {"status": "updated", "date": data.rec_date}
    else:
        # احسب رقم اليوم
        day_num = 1
        if b and b["date_in"]:
            d_in = datetime.strptime(b["date_in"], "%Y-%m-%d").date()
            d_rec = datetime.strptime(data.rec_date, "%Y-%m-%d").date()
            day_num = (d_rec - d_in).days + 1
        lid = db_execute("""
            INSERT INTO daily_records (batch_id, rec_date, day_num, dead_count, feed_kg, water_ltr, notes)
            VALUES (?,?,?,?,?,?,?)
        """, (data.batch_id, data.rec_date, day_num,
              data.dead_count, data.feed_kg, data.water_ltr, data.notes))
        
        # التزامن مع جدول الدفعات
        total_dead = db_fetch_one("SELECT SUM(dead_count) FROM daily_records WHERE batch_id=?", (data.batch_id,))[0] or 0
        chicks = db_fetch_one("SELECT chicks FROM batches WHERE id=?", (data.batch_id,))[0] or 1
        db_execute("UPDATE batches SET total_dead=?, mort_rate=? WHERE id=?", (total_dead, round(total_dead/chicks*100,2), data.batch_id))

        return {"status": "created", "id": lid, "date": data.rec_date}

@app.get("/daily/{batch_id}")
def get_daily_records(batch_id: int, limit: int = 30, user=Depends(get_current_user)):
    get_accessible_batch(batch_id, user)
    return db_fetch_all(
        "SELECT * FROM daily_records WHERE batch_id=? ORDER BY rec_date DESC LIMIT ?",
        (batch_id, limit))

# ════════════════════════════════════════════════════════════════
# المبيعات اليومية
# ════════════════════════════════════════════════════════════════
@app.post("/sales/farm", status_code=201)
def add_farm_sale(data: SaleIn, user=Depends(get_current_user)):
    """إضافة بيع عنبر"""
    get_accessible_batch(data.batch_id, user)
    lid = db_execute("""
        INSERT INTO farm_sales (batch_id, sale_date, sale_type, customer, qty, price, total_val)
        VALUES (?,?,?,?,?,?,?)
    """, (data.batch_id, data.sale_date, data.sale_type,
          data.customer, data.qty, data.price, data.total_val))
    
    # التزامن مع إجماليات الدفعة
    fs = db_fetch_one("SELECT SUM(qty) as q, SUM(total_val) as v FROM farm_sales WHERE batch_id=?", (data.batch_id,))
    ms = db_fetch_one("SELECT SUM(qty_sold) as q, SUM(net_val) as v FROM market_sales WHERE batch_id=?", (data.batch_id,))
    total_sold = (fs['q'] or 0) + (ms['q'] or 0)
    total_rev_sales = (fs['v'] or 0) + (ms['v'] or 0)
    
    # تحديث الدفعة (ملاحظة: قد يكون هناك إيرادات أخرى مثل الذبيل، لكننا نحدث المبيعات هنا)
    db_execute("UPDATE batches SET total_sold=?, cust_qty=?, cust_val=? WHERE id=?", 
               (int(total_sold), int(fs['q'] or 0), fs['v'] or 0, data.batch_id))

    return {"status": "created", "id": lid}

@app.get("/sales/farm/{batch_id}")
def get_farm_sales(batch_id: int, user=Depends(get_current_user)):
    get_accessible_batch(batch_id, user)
    return db_fetch_all(
        "SELECT * FROM farm_sales WHERE batch_id=? ORDER BY sale_date DESC", (batch_id,))

@app.post("/sales/market", status_code=201)
def add_market_sale(data: MarketSaleIn, user=Depends(get_current_user)):
    """إضافة بيع سوق"""
    get_accessible_batch(data.batch_id, user)
    qty_sold = data.qty_sent - data.deaths
    lid = db_execute("""
        INSERT INTO market_sales (batch_id, sale_date, office, qty_sent, deaths, qty_sold, net_val, inv_num)
        VALUES (?,?,?,?,?,?,?,?)
    """, (data.batch_id, data.sale_date, data.office, data.qty_sent, data.deaths, qty_sold, data.net_val, data.inv_num))
    
    # تحديث إحصائيات الدفعة
    fs = db_fetch_one("SELECT COALESCE(SUM(qty),0) as q, COALESCE(SUM(total_val),0) as v FROM farm_sales WHERE batch_id=?", (data.batch_id,))
    ms = db_fetch_one("SELECT COALESCE(SUM(qty_sold) ,0) as q, COALESCE(SUM(net_val),0) as v FROM market_sales WHERE batch_id=?", (data.batch_id,))
    total_sold = fs['q'] + ms['q']
    db_execute("UPDATE batches SET total_sold=?, mkt_qty=?, mkt_val=? WHERE id=?", 
               (int(total_sold), int(ms['q']), ms['v'], data.batch_id))
    
    return {"status": "created", "id": lid}

# ════════════════════════════════════════════════════════════════
# التكاليف والمصاريف
# ════════════════════════════════════════════════════════════════
@app.get("/cost-types")
def get_cost_types(user=Depends(get_current_user)):
    return db_fetch_all("SELECT * FROM cost_types WHERE is_active=1 ORDER BY sort_order")

@app.post("/expenses", status_code=201)
def add_expense(data: ExpenseIn, user=Depends(get_current_user)):
    """إضافة أو تحديث مصروف للدفعة"""
    get_accessible_batch(data.batch_id, user)
    ct = db_fetch_one("SELECT id FROM cost_types WHERE code=?", (data.cost_code,))
    if not ct: raise HTTPException(404, "نوع المصروف غير موجود")
    
    db_execute("""
        INSERT INTO batch_costs (batch_id, cost_type_id, amount, qty, notes)
        VALUES (?,?,?,?,?)
        ON CONFLICT(batch_id, cost_type_id) DO UPDATE SET
            amount=excluded.amount,
            qty=excluded.qty,
            notes=excluded.notes
    """, (data.batch_id, ct["id"], data.amount, data.qty, data.notes))
    
    # تحديث إجمالي التكاليف في الدفعة
    total_cost = db_fetch_one("SELECT SUM(amount) FROM batch_costs WHERE batch_id=?", (data.batch_id,))[0] or 0
    db_execute("UPDATE batches SET total_cost=? WHERE id=?", (total_cost, data.batch_id))
    
    return {"status": "saved"}

# ════════════════════════════════════════════════════════════════
# إدارة المستخدمين (مدير فقط)
# ════════════════════════════════════════════════════════════════
@app.get("/users")
def list_users(admin=Depends(require_admin)):
    users = db_fetch_all("SELECT id, username, full_name, role, is_active, created_at FROM users")
    for u in users:
        u["warehouses"] = db_fetch_all("""
            SELECT w.id, w.name FROM warehouses w
            JOIN user_warehouses uw ON w.id=uw.warehouse_id
            WHERE uw.user_id=?
        """, (u["id"],))
    return users

@app.post("/users", status_code=201)
def create_user(data: UserCreate, admin=Depends(require_admin)):
    existing = db_fetch_one("SELECT id FROM users WHERE username=?", (data.username,))
    if existing: raise HTTPException(400, "اسم المستخدم مستخدم مسبقاً")
    uid = db_execute(
        "INSERT INTO users (username, full_name, password, role) VALUES (?,?,?,?)",
        (data.username, data.full_name, pwd_ctx.hash(data.password), data.role))
    for wid in data.warehouse_ids:
        db_execute("INSERT OR IGNORE INTO user_warehouses (user_id, warehouse_id) VALUES (?,?)", (uid, wid))
    return {"status": "created", "id": uid}

@app.put("/users/{uid}")
def update_user(uid: int, data: UserUpdate, admin=Depends(require_admin)):
    target = db_fetch_one("SELECT id, role, is_active FROM users WHERE id=?", (uid,))
    if not target:
        raise HTTPException(404, "المستخدم غير موجود")
    if data.full_name:
        db_execute("UPDATE users SET full_name=? WHERE id=?", (data.full_name, uid))
    if data.password:
        db_execute("UPDATE users SET password=? WHERE id=?", (pwd_ctx.hash(data.password), uid))
    if data.is_active is not None:
        if target["role"] == "admin" and int(data.is_active) == 0:
            ensure_admin_integrity(uid)
        db_execute("UPDATE users SET is_active=? WHERE id=?", (data.is_active, uid))
    if data.warehouse_ids is not None:
        db_execute("DELETE FROM user_warehouses WHERE user_id=?", (uid,))
        for wid in data.warehouse_ids:
            db_execute("INSERT OR IGNORE INTO user_warehouses (user_id, warehouse_id) VALUES (?,?)", (uid, wid))
    return {"status": "updated"}

@app.delete("/users/{uid}")
def delete_user(uid: int, admin=Depends(require_admin)):
    target = db_fetch_one("SELECT id, role FROM users WHERE id=?", (uid,))
    if not target:
        raise HTTPException(404, "المستخدم غير موجود")
    if target["role"] == "admin":
        ensure_admin_integrity(uid)
    db_execute("DELETE FROM users WHERE id=?", (uid,))
    return {"status": "deleted"}

# ════════════════════════════════════════════════════════════════
# تشغيل مباشر
# ════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
