import logging
import os
import tkinter as tk
from datetime import date, datetime, timedelta
from tkinter import filedialog, messagebox, ttk

from poultry_app.contracts_logic import build_contract_info_text, evaluate_partner_contract
from poultry_app.database import db

logger = logging.getLogger("poultry_app")

try:
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    HAS_OPENPYXL = True
except ImportError:
    openpyxl = None
    Alignment = Font = PatternFill = get_column_letter = None
    HAS_OPENPYXL = False

try:
    from fpdf import FPDF
    HAS_FPDF = True
except ImportError:
    FPDF = None
    HAS_FPDF = False


def create_batch_form_window(deps):
    ToplevelBase = deps["ToplevelBase"]
    HAS_TTKB = deps["HAS_TTKB"]
    UIFrame = deps["UIFrame"]
    UILabel = deps["UILabel"]
    UIButton = deps["UIButton"]
    UIEntry = deps["UIEntry"]
    UILabelFrame = deps["UILabelFrame"]
    CLR = deps["CLR"]
    FT_TITLE = deps["FT_TITLE"]
    FT_HEADER = deps["FT_HEADER"]
    FT_BODY = deps["FT_BODY"]
    FT_SMALL = deps["FT_SMALL"]
    FT_TINY = deps["FT_TINY"]
    center_window = deps["center_window"]
    bind_date_entry = deps["bind_date_entry"]
    bind_numeric_entry = deps["bind_numeric_entry"]
    parse_iso_date = deps["parse_iso_date"]
    fmt_num = deps["fmt_num"]
    show_success = deps["show_success"]
    prepare_text = deps["prepare_text"]
    BASE_DIR = deps["BASE_DIR"]
    DailyRecordsWindow = deps["DailyRecordsWindow"]
    check_and_send_smart_alert = deps["check_and_send_smart_alert"]

    class BatchForm(ToplevelBase):
        def __init__(self, master, batch_id=None, on_save=None):
            super().__init__(master)
            self.batch_id = batch_id
            self.on_save  = on_save
            self.title("إدخال دفعة جديدة" if not batch_id else "تعديل دفعة")
            self.geometry("1250x820")
            if not HAS_TTKB: self.configure(bg=CLR["bg"])
            self.resizable(True, True)
            self.grab_set()
    
            self._vars = {}
            self._farm_sales = []
            self._market_sales = []
            self.is_batch_closed = False
            self._build_ui()
            if batch_id: self._load_batch()
            center_window(self)
    
        def _build_ui(self):
            hdr = UIFrame(self, bg=CLR["header"], pady=12)
            hdr.pack(fill="x")
            UILabel(hdr, text="الملف المالي للدفعة", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)
    
            summary_frm = UIFrame(self, bg=CLR["info_bg"], pady=8, padx=14)
            summary_frm.pack(fill="x", padx=10, pady=(10, 0))
            self.lbl_batch_summary = UILabel(summary_frm, text="دفعة جديدة", font=FT_HEADER, bg=CLR["info_bg"], fg=CLR["header"])
            self.lbl_batch_summary.pack(side="right")
            self.lbl_batch_finance = UILabel(summary_frm, text="التكلفة 0 | الإيراد 0 | الصافي 0", font=FT_SMALL, bg=CLR["info_bg"], fg=CLR["text2"])
            self.lbl_batch_finance.pack(side="left")
    
            nav_frm = UIFrame(self, bg=CLR["bg"], pady=6)
            nav_frm.pack(fill="x", padx=10, pady=(8, 0))
            self.tab_nav_buttons = {}
    
            btn_frm = UIFrame(self, bg=CLR["bg"], pady=10)
            btn_frm.pack(side="bottom", fill="x")
            UIButton(btn_frm, text="💾 حفظ الدفعة", font=FT_HEADER, bg=CLR["nav"], fg="white", padx=30, pady=8, cursor="hand2", relief="flat", command=self._save).pack(side="right", padx=20)
            if self.batch_id:
                from poultry_app.vaccinations_ui import VaccinationScheduleWindow
                UIButton(btn_frm, text="💉 التحصينات", font=FT_BODY, bg="#e1f5fe", fg="#0277bd", padx=10, pady=8, cursor="hand2", relief="flat", bd=1, command=lambda: VaccinationScheduleWindow(self, self.batch_id)).pack(side="right", padx=4)
                UIButton(btn_frm, text="📅 السجلات اليومية", font=FT_BODY, bg=CLR["daily_bg"], fg=CLR["accent"], padx=20, pady=8, cursor="hand2", relief="flat", bd=1, command=self._open_daily).pack(side="right", padx=4)
                self.btn_close_toggle = UIButton(btn_frm, text="🔒 إقفال الدفعة", font=FT_BODY, bg="#ffecb3", fg="#5d4037", padx=20, pady=8, cursor="hand2", relief="flat", bd=1, command=self._toggle_batch_lock)
                self.btn_close_toggle.pack(side="right", padx=4)
            UIButton(btn_frm, text="إلغاء وإغلاق", font=FT_BODY, bg="#e0e0e0", fg=CLR["text"], padx=20, pady=8, cursor="hand2", relief="solid", bd=1, command=self.destroy).pack(side="left", padx=20)
    
            style = ttk.Style()
            if not HAS_TTKB: style.theme_use('default')
            style.configure('TNotebook.Tab', font=FT_HEADER, padding=[15, 5])
    
            self.notebook = ttk.Notebook(self)
            self.notebook.pack(side="top", fill="both", expand=True, padx=10, pady=10)
    
            self.tab_basic   = UIFrame(self.notebook, bg=CLR["bg"], padx=20, pady=20)
            self.tab_costs   = UIFrame(self.notebook, bg=CLR["bg"], padx=20, pady=10)
            self.tab_sales   = UIFrame(self.notebook, bg=CLR["bg"], padx=20, pady=10)
            self.tab_results = UIFrame(self.notebook, bg=CLR["bg"], padx=20, pady=20)
    
            self.notebook.add(self.tab_basic,   text="📋 البيانات الأساسية")
            self.notebook.add(self.tab_costs,   text="💰 سجل التكاليف")
            self.notebook.add(self.tab_sales,   text="📈 سجل المبيعات")
            self.notebook.add(self.tab_results, text="📊 الخلاصة والنتائج")
    
            for idx, txt in enumerate(["📋 البيانات الأساسية", "💰 سجل التكاليف", "📈 سجل المبيعات", "📊 الخلاصة والنتائج"]):
                btn = UIButton(nav_frm, text=txt, font=FT_SMALL, cursor="hand2",
                               command=lambda i=idx: self._select_batch_tab(i))
                btn.pack(side="right", padx=4)
                self.tab_nav_buttons[idx] = btn
    
            self._build_basic_tab(self.tab_basic)
            self._build_costs_tab(self.tab_costs)
            self._build_sales_tab(self.tab_sales)
            self._build_results_tab(self.tab_results)
            if self._vars.get("batch_num"):
                self._vars["batch_num"].trace_add("write", lambda *a: self._update_batch_header_summary())
            self.notebook.bind("<<NotebookTabChanged>>", self._on_batch_tab_changed)
            self._update_batch_header_summary()
            self._sync_batch_tab_buttons()
    
        def _select_batch_tab(self, index):
            self.notebook.select(index)
            self._sync_batch_tab_buttons()
    
        def _on_batch_tab_changed(self, event=None):
            self._sync_batch_tab_buttons()
    
        def _sync_batch_tab_buttons(self):
            try:
                current_index = self.notebook.index(self.notebook.select())
            except Exception:
                current_index = 0
            for idx, btn in self.tab_nav_buttons.items():
                if HAS_TTKB:
                    btn.configure(bootstyle="primary" if idx == current_index else "secondary")
                else:
                    btn.configure(bg=CLR["nav"] if idx == current_index else "#e0e6ed",
                                  fg="white" if idx == current_index else CLR["text"])
    
        def _update_batch_header_summary(self):
            curr = db.get_setting("currency", "ريال")
            wh_name = self.wh_var.get().strip() if hasattr(self, "wh_var") else ""
            batch_num = self._vars.get("batch_num").get().strip() if self._vars.get("batch_num") else ""
            days = self._vars.get("days").get().strip() if self._vars.get("days") else ""
            total_cost_text = self.lbl_total_cost.cget("text") if hasattr(self, "lbl_total_cost") else f"0 {curr}"
            total_rev_text = self.lbl_total_rev.cget("text") if hasattr(self, "lbl_total_rev") else f"0 {curr}"
            net_text = self.lbl_net.cget("text") if hasattr(self, "lbl_net") else f"0 {curr}"
    
            parts = []
            if wh_name:
                parts.append(f"العنبر: {wh_name}")
            if batch_num:
                parts.append(f"الدفعة: {batch_num}")
            if days:
                parts.append(f"الأيام: {days}")
            status_text = " (مغلقة 🔒)" if self.is_batch_closed else ""
            self.lbl_batch_summary.config(text=" | ".join(parts) + status_text if parts else "دفعة جديدة" + status_text)
            self.lbl_batch_finance.config(text=f"التكلفة {total_cost_text} | الإيراد {total_rev_text} | الصافي {net_text}")
    
        def _suggest_batch_num(self):
            """اقتراح رقم دفعة تلقائي بصيغة: 2026-001 لكل عنبر على حده"""
            try:
                fy = int(self.v_fiscal_year.get())
            except ValueError:
                fy = date.today().year
    
            wh_name = self.wh_var.get().strip()
            if not wh_name:
                # إذا لم يتم اختيار عنبر، نترك الترقيم مفتوحاً أو نستخدم التنسيق الأساسي
                self._vars["batch_num"].set(f"{fy}-???")
                return
    
            # جلب ID العنبر المختار
            wh = db.fetch_one("SELECT id FROM warehouses WHERE name=?", (wh_name,))
            if not wh:
                # إذا كان عنبراً جديداً لم يُحفظ بعد في الدفعة
                self._vars["batch_num"].set(f"{fy}-001")
                return
    
            # عدد الدفعات لهذا العنبر في هذه السنة المالية (باستثناء الدفعة الحالية عند التعديل)
            row = db.fetch_one(
                "SELECT COUNT(*) AS c FROM batches WHERE fiscal_year=? AND warehouse_id=? AND id!=?",
                (fy, wh["id"], self.batch_id or 0))
            count = (row["c"] if row else 0) + 1
            suggested = f"{fy}-{count:03d}"
            self._vars["batch_num"].set(suggested)
    
        def _open_daily(self):
            if not self.batch_id: return
            batch = db.fetch_one("SELECT * FROM v_batches WHERE id=?", (self.batch_id,))
            if batch:
                DailyRecordsWindow(self, self.batch_id, dict(batch))
                # إعادة تحميل بيانات الدفعة لتحديث إجمالي النافق والإحصائيات الأخرى
                self._load_batch()

        def _toggle_batch_lock(self):
            if not self.batch_id: return
            if not self.is_batch_closed:
                if messagebox.askyesno("تأكيد الإقفال", "هل أنت متأكد من إقفال هذه الدفعة؟\nسيتم منع أي تعديلات إضافية.", parent=self):
                    db.close_batch(self.batch_id)
                    show_success(self, "تم إقفال الدفعة بنجاح")
                    self._load_batch()
            else:
                if messagebox.askyesno("إعادة فتح", "هل تريد إعادة فتح هذه الدفعة للتعديل؟", parent=self):
                    db.reopen_batch(self.batch_id)
                    show_success(self, "تم إعادة فتح الدفعة")
                    self._load_batch()
    
        def _build_basic_tab(self, F):
            def _l_e(txt, key, r, c, w=16, ro=False):
                UILabel(F, text=txt, font=FT_SMALL, bg=CLR["bg"], fg=CLR["text2"]).grid(row=r, column=c, sticky="e", padx=(8,2), pady=8)
                v = tk.StringVar()
                self._vars[key] = v
                st = "readonly" if ro else "normal"
                bg_c = "#e9ecef" if ro else CLR["white"]
                e = UIEntry(F, textvariable=v, width=w, font=FT_BODY, state=st, bg=bg_c, relief="solid")
                e.grid(row=r, column=c+1, sticky="ew", padx=(2,12), pady=8)
                e.configure(justify="right")
                if not ro:
                    if key in {"date_in", "date_out"}:
                        bind_date_entry(e)
                    elif key != "batch_num":
                        bind_numeric_entry(e)
                if not ro: v.trace_add("write", lambda *a: self._auto_calc())
    
            UILabel(F, text="اسم العنبر *", font=FT_SMALL, bg=CLR["bg"], fg=CLR["text2"]).grid(row=0, column=0, sticky="e", padx=(8,2), pady=10)
            
            wh_frm = UIFrame(F, bg=CLR["bg"])
            wh_frm.grid(row=0, column=1, sticky="ew", padx=(0,20), pady=10)
            self.wh_var = tk.StringVar()
            self.wh_var.trace_add("write", lambda *a: self._update_contract_warning())
            self.wh_combo = ttk.Combobox(wh_frm, textvariable=self.wh_var, width=18, font=FT_BODY)
            self.wh_combo["values"] = [r["name"] for r in db.fetch_all("SELECT name FROM warehouses ORDER BY name")]
            self.wh_combo.pack(side="right", fill="x", expand=True)
            self.wh_combo.bind("<<ComboboxSelected>>", lambda e: [self._suggest_batch_num(), self._update_batch_header_summary(), self._update_contract_warning()])
            UIButton(wh_frm, text="🗑", font=FT_SMALL, cursor="hand2", command=self._delete_selected_wh).pack(side="left", padx=5)
    
            _l_e("رقم الدفعة", "batch_num", 0, 2)
    
            # ── السنة المالية بجانب رقم الدفعة ──
            UILabel(F, text="السنة المالية:", font=FT_SMALL, bg=CLR["bg"], fg=CLR["text2"]).grid(
                row=0, column=4, sticky="e", padx=(8,2), pady=10)
            self.v_fiscal_year = tk.StringVar(value=str(date.today().year))
            fy_vals = [str(y) for y in range(date.today().year + 2, date.today().year - 6, -1)]
            self.fy_combo = ttk.Combobox(F, textvariable=self.v_fiscal_year,
                                          values=fy_vals, width=7, font=FT_BODY)
            self.fy_combo.grid(row=0, column=5, sticky="w", padx=(2,4), pady=10)
            self.fy_combo.bind("<<ComboboxSelected>>", lambda e: self._suggest_batch_num())
            UIButton(F, text="↺ ترقيم تلقائي", font=FT_TINY, padx=6, cursor="hand2",
                     command=self._suggest_batch_num).grid(row=0, column=6, padx=(0,8), pady=10)
    
            _l_e("تاريخ الدخول *", "date_in", 1, 0)
            _l_e("تاريخ الخروج", "date_out", 1, 2)
            _l_e("عدد الأيام", "days", 1, 4, 10, ro=True)
            _l_e("عدد الكتاكيت المستلمة *", "chicks", 2, 0)
            _l_e("إجمالي قيمة الكتاكيت", "chick_val", 2, 2)
            _l_e("متوسط وزن الطائر (كجم)", "avg_weight", 3, 0)
            _l_e("معدل التحويل (FCR)", "fcr", 3, 2, 16, ro=True)
    
        def _delete_selected_wh(self):
            if self.is_batch_closed:
                return messagebox.showwarning("تنبيه", "الدفعة مقفلة ولا يمكن التعديل.", parent=self)
            wh_name = self.wh_var.get().strip()
            if not wh_name: return messagebox.showwarning("تنبيه", "اختر عنبراً أولاً لحذفه", parent=self)
            wh = db.fetch_one("SELECT id FROM warehouses WHERE name=?", (wh_name,))
            if not wh: return
            cnt = db.fetch_one("SELECT COUNT(*) AS c FROM batches WHERE warehouse_id=?", (wh["id"],))["c"]
            if cnt > 0:
                return messagebox.showerror("خطأ", f"لا يمكن حذف العنبر لأنه مرتبط بـ {cnt} دفعة", parent=self)
            if messagebox.askyesno("تأكيد", f"حذف العنبر '{wh_name}' نهائياً؟", parent=self):
                db.execute("DELETE FROM warehouses WHERE id=?", (wh["id"],))
                self.wh_combo["values"] = [r["name"] for r in db.fetch_all("SELECT name FROM warehouses ORDER BY name")]
                self.wh_var.set("")
                if hasattr(self.master, '_load_batches'):
                    self.master._load_batches()
                show_success(self, "تم حذف العنبر بنجاح", status_message=f"تم حذف العنبر {wh_name}")
    
        def _build_costs_tab(self, F):
            """
            يبني تبويب التكاليف ديناميكياً من جدول cost_types في قاعدة البيانات.
            أي تغيير في إدارة التكاليف ينعكس فوراً عند فتح نافذة دفعة جديدة.
            """
            v = self._vars
            # تنظيف محتوى التبويب (في حال إعادة البناء)
            for widget in F.winfo_children():
                widget.destroy()
    
            # جلب أنواع التكاليف النشطة من قاعدة البيانات
            active_costs = db.get_cost_types(active_only=True)
    
            # بناء قائمة الحقول: الثابتة (كمية+قيمة) + الديناميكية
            cost_fields = []
            STATIC_QTY = {
                "feed_val":    ("feed_qty",    "علف—كمية(طن)"),
                "sawdust_val": ("sawdust_qty", "نشارة—كمية"),
                "gas_val":     ("gas_qty",     "غاز—كمية"),
            }
            shown_qty_keys = set()
    
            for ct in active_costs:
                code = ct["code"]
                if code == "chick_val": continue  # موجود مسبقاً في البيانات الأساسية
                # إذا كان له كمية ثابتة مرتبطة أضفها أولاً
                if code in STATIC_QTY:
                    qty_key, qty_lbl = STATIC_QTY[code]
                    if qty_key not in shown_qty_keys:
                        cost_fields.append((qty_key, qty_lbl))
                        shown_qty_keys.add(qty_key)
                cost_fields.append((code, ct["name_ar"]))
    
            # إضافة أعمدة الكمية الباقية إذا لم تُعرض
            for qty_key, qty_lbl in [("feed_qty","علف—كمية(طن)"),("sawdust_qty","نشارة—كمية"),("gas_qty","غاز—كمية")]:
                if qty_key not in shown_qty_keys:
                    cost_fields.insert(0, (qty_key, qty_lbl))
    
            row, col = 0, 0
            for i, (key, lbl) in enumerate(cost_fields):
                if i > 0 and i % 3 == 0: row += 1; col = 0
                UILabel(F, text=lbl, font=FT_SMALL, bg=CLR["bg"], fg=CLR["text2"]).grid(
                    row=row, column=col, sticky="e", padx=(8,2), pady=6)
                if key not in v:
                    v[key] = tk.StringVar()
                e = UIEntry(F, textvariable=v[key], width=16, font=FT_BODY,
                            relief="solid", highlightthickness=1, highlightbackground=CLR["border"])
                e.grid(row=row, column=col+1, sticky="ew", padx=(0,20), pady=6)
                e.configure(justify="right")
                bind_numeric_entry(e)
                v[key].trace_add("write", lambda *a: self._auto_calc())
                col += 2
    
            frm_tc = UIFrame(F, bg=CLR["loss_bg"], pady=8, padx=15, bd=1, relief="solid")
            frm_tc.grid(row=row+1, column=0, columnspan=6, sticky="ew", pady=(20,0))
            UILabel(frm_tc, text="إجمالي التكاليف والمصروفات:", font=FT_HEADER,
                    bg=CLR["loss_bg"], fg=CLR["loss"]).pack(side="right")
            self.lbl_total_cost = UILabel(frm_tc, text="0", font=("Arial",16,"bold"),
                                           bg=CLR["loss_bg"], fg=CLR["loss"])
            self.lbl_total_cost.pack(side="right", padx=15)
    
            self.contract_info_frm = UIFrame(F, bg=CLR["warn_bg"], pady=8, padx=15, bd=1, relief="solid")
            self.contract_info_frm.grid(row=row+2, column=0, columnspan=6, sticky="ew", pady=(10,0))
            self.lbl_contract_info = UILabel(self.contract_info_frm, text="العقود: لا يوجد عقد مرتبط حاليًا", font=FT_SMALL, bg=CLR["warn_bg"], fg=CLR["warn"])
            self.lbl_contract_info.pack(side="right")
            self.lbl_contract_alert = UILabel(self.contract_info_frm, text="", font=FT_SMALL, bg=CLR["warn_bg"], fg=CLR["loss"])
            self.lbl_contract_alert.pack(side="left")
    
        def _build_sales_tab(self, F):
            canvas = tk.Canvas(F, bg=CLR["bg"], highlightthickness=0)
            v_scroll = ttk.Scrollbar(F, orient="vertical", command=canvas.yview)
            scroll_frm = UIFrame(canvas, bg=CLR["bg"])
            canvas.configure(yscrollcommand=v_scroll.set)
            canvas.pack(side="right", fill="both", expand=True)
            v_scroll.pack(side="left", fill="y")
            
            # إنشاء نافذة الإطار داخل الكانفاس بدون عرض ثابت
            inner_id = canvas.create_window((0,0), window=scroll_frm, anchor="nw")
    
            def _on_cfg(e):
                # تحديث منطقة التمرير
                canvas.configure(scrollregion=canvas.bbox("all"))
                # تحديث عرض الإطار الداخلي ليطابق عرض الكانفاس (يساعد في التوسيط)
                canvas.itemconfig(inner_id, width=e.width)
                
            canvas.bind("<Configure>", _on_cfg)
    
            sales_summary = UIFrame(scroll_frm, bg=CLR["info_bg"], pady=10, padx=14, relief="solid", bd=1)
            sales_summary.pack(fill="x", pady=(0, 15), padx=20)
            self.lbl_sales_overview = UILabel(
                sales_summary,
                text="مبيعات العنبر: 0 طائر | 0 ريال   |   مبيعات السوق: 0 طائر | 0 ريال",
                font=FT_BODY,
                bg=CLR["info_bg"],
                fg=CLR["header"],
            )
            self.lbl_sales_overview.pack(side="right")
            self.lbl_sales_available = UILabel(
                sales_summary,
                text="المتاح للبيع: 0 طائر",
                font=FT_HEADER,
                bg=CLR["info_bg"],
                fg=CLR["accent"],
            )
            self.lbl_sales_available.pack(side="left")
    
            f_frm = UILabelFrame(scroll_frm, text="🐓 بيان مبيعات العنبر", font=FT_HEADER, bg=CLR["bg"], fg=CLR["nav"], padx=10, pady=10)
            f_frm.pack(fill="x", pady=(0,15), padx=20)
    
            inp_f = UIFrame(f_frm, bg=CLR["bg"])
            inp_f.pack(fill="x", pady=5)
    
            # الحقول المشتركة
            UILabel(inp_f, text="تاريخ البيع:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=0, padx=2, pady=2)
            self.v_fs_date = tk.StringVar(value=date.today().isoformat())
            e_fs_date = UIEntry(inp_f, textvariable=self.v_fs_date, width=12, font=FT_BODY, relief="solid")
            e_fs_date.grid(row=0,column=1, padx=2, pady=2)
            bind_date_entry(e_fs_date)
    
            UILabel(inp_f, text="النوع:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=2, padx=2, pady=2)
            self.v_fs_type = tk.StringVar(value="آجل")
            cbo_type = ttk.Combobox(inp_f, textvariable=self.v_fs_type, values=["آجل", "نقداً"], width=8, font=FT_BODY, state="readonly")
            cbo_type.grid(row=0,column=3, padx=2, pady=2)
    
            UILabel(inp_f, text="اسم العميل:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=4, padx=2, pady=2)
            self.v_fs_cust = tk.StringVar()
            UIEntry(inp_f, textvariable=self.v_fs_cust, width=18, font=FT_BODY, relief="solid").grid(row=0,column=5, padx=2, pady=2)
    
            UILabel(inp_f, text="رقم الفاتورة:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1,column=0, padx=2, pady=2)
            self.v_fs_inv = tk.StringVar()
            UIEntry(inp_f, textvariable=self.v_fs_inv, width=12, font=FT_BODY, relief="solid").grid(row=1,column=1, padx=2, pady=2)
    
            UILabel(inp_f, text="سند إخراج:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1,column=2, padx=2, pady=2)
            self.v_fs_deliv = tk.StringVar()
            UIEntry(inp_f, textvariable=self.v_fs_deliv, width=8, font=FT_BODY, relief="solid").grid(row=1,column=3, padx=2, pady=2)
    
            self.v_fs_qty1 = tk.StringVar()
            self.v_fs_price1 = tk.StringVar()
            self.v_fs_total1 = tk.StringVar()
            self.v_fs_qty2 = tk.StringVar()
            self.v_fs_price2 = tk.StringVar()
            self.v_fs_total2 = tk.StringVar()
            self.v_fs_qty3 = tk.StringVar()
            self.v_fs_price3 = tk.StringVar()
            self.v_fs_total3 = tk.StringVar()
    
            def _make_auto_calc(qty_var, price_var, total_var):
                """ربط تلقائي: عند تغيير الكمية أو السعر يُحسب الإجمالي، وعند تغيير الإجمالي يُحسب السعر"""
                _updating = [False]
                def _on_qty_or_price(*_):
                    if _updating[0]: return
                    try:
                        q = int(qty_var.get() or 0)
                        p = float(price_var.get() or 0)
                        if q > 0 and p > 0:
                            _updating[0] = True
                            total_var.set(f"{q * p:.0f}")
                            _updating[0] = False
                    except ValueError: pass
                def _on_total(*_):
                    if _updating[0]: return
                    try:
                        q = int(qty_var.get() or 0)
                        t = float(total_var.get() or 0)
                        if q > 0 and t > 0:
                            _updating[0] = True
                            price_var.set(f"{t / q:.2f}")
                            _updating[0] = False
                    except ValueError: pass
                qty_var.trace_add("write", _on_qty_or_price)
                price_var.trace_add("write", _on_qty_or_price)
                total_var.trace_add("write", _on_total)

            for row_idx, (qty_var, price_var, total_var, label_no) in enumerate([
                (self.v_fs_qty1, self.v_fs_price1, self.v_fs_total1, "1"),
                (self.v_fs_qty2, self.v_fs_price2, self.v_fs_total2, "2"),
                (self.v_fs_qty3, self.v_fs_price3, self.v_fs_total3, "3"),
            ], start=2):
                UILabel(inp_f, text=f"كمية {label_no}:", font=FT_SMALL, bg=CLR["bg"]).grid(row=row_idx, column=0, padx=2, pady=2)
                qty_entry = UIEntry(inp_f, textvariable=qty_var, width=12, font=FT_BODY, justify="right", relief="solid")
                qty_entry.grid(row=row_idx, column=1, padx=2, pady=2)
                bind_numeric_entry(qty_entry, allow_float=False)
    
                UILabel(inp_f, text=f"سعر {label_no}:", font=FT_SMALL, bg=CLR["bg"]).grid(row=row_idx, column=2, padx=2, pady=2)
                price_entry = UIEntry(inp_f, textvariable=price_var, width=15, font=FT_BODY, justify="right", relief="solid")
                price_entry.grid(row=row_idx, column=3, padx=2, pady=2)
                bind_numeric_entry(price_entry)

                UILabel(inp_f, text=f"إجمالي {label_no}:", font=FT_SMALL, bg=CLR["bg"]).grid(row=row_idx, column=4, padx=2, pady=2)
                total_entry = UIEntry(inp_f, textvariable=total_var, width=15, font=FT_BODY, justify="right", relief="solid", bg="#fffde7")
                total_entry.grid(row=row_idx, column=5, padx=2, pady=2)
                bind_numeric_entry(total_entry)
                _make_auto_calc(qty_var, price_var, total_var)
    
            self.lbl_farm_hint = UILabel(
                inp_f,
                text="💡 أدخل الإجمالي مباشرة إذا كان السعر كسرياً\n(مثال: 3 حبات بـ 2500 ريال)",
                font=FT_TINY,
                bg=CLR["bg"],
                fg="#1565c0",
            )
            self.lbl_farm_hint.grid(row=5, column=0, columnspan=6, sticky="e", padx=2, pady=2)
    
            btn_f_frm = UIFrame(f_frm, bg=CLR["bg"])
            btn_f_frm.pack(fill="x", pady=(8,0))
    
            UIButton(btn_f_frm, text="➕ إضافة", font=FT_BODY, bg=CLR["nav"], fg="white", relief="flat", cursor="hand2", command=self._add_farm_sale).pack(side="right", padx=4)
            UIButton(btn_f_frm, text="✏️ تعديل", font=FT_BODY, relief="flat", cursor="hand2", command=self._edit_farm_sale).pack(side="right", padx=4)
            UIButton(btn_f_frm, text="🗑 حذف", font=FT_BODY, bg=CLR["loss_bg"], fg=CLR["loss"], relief="flat", cursor="hand2", command=self._del_farm_sale).pack(side="right", padx=4)
            UIButton(btn_f_frm, text="↺ تفريغ", font=FT_BODY, relief="flat", cursor="hand2", command=self._clear_farm_sale_form).pack(side="right", padx=4)
    
            f_cols = ("م", "تاريخ البيع", "نوع البيع", "اسم العميل", "رقم الفاتورة", "سند الإخراج", "الكمية", "السعر", "الإجمالي")
            self.tv_farm = ttk.Treeview(f_frm, columns=f_cols, show="headings", selectmode="browse", height=8)
            widths_f = [35, 100, 70, 160, 90, 80, 70, 70, 90]
            for c, w in zip(f_cols, widths_f):
                self.tv_farm.heading(c, text=c, anchor="center")
                self.tv_farm.column(c, width=w, anchor="center")
            self.tv_farm.tag_configure("selected_row", background="#e8f4ff")
            self.tv_farm.bind("<<TreeviewSelect>>", lambda e: self._highlight_selected_sales_rows())
            self.tv_farm.pack(fill="both", expand=True, pady=5)
    
            sum_f = UIFrame(f_frm, bg=CLR["profit_bg"], pady=5, padx=15)
            sum_f.pack(fill="x")
            self.lbl_cust_tot = UILabel(sum_f, text="إجمالي مبيعات العنبر: 0 طائر | 0", font=FT_BODY, bg=CLR["profit_bg"], fg=CLR["profit"])
            self.lbl_cust_tot.pack(side="right")
    
            m_frm = UILabelFrame(scroll_frm, text="🏢 بيان مبيعات السوق (المكاتب)", font=FT_HEADER, bg=CLR["bg"], fg=CLR["accent"], padx=10, pady=10)
            m_frm.pack(fill="x", pady=15, padx=20)
    
            inp_m = UIFrame(m_frm, bg=CLR["bg"])
            inp_m.pack(fill="x", pady=5)
            
            UILabel(inp_m, text="تاريخ البيع:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=0, padx=2, pady=2)
            self.v_ms_date = tk.StringVar(value=date.today().isoformat())
            e_ms_date = UIEntry(inp_m, textvariable=self.v_ms_date, width=12, font=FT_BODY, relief="solid")
            e_ms_date.grid(row=0,column=1, padx=2, pady=2)
            bind_date_entry(e_ms_date)
    
            UILabel(inp_m, text="المكتب:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=2, padx=2, pady=2)
            self.v_ms_office = tk.StringVar()
            UIEntry(inp_m, textvariable=self.v_ms_office, width=15, font=FT_BODY, relief="solid").grid(row=0,column=3, padx=2, pady=2)
    
            UILabel(inp_m, text="رقم الفاتورة:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=4, padx=2, pady=2)
            self.v_ms_inv = tk.StringVar()
            UIEntry(inp_m, textvariable=self.v_ms_inv, width=12, font=FT_BODY, relief="solid").grid(row=0,column=5, padx=2, pady=2)
    
            UILabel(inp_m, text="الكمية:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1,column=0, padx=2, pady=2)
            self.v_ms_qty = tk.StringVar()
            e_ms_qty = UIEntry(inp_m, textvariable=self.v_ms_qty, width=12, font=FT_BODY, justify="right", relief="solid")
            e_ms_qty.grid(row=1,column=1, padx=2, pady=2)
            bind_numeric_entry(e_ms_qty, allow_float=False)
    
            UILabel(inp_m, text="الوفيات:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1,column=2, padx=2, pady=2)
            self.v_ms_dead = tk.StringVar(value="0")
            e_ms_dead = UIEntry(inp_m, textvariable=self.v_ms_dead, width=15, font=FT_BODY, justify="right", relief="solid")
            e_ms_dead.grid(row=1,column=3, padx=2, pady=2)
            bind_numeric_entry(e_ms_dead, allow_float=False)
    
            UILabel(inp_m, text="صافي الفاتورة:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1,column=4, padx=2, pady=2)
            self.v_ms_net = tk.StringVar()
            e_ms_net = UIEntry(inp_m, textvariable=self.v_ms_net, width=12, font=FT_BODY, justify="right", relief="solid")
            e_ms_net.grid(row=1,column=5, padx=2, pady=2)
            bind_numeric_entry(e_ms_net)
    
            btn_m_frm = UIFrame(inp_m, bg=CLR["bg"])
            btn_m_frm.grid(row=2, column=0, columnspan=6, sticky="w", pady=(8,0))
            UIButton(btn_m_frm, text="➕ إضافة", font=FT_BODY, bg=CLR["nav"], fg="white", relief="flat", cursor="hand2", command=self._add_market_sale).pack(side="right", padx=4)
            UIButton(btn_m_frm, text="✏️ تعديل", font=FT_BODY, relief="flat", cursor="hand2", command=self._edit_market_sale).pack(side="right", padx=4)
            UIButton(btn_m_frm, text="🗑 حذف", font=FT_BODY, bg=CLR["loss_bg"], fg=CLR["loss"], relief="flat", cursor="hand2", command=self._del_market_sale).pack(side="right", padx=4)
            UIButton(btn_m_frm, text="↺ تفريغ", font=FT_BODY, relief="flat", cursor="hand2", command=self._clear_market_sale_form).pack(side="right", padx=4)
    
            m_cols = ("م", "تاريخ البيع", "مكتب التسويق", "الكمية", "الوفيات", "المباع", "صافي الفاتورة", "رقم الفاتورة")
            self.tv_mkt = ttk.Treeview(m_frm, columns=m_cols, show="headings", selectmode="browse", height=6)
            widths_m = [35, 100, 170, 70, 70, 70, 100, 100]
            for c, w in zip(m_cols, widths_m):
                self.tv_mkt.heading(c, text=c, anchor="center")
                self.tv_mkt.column(c, width=w, anchor="center")
            self.tv_mkt.tag_configure("selected_row", background="#e8f4ff")
            self.tv_mkt.bind("<<TreeviewSelect>>", lambda e: self._highlight_selected_sales_rows())
            self.tv_mkt.pack(fill="both", expand=True, pady=5)
    
            sum_m = UIFrame(m_frm, bg=CLR["profit_bg"], pady=5, padx=15)
            sum_m.pack(fill="x")
            self.lbl_mkt_tot = UILabel(sum_m, text="إجمالي مبيعات السوق: 0 طائر | 0", font=FT_BODY, bg=CLR["profit_bg"], fg=CLR["profit"])
            self.lbl_mkt_tot.pack(side="right")
    
            o_frm = UILabelFrame(scroll_frm, text="💰 إيرادات وضبط مالي إضافي", font=FT_HEADER, bg=CLR["bg"], fg="#607d8b", padx=10, pady=10)
            o_frm.pack(fill="x", pady=(15,0))
    
            v = self._vars
            def _l_e_o(txt, key, r, c):
                UILabel(o_frm, text=txt, font=FT_SMALL, bg=CLR["bg"]).grid(row=r, column=c, sticky="e", padx=(8,2), pady=8)
                v[key] = tk.StringVar()
                e = UIEntry(o_frm, textvariable=v[key], width=14, font=FT_BODY, relief="solid")
                e.grid(row=r, column=c+1, sticky="w", padx=(0,15), pady=8); e.configure(justify="right")
                bind_numeric_entry(e)
                v[key].trace_add("write", lambda *a: self._auto_calc())
    
            _l_e_o("مبيعات ذبيل (قيمة):", "offal_val", 0, 0)
            _l_e_o("مرتجع علاجات (قيمة):", "drug_return", 0, 2)
            _l_e_o("نقل غاز/نشارة (قيمة):", "gas_return", 0, 4)
            _l_e_o("مبيعات علف (كمية/كيس):", "feed_sale_qty", 1, 0)
            _l_e_o("مبيعات علف (قيمة):", "feed_sale", 1, 2)
            _l_e_o("علف منقول لعنابر (كمية/كيس):", "feed_trans_r_qty", 2, 0)
            _l_e_o("علف منقول لعنابر (قيمة):", "feed_trans_r", 2, 2)
            _l_e_o("علف متبقي (كمية/كيس):", "feed_rem_qty", 3, 0)
            _l_e_o("علف متبقي (قيمة):", "feed_rem_val", 3, 2)
    
            sum_total = UIFrame(F, bg=CLR["profit_bg"], pady=10, padx=20, bd=1, relief="ridge")
            sum_total.pack(fill="x", side="bottom")
            UILabel(sum_total, text="إجمالي الإيرادات والمبيعات (بيان موحد):", font=FT_HEADER, bg=CLR["profit_bg"], fg=CLR["profit"]).pack(side="right")
            self.lbl_total_rev = UILabel(sum_total, text="0", font=("Arial",18,"bold"), bg=CLR["profit_bg"], fg=CLR["profit"])
            self.lbl_total_rev.pack(side="right", padx=20)
    
        def _add_farm_sale(self):
            if self.is_batch_closed:
                return messagebox.showwarning("تنبيه", "الدفعة مقفلة ولا يمكن التعديل.", parent=self)
            t  = self.v_fs_type.get().strip()
            c  = self.v_fs_cust.get().strip()
            sd = self.v_fs_date.get().strip()
            inv= self.v_fs_inv.get().strip()
            dlv= self.v_fs_deliv.get().strip()
    
            if not c or not sd:
                return messagebox.showwarning("تنبيه", "يرجى إدخال اسم العميل والتاريخ", parent=self)
            try:
                parse_iso_date(sd, "تاريخ بيع العنبر")
            except ValueError as e:
                return messagebox.showerror("خطأ", str(e), parent=self)
            rows_to_add = [
                (self.v_fs_qty1.get().strip(), self.v_fs_price1.get().strip(), self.v_fs_total1.get().strip()),
                (self.v_fs_qty2.get().strip(), self.v_fs_price2.get().strip(), self.v_fs_total2.get().strip()),
                (self.v_fs_qty3.get().strip(), self.v_fs_price3.get().strip(), self.v_fs_total3.get().strip()),
            ]
            if not any(q for q, _, _ in rows_to_add):
                return messagebox.showwarning("تنبيه", "يرجى إدخال كمية واحدة على الأقل", parent=self)
    
            # حساب إجمالي المتاح قبل البدء
            active = self._get_available_birds()
            new_rows = []
            for q_str, p_str, t_str in rows_to_add:
                if not q_str:
                    continue
                try:
                    q = int(q_str)
                    p = float(p_str or 0)
                    t_val = float(t_str) if t_str else None
                except ValueError:
                    return messagebox.showerror("خطأ", "قيم الكمية أو السعر أو الإجمالي في مبيعات العنبر غير صحيحة.", parent=self)
                if q <= 0:
                    return messagebox.showerror("خطأ", "كمية البيع في مبيعات العنبر يجب أن تكون أكبر من صفر", parent=self)
                # إذا أُدخل الإجمالي مباشرة، نعتمده ونحسب السعر منه
                if t_val is not None and t_val > 0:
                    total_val = t_val
                    price = total_val / q if q > 0 else 0
                else:
                    if p < 0:
                        return messagebox.showerror("خطأ", "سعر البيع في مبيعات العنبر لا يمكن أن يكون سالبًا", parent=self)
                    price = p
                    total_val = q * p
                if q > active:
                    return messagebox.showerror("تجاوز المتاح", f"الكمية {q} تتجاوز المتاح {active}", parent=self)
                new_rows.append({
                    "sale_date": sd, "sale_type": t, "customer": c,
                    "qty": q, "price": round(price, 4), "total_val": total_val,
                    "inv_num": inv, "deliv_num": dlv
                })
                active -= q
    
            self._farm_sales.extend(new_rows)
            self._clear_farm_sale_form()
            self._refresh_sales_views()
            self._auto_calc()
    
        def _del_farm_sale(self):
            if self.is_batch_closed:
                return messagebox.showwarning("تنبيه", "الدفعة مقفلة ولا يمكن التعديل.", parent=self)
            sel = self.tv_farm.selection()
            if not sel: return
            idx = self.tv_farm.index(sel[0])
            del self._farm_sales[idx]
            self._refresh_sales_views(); self._auto_calc()
    
        def _edit_farm_sale(self):
            if self.is_batch_closed:
                return messagebox.showwarning("تنبيه", "الدفعة مقفلة ولا يمكن التعديل.", parent=self)
            sel = self.tv_farm.selection()
            if not sel: return
            idx = self.tv_farm.index(sel[0])
            item = self._farm_sales[idx]
            
            # تحميل البيانات المشتركة
            self.v_fs_date.set(item.get("sale_date", ""))
            self.v_fs_type.set(item.get("sale_type", "آجل"))
            self.v_fs_cust.set(item["customer"])
            self.v_fs_inv.set(item.get("inv_num", ""))
            self.v_fs_deliv.set(item.get("deliv_num", ""))
            self.v_fs_qty1.set(str(item["qty"]))
            self.v_fs_price1.set(str(item["price"]))
            self.v_fs_total1.set(str(item.get("total_val", "")))
            del self._farm_sales[idx]
            self._refresh_sales_views(); self._auto_calc()
    
        def _add_market_sale(self):
            if self.is_batch_closed:
                return messagebox.showwarning("تنبيه", "الدفعة مقفلة ولا يمكن التعديل.", parent=self)
            off = self.v_ms_office.get().strip()
            sd  = self.v_ms_date.get().strip()
            try:
                parse_iso_date(sd, "تاريخ بيع السوق")
            except ValueError as e:
                return messagebox.showerror("خطأ", str(e), parent=self)
            try:
                q = int(self.v_ms_qty.get() or 0)
                d = int(self.v_ms_dead.get() or 0)
                n_val = float(self.v_ms_net.get() or 0)
            except ValueError:
                return messagebox.showerror("خطأ", "الكمية، الوفيات، وصافي الفاتورة يجب أن تكون أرقاماً", parent=self)
            if not off or q <= 0:
                return messagebox.showwarning("تنبيه", "يرجى إدخال مكتب التسويق والكمية", parent=self)
            if d < 0 or n_val < 0:
                return messagebox.showerror("خطأ", "الوفيات وصافي الفاتورة لا يمكن أن تكون قيمًا سالبة", parent=self)
            if d > q:
                return messagebox.showerror("خطأ", "الوفيات لا يمكن أن تتجاوز الكمية المرسلة", parent=self)
    
            active = self._get_available_birds()
            if q > active:
                chicks = int(self._n("chicks"))
                already_sold_farm = sum(s.get("qty",0) for s in self._farm_sales)
                already_sold_mkt  = sum(s.get("qty_sold",0) for s in self._market_sales)
                total_dead = int(self._n("total_dead") or 0)
                return messagebox.showerror(
                    "⚠️ تجاوز الكتل النشطة",
                    f"الكمية المرسلة ({q:,}) أكبر من الكتل النشطة المتاحة ({active:,})\n\n"
                    f"الكتاكيت: {chicks:,}  |  النافق: {total_dead:,}\n"
                    f"مباع عنبر: {already_sold_farm:,}  |  مباع سوق: {already_sold_mkt:,}\n"
                    f"المتاح الآن: {active:,}",
                    parent=self)
    
            sold = q - d
            self._market_sales.append({"sale_date": sd, "office": off, "qty_sent": q, "deaths": d, "qty_sold": sold, "net_val": n_val, "inv_num": self.v_ms_inv.get().strip()})
            self._clear_market_sale_form()
            self._refresh_sales_views(); self._auto_calc()
    
        def _del_market_sale(self):
            if self.is_batch_closed:
                return messagebox.showwarning("تنبيه", "الدفعة مقفلة ولا يمكن التعديل.", parent=self)
            sel = self.tv_mkt.selection()
            if not sel: return
            idx = self.tv_mkt.index(sel[0])
            del self._market_sales[idx]
            self._refresh_sales_views(); self._auto_calc()
    
        def _edit_market_sale(self):
            if self.is_batch_closed:
                return messagebox.showwarning("تنبيه", "الدفعة مقفلة ولا يمكن التعديل.", parent=self)
            sel = self.tv_mkt.selection()
            if not sel: return
            idx = self.tv_mkt.index(sel[0])
            item = self._market_sales[idx]
            self.v_ms_date.set(item.get("sale_date", ""))
            self.v_ms_office.set(item["office"]); self.v_ms_qty.set(str(item["qty_sent"]))
            self.v_ms_dead.set(str(item["deaths"])); self.v_ms_net.set(str(item["net_val"])); self.v_ms_inv.set(item.get("inv_num", ""))
            del self._market_sales[idx]
            self._refresh_sales_views(); self._auto_calc()
    
        def _refresh_sales_views(self):
            self.tv_farm.delete(*self.tv_farm.get_children())
            for i, s in enumerate(self._farm_sales, 1):
                self.tv_farm.insert("", "end", values=(
                    i, s.get("sale_date",""), s.get("sale_type", "آجل"), s["customer"],
                    s.get("inv_num",""), s.get("deliv_num",""),
                    fmt_num(s["qty"]), fmt_num(s["price"],2), fmt_num(s["total_val"])
                ))
            self.tv_mkt.delete(*self.tv_mkt.get_children())
            for i, s in enumerate(self._market_sales, 1):
                self.tv_mkt.insert("", "end", values=(i, s.get("sale_date",""), s["office"], fmt_num(s["qty_sent"]), fmt_num(s["deaths"]), fmt_num(s["qty_sold"]), fmt_num(s["net_val"]), s.get("inv_num","")))
            self._highlight_selected_sales_rows()
    
        def _clear_farm_sale_form(self):
            # تثبيت التاريخ ونوع البيع والعميل بعد كل عملية
            self.v_fs_inv.set("")
            self.v_fs_deliv.set("")
            self.v_fs_qty1.set("")
            self.v_fs_price1.set("")
            self.v_fs_total1.set("")
            self.v_fs_qty2.set("")
            self.v_fs_price2.set("")
            self.v_fs_total2.set("")
            self.v_fs_qty3.set("")
            self.v_fs_price3.set("")
            self.v_fs_total3.set("")
    
        def _clear_market_sale_form(self):
            # تثبيت التاريخ واسم المكتب بعد كل عملية
            self.v_ms_qty.set("")
            self.v_ms_dead.set("0")
            self.v_ms_net.set("")
            self.v_ms_inv.set("")
    
        def _highlight_selected_sales_rows(self):
            if hasattr(self, "tv_farm"):
                for item in self.tv_farm.get_children():
                    self.tv_farm.item(item, tags=())
                for item in self.tv_farm.selection():
                    self.tv_farm.item(item, tags=("selected_row",))
            if hasattr(self, "tv_mkt"):
                for item in self.tv_mkt.get_children():
                    self.tv_mkt.item(item, tags=())
                for item in self.tv_mkt.selection():
                    self.tv_mkt.item(item, tags=("selected_row",))
    
        def _get_available_birds(self):
            chicks = int(self._n("chicks") or 0)
            already_sold_farm = sum(s.get("qty", 0) for s in self._farm_sales)
            already_sold_mkt = sum(s.get("qty_sold", 0) for s in self._market_sales)
            total_dead = int(self._n("total_dead") or 0)
            consumed = int(self._n("consumed_birds") or 0)
            return max(0, chicks - total_dead - already_sold_farm - already_sold_mkt - consumed)
    
        def _update_sales_summary(self, total_cust_qty, total_cust_val, total_mkt_qty, total_mkt_val):
            curr = db.get_setting("currency", "ريال")
            
            # حساب مبيعات العنبر أجل ونقداً بشكل منفصل
            cust_credit_qty = sum(float(x.get('qty', 0)) for x in self._farm_sales if x.get('sale_type') == "آجل")
            cust_credit_val = sum(float(x.get('total_val', 0)) for x in self._farm_sales if x.get('sale_type') == "آجل")
            cust_cash_qty = sum(float(x.get('qty', 0)) for x in self._farm_sales if x.get('sale_type') == "نقداً")
            cust_cash_val = sum(float(x.get('total_val', 0)) for x in self._farm_sales if x.get('sale_type') == "نقداً")
            
            available = self._get_available_birds()
            if hasattr(self, "lbl_sales_overview"):
                self.lbl_sales_overview.config(
                    text=(
                        f"مبيعات العنبر (آجل): {fmt_num(cust_credit_qty)} طائر | {fmt_num(cust_credit_val)} {curr}"
                        f"   |   مبيعات العنبر (نقداً): {fmt_num(cust_cash_qty)} طائر | {fmt_num(cust_cash_val)} {curr}"
                    )
                )
            if hasattr(self, "lbl_sales_available"):
                self.lbl_sales_available.config(text=f"المتاح للبيع: {fmt_num(available)} طائر")
    
        def _build_results_tab(self, F):
            def _l_e(txt, key, r, c, w=16, ro=False, cs=1):
                UILabel(F, text=txt, font=FT_SMALL, bg=CLR["bg"]).grid(row=r, column=c, sticky="e", padx=(8,2), pady=8)
                v = tk.StringVar(); self._vars[key] = v
                e = UIEntry(F, textvariable=v, width=w, font=FT_BODY, state="readonly" if ro else "normal", relief="solid")
                e.grid(row=r, column=c+1, sticky="ew", padx=(2,15), pady=8, columnspan=cs); e.configure(justify="right")
                if not ro: v.trace_add("write", lambda *a: self._auto_calc())
    
            _l_e("إجمالي الطيور المباعة (حبة)", "total_sold", 0, 0, ro=True)
            _l_e("النافق الكلي (حبة)", "total_dead", 0, 2)
            _l_e("نسبة النافق الكلية %", "mort_rate", 0, 4, ro=True)
            _l_e("طيور ضيافة / مستهلكة (حبة)", "consumed_birds", 1, 0)
            _l_e("متوسط سعر البيع للطائر", "avg_price", 1, 2, ro=True)
            _l_e("نصيب الشركة من الأرباح %", "share_pct", 2, 0); self._vars["share_pct"].set("65")
            _l_e("نصيب الشركة (ريال)", "share_val", 2, 2, ro=True)
            _l_e("اسم الشريك", "partner_name", 3, 0)
            _l_e("ملاحظات إضافية على الدفعة", "notes", 4, 0, w=40, cs=5)
    
            frm_epef = UIFrame(F, pady=5, padx=20, bg=CLR["info_bg"])
            frm_epef.grid(row=5, column=0, columnspan=6, sticky="ew", pady=(10,0))
            UILabel(frm_epef, text="مؤشر الكفاءة الأوروبي (EPEF):", font=("Arial",12,"bold"), bg=CLR["info_bg"]).pack(side="right")
            self.lbl_epef = UILabel(frm_epef, text="0", font=("Arial",14,"bold"), bg=CLR["info_bg"], fg=CLR["accent"])
            self.lbl_epef.pack(side="right", padx=20)
    
            frm_net = UIFrame(F, pady=15, padx=20, bd=2, relief="groove")
            frm_net.grid(row=6, column=0, columnspan=6, sticky="ew", pady=(20,0))
            UILabel(frm_net, text="صافي النتيجة للدفعة:", font=("Arial",18,"bold")).pack(side="right")
            self.lbl_net = UILabel(frm_net, text="0", font=("Arial",24,"bold"))
            self.lbl_net.pack(side="right", padx=20)
            self._net_frame = frm_net
    
        def _n(self, key):
            try: return float(self._vars[key].get()) if self._vars.get(key) and self._vars[key].get() else 0.0
            except: return 0.0
    
        def _get_contract_cost_snapshot(self):
            active_cost_codes = [ct["code"] for ct in db.get_cost_types(active_only=True) if ct["code"] != "chick_val"]
            static_extra = ["feed_trans"]
            all_cost_keys = list(set(active_cost_codes + static_extra))
            return {code: self._n(code) for code in all_cost_keys}
    
        def _evaluate_partner_contract(self):
            wh_name = self.wh_var.get().strip() if hasattr(self, "wh_var") else ""
            partner_name = self._vars.get("partner_name").get().strip() if self._vars.get("partner_name") else ""
            ref_date = self._vars.get("date_in").get().strip() if self._vars.get("date_in") else ""
            cost_values = self._get_contract_cost_snapshot()
            return evaluate_partner_contract(
                db=db,
                warehouse_name=wh_name,
                partner_name=partner_name,
                ref_date=ref_date,
                batch_id=self.batch_id,
                cost_values=cost_values,
                feed_qty=float(self._n("feed_qty") or 0),
                rent_value=float(self._n("rent_val") or 0),
                fmt_num=fmt_num,
            )
    
        def _update_contract_warning(self):
            if not hasattr(self, "lbl_contract_info"):
                return
            contract, items, overruns, total_tracked = self._evaluate_partner_contract()
            if not contract:
                self.lbl_contract_info.config(text="العقود: لا يوجد عقد نشط مطابق للشريك والعنبر الحاليين")
                self.lbl_contract_alert.config(text="")
                return
            self.lbl_contract_info.config(text=build_contract_info_text(contract, len(items), total_tracked, fmt_num))
            self.lbl_contract_alert.config(
                text=("⚠ تجاوزات: " + " | ".join(overruns)) if overruns else "ضمن حدود العقد"
            )
    
        def _auto_calc(self):
            v = self._vars
            curr = db.get_setting("currency", "ريال")
            
            d_in, d_out = None, None
            for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%d/%m/%Y"):
                if not d_in:
                    try:
                        d_in = datetime.strptime(v.get("date_in", tk.StringVar()).get().strip(), fmt)
                    except ValueError:
                        pass
                if not d_out:
                    try:
                        d_out = datetime.strptime(v.get("date_out", tk.StringVar()).get().strip(), fmt)
                    except ValueError:
                        pass
            if d_in and d_out:
                days = (d_out - d_in).days + 1
                v["days"].set(days if days >= 1 else "")
            else: v["days"].set("")
    
            chick_val = self._n("chick_val")
            # قراءة التكاليف ديناميكياً من قاعدة البيانات (تعكس التغييرات فوراً)
            active_cost_codes = [ct["code"] for ct in db.get_cost_types(active_only=True) if ct["code"] != "chick_val"]
            static_extra = ["feed_trans"]  # أجور نقل علف — قد لا تكون في cost_types
            all_cost_keys = list(set(active_cost_codes + static_extra))
            total_cost = chick_val + sum(self._n(k) for k in all_cost_keys)
            if hasattr(self, 'lbl_total_cost'): self.lbl_total_cost.config(text=f"{fmt_num(total_cost)} {curr}")
    
            total_cust_qty = sum(float(x.get('qty', 0)) for x in self._farm_sales)
            total_cust_val = sum(float(x.get('total_val', 0)) for x in self._farm_sales)
            total_mkt_qty  = sum(float(x.get('qty_sold', 0)) for x in self._market_sales)
            total_mkt_val  = sum(float(x.get('net_val', 0)) for x in self._market_sales)
    
            if hasattr(self, 'lbl_cust_tot'): self.lbl_cust_tot.config(text=f"إجمالي مبيعات العنبر: {fmt_num(total_cust_qty)} طائر | {fmt_num(total_cust_val)} {curr}")
            if hasattr(self, 'lbl_mkt_tot'): self.lbl_mkt_tot.config(text=f"إجمالي مبيعات السوق: {fmt_num(total_mkt_qty)} طائر | {fmt_num(total_mkt_val)} {curr}")
            self._update_sales_summary(total_cust_qty, total_cust_val, total_mkt_qty, total_mkt_val)
    
            rev_keys = ["offal_val","feed_sale","feed_trans_r","feed_rem_val","drug_return","gas_return"]
            total_rev = total_cust_val + total_mkt_val + sum(self._n(k) for k in rev_keys)
            if hasattr(self, 'lbl_total_rev'): self.lbl_total_rev.config(text=f"{fmt_num(total_rev)} {curr}")
    
            chicks = self._n("chicks"); dead = self._n("total_dead")
            days = self._n("days"); avg_weight = self._n("avg_weight"); feed_tons = self._n("feed_qty")
    
            if "mort_rate" in v: v["mort_rate"].set(f"{(dead / chicks * 100):.2f}" if chicks > 0 else "")
            sold_qty = total_cust_qty + total_mkt_qty
            if "total_sold" in v: v["total_sold"].set(fmt_num(sold_qty))
            if sold_qty > 0 and "avg_price" in v: v["avg_price"].set(fmt_num((total_cust_val + total_mkt_val) / sold_qty, 2))
            if sold_qty > 0 and avg_weight > 0 and feed_tons > 0 and "fcr" in v: v["fcr"].set(f"{(feed_tons * 1000) / (sold_qty * avg_weight):.3f}")
    
            if hasattr(self, 'lbl_epef'):
                if days > 0 and chicks > 0 and avg_weight > 0:
                    epef = ((100 - (dead/chicks*100)) * avg_weight / days) * 100
                    self.lbl_epef.config(text=f"{epef:.0f}", foreground=CLR["profit"] if epef >= 300 else CLR["loss"])
                else: self.lbl_epef.config(text="0", foreground=CLR["text2"])
    
            net = total_rev - total_cost
            if hasattr(self, 'lbl_net'):
                self.lbl_net.config(text=f"{fmt_num(net)} {curr}", foreground=CLR["profit"] if net >= 0 else CLR["loss"])
            if not HAS_TTKB and hasattr(self, '_net_frame'):
                try:
                    self._net_frame.config(bg=CLR["profit_bg"] if net >= 0 else CLR["loss_bg"])
                except Exception as e:
                    logger.warning("Failed to recolor net frame for batch %s: %s", getattr(self, 'batch_id', 'new'), e)
            try:
                v["share_val"].set(fmt_num(net * float(v["share_pct"].get()) / 100))
            except Exception as e:
                logger.warning("Failed to calculate share value for batch %s: %s", getattr(self, 'batch_id', 'new'), e)
            self._update_contract_warning()
            self._update_batch_header_summary()
    
        def _load_batch(self):
            row = db.fetch_one("SELECT * FROM v_batches WHERE id=?", (self.batch_id,))
            if not row: return
            self.is_batch_closed = bool(row.get("is_closed", 0))
            if hasattr(self, 'btn_close_toggle'):
                if HAS_TTKB:
                    self.btn_close_toggle.config(text="🔓 إعادة فتح الدفعة" if self.is_batch_closed else "🔒 إقفال الدفعة")
                else:
                    self.btn_close_toggle.config(
                        text="🔓 إعادة فتح الدفعة" if self.is_batch_closed else "🔒 إقفال الدفعة",
                        bg="#b2dfdb" if self.is_batch_closed else "#ffecb3"
                    )
            self.wh_var.set(row["warehouse_name"])
            # استرداد السنة المالية
            fy = row["fiscal_year"] if "fiscal_year" in row.keys() and row["fiscal_year"] else 0
            if not fy:
                try: fy = int(str(row["date_in"])[:4])
                except: fy = date.today().year
            if hasattr(self, 'v_fiscal_year'): self.v_fiscal_year.set(str(fy))
            for k in [x for x in row.keys() if x in self._vars]:
                val = row[k]
                if val is not None:
                    # تحويل الطن إلى أكياس عند العرض في الواجهة (لإيرادات العلف فقط)
                    if k in ["feed_sale_qty", "feed_trans_r_qty", "feed_rem_qty"]:
                        try: val = float(val) * 20
                        except (TypeError, ValueError):
                            logger.warning("Failed to convert feed quantity display value for %s in batch %s", k, self.batch_id)
                    self._vars[k].set(str(val))
                else:
                    self._vars[k].set("")
    
            f_sales = db.fetch_all("SELECT * FROM farm_sales WHERE batch_id=?", (self.batch_id,))
            if f_sales:
                self._farm_sales = [dict(r) for r in f_sales]
                for s in self._farm_sales:
                    if "sale_date" not in s: s["sale_date"] = ""
            elif row["cust_qty"] or row["cust_val"]:
                old_qty = row["cust_qty"] or 0
                self._farm_sales.append({"sale_date":"", "sale_type":"آجل", "customer": "مبيعات سابقة (مرحلة)", "qty": old_qty, "price": (row["cust_val"]/old_qty) if old_qty else 0, "total_val": row["cust_val"] or 0})
    
            m_sales = db.fetch_all("SELECT * FROM market_sales WHERE batch_id=?", (self.batch_id,))
            if m_sales:
                self._market_sales = [dict(r) for r in m_sales]
                for s in self._market_sales:
                    if "sale_date" not in s: s["sale_date"] = ""
            elif row["mkt_qty"] or row["mkt_val"]:
                old_m_qty = row["mkt_qty"] or 0
                self._market_sales.append({"sale_date":"", "office": "مبيعات سابقة (مرحلة)", "qty_sent": old_m_qty, "deaths": 0, "qty_sold": old_m_qty, "net_val": row["mkt_val"] or 0, "inv_num": ""})
    
            self._refresh_sales_views(); self._auto_calc(); self._update_batch_header_summary()
    
        def _collect(self):
            v = self._vars
    
            def n(k):
                if not v.get(k):
                    return 0.0
                raw = v[k].get().strip()
                if not raw:
                    return 0.0
                try:
                    return float(raw)
                except ValueError:
                    raise ValueError(f"invalid_numeric:{k}")
    
            s = lambda k: v[k].get().strip() if v.get(k) else ""
    
            chicks_count = int(n("chicks")); chick_val_total = n("chick_val")
            active_cost_codes = [ct["code"] for ct in db.get_cost_types(active_only=True) if ct["code"] != "chick_val"]
            all_cost_keys = list(set(active_cost_codes + ["feed_trans"]))
            total_cost = chick_val_total + sum(n(k) for k in all_cost_keys)
    
            total_cust_qty = sum(float(x.get('qty', 0)) for x in self._farm_sales)
            total_cust_val = sum(float(x.get('total_val', 0)) for x in self._farm_sales)
            total_mkt_qty  = sum(float(x.get('qty_sold', 0)) for x in self._market_sales)
            total_mkt_val  = sum(float(x.get('net_val', 0)) for x in self._market_sales)
            total_rev  = total_cust_val + total_mkt_val + sum(n(k) for k in ["offal_val","feed_sale","feed_trans_r","feed_rem_val","drug_return","gas_return"])
    
            net = total_rev - total_cost; sold_qty = total_cust_qty + total_mkt_qty
    
            return {
                "batch_num":s("batch_num"), "date_in":s("date_in"), "date_out":s("date_out"), "days":int(n("days")),
                "chicks":chicks_count, "chick_price":chick_val_total/chicks_count if chicks_count>0 else 0, "chick_val":chick_val_total,
                "feed_qty":n("feed_qty"), "feed_val":n("feed_val"), "feed_trans":n("feed_trans"),
                "sawdust_qty":n("sawdust_qty"), "sawdust_val":n("sawdust_val"), "water_val":n("water_val"),
                "gas_qty":n("gas_qty"), "gas_val":n("gas_val"), "drugs_val":n("drugs_val"),
                "wh_expenses":n("wh_expenses"), "house_exp":n("house_exp"), "breeders_pay":n("breeders_pay"),
                "qat_pay":n("qat_pay"), "rent_val":n("rent_val"), "light_val":n("light_val"),
                "sup_wh_pay":n("sup_wh_pay"), "sup_co_pay":n("sup_co_pay"), "sup_sale_pay":n("sup_sale_pay"),
                "admin_val":n("admin_val"), "vaccine_pay":n("vaccine_pay"), "delivery_val":n("delivery_val"),
                "mixing_val":n("mixing_val"), "wash_val":n("wash_val"), "other_costs":n("other_costs"),
                "total_cost":total_cost, "cust_qty":int(total_cust_qty), "cust_val":total_cust_val,
                "mkt_qty":int(total_mkt_qty), "mkt_val":total_mkt_val,
                "offal_val":n("offal_val"), "feed_sale":n("feed_sale"), "feed_trans_r":n("feed_trans_r"), "drug_return":n("drug_return"), "gas_return":n("gas_return"),
                "total_rev":total_rev, "total_sold":int(sold_qty), "total_dead":int(n("total_dead")), "mort_rate": round(n("total_dead")/chicks_count*100, 2) if chicks_count>0 else 0,
                "avg_weight":n("avg_weight"), "fcr":n("fcr"), "avg_price": round((total_cust_val+total_mkt_val)/sold_qty,2) if sold_qty>0 else 0, "net_result":net,
                "share_pct": n("share_pct") or 65, "share_val": net * (n("share_pct") or 65) / 100, "notes":s("notes"),
                "consumed_birds": int(n("consumed_birds")), "partner_name": s("partner_name"),
                # تحويل الأكياس إلى أطنان قبل الحفظ في قاعدة البيانات
                "feed_sale_qty": n("feed_sale_qty") / 20, 
                "feed_trans_r_qty": n("feed_trans_r_qty") / 20, 
                "feed_rem_qty": n("feed_rem_qty") / 20, 
                "feed_rem_val": n("feed_rem_val"),
                "fiscal_year": int(self.v_fiscal_year.get()) if hasattr(self, 'v_fiscal_year') else date.today().year,
            }
    
        def _save(self):
            if self.is_batch_closed:
                return messagebox.showwarning("تنبيه", "هذه الدفعة مقفلة. يرجى إعادة فتحها أولاً لتتمكن من التعديل.", parent=self)
            wh_name = self.wh_var.get().strip()
            if not wh_name: return messagebox.showwarning("تنبيه", "يرجى تحديد اسم العنبر", parent=self)
            try:
                d = self._collect()
                date_in  = parse_iso_date(d["date_in"], "تاريخ الدخول")
                date_out = parse_iso_date(d["date_out"], "تاريخ الخروج") if d["date_out"] else None
            except ValueError as e:
                msg = str(e)
                if msg.startswith("invalid_numeric:"):
                    field_key = msg.split(":", 1)[1]
                    field_labels = {
                        "chicks": "عدد الكتاكيت المستلمة",
                        "chick_val": "إجمالي قيمة الكتاكيت",
                        "avg_weight": "متوسط وزن الطائر",
                        "feed_qty": "كمية العلف",
                        "feed_val": "قيمة العلف",
                        "feed_trans": "العلف المنقول",
                        "sawdust_qty": "كمية النشارة",
                        "sawdust_val": "قيمة النشارة",
                        "water_val": "قيمة الماء",
                        "gas_qty": "كمية الغاز",
                        "gas_val": "قيمة الغاز",
                        "drugs_val": "قيمة العلاجات",
                        "wh_expenses": "مصروفات العنبر",
                        "house_exp": "مصروفات البيت",
                        "breeders_pay": "أجور المربين",
                        "qat_pay": "القات",
                        "rent_val": "الإيجار",
                        "light_val": "الكهرباء",
                        "sup_wh_pay": "راتب مشرف العنبر",
                        "sup_co_pay": "راتب مشرف الشركة",
                        "sup_sale_pay": "راتب مشرف المبيعات",
                        "admin_val": "الإدارة",
                        "vaccine_pay": "اللقاحات",
                        "delivery_val": "النقل",
                        "mixing_val": "الخلط",
                        "wash_val": "الغسيل",
                        "other_costs": "تكاليف أخرى",
                        "offal_val": "مبيعات الذبيل",
                        "feed_sale_qty": "كمية مبيعات العلف",
                        "feed_sale": "قيمة مبيعات العلف",
                        "feed_trans_r_qty": "كمية علف منقول لعنابر",
                        "feed_trans_r": "قيمة علف منقول لعنابر",
                        "feed_rem_qty": "كمية العلف المتبقي",
                        "feed_rem_val": "قيمة العلف المتبقي",
                        "drug_return": "مرتجع علاجات",
                        "gas_return": "نقل غاز/نشارة",
                        "total_dead": "إجمالي النافق",
                        "consumed_birds": "الاستهلاك الشخصي",
                    }
                    field_name = field_labels.get(field_key, field_key)
                    msg = f"القيمة المدخلة في الحقل «{field_name}» غير صحيحة. يرجى مراجعتها ثم إعادة الحفظ."
                return messagebox.showerror("خطأ", msg, parent=self)
            if not d["date_in"] or not d["chicks"]:
                return messagebox.showwarning("تنبيه", "يرجى ملء: تاريخ الدخول وعدد الكتاكيت", parent=self)
            if date_out and date_out < date_in:
                return messagebox.showerror("خطأ", "تاريخ الخروج يجب أن يكون بعد تاريخ الدخول", parent=self)
            # إذا لم يُدخل تاريخ الخروج — الدفعة نشطة، احسب الأيام حتى اليوم
            if not date_out:
                from datetime import date as _date
                d["days"] = (_date.today() - date_in).days + 1
                d["date_out"] = ""
            contract, _, overruns, _ = self._evaluate_partner_contract()
            if contract and overruns:
                if not messagebox.askyesno(
                    "تنبيه عقد الشراكة",
                    "تم رصد تجاوز على حدود العقد التشغيلي:\n\n- " + "\n- ".join(overruns) + "\n\nهل تريد متابعة حفظ الدفعة رغم ذلك؟",
                    parent=self
                ):
                    return
    
            try:
                with db.get_conn() as conn:
                    wh = conn.execute("SELECT id FROM warehouses WHERE name=?", (wh_name,)).fetchone()
                    if not wh:
                        conn.execute("INSERT INTO warehouses (name) VALUES (?)", (wh_name,))
                        wh = conn.execute("SELECT id FROM warehouses WHERE name=?", (wh_name,)).fetchone()
    
                    vals = list(d.values())
                    if self.batch_id:
                        conn.execute(f"UPDATE batches SET warehouse_id=?,{','.join(f'{k}=?' for k in d)} WHERE id=?",
                                     [wh["id"]] + vals + [self.batch_id])
                        b_id = self.batch_id
                    else:
                        cur = conn.execute(
                            f"INSERT INTO batches (warehouse_id,{','.join(k for k in d)},created_at) "
                            f"VALUES (?,{','.join('?' for _ in d)},datetime('now'))",
                            [wh["id"]] + vals)
                        b_id = cur.lastrowid
    
                    conn.execute("DELETE FROM farm_sales WHERE batch_id=?", (b_id,))
                    for fs in self._farm_sales:
                        sale_date = fs.get("sale_date", "")
                        if sale_date:
                            sale_dt = parse_iso_date(sale_date, "تاريخ بيع العنبر")
                            if sale_dt < date_in or (date_out and sale_dt > date_out):
                                raise ValueError("تاريخ بيع العنبر يجب أن يكون ضمن فترة الدفعة")
                        conn.execute("INSERT INTO farm_sales (batch_id, sale_date, sale_type, customer, qty, price, total_val, inv_num, deliv_num) VALUES (?,?,?,?,?,?,?,?,?)",
                                     (b_id, sale_date, fs.get("sale_type", "آجل"), fs["customer"], fs["qty"], fs["price"], fs["total_val"], fs.get("inv_num",""), fs.get("deliv_num","")))
    
                    conn.execute("DELETE FROM market_sales WHERE batch_id=?", (b_id,))
                    for ms in self._market_sales:
                        sale_date = ms.get("sale_date", "")
                        if sale_date:
                            sale_dt = parse_iso_date(sale_date, "تاريخ بيع السوق")
                            if sale_dt < date_in or (date_out and sale_dt > date_out):
                                raise ValueError("تاريخ بيع السوق يجب أن يكون ضمن فترة الدفعة")
                        conn.execute("INSERT INTO market_sales (batch_id, sale_date, office, qty_sent, deaths, qty_sold, net_val, inv_num) VALUES (?,?,?,?,?,?,?,?)",
                                     (b_id, sale_date, ms["office"], ms["qty_sent"], ms["deaths"], ms["qty_sold"], ms["net_val"], ms.get("inv_num","")))
    
                    costs_dict = {
                        "chick_val":    {"amount": d["chick_val"],    "qty": d["chicks"]},
                        "feed_val":     {"amount": d["feed_val"],     "qty": d["feed_qty"]},
                        "feed_trans":   {"amount": d["feed_trans"],   "qty": 0},
                        "sawdust_val":  {"amount": d["sawdust_val"],  "qty": d["sawdust_qty"]},
                        "water_val":    {"amount": d["water_val"],    "qty": 0},
                        "gas_val":      {"amount": d["gas_val"],      "qty": d["gas_qty"]},
                        "drugs_val":    {"amount": d["drugs_val"],    "qty": 0},
                        "wh_expenses":  {"amount": d["wh_expenses"],  "qty": 0},
                        "house_exp":    {"amount": d["house_exp"],    "qty": 0},
                        "breeders_pay": {"amount": d["breeders_pay"], "qty": 0},
                        "qat_pay":      {"amount": d["qat_pay"],      "qty": 0},
                        "rent_val":     {"amount": d["rent_val"],     "qty": 0},
                        "light_val":    {"amount": d["light_val"],    "qty": 0},
                        "sup_wh_pay":   {"amount": d["sup_wh_pay"],   "qty": 0},
                        "sup_co_pay":   {"amount": d["sup_co_pay"],   "qty": 0},
                        "sup_sale_pay": {"amount": d["sup_sale_pay"], "qty": 0},
                        "admin_val":    {"amount": d["admin_val"],    "qty": 0},
                        "vaccine_pay":  {"amount": d["vaccine_pay"],  "qty": 0},
                        "delivery_val": {"amount": d["delivery_val"], "qty": 0},
                        "mixing_val":   {"amount": d["mixing_val"],   "qty": 0},
                        "wash_val":     {"amount": d["wash_val"],     "qty": 0},
                        "other_costs":  {"amount": d["other_costs"],  "qty": 0},
                    }
                    revenues_dict = {
                        "offal_val":    {"amount": d["offal_val"],    "qty": 0},
                        "feed_sale":    {"amount": d["feed_sale"],    "qty": d["feed_sale_qty"]},
                        "feed_trans_r": {"amount": d["feed_trans_r"], "qty": d["feed_trans_r_qty"]},
                        "feed_rem_val": {"amount": d["feed_rem_val"], "qty": d["feed_rem_qty"]},
                        "drug_return":  {"amount": d["drug_return"],  "qty": 0},
                        "gas_return":   {"amount": d["gas_return"],   "qty": 0},
                    }
                    db.save_batch_costs(b_id, costs_dict, conn=conn)
                    db.save_batch_revenues(b_id, revenues_dict, conn=conn)
                    conn.commit()
            except Exception as e:
                logger.exception("Failed to save batch %s", self.batch_id or "new")
                return messagebox.showerror("خطأ", f"فشل حفظ الدفعة:\n{e}", parent=self)
    
            show_success(self, "تم حفظ الدفعة بنجاح", status_message=f"تم حفظ الدفعة {d['batch_num'] or b_id}")
            if self.on_save: self.on_save()
            self.destroy()
    

    return BatchForm
