import os
import sqlite3
from datetime import date
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from a2wsgi import ASGIMiddleware

# استيراد إعدادات قاعدة البيانات من النظام الأصلي
from poultry_app.database import DB_PATH, db

# إعدادات الأمان
SECRET_KEY = "POULTRY_SECRET_9988" # يجب تغييره في الإنتاج
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7 # أسبوع

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

app = FastAPI(title="Poultry System Cloud")

# إعداد القوالب والملفات الثابتة
templates = Jinja2Templates(directory="web/templates")
app.mount("/static", StaticFiles(directory="web/static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------- Models -----------------
class DailyRecordIn(BaseModel):
    batch_id:   int
    rec_date:   str
    dead_count: int
    feed_kg:    float
    water_ltr:  float = 0
    notes:      str = ""

class SaleIn(BaseModel):
    batch_id:   int
    sale_date:  str
    sale_type:  str = "آجل"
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

# ----------------- Helpers -----------------
def db_fetch_one(query, params=()):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        return conn.execute(query, params).fetchone()

def db_fetch_all(query, params=()):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        return conn.execute(query, params).fetchall()

def db_execute(query, params=()):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(query, params)
        conn.commit()
        return cursor.lastrowid

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None: raise HTTPException(401)
        user = db_fetch_one("SELECT * FROM users WHERE username=?", (username,))
        if user is None: raise HTTPException(401)
        return dict(user)
    except JWTError:
        raise HTTPException(401)

# ----------------- Web Routes -----------------
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/mobile")
def mobile_ui(request: Request):
    return templates.TemplateResponse("mobile.html", {"request": request})

# ----------------- Auth API -----------------
@app.post("/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = db_fetch_one("SELECT * FROM users WHERE username=?", (form_data.username,))
    if not user or not pwd_context.verify(form_data.password, user["password_hash"]):
        raise HTTPException(401, "خطأ في اسم المستخدم أو كلمة المرور")
    
    token = jwt.encode({"sub": user["username"]}, SECRET_KEY, algorithm=ALGORITHM)
    return {
        "access_token": token, 
        "token_type": "bearer",
        "user": {"username": user["username"], "full_name": user["full_name"], "role": user["role"]}
    }

# ----------------- Batches API -----------------
@app.get("/batches/active")
def get_active_batches(user=Depends(get_current_user)):
    today = date.today().isoformat()
    rows = db_fetch_all("""
        SELECT b.id, b.batch_num, b.date_in, b.chicks, w.name AS warehouse_name,
               CAST(julianday('now') - julianday(b.date_in) AS INTEGER)+1 AS day_num
        FROM batches b JOIN warehouses w ON b.warehouse_id=w.id
        WHERE b.date_in <= ? AND (b.date_out='' OR b.date_out IS NULL OR b.date_out >= ?)
    """, (today, today))
    
    res = []
    for b in rows:
        bid = b["id"]
        # حساب الكتل النشطة
        fs = db_fetch_one("SELECT SUM(qty) FROM farm_sales WHERE batch_id=?", (bid,))[0] or 0
        ms = db_fetch_all("SELECT SUM(qty_sold), SUM(deaths) FROM market_sales WHERE batch_id=?", (bid,))[0]
        ms_q, ms_d = ms[0] or 0, ms[1] or 0
        dr = db_fetch_one("SELECT SUM(dead_count) FROM daily_records WHERE batch_id=?", (bid,))[0] or 0
        con = db_fetch_one("SELECT consumed_birds FROM batches WHERE id=?", (bid,))[0] or 0
        
        item = dict(b)
        item["active_birds"] = max(0, b["chicks"] - dr - fs - ms_q - ms_d - con)
        res.append(item)
    return res

@app.get("/batches/{bid}/summary")
def get_batch_summary(bid: int, user=Depends(get_current_user)):
    b = db_fetch_one("SELECT * FROM v_batches WHERE id=?", (bid,))
    if not b: raise HTTPException(404)
    return dict(b)

# ----------------- Data Entry API -----------------
@app.post("/daily")
def add_daily(data: DailyRecordIn, user=Depends(get_current_user)):
    db_execute("""
        INSERT INTO daily_records (batch_id, rec_date, dead_count, feed_kg, water_ltr, notes)
        VALUES (?,?,?,?,?,?)
        ON CONFLICT(batch_id, rec_date) DO UPDATE SET
            dead_count=excluded.dead_count, feed_kg=excluded.feed_kg, 
            water_ltr=excluded.water_ltr, notes=excluded.notes
    """, (data.batch_id, data.rec_date, data.dead_count, data.feed_kg, data.water_ltr, data.notes))
    
    # تحديث إحصائيات الدفعة
    total_dead = db_fetch_one("SELECT SUM(dead_count) FROM daily_records WHERE batch_id=?", (data.batch_id,))[0] or 0
    chicks = db_fetch_one("SELECT chicks FROM batches WHERE id=?", (data.batch_id,))[0] or 1
    db_execute("UPDATE batches SET total_dead=?, mort_rate=? WHERE id=?", (total_dead, round(total_dead/chicks*100,2), data.batch_id))
    return {"status": "ok"}

@app.post("/sales/farm")
def add_farm_sale(data: SaleIn, user=Depends(get_current_user)):
    db_execute("""
        INSERT INTO farm_sales (batch_id, sale_date, sale_type, customer, qty, price, total_val)
        VALUES (?,?,?,?,?,?,?)
    """, (data.batch_id, data.sale_date, data.sale_type, data.customer, data.qty, data.price, data.total_val))
    
    total_sold = db_fetch_one("SELECT SUM(qty) FROM farm_sales WHERE batch_id=?", (data.batch_id,))[0] or 0
    db_execute("UPDATE batches SET total_sold=? WHERE id=?", (int(total_sold), data.batch_id))
    return {"status": "ok"}

@app.get("/cost-types")
def get_costs(user=Depends(get_current_user)):
    return db_fetch_all("SELECT * FROM cost_types WHERE is_active=1")

@app.post("/expenses")
def add_exp(data: ExpenseIn, user=Depends(get_current_user)):
    ct = db_fetch_one("SELECT id FROM cost_types WHERE code=?", (data.cost_code,))
    db_execute("""
        INSERT INTO batch_costs (batch_id, cost_type_id, amount, qty, notes)
        VALUES (?,?,?,?,?)
        ON CONFLICT(batch_id, cost_type_id) DO UPDATE SET amount=excluded.amount, qty=excluded.qty
    """, (data.batch_id, ct["id"], data.amount, data.qty, data.notes))
    return {"status": "ok"}

# محول WSGI ليعمل على PythonAnywhere
wsgi_app = ASGIMiddleware(app)
