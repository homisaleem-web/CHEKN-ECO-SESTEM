import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
import os
from poultry_app.database import db

def prepare_text(text):
    try:
        from bidi.algorithm import get_display
        import arabic_reshaper
        if not text: return ""
        reshaped_text = arabic_reshaper.reshape(str(text))
        return get_display(reshaped_text)
    except:
        return str(text)

def create_assets_window(ctx):
    ToplevelBase = ctx.get("ToplevelBase", tk.Toplevel)
    UIFrame = ctx.get("UIFrame", ttk.Frame)
    UILabel = ctx.get("UILabel", ttk.Label)
    UIButton = ctx.get("UIButton", ttk.Button)
    UIEntry = ctx.get("UIEntry", ttk.Entry)
    UILabelFrame = ctx.get("UILabelFrame", ttk.Labelframe)
    CLR = ctx.get("CLR", {})
    FT_TITLE = ctx.get("FT_TITLE", ("Arial", 14, "bold"))
    FT_HEADER = ctx.get("FT_HEADER", ("Arial", 12, "bold"))
    FT_BODY = ctx.get("FT_BODY", ("Arial", 11))
    FT_SMALL = ctx.get("FT_SMALL", ("Arial", 10))
    center_window = ctx.get("center_window")
    bind_date_entry = ctx.get("bind_date_entry")
    bind_numeric_entry = ctx.get("bind_numeric_entry")
    fmt_num = ctx.get("fmt_num", lambda x, d=0: str(x))

    class AssetsManagementWindow(ToplevelBase):
        def __init__(self, master):
            super().__init__(master)
            self.title("إدارة الأصول والمعدات")
            self.geometry("1200x850")
            if center_window: center_window(self)
            self.grab_set()
            
            self._init_vars()
            self._build_ui()
            self._load_initial_data()

        def _init_vars(self):
            self.warehouses = db.fetch_all("SELECT id, name FROM warehouses ORDER BY name")
            self.wh_names = ["بلا عنبر"] + [w["name"] for w in self.warehouses]
            self.wh_id_map = {w["name"]: w["id"] for w in self.warehouses}
            self.wh_id_map["بلا عنبر"] = None
            
            self.edit_id = None
            self.v_name = tk.StringVar()
            self.v_category = tk.StringVar() # نص حر كما طلب المستخدم
            self.v_wh = tk.StringVar(value="بلا عنبر")
            self.v_p_date = tk.StringVar(value=date.today().isoformat())
            self.v_p_price = tk.StringVar(value="0")
            self.v_status = tk.StringVar(value="نشط")
            self.v_notes = tk.StringVar()
            
            # متغيرات النقل
            self.v_trans_to_wh = tk.StringVar()
            self.v_trans_date = tk.StringVar(value=date.today().isoformat())
            self.v_trans_reason = tk.StringVar()

            # متغيرات الصيانة
            self.v_maint_date = tk.StringVar(value=date.today().isoformat())
            self.v_maint_type = tk.StringVar(value="إصلاح")
            self.v_maint_cost = tk.StringVar(value="0")
            self.v_maint_by = tk.StringVar()
            self.v_maint_notes = tk.StringVar()

        def _build_ui(self):
            hdr = UIFrame(self, bg=CLR.get("header", "#1F4E79"), pady=10)
            hdr.pack(fill="x")
            UILabel(hdr, text="🚜 إدارة الأصول والمعدات وصيانتها", font=FT_TITLE, 
                    bg=CLR.get("header", "#1F4E79"), fg="white").pack()

            nb = ttk.Notebook(self)
            nb.pack(fill="both", expand=True, padx=10, pady=10)

            self.tab_assets = UIFrame(nb)
            self.tab_maint  = UIFrame(nb)
            self.tab_trans  = UIFrame(nb)

            nb.add(self.tab_assets, text="📦 قائمة الأصول")
            nb.add(self.tab_maint,  text="🔧 سجل الصيانة")
            nb.add(self.tab_trans,  text="🚚 سجل التنقلات")

            self._build_assets_tab()
            self._build_maint_tab()
            self._build_trans_tab()

        def _build_assets_tab(self):
            # نموذج الإضافة
            frm = UILabelFrame(self.tab_assets, text="بيانات المعدة / الأصل", padding=10)
            frm.pack(fill="x", padx=10, pady=5)

            grid_opts = {"sticky": "e", "padx": 5, "pady": 5}
            
            UILabel(frm, text="اسم المعدة:").grid(row=0, column=0, **grid_opts)
            UIEntry(frm, textvariable=self.v_name, width=30).grid(row=0, column=1, sticky="w")

            UILabel(frm, text="التصنيف:").grid(row=0, column=2, **grid_opts)
            UIEntry(frm, textvariable=self.v_category, width=20).grid(row=0, column=3, sticky="w")

            UILabel(frm, text="العنبر الحالي:").grid(row=0, column=4, **grid_opts)
            self.cb_wh = ttk.Combobox(frm, textvariable=self.v_wh, values=self.wh_names, state="readonly", width=15)
            self.cb_wh.grid(row=0, column=5, sticky="w")

            UILabel(frm, text="تاريخ الشراء:").grid(row=1, column=0, **grid_opts)
            e_pdate = UIEntry(frm, textvariable=self.v_p_date, width=15)
            e_pdate.grid(row=1, column=1, sticky="w")
            if bind_date_entry: bind_date_entry(e_pdate)

            UILabel(frm, text="سعر الشراء:").grid(row=1, column=2, **grid_opts)
            e_price = UIEntry(frm, textvariable=self.v_p_price, width=15)
            e_price.grid(row=1, column=3, sticky="w")
            if bind_numeric_entry: bind_numeric_entry(e_price)

            UILabel(frm, text="الحالة:").grid(row=1, column=4, **grid_opts)
            ttk.Combobox(frm, textvariable=self.v_status, values=["نشط", "تحت الصيانة", "تالف", "مباع"], state="readonly", width=15).grid(row=1, column=5, sticky="w")

            UILabel(frm, text="ملاحظات:").grid(row=2, column=0, **grid_opts)
            UIEntry(frm, textvariable=self.v_notes, width=60).grid(row=2, column=1, columnspan=3, sticky="w")

            self.btn_save = UIButton(frm, text="➕ حفظ المعدة", command=self._save_asset, bootstyle="success")
            self.btn_save.grid(row=2, column=4, padx=5)
            UIButton(frm, text="🔄 تراجع", command=self._reset_form, bootstyle="secondary").grid(row=2, column=5)

            # الفلترة والتصدير
            filter_frm = UIFrame(self.tab_assets, padding=5)
            filter_frm.pack(fill="x", padx=10)
            
            UILabel(filter_frm, text="تصفية حسب العنبر:").pack(side="right", padx=5)
            self.v_filter_wh = tk.StringVar(value="الكل")
            cb_filter = ttk.Combobox(filter_frm, textvariable=self.v_filter_wh, values=["الكل"] + self.wh_names, state="readonly", width=15)
            cb_filter.pack(side="right", padx=5)
            cb_filter.bind("<<ComboboxSelected>>", lambda e: self._load_assets())
            
            UIButton(filter_frm, text="📊 تصدير Excel لمخزن الأصول", command=self._export_excel, bootstyle="info").pack(side="left", padx=5)
            UIButton(filter_frm, text="📄 تصدير PDF لمخزن الأصول", command=self._export_pdf, bootstyle="info-outline").pack(side="left", padx=5)

            # الجدول
            cols = ("ID", "اسم المعدة", "التصنيف", "العنبر", "تاريخ الشراء", "سعر الشراء", "الحالة", "ملاحظات")
            self.tree_assets = ttk.Treeview(self.tab_assets, columns=cols, show="headings", height=15)
            for c in cols:
                self.tree_assets.heading(c, text=c)
                self.tree_assets.column(c, width=100, anchor="center")
            self.tree_assets.column("ملاحظات", width=200)
            self.tree_assets.pack(fill="both", expand=True, padx=10, pady=5)
            self.tree_assets.bind("<<TreeviewSelect>>", self._on_asset_select)

            # أزرار النقل والحذف
            btn_frm = UIFrame(self.tab_assets, padding=5)
            btn_frm.pack(fill="x", padx=10)
            UIButton(btn_frm, text="✏️ تعديل", command=self._edit_asset, bootstyle="warning").pack(side="right", padx=5)
            UIButton(btn_frm, text="🗑 حذف", command=self._delete_asset, bootstyle="danger").pack(side="right", padx=5)
            UIButton(btn_frm, text="🚚 نقل لعنبر آخر", command=self._show_transfer_dialog, bootstyle="primary").pack(side="left", padx=5)

        def _build_maint_tab(self):
            self.lbl_maint_target = UILabel(self.tab_maint, text="🔧 سجل الصيانة للمعدة: (اختر معدة من القائمة)", font=FT_HEADER, foreground="blue")
            self.lbl_maint_target.pack(pady=10)

            frm = UILabelFrame(self.tab_maint, text="إضافة سجل صيانة", padding=10)
            frm.pack(fill="x", padx=10, pady=5)

            grid_opts = {"sticky": "e", "padx": 5, "pady": 5}
            UILabel(frm, text="التاريخ:").grid(row=0, column=0, **grid_opts)
            e_mdate = UIEntry(frm, textvariable=self.v_maint_date, width=15)
            e_mdate.grid(row=0, column=1, sticky="w")
            if bind_date_entry: bind_date_entry(e_mdate)

            UILabel(frm, text="نوع الصيانة:").grid(row=0, column=2, **grid_opts)
            UIEntry(frm, textvariable=self.v_maint_type, width=15).grid(row=0, column=3, sticky="w")

            UILabel(frm, text="التكلفة:").grid(row=0, column=4, **grid_opts)
            e_mcost = UIEntry(frm, textvariable=self.v_maint_cost, width=15)
            e_mcost.grid(row=0, column=5, sticky="w")
            if bind_numeric_entry: bind_numeric_entry(e_mcost)

            UILabel(frm, text="الجهة المنفذة:").grid(row=1, column=0, **grid_opts)
            UIEntry(frm, textvariable=self.v_maint_by, width=20).grid(row=1, column=1, sticky="w")

            UILabel(frm, text="ملاحظات:").grid(row=1, column=2, **grid_opts)
            UIEntry(frm, textvariable=self.v_maint_notes, width=50).grid(row=1, column=3, columnspan=3, sticky="w")

            UIButton(frm, text="➕ حفظ السجل", command=self._save_maintenance, bootstyle="success").grid(row=0, column=6, rowspan=2, padx=10)

            cols = ("التاريخ", "النوع", "التكلفة", "المنفذ", "ملاحظات")
            self.tree_maint = ttk.Treeview(self.tab_maint, columns=cols, show="headings")
            for c in cols:
                self.tree_maint.heading(c, text=c)
                self.tree_maint.column(c, width=120, anchor="center")
            self.tree_maint.column("ملاحظات", width=300)
            self.tree_maint.pack(fill="both", expand=True, padx=10, pady=10)

        def _build_trans_tab(self):
            self.lbl_trans_target = UILabel(self.tab_trans, text="🚚 سجل تنقلات المعدة: (اختر معدة من القائمة)", font=FT_HEADER, foreground="blue")
            self.lbl_trans_target.pack(pady=10)

            cols = ("التاريخ", "من عنبر", "إلى عنبر", "السبب")
            self.tree_trans = ttk.Treeview(self.tab_trans, columns=cols, show="headings")
            for c in cols:
                self.tree_trans.heading(c, text=c)
                self.tree_trans.column(c, width=150, anchor="center")
            self.tree_trans.column("السبب", width=300)
            self.tree_trans.pack(fill="both", expand=True, padx=10, pady=10)

        # ─── الدوال المنطقية ───

        def _load_initial_data(self):
            self._load_assets()

        def _load_assets(self):
            for i in self.tree_assets.get_children(): self.tree_assets.delete(i)
            f_wh = self.v_filter_wh.get()
            wh_id = self.wh_id_map.get(f_wh) if f_wh != "الكل" else None
            
            assets = db.get_assets(wh_id)
            for a in assets:
                self.tree_assets.insert("", "end", values=(
                    a["id"], a["name"], a["category"], a["warehouse_name"] or "بلا عنبر",
                    a["purchase_date"], fmt_num(a["purchase_price"], 2), a["status"], a["notes"]
                ))

        def _on_asset_select(self, event):
            sel = self.tree_assets.selection()
            if not sel: return
            vals = self.tree_assets.item(sel[0])["values"]
            self.lbl_maint_target.configure(text=f"🔧 سجل الصيانة للمعدة: {vals[1]}")
            self.lbl_trans_target.configure(text=f"🚚 سجل تنقلات المعدة: {vals[1]}")
            self._load_maintenance(vals[0])
            self._load_transfers(vals[0])

        def _load_maintenance(self, asset_id):
            for i in self.tree_maint.get_children(): self.tree_maint.delete(i)
            records = db.get_asset_maintenance(asset_id)
            for r in records:
                self.tree_maint.insert("", "end", values=(
                    r["maint_date"], r["maint_type"], fmt_num(r["cost"], 2),
                    r["performed_by"], r["notes"]
                ))

        def _load_transfers(self, asset_id):
            for i in self.tree_trans.get_children(): self.tree_trans.delete(i)
            records = db.get_asset_transfers(asset_id)
            for r in records:
                self.tree_trans.insert("", "end", values=(
                    r["transfer_date"], r["from_name"] or "بلا عنبر",
                    r["to_name"] or "بلا عنبر", r["reason"]
                ))

        def _save_asset(self):
            name = self.v_name.get().strip()
            if not name: return messagebox.showwarning("تنبيه", "اسم المعدة مطلوب")
            
            wh_id = self.wh_id_map.get(self.v_wh.get())
            try:
                db.save_asset(self.edit_id, name, self.v_category.get(), wh_id,
                             self.v_p_date.get(), self.v_p_price.get(),
                             self.v_status.get(), self.v_notes.get())
                self._reset_form()
                self._load_assets()
                messagebox.showinfo("تم", "تم حفظ بيانات المعدة بنجاح")
            except Exception as e:
                messagebox.showerror("خطأ", str(e))

        def _reset_form(self):
            self.edit_id = None
            self.v_name.set("")
            self.v_category.set("")
            self.v_wh.set("بلا عنبر")
            self.v_p_date.set(date.today().isoformat())
            self.v_p_price.set("0")
            self.v_status.set("نشط")
            self.v_notes.set("")
            self.btn_save.configure(text="➕ حفظ المعدة")

        def _edit_asset(self):
            sel = self.tree_assets.selection()
            if not sel: return messagebox.showwarning("تنبيه", "اختر المعدة للتعديل")
            v = self.tree_assets.item(sel[0])["values"]
            self.edit_id = v[0]
            self.v_name.set(v[1])
            self.v_category.set(v[2])
            self.v_wh.set(v[3])
            self.v_p_date.set(v[4])
            self.v_p_price.set(str(v[5]).replace(",", ""))
            self.v_status.set(v[6])
            self.v_notes.set(v[7])
            self.btn_save.configure(text="✏️ تحديث البيانات")

        def _delete_asset(self):
            sel = self.tree_assets.selection()
            if not sel: return
            if not messagebox.askyesno("حذف", "هل أنت متأكد من حذف هذه المعدة نهائياً؟"): return
            db.delete_asset(self.tree_assets.item(sel[0])["values"][0])
            self._load_assets()

        def _save_maintenance(self):
            sel = self.tree_assets.selection()
            if not sel: return messagebox.showwarning("تنبيه", "يجب اختيار معدة من القائمة أولاً")
            asset_id = self.tree_assets.item(sel[0])["values"][0]
            
            try:
                db.add_maintenance(asset_id, self.v_maint_date.get(), self.v_maint_type.get(),
                                  self.v_maint_cost.get(), self.v_maint_by.get(), self.v_maint_notes.get())
                self._load_maintenance(asset_id)
                self.v_maint_cost.set("0")
                self.v_maint_notes.set("")
                messagebox.showinfo("تم", "تم تسجيل الصيانة بنجاح")
            except Exception as e:
                messagebox.showerror("خطأ", str(e))

        def _show_transfer_dialog(self):
            sel = self.tree_assets.selection()
            if not sel: return messagebox.showwarning("تنبيه", "اختر المعدة المراد نقلها")
            vals = self.tree_assets.item(sel[0])["values"]
            asset_id = vals[0]
            curr_wh = vals[3]

            win = tk.Toplevel(self)
            win.title("نقل معدة بين العنابر")
            win.geometry("400x350")
            if center_window: center_window(win)
            win.grab_set()

            UIFrame(win, padding=20).pack(fill="both", expand=True)
            main = win.winfo_children()[0]

            UILabel(main, text=f"نقل المعدة: {vals[1]}", font=FT_HEADER).pack(pady=5)
            UILabel(main, text=f"العنبر الحالي: {curr_wh}", foreground="grey").pack(pady=5)

            UILabel(main, text="إلى عنبر:").pack(pady=(10,0))
            cb = ttk.Combobox(main, textvariable=self.v_trans_to_wh, values=self.wh_names, state="readonly", width=25)
            cb.pack(pady=5)

            UILabel(main, text="التاريخ:").pack(pady=(10,0))
            e_dt = UIEntry(main, textvariable=self.v_trans_date, width=25)
            e_dt.pack(pady=5)
            if bind_date_entry: bind_date_entry(e_dt)

            UILabel(main, text="السبب:").pack(pady=(10,0))
            UIEntry(main, textvariable=self.v_trans_reason, width=40).pack(pady=5)

            def _do_transfer():
                to_wh = self.v_trans_to_wh.get()
                if to_wh == curr_wh: return messagebox.showwarning("تنبيه", "المعدة موجودة بالفعل في هذا العنبر")
                wh_id = self.wh_id_map.get(to_wh)
                try:
                    db.transfer_asset(asset_id, wh_id, self.v_trans_date.get(), self.v_trans_reason.get())
                    self._load_assets()
                    win.destroy()
                    messagebox.showinfo("تم", f"تم نقل المعدة إلى {to_wh} بنجاح")
                except Exception as e:
                    messagebox.showerror("خطأ", str(e))

            UIButton(main, text="🚚 تأكيد النقل", command=_do_transfer, bootstyle="primary").pack(pady=20)

        def _export_excel(self):
            """تصدير تقرير مخزن الأصول في العنبر المحدد إلى Excel"""
            f_wh = self.v_filter_wh.get()
            wh_id = self.wh_id_map.get(f_wh) if f_wh != "الكل" else None
            assets = db.get_assets(wh_id)
            
            if not assets: return messagebox.showwarning("تنبيه", "لا توجد بيانات للتصدير")

            path = filedialog.asksaveasfilename(defaultextension=".xlsx", 
                                               filetypes=[("Excel", "*.xlsx")],
                                               initialfile=f"مخزن_الأصول_{f_wh}_{date.today().isoformat()}.xlsx")
            if not path: return

            try:
                import openpyxl
                from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
                
                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = "مخزن الأصول"
                ws.sheet_view.rightToLeft = True

                headers = ["ID", "اسم المعدة", "التصنيف", "العنبر", "تاريخ الشراء", "سعر الشراء", "الحالة", "ملاحظات"]
                ws.append(headers)
                
                # تنسيق الرأس
                header_fill = PatternFill("solid", fgColor="1F4E79")
                header_font = Font(color="FFFFFF", bold=True)
                for cell in ws[1]:
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = Alignment(horizontal="center")

                for a in assets:
                    ws.append([
                        a["id"], a["name"], a["category"], a["warehouse_name"] or "بلا عنبر",
                        a["purchase_date"], a["purchase_price"], a["status"], a["notes"]
                    ])

                # ضبط عرض الأعمدة
                for col in ws.columns:
                    max_length = 0
                    column = col[0].column_letter
                    for cell in col:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except: pass
                    ws.column_dimensions[column].width = max_length + 5

                wb.save(path)
                messagebox.showinfo("تم", f"تم تصدير التقرير بنجاح:\n{path}")
                os.startfile(path)
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل تصدير Excel: {e}")

        def _export_pdf(self):
            """تصدير تقرير مخزن الأصول في العنبر المحدد إلى PDF"""
            f_wh = self.v_filter_wh.get()
            wh_id = self.wh_id_map.get(f_wh) if f_wh != "الكل" else None
            assets = db.get_assets(wh_id)
            
            if not assets: return messagebox.showwarning("تنبيه", "لا توجد بيانات للتصدير")

            try:
                from fpdf import FPDF
            except ImportError:
                return messagebox.showerror("خطأ", "مكتبة fpdf غير مثبتة")

            path = filedialog.asksaveasfilename(defaultextension=".pdf", 
                                               filetypes=[("PDF", "*.pdf")],
                                               initialfile=f"مخزن_الأصول_{f_wh}_{date.today().isoformat()}.pdf")
            if not path: return

            try:
                pdf = FPDF(orientation='L', unit='mm', format='A4')
                pdf.add_page()
                
                # إعداد الخط العربي
                font_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Times-New-Roman.ttf")
                if os.path.exists(font_path):
                    pdf.add_font('Arabic', '', font_path, uni=True)
                    pdf.set_font('Arabic', '', 14)
                else:
                    pdf.set_font('Arial', 'B', 14)

                company = db.get_setting("company_name", "شركة آفاق الريف للدواجن")
                pdf.cell(0, 10, prepare_text(company), ln=True, align='C')
                pdf.set_font('Arabic', '', 16) if os.path.exists(font_path) else pdf.set_font('Arial', 'B', 16)
                pdf.cell(0, 10, prepare_text(f"تقرير مخزن الأصول والمعدات - {f_wh}"), ln=True, align='C')
                pdf.set_font('Arabic', '', 10) if os.path.exists(font_path) else pdf.set_font('Arial', '', 10)
                pdf.cell(0, 8, prepare_text(f"تاريخ التقرير: {date.today().isoformat()}"), ln=True, align='C')
                pdf.ln(5)

                # رؤوس الجدول
                hdrs = ["ملاحظات", "الحالة", "السعر", "التاريخ", "العنبر", "التصنيف", "اسم المعدة", "ID"]
                w = [60, 25, 25, 30, 30, 35, 60, 12] # Total 277mm for A4 Landscape (297-20)
                
                pdf.set_fill_color(31, 78, 121)
                pdf.set_text_color(255, 255, 255)
                for i, h in enumerate(hdrs):
                    pdf.cell(w[i], 10, prepare_text(h), 1, 0, 'C', True)
                pdf.ln()

                # البيانات
                pdf.set_text_color(0, 0, 0)
                for a in assets:
                    # سطر البيانات
                    pdf.cell(w[0], 8, prepare_text(a["notes"] or ""), 1, 0, 'R')
                    pdf.cell(w[1], 8, prepare_text(a["status"]), 1, 0, 'C')
                    pdf.cell(w[2], 8, fmt_num(a["purchase_price"], 2), 1, 0, 'C')
                    pdf.cell(w[3], 8, prepare_text(a["purchase_date"]), 1, 0, 'C')
                    pdf.cell(w[4], 8, prepare_text(a["warehouse_name"] or "بلا عنبر"), 1, 0, 'C')
                    pdf.cell(w[5], 8, prepare_text(a["category"]), 1, 0, 'C')
                    pdf.cell(w[6], 8, prepare_text(a["name"]), 1, 0, 'R')
                    pdf.cell(w[7], 8, str(a["id"]), 1, 0, 'C')
                    pdf.ln()

                pdf.output(path)
                messagebox.showinfo("تم", f"تم تصدير التقرير بنجاح:\n{path}")
                os.startfile(path)
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل تصدير PDF: {e}")

    return AssetsManagementWindow
