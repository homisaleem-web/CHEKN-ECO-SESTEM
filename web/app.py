import sqlite3
import os
import sys
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from poultry_app.database import DB_PATH, db

for stmt in (
    "ALTER TABLE warehouses ADD COLUMN capacity INTEGER DEFAULT 0",
    "ALTER TABLE warehouses ADD COLUMN location TEXT DEFAULT ''",
):
    try:
        db.execute(stmt)
    except sqlite3.OperationalError as exc:
        if "duplicate column name" not in str(exc).lower():
            raise

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys=ON;")
    # Enable WAL mode so web and desktop don't lock each other
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.row_factory = sqlite3.Row
    return conn

import urllib.request
import urllib.parse

def send_telegram(token, chat_id, message):
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = urllib.parse.urlencode({"chat_id": chat_id, "text": message, "parse_mode": "HTML"}).encode("utf-8")
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req, timeout=10) as response:
            return True
    except: return False

def check_and_send_smart_alert(batch_id, rec_date, day_num, dead, feed, notes):
    conn = get_db()
    token = conn.execute("SELECT value FROM system_settings WHERE key='tg_token'").fetchone()
    chat_id = conn.execute("SELECT value FROM system_settings WHERE key='tg_chat_id'").fetchone()
    if not token or not chat_id: return

    b = conn.execute("SELECT * FROM batches WHERE id=?", (batch_id,)).fetchone()
    if not b: return

    # Ross 308 standards
    M_STD = {1:0.15, 2:0.08, 3:0.06, 4:0.05, 5:0.05, 6:0.05, 7:0.05, 8:0.05}
    F_STD = {1:22,   2:48,   3:88,   4:125,  5:158,  6:182,  7:195,  8:205}
    week = min(max(1, (int(day_num or 1) - 1) // 7 + 1), 8)

    # Calculate active birds
    d_sum = conn.execute("SELECT SUM(dead_count) FROM daily_records WHERE batch_id=? AND rec_date<=?", (batch_id, rec_date)).fetchone()[0] or 0
    f_sum = conn.execute("SELECT SUM(qty) FROM farm_sales WHERE batch_id=? AND sale_date<=?", (batch_id, rec_date)).fetchone()[0] or 0
    active = max(0, (b["chicks"] or 0) - d_sum - f_sum - (b["consumed_birds"] or 0))

    exp_dead = active * M_STD[week] / 100
    exp_feed = active * F_STD[week] / 1000

    alerts = []
    if dead > exp_dead * 1.5 and dead > 0:
        alerts.append(f"⚰ <b>انحراف النافق:</b> {dead} (الطبيعي {exp_dead:.1f})")
    if feed > 0 and feed < exp_feed * 0.85:
        alerts.append(f"🌡 <b>انخفاض العلف:</b> {feed:.1f} كجم (المستهدف {exp_feed:.1f})")

    if alerts:
        msg = [f"🚨 <b>تنبيه موبايل ذكي (Ross): {b['batch_num'] or batch_id}</b>",
               f"📅 التاريخ: {rec_date} (اليوم {day_num})",
               f"📋 الحالة: " + " | ".join(alerts),
               f"🐥 الكتل النشطة: {active:,} طائر"]
        if notes: msg.append(f"📝 ملاحظة: {notes}")
        send_telegram(token['value'], chat_id['value'], "\n".join(msg))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/mobile')
def mobile():
    return render_template('mobile.html')

# ----------------- Dashboard -----------------
@app.route('/api/dashboard')
def dashboard():
    conn = get_db()
    tot_batches_row = conn.execute("SELECT COUNT(id) as c FROM batches").fetchone()
    total_batches = tot_batches_row['c'] if tot_batches_row else 0
    profit_row = conn.execute("SELECT SUM(net_result) as p FROM batches").fetchone()
    total_profit = profit_row['p'] if profit_row and profit_row['p'] else 0
    chicks = conn.execute("SELECT SUM(chicks) as ch, SUM(total_dead) as d FROM batches").fetchone()
    total_chicks = chicks['ch'] if chicks and chicks['ch'] else 1
    total_dead = chicks['d'] if chicks and chicks['d'] else 0
    mortality = round((total_dead / total_chicks) * 100, 2)
    return jsonify({
        "total_batches": total_batches,
        "total_profit": total_profit,
        "total_chicks": chicks['ch'] if chicks['ch'] else 0,
        "mortality": mortality
    })

# ----------------- Batches -----------------
@app.route('/api/batches', methods=['GET', 'POST'])
def batches():
    conn = get_db()
    if request.method == 'POST':
        data = request.json
        conn.execute("""
            INSERT INTO batches (batch_num, warehouse_id, date_in, date_out, chicks, net_result, chick_price, chick_val, created_at)
            VALUES (?, ?, ?, ?, ?, 0, 0, 0, datetime('now'))
        """, (data['batch_num'], data['warehouse_id'], data['date_in'], data.get('date_out', ''), data['chicks']))
        conn.commit()
        return jsonify({"status": "success"})

    rows = conn.execute("""
        SELECT b.id, b.batch_num, w.name as warehouse, b.date_in, b.date_out, b.chicks, b.total_dead, b.net_result
        FROM batches b
        LEFT JOIN warehouses w ON b.warehouse_id = w.id
        ORDER BY b.date_in DESC
    """).fetchall()
    return jsonify([dict(r) for r in rows])

# ----------------- Daily Records -----------------
@app.route('/api/batches/<int:batch_id>/daily', methods=['GET', 'POST'])
def daily_records(batch_id):
    conn = get_db()
    if request.method == 'POST':
        data = request.json
        conn.execute("""
            INSERT INTO daily_records (batch_id, rec_date, day_num, dead_count, feed_kg, water_ltr, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(batch_id, rec_date) DO UPDATE SET
                day_num=excluded.day_num,
                dead_count=excluded.dead_count,
                feed_kg=excluded.feed_kg,
                water_ltr=excluded.water_ltr,
                notes=excluded.notes
        """, (
            batch_id,
            data['rec_date'],
            data['day_num'],
            data['dead_count'],
            data['feed_kg'],
            data.get('water_ltr', 0),
            data.get('notes', ''),
        ))

        # Update Total Dead in Batches Table
        total_dead = conn.execute("SELECT SUM(dead_count) FROM daily_records WHERE batch_id=?", (batch_id,)).fetchone()[0] or 0
        chicks = conn.execute("SELECT chicks FROM batches WHERE id=?", (batch_id,)).fetchone()[0] or 1
        mort_rate = round((total_dead / chicks) * 100, 2)
        conn.execute("UPDATE batches SET total_dead=?, mort_rate=? WHERE id=?", (total_dead, mort_rate, batch_id))
        conn.commit()

        # إرسال التنبيه الذكي
        check_and_send_smart_alert(batch_id, data['rec_date'], data['day_num'], data['dead_count'], data['feed_kg'], data.get('notes', ''))

        return jsonify({"status": "success"})

    rows = conn.execute("SELECT * FROM daily_records WHERE batch_id=? ORDER BY rec_date", (batch_id,)).fetchall()
    return jsonify([dict(r) for r in rows])

# ----------------- Warehouses -----------------
@app.route('/api/warehouses', methods=['GET', 'POST'])
def warehouses():
    conn = get_db()
    if request.method == 'POST':
        data = request.json
        conn.execute("INSERT INTO warehouses (name, capacity, location) VALUES (?, ?, ?)",
                    (data['name'], data['capacity'], data.get('location', '')))
        conn.commit()
        return jsonify({"status": "success"})

    rows = conn.execute("SELECT * FROM warehouses ORDER BY id DESC").fetchall()
    return jsonify([dict(r) for r in rows])

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
