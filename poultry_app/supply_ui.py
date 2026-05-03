import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
import os
from poultry_app.database import db

# دالة مساعدة لتهيئة النص العربي للـ PDF
def prepare_text(text):
    try:
        from bidi.algorithm import get_display
        import arabic_reshaper
        if not text: return ""
        reshaped_text = arabic_reshaper.reshape(str(text))
        return get_display(reshaped_text)
    except:
        return str(text)

def create_supply_window(ctx):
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

    class SupplyWarehouseWindow(ToplevelBase):
        def __init__(self, master):
            super().__init__(master)
            self.title("نظام مخازن العنابر (كميات)")
            self.geometry("1150x800")
            if center_window: center_window(self)
            self.grab_set()
            
            self._init_vars()
            self._build_ui()
            self._load_initial_data()

        def _init_vars(self):
            # جلب العنابر والمواد من القاعدة
            self.warehouses = db.fetch_all("SELECT id, name FROM warehouses ORDER BY name")
            self.items = db.get_supply_items()
            self.wh_names = [w["name"] for w in self.warehouses]
            self.item_names = [i["name_ar"] for i in self.items]
            
            # خرائط الدفعات
            self.wh_batches_in = {}
            self.wh_batches_out = {}

            # متغيرات الإدخال (توريد)
            self.edit_id_in = None
            self.v_in_wh = tk.StringVar()
            self.v_in_batch = tk.StringVar()
            self.v_in_item = tk.StringVar()
            self.v_in_date = tk.StringVar(value=date.today().isoformat())
            self.v_in_qty = tk.StringVar()
            self.v_in_notes = tk.StringVar()

            # متغيرات الإدخال (صرف)
            self.edit_id_out = None
            self.v_out_wh = tk.StringVar()
            self.v_out_batch = tk.StringVar()
            self.v_out_item = tk.StringVar()
            self.v_out_date = tk.StringVar(value=date.today().isoformat())
            self.v_out_qty = tk.StringVar()
            self.v_out_order = tk.StringVar()
            self.v_out_notes = tk.StringVar()

            # متغيرات التقرير
            self.v_rep_date = tk.StringVar(value=date.today().isoformat())

        def _build_ui(self):
            # Header
            hdr = UIFrame(self, bg=CLR.get("header", "#1F4E79"), pady=10)
            hdr.pack(fill="x")
            UILabel(hdr, text="🏪 إدارة مخازن العنابر (تتبع الكميات والتعميد على الدفعات)", font=FT_TITLE, 
                    bg=CLR.get("header", "#1F4E79"), fg="white").pack()

            # Notebook (Tabs)
            self.nb = ttk.Notebook(self)
            self.nb.pack(fill="both", expand=True, padx=10, pady=10)

            self.tab_rep = UIFrame(self.nb)
            self.tab_in = UIFrame(self.nb)
            self.tab_out = UIFrame(self.nb)

            self.nb.add(self.tab_rep, text="📊 أرصدة المخازن")
            self.nb.add(self.tab_in, text="📥 توريد وارد")
            self.nb.add(self.tab_out, text="📤 صرف (نشارة/غاز)")

            self._build_tab_in()
            self._build_tab_out()
            self._build_tab_rep()

        def _build_tab_in(self):
            frm = UILabelFrame(self.tab_in, text="بيانات التوريد", padding=15)
            frm.pack(fill="x", padx=10, pady=10)

            grid_opts = {"sticky": "e", "padx": 5, "pady": 5}
            
            UILabel(frm, text="العنبر:").grid(row=0, column=0, **grid_opts)
            self.cb_in_wh = ttk.Combobox(frm, textvariable=self.v_in_wh, values=self.wh_names, state="readonly", width=20)
            self.cb_in_wh.grid(row=0, column=1, sticky="w")
            self.cb_in_wh.bind("<<ComboboxSelected>>", lambda e: self._update_batches_cb("in"))

            UILabel(frm, text="رقم الدفعة:").grid(row=0, column=2, **grid_opts)
            self.cb_in_batch = ttk.Combobox(frm, textvariable=self.v_in_batch, state="readonly", width=15)
            self.cb_in_batch.grid(row=0, column=3, sticky="w")

            UILabel(frm, text="المادة:").grid(row=0, column=4, **grid_opts)
            self.cb_in_item = ttk.Combobox(frm, textvariable=self.v_in_item, values=self.item_names, state="readonly", width=15)
            self.cb_in_item.grid(row=0, column=5, sticky="w")

            UILabel(frm, text="التاريخ:").grid(row=1, column=0, **grid_opts)
            e_date = UIEntry(frm, textvariable=self.v_in_date, width=15)
            e_date.grid(row=1, column=1, sticky="w")
            if bind_date_entry: bind_date_entry(e_date)

            UILabel(frm, text="الكمية:").grid(row=1, column=2, **grid_opts)
            e_qty = UIEntry(frm, textvariable=self.v_in_qty, width=15)
            e_qty.grid(row=1, column=3, sticky="w")
            if bind_numeric_entry: bind_numeric_entry(e_qty)

            UILabel(frm, text="ملاحظات:").grid(row=1, column=4, **grid_opts)
            UIEntry(frm, textvariable=self.v_in_notes, width=25).grid(row=1, column=5, sticky="w")

            self.btn_save_in = UIButton(frm, text="➕ حفظ التوريد", command=self._save_in, bootstyle="success")
            self.btn_save_in.grid(row=0, column=6, rowspan=2, padx=20)
            
            UIButton(frm, text="🔄 تراجع", command=self._reset_in, bootstyle="secondary").grid(row=0, column=7, rowspan=2)

            # الجدول
            cols = ("ID", "العنبر", "الدفعة", "المادة", "التاريخ", "الكمية", "الوحدة", "ملاحظات")
            self.tree_in = ttk.Treeview(self.tab_in, columns=cols, show="headings", height=15)
            for c in cols:
                self.tree_in.heading(c, text=c)
                self.tree_in.column(c, width=100, anchor="center")
            self.tree_in.column("ملاحظات", width=250)
            self.tree_in.pack(fill="both", expand=True, padx=10, pady=5)
            
            # أزرار التحكم
            btn_frm = UIFrame(self.tab_in, padding=5)
            btn_frm.pack(fill="x", padx=10)
            UIButton(btn_frm, text="✏️ تعديل المحدّد", command=self._edit_in, bootstyle="warning").pack(side="right", padx=5)
            UIButton(btn_frm, text="🗑 حذف المحدّد", command=self._delete_in, bootstyle="danger").pack(side="right", padx=5)

        def _build_tab_out(self):
            frm = UILabelFrame(self.tab_out, text="بيانات الصرف اليدوي", padding=15)
            frm.pack(fill="x", padx=10, pady=10)

            grid_opts = {"sticky": "e", "padx": 5, "pady": 5}
            
            UILabel(frm, text="العنبر:").grid(row=0, column=0, **grid_opts)
            self.cb_out_wh = ttk.Combobox(frm, textvariable=self.v_out_wh, values=self.wh_names, state="readonly", width=20)
            self.cb_out_wh.grid(row=0, column=1, sticky="w")
            self.cb_out_wh.bind("<<ComboboxSelected>>", lambda e: self._update_batches_cb("out"))

            UILabel(frm, text="رقم الدفعة:").grid(row=0, column=2, **grid_opts)
            self.cb_out_batch = ttk.Combobox(frm, textvariable=self.v_out_batch, state="readonly", width=15)
            self.cb_out_batch.grid(row=0, column=3, sticky="w")

            UILabel(frm, text="المادة:").grid(row=0, column=4, **grid_opts)
            out_items = [i["name_ar"] for i in self.items if i["code"] != "feed"]
            self.cb_out_item = ttk.Combobox(frm, textvariable=self.v_out_item, values=out_items, state="readonly", width=15)
            self.cb_out_item.grid(row=0, column=5, sticky="w")

            UILabel(frm, text="التاريخ:").grid(row=1, column=0, **grid_opts)
            e_date = UIEntry(frm, textvariable=self.v_out_date, width=15)
            e_date.grid(row=1, column=1, sticky="w")
            if bind_date_entry: bind_date_entry(e_date)

            UILabel(frm, text="الكمية:").grid(row=1, column=2, **grid_opts)
            e_qty = UIEntry(frm, textvariable=self.v_out_qty, width=15)
            e_qty.grid(row=1, column=3, sticky="w")
            if bind_numeric_entry: bind_numeric_entry(e_qty)

            UILabel(frm, text="رقم الأمر:").grid(row=1, column=4, **grid_opts)
            UIEntry(frm, textvariable=self.v_out_order, width=15).grid(row=1, column=5, sticky="w")

            UILabel(frm, text="ملاحظات:").grid(row=2, column=0, **grid_opts)
            UIEntry(frm, textvariable=self.v_out_notes, width=50).grid(row=2, column=1, columnspan=3, sticky="w")

            self.btn_save_out = UIButton(frm, text="➕ حفظ الصرف", command=self._save_out, bootstyle="success")
            self.btn_save_out.grid(row=0, column=6, rowspan=2, padx=20)
            
            UIButton(frm, text="🔄 تراجع", command=self._reset_out, bootstyle="secondary").grid(row=0, column=7, rowspan=2)

            info_lbl = UILabel(self.tab_out, text="⚠️ استهلاك العلف يُحسب تلقائياً من السجل اليومي.", foreground="blue", font=FT_SMALL)
            info_lbl.pack(pady=2)

            # الجدول
            cols = ("ID", "العنبر", "الدفعة", "المادة", "التاريخ", "الكمية", "رقم الأمر", "ملاحظات")
            self.tree_out = ttk.Treeview(self.tab_out, columns=cols, show="headings", height=15)
            for c in cols:
                self.tree_out.heading(c, text=c)
                self.tree_out.column(c, width=100, anchor="center")
            self.tree_out.pack(fill="both", expand=True, padx=10, pady=5)
            
            # أزرار التحكم
            btn_frm = UIFrame(self.tab_out, padding=5)
            btn_frm.pack(fill="x", padx=10)
            UIButton(btn_frm, text="✏️ تعديل المحدّد", command=self._edit_out, bootstyle="warning").pack(side="right", padx=5)
            UIButton(btn_frm, text="🗑 حذف المحدّد", command=self._delete_out, bootstyle="danger").pack(side="right", padx=5)

        def _build_tab_rep(self):
            filter_frm = UIFrame(self.tab_rep, padding=10)
            filter_frm.pack(fill="x")
            
            UILabel(filter_frm, text="عرض الأرصدة حتى تاريخ:", font=FT_HEADER).pack(side="right", padx=10)
            e_date = UIEntry(filter_frm, textvariable=self.v_rep_date, width=15, font=FT_HEADER)
            e_date.pack(side="right", padx=10)
            if bind_date_entry: bind_date_entry(e_date)
            
            UIButton(filter_frm, text="🔍 تحديث", command=self._load_balance, bootstyle="primary").pack(side="right", padx=10)
            UIButton(filter_frm, text="🖨 تصدير PDF", command=self._export_pdf, bootstyle="info").pack(side="left", padx=10)

            cols = ("رصيد", "إجمالي منصرف", "إجمالي وارد", "الوحدة", "اسم الصنف", "رقم الدفعة", "اسم العنبر")
            self.tree_rep = ttk.Treeview(self.tab_rep, columns=cols, show="headings")
            for c in cols:
                self.tree_rep.heading(c, text=c)
                w = 120 if c in ("اسم العنبر", "اسم الصنف") else 100
                self.tree_rep.column(c, width=w, anchor="center")
            
            self.tree_rep.tag_configure("low", background="#fff0f0")
            self.tree_rep.pack(fill="both", expand=True, padx=10, pady=10)

        # ─── الدوال المنطقية ───

        def _update_batches_cb(self, mode):
            wh_name = self.v_in_wh.get() if mode == "in" else self.v_out_wh.get()
            if not wh_name: return
            wh_id = next(w["id"] for w in self.warehouses if w["name"] == wh_name)
            batches = db.get_warehouse_batches(wh_id)
            vals = [""] + [f"{b['batch_num'] or b['id']}" for b in batches]
            mapping = {f"{b['batch_num'] or b['id']}": b["id"] for b in batches}
            
            if mode == "in":
                self.cb_in_batch["values"] = vals
                self.wh_batches_in = mapping
                self.v_in_batch.set("")
            else:
                self.cb_out_batch["values"] = vals
                self.wh_batches_out = mapping
                self.v_out_batch.set("")

        def _load_initial_data(self):
            self._load_in_history()
            self._load_out_history()
            self._load_balance()

        def _load_in_history(self):
            for i in self.tree_in.get_children(): self.tree_in.delete(i)
            records = db.get_supply_in_records()
            items_dict = {i["code"]: i for i in self.items}
            for r in records:
                unit = items_dict.get(r["item_code"], {}).get("unit", "")
                name = items_dict.get(r["item_code"], {}).get("name_ar", r["item_code"])
                self.tree_in.insert("", "end", values=(r["id"], r["warehouse_name"], r["batch_num"] or "", 
                                                      name, r["supply_date"], fmt_num(r["qty"], 2), unit, r["notes"]))

        def _load_out_history(self):
            for i in self.tree_out.get_children(): self.tree_out.delete(i)
            records = db.get_supply_out_records()
            items_dict = {i["code"]: i for i in self.items}
            for r in records:
                name = items_dict.get(r["item_code"], {}).get("name_ar", r["item_code"])
                self.tree_out.insert("", "end", values=(r["id"], r["warehouse_name"], r["batch_num"] or "",
                                                       name, r["out_date"], fmt_num(r["qty"], 2), r["order_num"], r["notes"]))

        def _load_balance(self):
            for i in self.tree_rep.get_children(): self.tree_rep.delete(i)
            try:
                dt = self.v_rep_date.get()
                balances = db.get_supply_balance(dt)
                for b in balances:
                    tag = "low" if b["balance"] <= 0 else ""
                    self.tree_rep.insert("", "end", values=(
                        fmt_num(b["balance"], 2), fmt_num(b["total_out"], 2),
                        fmt_num(b["total_in"], 2), b["unit"], b["item_name"],
                        b["batch_num"], b["warehouse_name"]
                    ), tags=(tag,))
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل تحميل التقرير: {e}")

        def _save_in(self):
            wh_name = self.v_in_wh.get()
            item_name = self.v_in_item.get()
            qty = self.v_in_qty.get()
            dt = self.v_in_date.get()
            
            if not wh_name or not item_name or not qty:
                return messagebox.showwarning("تنبيه", "يرجى إكمال البيانات الأساسية")
            
            wh_id = next(w["id"] for w in self.warehouses if w["name"] == wh_name)
            item_code = next(i["code"] for i in self.items if i["name_ar"] == item_name)
            batch_id = self.wh_batches_in.get(self.v_in_batch.get())
            if batch_id:
                b = db.fetch_one("SELECT is_closed FROM batches WHERE id=?", (batch_id,))
                if b and b["is_closed"]:
                    return messagebox.showwarning("تنبيه", "هذه الدفعة مقفلة. لا يمكن التوريد إليها.")

            try:
                db.add_supply_in(wh_id, item_code, dt, qty, self.v_in_notes.get(), batch_id, self.edit_id_in)
                self._reset_in()
                self._load_in_history()
                self._load_balance()
                messagebox.showinfo("تم", "تم حفظ سجل التوريد")
            except Exception as e:
                messagebox.showerror("خطأ", str(e))

        def _reset_in(self):
            self.edit_id_in = None
            self.v_in_qty.set("")
            self.v_in_notes.set("")
            self.btn_save_in.configure(text="➕ حفظ التوريد")

        def _edit_in(self):
            sel = self.tree_in.selection()
            if not sel: return messagebox.showwarning("تنبيه", "اختر السجل للتعديل")
            vals = self.tree_in.item(sel[0])["values"]
            self.edit_id_in = vals[0]
            self.v_in_wh.set(vals[1])
            self._update_batches_cb("in")
            self.v_in_batch.set(str(vals[2]))
            self.v_in_item.set(vals[3])
            self.v_in_date.set(vals[4])
            self.v_in_qty.set(str(vals[5]).replace(",", ""))
            self.v_in_notes.set(vals[7])
            self.btn_save_in.configure(text="✏️ تحديث التوريد")

        def _delete_in(self):
            sel = self.tree_in.selection()
            if not sel: return
            if not messagebox.askyesno("حذف", "هل أنت متأكد من حذف هذا التوريد؟"): return
            rid = self.tree_in.item(sel[0])["values"][0]
            db.delete_supply_in(rid)
            self._load_in_history()
            self._load_balance()

        def _save_out(self):
            wh_name = self.v_out_wh.get()
            item_name = self.v_out_item.get()
            qty = self.v_out_qty.get()
            dt = self.v_out_date.get()
            
            if not wh_name or not item_name or not qty:
                return messagebox.showwarning("تنبيه", "يرجى إكمال البيانات الأساسية")
            
            wh_id = next(w["id"] for w in self.warehouses if w["name"] == wh_name)
            item_code = next(i["code"] for i in self.items if i["name_ar"] == item_name)
            batch_id = self.wh_batches_out.get(self.v_out_batch.get())
            if batch_id:
                b = db.fetch_one("SELECT is_closed FROM batches WHERE id=?", (batch_id,))
                if b and b["is_closed"]:
                    return messagebox.showwarning("تنبيه", "هذه الدفعة مقفلة. لا يمكن الصرف منها.")

            try:
                db.add_supply_out(wh_id, item_code, dt, qty, self.v_out_order.get(), self.v_out_notes.get(), batch_id, self.edit_id_out)
                self._reset_out()
                self._load_out_history()
                self._load_balance()
                messagebox.showinfo("تم", "تم حفظ سجل الصرف")
            except Exception as e:
                messagebox.showerror("خطأ", str(e))

        def _reset_out(self):
            self.edit_id_out = None
            self.v_out_qty.set("")
            self.v_out_order.set("")
            self.v_out_notes.set("")
            self.btn_save_out.configure(text="➕ حفظ الصرف")

        def _edit_out(self):
            sel = self.tree_out.selection()
            if not sel: return messagebox.showwarning("تنبيه", "اختر السجل للتعديل")
            vals = self.tree_out.item(sel[0])["values"]
            self.edit_id_out = vals[0]
            self.v_out_wh.set(vals[1])
            self._update_batches_cb("out")
            self.v_out_batch.set(str(vals[2]))
            self.v_out_item.set(vals[3])
            self.v_out_date.set(vals[4])
            self.v_out_qty.set(str(vals[5]).replace(",", ""))
            self.v_out_order.set(vals[6])
            self.v_out_notes.set(vals[7])
            self.btn_save_out.configure(text="✏️ تحديث الصرف")

        def _delete_out(self):
            sel = self.tree_out.selection()
            if not sel: return
            if not messagebox.askyesno("حذف", "هل أنت متأكد من حذف سجل الصرف هذا؟"): return
            rid = self.tree_out.item(sel[0])["values"][0]
            db.delete_supply_out(rid)
            self._load_out_history()
            self._load_balance()

        def _export_pdf(self):
            try:
                from fpdf import FPDF
            except ImportError:
                return messagebox.showerror("خطأ", "مكتبة fpdf غير مثبتة")

            path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")],
                                               initialfile=f"أرصدة_المخازن_{date.today().isoformat()}.pdf")
            if not path: return

            try:
                pdf = FPDF(orientation='P', unit='mm', format='A4')
                pdf.add_page()
                # محاولة تحميل خط يدعم العربية
                font_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Times-New-Roman.ttf")
                if os.path.exists(font_path):
                    pdf.add_font('Arabic', '', font_path, uni=True)
                    pdf.set_font('Arabic', '', 14)
                else:
                    pdf.set_font('Arial', 'B', 14)

                pdf.cell(0, 10, prepare_text("تقرير أرصدة مخازن العنابر (كميات)"), ln=True, align='C')
                pdf.cell(0, 8, prepare_text(f"حتى تاريخ: {self.v_rep_date.get()}"), ln=True, align='C')
                pdf.ln(5)

                # رؤوس الجدول (ترتيب من اليمين للأمام لتقرأ من اليمين لليسار)
                hdrs = ["رصيد", "إجمالي منصرف", "إجمالي وارد", "الوحدة", "اسم الصنف", "رقم الدفعة", "اسم العنبر"]
                w = [20, 25, 25, 20, 35, 30, 35]
                pdf.set_fill_color(200, 220, 255)
                for i, h in enumerate(hdrs):
                    pdf.cell(w[i], 10, prepare_text(h), 1, 0, 'C', True)
                pdf.ln()

                # البيانات
                balances = db.get_supply_balance(self.v_rep_date.get())
                pdf.set_font('Arabic', '', 11) if os.path.exists(font_path) else pdf.set_font('Arial', '', 10)
                for b in balances:
                    pdf.cell(w[0], 8, fmt_num(b["balance"], 2), 1, 0, 'C')
                    pdf.cell(w[1], 8, fmt_num(b["total_out"], 2), 1, 0, 'C')
                    pdf.cell(w[2], 8, fmt_num(b["total_in"], 2), 1, 0, 'C')
                    pdf.cell(w[3], 8, prepare_text(b["unit"]), 1, 0, 'C')
                    pdf.cell(w[4], 8, prepare_text(b["item_name"]), 1, 0, 'C')
                    pdf.cell(w[5], 8, prepare_text(b["batch_num"]), 1, 0, 'C')
                    pdf.cell(w[6], 8, prepare_text(b["warehouse_name"]), 1, 0, 'C')
                    pdf.ln()

                pdf.output(path)
                messagebox.showinfo("تم", f"تم تصدير التقرير بنجاح:\n{path}")
                os.startfile(path)
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل تصدير PDF: {e}")

    return SupplyWarehouseWindow
