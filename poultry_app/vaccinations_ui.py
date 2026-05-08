import tkinter as tk
from tkinter import ttk, messagebox
try:
    import ttkbootstrap as ttkb
    from ttkbootstrap.constants import *
    ToplevelBase = ttkb.Toplevel
except ImportError:
    ToplevelBase = tk.Toplevel

from poultry_app.database import db

class VaccinationScheduleWindow(ToplevelBase):
    def __init__(self, master, batch_id):
        super().__init__(master)
        self.batch_id = batch_id
        self.title("💉 جدول التحصينات للدفعة")
        self.geometry("600x500")
        self.grab_set()
        
        self.vaccines = []
        self._build_ui()
        self._load_data()
        
    def _build_ui(self):
        f1 = tk.Frame(self, padx=10, pady=10)
        f1.pack(fill="x")
        
        tk.Label(f1, text="اسم اللقاح:").grid(row=0, column=0, padx=5)
        self.v_name = tk.StringVar()
        tk.Entry(f1, textvariable=self.v_name, width=20).grid(row=0, column=1, padx=5)
        
        tk.Label(f1, text="عمر التحصين (بالأيام):").grid(row=0, column=2, padx=5)
        self.v_day = tk.StringVar()
        tk.Entry(f1, textvariable=self.v_day, width=10).grid(row=0, column=3, padx=5)
        
        tk.Button(f1, text="إضافة / حفظ", command=self._add_vaccine, bg="#4CAF50", fg="white").grid(row=0, column=4, padx=10)
        
        f2 = tk.Frame(self, padx=10, pady=10)
        f2.pack(fill="both", expand=True)
        
        cols = ("ID", "يوم العمر", "اللقاح", "الحالة")
        self.tv = ttk.Treeview(f2, columns=cols, show="headings")
        self.tv.heading("ID", text="ID")
        self.tv.heading("يوم العمر", text="يوم العمر")
        self.tv.heading("اللقاح", text="اللقاح")
        self.tv.heading("الحالة", text="الحالة")
        
        self.tv.column("ID", width=0, stretch=False)
        self.tv.column("يوم العمر", width=100, anchor="center")
        self.tv.column("اللقاح", width=250, anchor="center")
        self.tv.column("الحالة", width=100, anchor="center")
        
        self.tv.pack(fill="both", expand=True, side="left")
        
        btn_f = tk.Frame(self, padx=10, pady=10)
        btn_f.pack(fill="x")
        
        tk.Button(btn_f, text="✅ تحديد كمنجز", command=self._mark_done, bg="#2196F3", fg="white").pack(side="right", padx=5)
        tk.Button(btn_f, text="🗑 حذف اللقاح", command=self._delete_vaccine, bg="#F44336", fg="white").pack(side="right", padx=5)

    def _load_data(self):
        for item in self.tv.get_children():
            self.tv.delete(item)
        
        vacs = db.fetch_all("SELECT * FROM batch_vaccines WHERE batch_id=? ORDER BY day_num", (self.batch_id,))
        for v in vacs:
            status = "✅ منجز" if v["is_done"] else "⏳ بانتظار التحصين"
            self.tv.insert("", "end", values=(v["id"], v["day_num"], v["vaccine_name"], status))
            
    def _add_vaccine(self):
        name = self.v_name.get().strip()
        day_str = self.v_day.get().strip()
        
        if not name or not day_str:
            return messagebox.showwarning("تنبيه", "الرجاء إدخال اسم اللقاح وعمر التحصين")
            
        try:
            day_num = int(day_str)
        except:
            return messagebox.showwarning("تنبيه", "يوم العمر يجب أن يكون رقماً")
            
        db.execute("INSERT INTO batch_vaccines (batch_id, day_num, vaccine_name) VALUES (?, ?, ?)", 
                   (self.batch_id, day_num, name))
                   
        self.v_name.set("")
        self.v_day.set("")
        self._load_data()
        messagebox.showinfo("تم", "تمت إضافة اللقاح للجدول بنجاح")
        
    def _mark_done(self):
        sel = self.tv.selection()
        if not sel: return
        item = self.tv.item(sel[0])
        vid = item["values"][0]
        db.execute("UPDATE batch_vaccines SET is_done=1 WHERE id=?", (vid,))
        self._load_data()
        
    def _delete_vaccine(self):
        sel = self.tv.selection()
        if not sel: return
        if messagebox.askyesno("تأكيد", "هل أنت متأكد من حذف هذا اللقاح؟"):
            item = self.tv.item(sel[0])
            vid = item["values"][0]
            db.execute("DELETE FROM batch_vaccines WHERE id=?", (vid,))
            self._load_data()
