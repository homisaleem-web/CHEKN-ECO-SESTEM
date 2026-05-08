import logging
import os
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

from poultry_app.contracts_logic import rent_mode_label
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


def create_contract_windows(deps):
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

    class PartnerContractsReportWindow(ToplevelBase):
        def __init__(self, master):
            super().__init__(master)
            self.title("📊 تقرير العقود التشغيلية")
            self.geometry("1380x820")
            center_window(self)
            if not HAS_TTKB:
                self.configure(bg=CLR["bg"])
            self.resizable(True, True)
            self.grab_set()
            self._active_only = tk.BooleanVar(value=True)
            self._build()
            self._load()

        def _build(self):
            hdr = UIFrame(self, bg=CLR["header"], pady=10)
            hdr.pack(fill="x")
            UILabel(hdr, text="📊 تقرير العقود التشغيلية للشركاء", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)

            toolbar = UIFrame(self, bg=CLR["info_bg"], pady=6, padx=10)
            toolbar.pack(fill="x", padx=10, pady=8)
            tk.Checkbutton(toolbar, text="العقود النشطة فقط", variable=self._active_only, bg=CLR["info_bg"], activebackground=CLR["info_bg"], font=FT_SMALL, command=self._load).pack(side="right", padx=4)
            UIButton(toolbar, text="📥 تصدير Excel", font=FT_SMALL, cursor="hand2", command=self._export_excel).pack(side="left", padx=4)
            UIButton(toolbar, text="🔄 تحديث", font=FT_SMALL, cursor="hand2", command=self._load).pack(side="left", padx=4)

            self.sum_frm = UIFrame(self, bg=CLR["bg"], pady=4)
            self.sum_frm.pack(fill="x", padx=10)

            frm = UIFrame(self, bg=CLR["bg"])
            frm.pack(fill="both", expand=True, padx=10, pady=8)
            cols = (
                "الشريك", "العقد", "العنبر", "الفترة", "الدفعات", "التشغيل المستخدم", "سقف التشغيل", "الرصيد",
                "نقل العلف الفعلي", "نقل العلف المسموح", "الإيجار الفعلي", "الإيجار المسموح", "الحالة"
            )
            self.tree = ttk.Treeview(frm, columns=cols, show="headings", selectmode="browse")
            widths = [130, 140, 120, 180, 70, 120, 120, 110, 120, 130, 110, 130, 90]
            for c, w in zip(cols, widths):
                self.tree.heading(c, text=c, anchor="center")
                self.tree.column(c, width=w, anchor="center")
            self.tree.tag_configure("over", background="#fff0f0")
            self.tree.tag_configure("ok", background="#f0f9ea")
            sb = ttk.Scrollbar(frm, command=self.tree.yview)
            self.tree.configure(yscrollcommand=sb.set)
            sb.pack(side="left", fill="y")
            self.tree.pack(fill="both", expand=True)

        def _load(self):
            rows = db.get_contract_report_rows(active_only=self._active_only.get())
            self._report_rows = rows
            self.tree.delete(*self.tree.get_children())

            total_contracts = len(rows)
            over_contracts = 0
            total_limit = 0.0
            total_used = 0.0
            for row in rows:
                total_limit += float(row.get("total_limit", 0) or 0)
                total_used += float(row.get("operational_used", 0) or 0)
                if row.get("is_over"):
                    over_contracts += 1
                status = "تجاوز" if row.get("is_over") else "ضمن الحدود"
                period = f"{row.get('date_from') or 'غير محدد'} → {row.get('date_to') or 'غير محدد'}"
                balance = row.get("total_balance")
                self.tree.insert("", "end", tags=("over" if row.get("is_over") else "ok",), values=(
                    row["partner_name"],
                    row["contract_name"] or "—",
                    row["warehouse_name"],
                    period,
                    row["batch_count"],
                    fmt_num(row["operational_used"]),
                    fmt_num(row["total_limit"]) if row.get("total_limit") else "—",
                    fmt_num(balance) if balance is not None else "—",
                    fmt_num(row["feed_trans_actual"]),
                    fmt_num(row["feed_trans_allowed"]) if row.get("feed_trans_allowed") is not None else "—",
                    fmt_num(row["rent_actual"]),
                    fmt_num(row["rent_allowed"]) if row.get("rent_allowed") is not None else "—",
                    status,
                ))

            for widget in self.sum_frm.winfo_children():
                widget.destroy()
            for lbl, val, bg, fg in [
                ("العقود", str(total_contracts), "#dce6f1", CLR["header"]),
                ("متجاوزة", str(over_contracts), CLR["loss_bg"], CLR["loss"]),
                ("سقف التشغيل", fmt_num(total_limit), "#fff2cc", CLR["warn"]),
                ("التشغيل المستخدم", fmt_num(total_used), CLR["info_bg"], CLR["accent"]),
                ("الرصيد الإجمالي", fmt_num(total_limit - total_used) if total_limit > 0 else "—",
                 CLR["profit_bg"] if total_limit == 0 or total_limit >= total_used else CLR["loss_bg"],
                 CLR["profit"] if total_limit == 0 or total_limit >= total_used else CLR["loss"]),
            ]:
                box = UIFrame(self.sum_frm, bg=bg, padx=12, pady=5, relief="solid", bd=1)
                box.pack(side="right", padx=3)
                UILabel(box, text=lbl, font=FT_TINY, bg=bg, fg=CLR["text2"]).pack()
                UILabel(box, text=val, font=("Arial", 11, "bold"), bg=bg, fg=fg).pack()

        def _export_excel(self):
            if not HAS_OPENPYXL:
                return messagebox.showerror("خطأ", "يرجى تثبيت openpyxl", parent=self)
            rows = getattr(self, "_report_rows", None) or db.get_contract_report_rows(active_only=self._active_only.get())
            path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel", "*.xlsx")],
                initialfile=f"تقرير_العقود_{datetime.now().strftime('%Y%m%d')}.xlsx",
                parent=self,
            )
            if not path:
                return

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "تقرير العقود"
            ws.sheet_view.rightToLeft = True

            hdr_fill = PatternFill("solid", fgColor="1F4E79")
            over_fill = PatternFill("solid", fgColor="FCE4D6")
            ok_fill = PatternFill("solid", fgColor="E2EFDA")
            sum_fill = PatternFill("solid", fgColor="DCE6F1")
            bold_font = Font(bold=True, color="FFFFFF")
            center = Alignment(horizontal="center", vertical="center")

            summary = [
                ("العقود", len(rows)),
                ("المتجاوزة", sum(1 for r in rows if r.get("is_over"))),
                ("سقف التشغيل", sum(float(r.get("total_limit", 0) or 0) for r in rows)),
                ("التشغيل المستخدم", sum(float(r.get("operational_used", 0) or 0) for r in rows)),
            ]
            for ci, (label, value) in enumerate(summary, 1):
                ws.cell(1, ci * 2 - 1, label)
                ws.cell(1, ci * 2, value)
                ws.cell(1, ci * 2 - 1).fill = sum_fill
                ws.cell(1, ci * 2).fill = sum_fill
                ws.cell(1, ci * 2 - 1).alignment = center
                ws.cell(1, ci * 2).alignment = center
                ws.cell(1, ci * 2 - 1).font = Font(bold=True)
                ws.cell(1, ci * 2).font = Font(bold=True)

            headers = [
                "الشريك", "العقد", "العنبر", "من تاريخ", "إلى تاريخ", "عدد الدفعات",
                "التشغيل المستخدم", "سقف التشغيل", "الرصيد",
                "كمية العلف طن", "نقل العلف الفعلي", "نقل العلف المسموح", "فرق نقل العلف",
                "نوع الإيجار", "الإيجار الفعلي", "الإيجار المسموح", "فرق الإيجار", "الحالة", "ملاحظات",
            ]
            for ci, header in enumerate(headers, 1):
                cell = ws.cell(3, ci, header)
                cell.fill = hdr_fill
                cell.font = bold_font
                cell.alignment = center

            for ri, row in enumerate(rows, 4):
                rent_mode_text = "—" if not row.get("rent_mode") else rent_mode_label(row.get("rent_mode"))
                values = [
                    row["partner_name"],
                    row["contract_name"] or "—",
                    row["warehouse_name"],
                    row.get("date_from") or "",
                    row.get("date_to") or "",
                    row["batch_count"],
                    row["operational_used"],
                    row["total_limit"] if row.get("total_limit") else "",
                    row["total_balance"] if row.get("total_balance") is not None else "",
                    row["feed_qty_total"],
                    row["feed_trans_actual"],
                    row["feed_trans_allowed"] if row.get("feed_trans_allowed") is not None else "",
                    row["feed_trans_balance"] if row.get("feed_trans_balance") is not None else "",
                    rent_mode_text,
                    row["rent_actual"],
                    row["rent_allowed"] if row.get("rent_allowed") is not None else "",
                    row["rent_balance"] if row.get("rent_balance") is not None else "",
                    "تجاوز" if row.get("is_over") else "ضمن الحدود",
                    row.get("notes") or "",
                ]
                fill = over_fill if row.get("is_over") else ok_fill
                for ci, value in enumerate(values, 1):
                    cell = ws.cell(ri, ci, value)
                    cell.alignment = center
                    cell.fill = fill

            widths = [18, 18, 16, 14, 14, 10, 14, 14, 14, 12, 14, 15, 14, 14, 14, 15, 14, 12, 26]
            for idx, width in enumerate(widths, 1):
                ws.column_dimensions[get_column_letter(idx)].width = width

            try:
                wb.save(path)
                show_success(self, "تم تصدير تقرير العقود إلى Excel بنجاح", status_message="تم تصدير تقرير العقود إلى Excel")
                try:
                    os.startfile(path)
                except Exception as e:
                    logger.info("Could not open exported contracts workbook automatically: %s", e)
            except PermissionError:
                messagebox.showerror("خطأ", "الملف مفتوح في Excel! أغلقه أولاً.", parent=self)

    class PartnerContractsManager(ToplevelBase):
        def __init__(self, master):
            super().__init__(master)
            self.title("🤝 عقود الشراكة التشغيلية")
            self.geometry("1280x820")
            center_window(self)
            if not HAS_TTKB:
                self.configure(bg=CLR["bg"])
            self.resizable(True, True)
            self.grab_set()
            self._cost_vars = {}
            self._build()
            self._load()

        def _build(self):
            hdr = UIFrame(self, bg=CLR["header"], pady=10)
            hdr.pack(fill="x")
            UILabel(hdr, text="🤝 إدارة عقود الشركاء وربطها بالعنابر", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)

            top = UILabelFrame(self, text="بيانات العقد", font=FT_HEADER, bg=CLR["bg"], padx=12, pady=8)
            top.pack(fill="x", padx=10, pady=8)

            self.v_contract_id = tk.StringVar()
            self.v_partner_name = tk.StringVar()
            self.v_contract_name = tk.StringVar()
            self.v_date_from = tk.StringVar()
            self.v_date_to = tk.StringVar()
            self.v_contract_total = tk.StringVar(value="0")
            self.v_feed_trans_ton_rate = tk.StringVar(value="0")
            self.v_rent_mode = tk.StringVar(value="")
            self.v_rent_amount = tk.StringVar(value="0")
            self.v_contract_notes = tk.StringVar()
            self.v_contract_active = tk.BooleanVar(value=True)
            self.v_contract_wh = tk.StringVar()
            self.v_partner_id_no = tk.StringVar()
            self.v_company_profit_percent = tk.StringVar(value="50")
            self.v_partner_profit_percent = tk.StringVar(value="50")
            self.v_archived_file_path = tk.StringVar()

            UILabel(top, text="اسم الشريك *", font=FT_SMALL, bg=CLR["bg"]).grid(row=0, column=0, sticky="e", padx=4, pady=6)
            UIEntry(top, textvariable=self.v_partner_name, width=22, font=FT_BODY, relief="solid").grid(row=0, column=1, sticky="ew", padx=4)
            UILabel(top, text="اسم العقد", font=FT_SMALL, bg=CLR["bg"]).grid(row=0, column=2, sticky="e", padx=4)
            UIEntry(top, textvariable=self.v_contract_name, width=22, font=FT_BODY, relief="solid").grid(row=0, column=3, sticky="ew", padx=4)
            UILabel(top, text="العنبر *", font=FT_SMALL, bg=CLR["bg"]).grid(row=0, column=4, sticky="e", padx=4)
            self.cbo_contract_wh = ttk.Combobox(top, textvariable=self.v_contract_wh, width=20, font=FT_BODY, state="readonly")
            self.cbo_contract_wh.grid(row=0, column=5, sticky="ew", padx=4)

            UILabel(top, text="من تاريخ", font=FT_SMALL, bg=CLR["bg"]).grid(row=1, column=0, sticky="e", padx=4, pady=6)
            ent_date_from = UIEntry(top, textvariable=self.v_date_from, width=16, font=FT_BODY, relief="solid")
            ent_date_from.grid(row=1, column=1, sticky="ew", padx=4)
            bind_date_entry(ent_date_from)
            UILabel(top, text="إلى تاريخ", font=FT_SMALL, bg=CLR["bg"]).grid(row=1, column=2, sticky="e", padx=4)
            ent_date_to = UIEntry(top, textvariable=self.v_date_to, width=16, font=FT_BODY, relief="solid")
            ent_date_to.grid(row=1, column=3, sticky="ew", padx=4)
            bind_date_entry(ent_date_to)
            UILabel(top, text="أجور نقل العلف / طن", font=FT_SMALL, bg=CLR["bg"]).grid(row=1, column=4, sticky="e", padx=4)
            ent_feed_rate = UIEntry(top, textvariable=self.v_feed_trans_ton_rate, width=16, font=FT_BODY, relief="solid")
            ent_feed_rate.grid(row=1, column=5, sticky="ew", padx=4)
            bind_numeric_entry(ent_feed_rate)

            UILabel(top, text="السقف الإجمالي", font=FT_SMALL, bg=CLR["bg"]).grid(row=2, column=0, sticky="e", padx=4, pady=6)
            ent_total = UIEntry(top, textvariable=self.v_contract_total, width=16, font=FT_BODY, relief="solid")
            ent_total.grid(row=2, column=1, sticky="ew", padx=4)
            bind_numeric_entry(ent_total)
            UILabel(top, text="نوع الإيجار", font=FT_SMALL, bg=CLR["bg"]).grid(row=2, column=2, sticky="e", padx=4)
            self.cbo_rent_mode = ttk.Combobox(top, textvariable=self.v_rent_mode, values=["", "لكل دفعة", "لفترة العقد"], width=14, font=FT_BODY, state="readonly")
            self.cbo_rent_mode.grid(row=2, column=3, sticky="ew", padx=4)
            UILabel(top, text="قيمة الإيجار", font=FT_SMALL, bg=CLR["bg"]).grid(row=2, column=4, sticky="e", padx=4)
            ent_rent_amount = UIEntry(top, textvariable=self.v_rent_amount, width=16, font=FT_BODY, relief="solid")
            ent_rent_amount.grid(row=2, column=5, sticky="ew", padx=4)
            bind_numeric_entry(ent_rent_amount)

            UILabel(top, text="ملاحظات", font=FT_SMALL, bg=CLR["bg"]).grid(row=3, column=0, sticky="e", padx=4, pady=6)
            UIEntry(top, textvariable=self.v_contract_notes, width=40, font=FT_BODY, relief="solid").grid(row=3, column=1, columnspan=5, sticky="ew", padx=4)

            UILabel(top, text="رقم البطاقة", font=FT_SMALL, bg=CLR["bg"]).grid(row=4, column=0, sticky="e", padx=4, pady=6)
            UIEntry(top, textvariable=self.v_partner_id_no, width=22, font=FT_BODY, relief="solid").grid(row=4, column=1, sticky="ew", padx=4)
            UILabel(top, text="نسبة الشركة %", font=FT_SMALL, bg=CLR["bg"]).grid(row=4, column=2, sticky="e", padx=4)
            UIEntry(top, textvariable=self.v_company_profit_percent, width=16, font=FT_BODY, relief="solid").grid(row=4, column=3, sticky="ew", padx=4)
            UILabel(top, text="نسبة الشريك %", font=FT_SMALL, bg=CLR["bg"]).grid(row=4, column=4, sticky="e", padx=4)
            UIEntry(top, textvariable=self.v_partner_profit_percent, width=16, font=FT_BODY, relief="solid").grid(row=4, column=5, sticky="ew", padx=4)

            tk.Checkbutton(top, text="عقد نشط", variable=self.v_contract_active, bg=CLR["bg"], activebackground=CLR["bg"], font=FT_SMALL).grid(row=5, column=5, sticky="w", padx=4, pady=6)

            btns = UIFrame(top, bg=CLR["bg"])
            btns.grid(row=5, column=0, columnspan=5, sticky="e", pady=6)
            self.btn_save_contract = UIButton(btns, text="💾 حفظ العقد", font=FT_BODY, cursor="hand2", command=self._save_contract)
            self.btn_save_contract.pack(side="right", padx=4)
            UIButton(btns, text="🖨️ طباعة العقد", font=FT_BODY, cursor="hand2", bootstyle="success", command=self._print_contract).pack(side="right", padx=4)
            UIButton(btns, text="📁 إرفاق العقد", font=FT_BODY, cursor="hand2", bootstyle="info", command=self._upload_archive).pack(side="right", padx=4)
            UIButton(btns, text="👁️ عرض العقد", font=FT_BODY, cursor="hand2", bootstyle="secondary", command=self._view_archive).pack(side="right", padx=4)
            UIButton(btns, text="📊 تقرير العقود", font=FT_BODY, cursor="hand2", command=self._open_report).pack(side="right", padx=4)
            UIButton(btns, text="🔄 تفريغ", font=FT_BODY, cursor="hand2", command=self._clear_form).pack(side="right", padx=4)
            UIButton(btns, text="🗑 حذف", font=FT_BODY, cursor="hand2", command=self._delete_contract).pack(side="right", padx=4)
            UIButton(btns, text="✅ تفعيل/إيقاف", font=FT_BODY, cursor="hand2", command=self._toggle_active).pack(side="right", padx=4)

            for col in range(6):
                top.columnconfigure(col, weight=1)

            items_box = UILabelFrame(self, text="حدود بنود التكاليف التشغيلية في العقد", font=FT_HEADER, bg=CLR["bg"], padx=12, pady=8)
            items_box.pack(fill="x", padx=10, pady=(0, 8))
            UILabel(items_box, text="أدخل فقط البنود المتفق عليها في العقد. بالنسبة لأجور نقل العلف استخدم حقل المعدل لكل طن أعلى النافذة.", font=FT_TINY, bg=CLR["bg"], fg=CLR["text2"]).pack(anchor="e")

            grid = UIFrame(items_box, bg=CLR["bg"])
            grid.pack(fill="x", pady=8)
            active_costs = [ct for ct in db.get_cost_types(active_only=True) if ct["code"] not in {"chick_val", "feed_trans", "rent_val"}]
            for idx, ct in enumerate(active_costs):
                row = idx // 3
                col = (idx % 3) * 2
                UILabel(grid, text=ct["name_ar"], font=FT_SMALL, bg=CLR["bg"]).grid(row=row, column=col, sticky="e", padx=(8, 2), pady=4)
                var = tk.StringVar()
                self._cost_vars[ct["code"]] = var
                ent = UIEntry(grid, textvariable=var, width=14, font=FT_BODY, relief="solid")
                ent.grid(row=row, column=col + 1, sticky="ew", padx=(0, 10), pady=4)
                bind_numeric_entry(ent)
            for col in range(6):
                grid.columnconfigure(col, weight=1)

            tbl_wrap = UIFrame(self, bg=CLR["bg"])
            tbl_wrap.pack(fill="both", expand=True, padx=10, pady=8)
            cols = ("الشريك", "العقد", "العنبر", "الفترة", "نقل العلف/طن", "الإيجار", "السقف الإجمالي", "البنود", "الحالة", "ملاحظات")
            self.tree_contracts = ttk.Treeview(tbl_wrap, columns=cols, show="headings", selectmode="browse")
            for c, w in zip(cols, [140, 140, 120, 170, 100, 160, 100, 60, 80, 200]):
                self.tree_contracts.heading(c, text=c, anchor="center")
                self.tree_contracts.column(c, width=w, anchor="center")
            self.tree_contracts.tag_configure("inactive", foreground="#999999")
            self.tree_contracts.bind("<<TreeviewSelect>>", self._on_select_contract)
            sb = ttk.Scrollbar(tbl_wrap, command=self.tree_contracts.yview)
            self.tree_contracts.configure(yscrollcommand=sb.set)
            sb.pack(side="left", fill="y")
            self.tree_contracts.pack(fill="both", expand=True)

        def _load(self):
            whs = db.fetch_all("SELECT name FROM warehouses ORDER BY name")
            self.cbo_contract_wh["values"] = [r["name"] for r in whs]
            self.tree_contracts.delete(*self.tree_contracts.get_children())
            for row in db.get_partner_contracts(active_only=False):
                items = db.get_contract_items(row["id"])
                tag = "" if row["is_active"] else "inactive"
                rent_mode_text = "—" if not row.get("rent_mode") else rent_mode_label(row.get("rent_mode"))
                rent_value_text = f"{rent_mode_text} {fmt_num(row['rent_amount'])}" if row.get("rent_amount") else rent_mode_text
                self.tree_contracts.insert("", "end", iid=str(row["id"]), tags=(tag,), values=(
                    row["partner_name"],
                    row["contract_name"] or "—",
                    row["warehouse_name"],
                    f"{row.get('date_from') or 'غير محدد'} → {row.get('date_to') or 'غير محدد'}",
                    fmt_num(row["feed_trans_ton_rate"]) if row.get("feed_trans_ton_rate") else "—",
                    rent_value_text,
                    fmt_num(row["total_limit"]) if row["total_limit"] else "—",
                    str(len(items)),
                    "نشط" if row["is_active"] else "موقف",
                    row["notes"] or ""
                ))

        def _clear_form(self):
            self.v_contract_id.set("")
            self.v_partner_name.set("")
            self.v_contract_name.set("")
            self.v_date_from.set("")
            self.v_date_to.set("")
            self.v_contract_total.set("0")
            self.v_feed_trans_ton_rate.set("0")
            self.v_rent_mode.set("")
            self.v_rent_amount.set("0")
            self.v_contract_notes.set("")
            self.v_contract_active.set(True)
            self.v_contract_wh.set("")
            self.v_partner_id_no.set("")
            self.v_company_profit_percent.set("50")
            self.v_partner_profit_percent.set("50")
            self.v_archived_file_path.set("")
            for var in self._cost_vars.values():
                var.set("")
            self.tree_contracts.selection_remove(*self.tree_contracts.selection())
            if hasattr(self, 'btn_save_contract'):
                self.btn_save_contract.config(text="💾 حفظ العقد")

        def _on_select_contract(self, _event=None):
            sel = self.tree_contracts.selection()
            if not sel:
                return
            cid = int(sel[0])
            row = db.fetch_one("SELECT pc.*, w.name AS warehouse_name FROM partner_contracts pc JOIN warehouses w ON pc.warehouse_id=w.id WHERE pc.id=?", (cid,))
            if not row:
                return
            self.v_contract_id.set(str(cid))
            self.v_partner_name.set(row["partner_name"])
            self.v_contract_name.set(row["contract_name"] or "")
            self.v_date_from.set(row.get("date_from") or "")
            self.v_date_to.set(row.get("date_to") or "")
            self.v_contract_total.set(str(row["total_limit"] or 0))
            self.v_feed_trans_ton_rate.set(str(row.get("feed_trans_ton_rate") or 0))
            self.v_rent_mode.set("" if not row.get("rent_mode") else rent_mode_label(row.get("rent_mode")))
            self.v_rent_amount.set(str(row.get("rent_amount") or 0))
            self.v_contract_notes.set(row["notes"] or "")
            self.v_contract_active.set(bool(row["is_active"]))
            self.v_contract_wh.set(row["warehouse_name"])
            self.v_partner_id_no.set(row.get("partner_id_no") or "")
            self.v_company_profit_percent.set(str(row.get("company_profit_percent") or 50))
            self.v_partner_profit_percent.set(str(row.get("partner_profit_percent") or 50))
            self.v_archived_file_path.set(row.get("archived_file_path") or "")
            items = db.get_contract_items(cid)
            for code, var in self._cost_vars.items():
                amount = items.get(code, {}).get("limit_amount", 0)
                var.set(str(amount) if amount else "")
            if hasattr(self, 'btn_save_contract'):
                self.btn_save_contract.config(text="✏️ حفظ التعديلات")

        def _collect_contract_payload(self):
            partner_name = self.v_partner_name.get().strip()
            warehouse_name = self.v_contract_wh.get().strip()
            if not partner_name:
                return None, "اسم الشريك مطلوب"
            if not warehouse_name:
                return None, "يرجى اختيار العنبر"
            warehouse = db.fetch_one("SELECT id FROM warehouses WHERE name=?", (warehouse_name,))
            if not warehouse:
                return None, "العنبر المحدد غير موجود"
            try:
                total_limit = float(self.v_contract_total.get() or 0)
            except ValueError:
                return None, "السقف الإجمالي يجب أن يكون رقمًا صالحًا"
            try:
                feed_trans_ton_rate = float(self.v_feed_trans_ton_rate.get() or 0)
            except ValueError:
                return None, "أجور نقل العلف للطن يجب أن تكون رقمًا صالحًا"
            try:
                rent_amount = float(self.v_rent_amount.get() or 0)
            except ValueError:
                return None, "قيمة الإيجار يجب أن تكون رقمًا صالحًا"
            date_from = self.v_date_from.get().strip()
            date_to = self.v_date_to.get().strip()
            try:
                date_from_obj = parse_iso_date(date_from, "من تاريخ العقد") if date_from else None
                date_to_obj = parse_iso_date(date_to, "إلى تاريخ العقد") if date_to else None
            except ValueError as e:
                return None, str(e)
            if date_from_obj and date_to_obj and date_to_obj < date_from_obj:
                return None, "تاريخ نهاية العقد يجب أن يكون بعد تاريخ البداية أو مساويًا له"
            rent_mode_map = {"لكل دفعة": "per_batch", "لفترة العقد": "contract_period", "": ""}
            rent_mode = rent_mode_map.get(self.v_rent_mode.get().strip(), "")
            item_limits = {}
            for code, var in self._cost_vars.items():
                if code in {"feed_trans", "rent_val"}:
                    continue
                raw = var.get().strip()
                if not raw:
                    continue
                try:
                    amount = float(raw)
                except ValueError:
                    return None, f"قيمة البند {code} غير صحيحة"
                if amount < 0:
                    return None, f"قيمة البند {code} لا يمكن أن تكون سالبة"
                if amount > 0:
                    item_limits[code] = amount
            return {
                "contract_id": int(self.v_contract_id.get()) if self.v_contract_id.get() else None,
                "partner_name": partner_name,
                "warehouse_id": warehouse["id"],
                "contract_name": self.v_contract_name.get().strip(),
                "date_from": date_from,
                "date_to": date_to,
                "total_limit": total_limit,
                "feed_trans_ton_rate": feed_trans_ton_rate,
                "rent_mode": rent_mode,
                "rent_amount": rent_amount,
                "partner_id_no": self.v_partner_id_no.get().strip(),
                "company_profit_percent": self.v_company_profit_percent.get().strip(),
                "partner_profit_percent": self.v_partner_profit_percent.get().strip(),
                "archived_file_path": self.v_archived_file_path.get().strip(),
                "notes": self.v_contract_notes.get().strip(),
                "is_active": self.v_contract_active.get(),
                "item_limits": item_limits,
            }, None

        def _save_contract(self):
            payload, err = self._collect_contract_payload()
            if err:
                return messagebox.showwarning("تنبيه", err, parent=self)
            db.save_partner_contract(
                payload["contract_id"],
                payload["partner_name"],
                payload["warehouse_id"],
                payload["contract_name"],
                payload["date_from"],
                payload["date_to"],
                payload["total_limit"],
                payload["feed_trans_ton_rate"],
                payload["rent_mode"],
                payload["rent_amount"],
                payload["partner_id_no"],
                payload["company_profit_percent"],
                payload["partner_profit_percent"],
                payload["archived_file_path"],
                payload["notes"],
                payload["is_active"],
                payload["item_limits"]
            )
            self._load()
            self._clear_form()
            show_success(self, "تم حفظ العقد بنجاح", status_message="تم حفظ عقد شراكة تشغيلي")

        def _print_contract(self):
            payload, err = self._collect_contract_payload()
            if err:
                return messagebox.showwarning("تنبيه", f"الرجاء إكمال البيانات بشكل صحيح أولاً:\n{err}", parent=self)
            try:
                from poultry_app.contract_printer import print_contract
                print_contract(payload)
            except Exception as e:
                logger.error(f"Error printing contract: {e}")
                messagebox.showerror("خطأ", f"حدث خطأ أثناء محاولة توليد ملف الطباعة:\n{e}", parent=self)

        def _upload_archive(self):
            import shutil
            import os
            sel = self.tree_contracts.selection()
            if not sel:
                return messagebox.showwarning("تنبيه", "الرجاء تحديد وحفظ العقد أولاً قبل إرفاق الملف.", parent=self)
            cid = int(sel[0])
            
            path = filedialog.askopenfilename(
                title="اختر ملف العقد (صورة أو PDF)",
                filetypes=[("All Files", "*.*"), ("PDF", "*.pdf"), ("Images", "*.png;*.jpg;*.jpeg")],
                parent=self
            )
            if not path:
                return
            
            archive_dir = os.path.join(os.path.abspath(os.path.dirname(__file__)), "..", "archives")
            os.makedirs(archive_dir, exist_ok=True)
            
            ext = os.path.splitext(path)[1]
            new_filename = f"contract_archive_{cid}{ext}"
            new_path = os.path.join(archive_dir, new_filename)
            
            try:
                shutil.copy2(path, new_path)
                self.v_archived_file_path.set(new_path)
                self._save_contract()
                show_success(self, "تم إرفاق ملف العقد وأرشفته بنجاح.", status_message="تم أرشفة العقد")
            except Exception as e:
                logger.error(f"Error archiving contract: {e}")
                messagebox.showerror("خطأ", f"فشل أرشفة الملف:\n{e}", parent=self)

        def _view_archive(self):
            import os
            path = self.v_archived_file_path.get()
            if not path or not os.path.exists(path):
                return messagebox.showwarning("تنبيه", "لا يوجد ملف مؤرشف لهذا العقد، أو تم حذفه من المجلد.", parent=self)
            try:
                os.startfile(path)
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل فتح الملف:\n{e}", parent=self)

        def _delete_contract(self):
            sel = self.tree_contracts.selection()
            if not sel:
                return messagebox.showwarning("تنبيه", "اختر عقدًا أولًا", parent=self)
            cid = int(sel[0])
            if not messagebox.askyesno("تأكيد", "حذف العقد المحدد نهائيًا؟", parent=self):
                return
            db.delete_partner_contract(cid)
            self._load()
            self._clear_form()

        def _toggle_active(self):
            sel = self.tree_contracts.selection()
            if not sel:
                return messagebox.showwarning("تنبيه", "اختر عقدًا أولًا", parent=self)
            db.toggle_partner_contract_active(int(sel[0]))
            self._load()

        def _open_report(self):
            PartnerContractsReportWindow(self)

    return PartnerContractsManager, PartnerContractsReportWindow
