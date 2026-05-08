import tkinter as tk
from tkinter import messagebox
try:
    import ttkbootstrap as ttkb
    from ttkbootstrap.constants import *
    ToplevelBase = ttkb.Toplevel
except ImportError:
    ToplevelBase = tk.Toplevel

from poultry_app.database import db

def check_system_alerts():
    alerts = []
    
    # 1. Check Vaccinations Due Today, Tomorrow, or Overdue
    try:
        from datetime import datetime, date
        today_str = date.today().strftime("%Y-%m-%d")
        
        active_batches = db.fetch_all("SELECT id, chicks, date_in FROM batches WHERE status='active'")
        for b in active_batches:
            bid = b["id"]
            try:
                d_in = datetime.strptime(b["date_in"], "%Y-%m-%d").date()
                day_num = (date.today() - d_in).days + 1
            except Exception: 
                day_num = 1
            
            vacs = db.fetch_all("SELECT vaccine_name, day_num FROM batch_vaccines WHERE batch_id=? AND is_done=0 AND day_num<=?", (bid, day_num + 1))
            for v in vacs:
                if v["day_num"] == day_num:
                    status = "اليوم"
                elif v["day_num"] < day_num:
                    status = f"متأخر منذ {day_num - v['day_num']} يوم"
                else:
                    status = "غداً"
                alerts.append(f"لقاح مستحق ({status}): دفعة {bid} - لقاح {v['vaccine_name']}")
    except Exception as e:
        print("Error checking vaccines:", e)
            
    return alerts

def open_alerts_window(parent):
    alerts = check_system_alerts()
    win = ToplevelBase(parent)
    win.title("🔔 التنبيهات والإشعارات")
    win.geometry("500x400")
    
    if 'ttkb' in globals():
        lbl = ttkb.Label(win, text="قائمة التنبيهات الحالية", font=("Arial", 14, "bold"), bootstyle="primary")
        lbl.pack(pady=10)
    else:
        lbl = tk.Label(win, text="قائمة التنبيهات الحالية", font=("Arial", 14, "bold"))
        lbl.pack(pady=10)
    
    if not alerts:
        if 'ttkb' in globals():
            msg = ttkb.Label(win, text="✅ لا توجد تنبيهات حالية. كل شيء على ما يرام!", font=("Arial", 12), bootstyle="success")
        else:
            msg = tk.Label(win, text="✅ كل شيء على ما يرام", fg="green")
        msg.pack(pady=20)
        return
        
    for a in alerts:
        if 'ttkb' in globals():
            a_lbl = ttkb.Label(win, text="⚠️ " + a, font=("Arial", 11), bootstyle="danger")
        else:
            a_lbl = tk.Label(win, text="⚠️ " + a, fg="red", font=("Arial", 11))
        a_lbl.pack(anchor="e", padx=20, pady=5)
