import os
import sqlite3
import openpyxl
from datetime import datetime, date

# مسار قاعدة البيانات
DB_PATH = "poultry_data.db"

def get_db_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def find_sheet(wb, keywords):
    for ws in wb.worksheets:
        title = ws.title
        for kw in keywords:
            if kw in title:
                return ws
    return None

def get_or_create_warehouse(name):
    conn = get_db_conn()
    row = conn.execute("SELECT id FROM warehouses WHERE name=?", (name,)).fetchone()
    if row:
        wid = row["id"]
    else:
        cursor = conn.execute("INSERT INTO warehouses (name) VALUES (?)", (name,))
        wid = cursor.lastrowid
        conn.commit()
    conn.close()
    return wid

def get_cost_type_id(name):
    conn = get_db_conn()
    row = conn.execute("SELECT id FROM cost_types WHERE name_ar=? OR code=?", (name, name)).fetchone()
    if row:
        cid = row["id"]
    else:
        cursor = conn.execute("INSERT INTO cost_types (code, name_ar) VALUES (?, ?)", (name, name))
        cid = cursor.lastrowid
        conn.commit()
    conn.close()
    return cid

def import_excel_batch(file_path):
    print(f"\n--- Processing: {os.path.basename(file_path)} ---")
    
    fname = os.path.basename(file_path).replace(".xlsm", "").replace(".xlsx", "")
    parts = fname.split(" دفعة")
    wh_name = parts[0].replace("عنبر ", "").strip()
    batch_num = parts[1] if len(parts) > 1 else "1001"
    
    wid = get_or_create_warehouse(wh_name)
    
    try:
        wb = openpyxl.load_workbook(file_path, data_only=True, read_only=True)
    except Exception as e:
        print(f"Error opening file: {e}")
        return

    ws_data = wb.worksheets[0]
    ws_tech = find_sheet(wb, ["السجل", "فني", "النمو"])
    ws_costs = find_sheet(wb, ["مصاريف", "تكاليف", "Expenses"])
    ws_sales = find_sheet(wb, ["مبيعات", "Sales"])
    
    chicks = 0
    date_in = str(date.today())
    other_expenses = 0.0

    # البيانات الأساسية
    for i, row_cells in enumerate(ws_data.iter_rows(max_row=40, values_only=True), 1):
        if date_in == str(date.today()):
            for v in row_cells[:5]:
                if isinstance(v, datetime):
                    date_in = v.strftime("%Y-%m-%d")
                    break
        if chicks == 0:
            for v in row_cells:
                if isinstance(v, (int, float)) and 1000 < v < 60000:
                    chicks = v; break
        if i in [22, 23]:
            for v in row_cells:
                if isinstance(v, (int, float)):
                    other_expenses += v

    if chicks == 0: chicks = 5000 
    print(f"  Data: {wh_name} | {batch_num} | {chicks} birds | {date_in}")

    conn = get_db_conn()
    try:
        cursor = conn.execute("""INSERT INTO batches (warehouse_id, batch_num, date_in, date_out, chicks) 
                        VALUES (?, ?, ?, ?, ?)""", (wid, batch_num, date_in, '', chicks))
        batch_id = cursor.lastrowid
        conn.commit()
    except Exception as e:
        row = conn.execute("SELECT id FROM batches WHERE warehouse_id=? AND batch_num=?", (wid, batch_num)).fetchone()
        if row:
            batch_id = row["id"]
        else:
            print(f"  Error: {e}")
            conn.close(); return

    if other_expenses > 0:
        ctype_id = get_cost_type_id("نثريات/أخرى")
        conn.execute("INSERT OR IGNORE INTO batch_costs (batch_id, cost_type_id, amount) VALUES (?, ?, ?)",
                     (batch_id, ctype_id, other_expenses))

    # السجل الفني
    if ws_tech:
        daily_count = 0
        for i, row in enumerate(ws_tech.iter_rows(min_row=5, max_row=120, values_only=True), 5):
            if not any(row) or not isinstance(row[0], datetime): continue
            r_dt = row[0].strftime("%Y-%m-%d")
            dnum = row[1]
            try:
                conn.execute("INSERT OR IGNORE INTO daily_records (batch_id, rec_date, day_num, dead_count, feed_kg) VALUES (?, ?, ?, ?, ?)",
                             (batch_id, r_dt, dnum, row[3] or 0, row[5] or 0))
                daily_count += 1
            except: pass
        if daily_count: print(f"  Technical: {daily_count} records.")

    # المبيعات
    if ws_sales:
        f_count = 0; m_count = 0
        for i, row in enumerate(ws_sales.iter_rows(min_row=5, max_row=120, values_only=True), 5):
            if not any(row): continue
            cust = row[0]; q_f = row[1]; p_f = row[2]; t_f = row[3]
            if cust and q_f and p_f:
                conn.execute("INSERT OR IGNORE INTO farm_sales (batch_id, sale_date, customer, qty, price, total_val) VALUES (?, ?, ?, ?, ?, ?)",
                             (batch_id, date_in, str(cust), q_f, p_f, t_f))
                f_count += 1
            
            if len(row) > 13:
                off = row[7]; sent = row[8]; m_dead = row[9]; sold = row[10]; val = row[11]; s_dt = row[13]
                if off and sent:
                    s_dt_str = s_dt.strftime("%Y-%m-%d") if isinstance(s_dt, datetime) else date_in
                    conn.execute("""INSERT OR IGNORE INTO market_sales (batch_id, sale_date, office, qty_sent, deaths, qty_sold, net_val) 
                                    VALUES (?, ?, ?, ?, ?, ?, ?)""", (batch_id, s_dt_str, str(off), sent, m_dead or 0, sold or 0, val or 0))
                    m_count += 1
        if f_count or m_count: print(f"  Sales: {f_count}F, {m_count}M.")

    conn.commit()
    conn.close()

def run_full_import(directory):
    if not os.path.exists(directory): return
    files = [f for f in os.listdir(directory) if f.upper().endswith((".XLSM", ".XLSX"))]
    print(f"Total files: {len(files)}")
    for f in files:
        if "سنوي" in f or "تحليلي" in f: continue
        import_excel_batch(os.path.join(directory, f))
    print("\nImport Done.")

if __name__ == "__main__":
    run_full_import(r"H:\تصفيات عنابر2026")
