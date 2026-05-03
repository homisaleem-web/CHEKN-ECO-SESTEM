import logging
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from poultry_app.database import db

logger = logging.getLogger("poultry_app")

try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

def create_standards_window(deps):
    ToplevelBase = deps["ToplevelBase"]
    HAS_TTKB = deps["HAS_TTKB"]
    UIFrame = deps["UIFrame"]
    UILabel = deps["UILabel"]
    UIButton = deps["UIButton"]
    UIEntry = deps["UIEntry"]
    CLR = deps["CLR"]
    FT_TITLE = deps["FT_TITLE"]
    FT_HEADER = deps["FT_HEADER"]
    FT_BODY = deps["FT_BODY"]
    FT_SMALL = deps["FT_SMALL"]
    center_window = deps["center_window"]
    show_success = deps["show_success"]

    class StandardsWindow(ToplevelBase):
        def __init__(self, master):
            super().__init__(master)
            self.title("إدارة المعايير القياسية العالمية")
            self.geometry("800x750")
            center_window(self)
            if not HAS_TTKB:
                self.configure(bg=CLR["bg"])
            self.grab_set()
            self._build()
            self._load_data()

        def _build(self):
            hdr = UIFrame(self, bg=CLR["header"], pady=12)
            hdr.pack(fill="x")
            UILabel(hdr, text="⚙️ المعايير القياسية العالمية للنمو (Ross 308)", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)

            ctrl_frm = UIFrame(self, bg=CLR["bg"], pady=10, padx=10)
            ctrl_frm.pack(fill="x")
            
            UIButton(ctrl_frm, text="📥 استيراد من Excel", font=FT_BODY, command=self._import_excel).pack(side="right", padx=5)
            UIButton(ctrl_frm, text="💾 حفظ التعديلات", font=FT_BODY, bootstyle="success", command=self._save).pack(side="right", padx=5)
            UIButton(ctrl_frm, text="♻️ استعادة الافتراضي", font=FT_BODY, bootstyle="outline-secondary", command=self._reset_defaults).pack(side="left", padx=5)

            # Table Header
            th_frm = UIFrame(self, bg="#eef2f7", pady=5)
            th_frm.pack(fill="x", padx=10)
            UILabel(th_frm, text="اليوم", font=FT_SMALL, width=10).pack(side="right")
            UILabel(th_frm, text="حرارة قياسية", font=FT_SMALL, width=15, fg="#d35400").pack(side="right", padx=5)
            UILabel(th_frm, text="علف قياسي (غ)", font=FT_SMALL, width=15, fg="#2980b9").pack(side="right", padx=5)
            UILabel(th_frm, text="ماء قياسي (لتر/1000)", font=FT_SMALL, width=20, fg="#16a085").pack(side="right", padx=5)

            # Scrollable Area
            canvas_frm = UIFrame(self)
            canvas_frm.pack(fill="both", expand=True, padx=10, pady=5)
            self.canvas = tk.Canvas(canvas_frm, bg=CLR["bg"], highlightthickness=0)
            scrollbar = ttk.Scrollbar(canvas_frm, orient="vertical", command=self.canvas.yview)
            self.scroll_content = UIFrame(self.canvas, bg=CLR["bg"])
            self.scroll_content.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
            self.canvas.create_window((0, 0), window=self.scroll_content, anchor="nw")
            self.canvas.configure(yscrollcommand=scrollbar.set)
            self.canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            self.vars = {}

        def _load_data(self):
            for widget in self.scroll_content.winfo_children():
                widget.destroy()
            
            data = db.get_global_standards()
            self.vars = {}
            for row in data:
                d = row["day_num"]
                row_frm = UIFrame(self.scroll_content, bg=CLR["bg"])
                row_frm.pack(fill="x", pady=1)
                
                UILabel(row_frm, text=f"يوم {d}", font=FT_SMALL, width=10, anchor="e").pack(side="right")
                
                vt = tk.StringVar(value=str(row["temp_std"]))
                vf = tk.StringVar(value=str(row["feed_std"]))
                vw = tk.StringVar(value=str(row["water_std"]))
                
                UIEntry(row_frm, textvariable=vt, width=12, font=FT_SMALL, justify="center").pack(side="right", padx=10)
                UIEntry(row_frm, textvariable=vf, width=12, font=FT_SMALL, justify="center").pack(side="right", padx=10)
                UIEntry(row_frm, textvariable=vw, width=12, font=FT_SMALL, justify="center").pack(side="right", padx=25)
                
                self.vars[d] = {"temp": vt, "feed": vf, "water": vw}

        def _import_excel(self):
            if not HAS_OPENPYXL:
                return messagebox.showerror("خطأ", "مكتبة openpyxl غير مثبتة")
            
            path = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx")])
            if not path:
                return
            
            try:
                wb = openpyxl.load_workbook(path, data_only=True)
                ws = wb.active
                
                new_data = []
                for row in ws.iter_rows(min_row=2, values_only=True):
                    if row[0] is not None:
                        day = int(row[0])
                        temp = float(row[1]) if row[1] is not None else 0
                        feed = float(row[2]) if row[2] is not None else 0
                        water = float(row[3]) if row[3] is not None else 0
                        new_data.append((day, temp, feed, water))
                
                if not new_data:
                    return messagebox.showwarning("تنبيه", "لم يتم العثور على بيانات في الملف")
                
                if messagebox.askyesno("تأكيد", f"تم العثور على {len(new_data)} يوم. هل تريد استبدال المعايير الحالية؟"):
                    db.save_global_standards(new_data)
                    self._load_data()
                    show_success(self, "تم الاستيراد بنجاح")
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل الاستيراد: {str(e)}")

        def _save(self):
            try:
                new_data = []
                for d, v in self.vars.items():
                    new_data.append((d, float(v["temp"].get()), float(v["feed"].get()), float(v["water"].get())))
                
                db.save_global_standards(new_data)
                show_success(self, "تم حفظ التعديلات بنجاح")
            except ValueError:
                messagebox.showerror("خطأ", "يرجى التأكد من أن جميع القيم أرقام صحيحة")

        def _reset_defaults(self):
            if messagebox.askyesno("تأكيد", "هل تريد استعادة المعايير الافتراضية؟"):
                from poultry_app.core import ROSS_DAILY_T, ROSS_DAILY_F, ROSS_DAILY_W
                data = []
                for d in range(1, 66):
                    data.append((d, ROSS_DAILY_T.get(d, 0), ROSS_DAILY_F.get(d, 0), ROSS_DAILY_W.get(d, 0)))
                db.save_global_standards(data)
                self._load_data()

    return StandardsWindow
