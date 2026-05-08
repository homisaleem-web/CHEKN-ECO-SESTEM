import re
import sqlite3
import tkinter as tk
from datetime import date, datetime
from tkinter import filedialog, messagebox, ttk

from poultry_app.database import db

try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    openpyxl = None
    HAS_OPENPYXL = False


def create_admin_windows(deps):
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
    fmt_num = deps["fmt_num"]
    show_success = deps["show_success"]
    enable_clipboard_shortcuts = deps["enable_clipboard_shortcuts"]
    make_backup = deps["make_backup"]
    restore_db = deps["restore_db"]
    build_daily_telegram_report = deps["build_daily_telegram_report"]
    send_telegram = deps["send_telegram"]
    DB_PATH = deps["DB_PATH"]

    class OnyxImporterWindow(ToplevelBase):
        AUTO_MAP = {
            "feed_val": ["علف", "بادي", "نامي", "ناهي", "مركز", "صومعة", "كيس"],
            "chick_val": ["صوص", "كتكوت", "كتاكيت", "فقاسة"],
            "drugs_val": ["أدوية", "علاج", "علاجات", "لقاح", "تحصين", "فيتامين", "مضاد", "جاليميسين", "أوكسي"],
            "gas_val": ["غاز", "ديزل", "وقود", "بترول", "أسطوانة"],
            "sawdust_val": ["نشارة", "خشب"],
            "water_val": ["ماء", "وايت", "تحلية"],
            "breeders_pay": ["أجور", "راتب", "رواتب", "حساب المربي", "عامل"],
            "rent_val": ["إيجار", "ايجار"],
        }

        def __init__(self, master):
            super().__init__(master)
            self.title("📥 مستورد أونكس برو (OnyxPro Importer)")
            self.geometry("1100x700")
            center_window(self)
            if not HAS_TTKB:
                self.configure(bg=CLR["bg"])
            self.grab_set()
            self.cost_types = {ct["code"]: ct["name_ar"] for ct in db.get_cost_types()}
            self.cost_codes = list(self.cost_types.keys())
            self.extracted_data = []
            self._build()

        def _normalize_onyx_text(self, value):
            text = str(value or "").strip().lower()
            text = text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
            text = text.replace("ة", "ه").replace("ى", "ي")
            text = re.sub(r"\s+", " ", text)
            return text

        def _coerce_excel_date(self, value):
            if isinstance(value, datetime):
                return value.strftime("%Y-%m-%d")
            if isinstance(value, date):
                return value.strftime("%Y-%m-%d")
            text = str(value or "").strip()
            if not text:
                return ""
            for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y", "%Y/%m/%d"):
                try:
                    return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
                except ValueError:
                    continue
            return ""

        def _to_amount(self, value):
            if value is None:
                return 0.0
            if isinstance(value, (int, float)):
                return float(value)
            text = str(value).strip()
            if not text:
                return 0.0
            text = text.replace(",", "")
            text = text.replace("(", "-").replace(")", "")
            text = re.sub(r"[^\d.\-]", "", text)
            if not text or text in {"-", ".", "-."}:
                return 0.0
            try:
                return float(text)
            except ValueError:
                return 0.0

        def _find_header_map(self, ws):
            aliases = {
                "date": ["التاريخ", "تاريخ", "date", "voucher date", "posting date"],
                "desc": ["البيان", "الوصف", "شرح", "description", "details", "memo", "particulars"],
                "debit": ["مدين", "debit", "debit amount", "amount", "local debit"],
                "credit": ["دائن", "credit", "credit amount", "local credit"],
            }
            for ri, row in enumerate(ws.iter_rows(min_row=1, max_row=min(ws.max_row, 25), values_only=True), 1):
                row_map = {}
                for ci, cell in enumerate(row):
                    cell_text = self._normalize_onyx_text(cell)
                    if not cell_text:
                        continue
                    for key, names in aliases.items():
                        if key in row_map:
                            continue
                        if any(self._normalize_onyx_text(name) in cell_text for name in names):
                            row_map[key] = ci
                            break
                if "date" in row_map and "desc" in row_map and ("debit" in row_map or "credit" in row_map):
                    return ri, row_map
            return None, {}

        def _suggest_cost_category(self, desc):
            suggested = "-- غير مصنف --"
            norm_desc = self._normalize_onyx_text(desc)
            for code, keys in self.AUTO_MAP.items():
                if any(self._normalize_onyx_text(k) in norm_desc for k in keys):
                    return self.cost_types.get(code, suggested)
            return suggested

        def _build(self):
            hdr = UIFrame(self, bg=CLR["header"], pady=12)
            hdr.pack(fill="x")
            UILabel(hdr, text="📥 استيراد كشف حساب OnyxPro", font=FT_TITLE, bg=CLR["header"], fg="white").pack()

            top = UIFrame(self, padx=20, pady=20, relief="solid", bd=1)
            top.pack(fill="x", padx=15, pady=10)
            UILabel(top, text="1️⃣ إعدادات الاستيراد:", font=FT_HEADER).pack(pady=(0, 10))

            row1 = UIFrame(top)
            row1.pack(fill="x", pady=5)
            self.v_file = tk.StringVar(value="لم يتم اختيار ملف")
            UILabel(row1, text="الملف المختارة:", font=FT_SMALL).pack(side="right", padx=5)
            UILabel(row1, textvariable=self.v_file, font=FT_TINY, fg=CLR["info"]).pack(side="right", padx=10)
            tk.Button(
                row1,
                text="📁 اختيار ملف الإكسل...",
                command=self._pick_file,
                font=FT_SMALL,
                cursor="hand2",
                relief="flat",
                bg="#17a2b8",
                fg="white",
                padx=10,
                pady=4,
            ).pack(side="left", padx=5)

            row2 = UIFrame(top)
            row2.pack(fill="x", pady=5)
            UILabel(row2, text="الدفعة المستهدفة:", font=FT_SMALL).pack(side="right", padx=5)
            self.batches = db.fetch_all("SELECT id, batch_num, warehouse_name FROM v_batches ORDER BY date_in DESC LIMIT 50")
            self.batch_options = [f"{b['batch_num']} - {b['warehouse_name']} (ID:{b['id']})" for b in self.batches]
            self.v_batch_sel = ttk.Combobox(row2, values=self.batch_options, width=50, font=FT_SMALL, state="readonly")
            self.v_batch_sel.pack(side="right", padx=10)
            if self.batch_options:
                self.v_batch_sel.current(0)

            mid = UIFrame(self, padx=15, pady=15)
            mid.pack(fill="both", expand=True)
            UILabel(mid, text="2️⃣ مراجعة البيانات المكتشفة وتصنيفها:", font=FT_HEADER).pack(anchor="w", pady=(0, 5))

            cols = ("التاريخ", "البيان", "المبلغ", "التصنيف المقترح")
            self.tree = ttk.Treeview(mid, columns=cols, show="headings", selectmode="browse")
            for c, w in zip(cols, [100, 500, 100, 150]):
                self.tree.heading(c, text=c)
                self.tree.column(c, width=w, anchor="center" if c != "البيان" else "e")
            sb = ttk.Scrollbar(mid, command=self.tree.yview)
            self.tree.configure(yscrollcommand=sb.set)
            sb.pack(side="right", fill="y")
            self.tree.pack(fill="both", expand=True)

            tool = UIFrame(self, padx=10, pady=10, relief="solid", bd=1)
            tool.pack(fill="x", padx=15, pady=10)
            UILabel(tool, text="تعديل التصنيف للسطر المختار:", font=FT_SMALL).pack(side="right", padx=10)
            self.v_cat = ttk.Combobox(tool, values=["-- غير مصنف --"] + list(self.cost_types.values()), state="readonly", width=30)
            self.v_cat.pack(side="right", padx=5)
            UIButton(tool, text="✅ اعتماد التصنيف", command=self._apply_cat).pack(side="right", padx=5)

            bot = UIFrame(self, padx=15, pady=15)
            bot.pack(fill="x")
            tk.Button(
                bot,
                text="💾 حفظ التكاليف المختارة في الدفعة",
                command=self._save_to_db,
                font=FT_BODY,
                cursor="hand2",
                relief="flat",
                bg="#28a745",
                fg="white",
                padx=14,
                pady=6,
            ).pack(side="left", padx=10)
            UIButton(bot, text="❌ إلغاء", command=self.destroy).pack(side="left")

        def _pick_file(self):
            path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")], parent=self)
            if not path:
                return
            self.v_file.set(path)
            self._process_file(path)

        def _process_file(self, path):
            if not HAS_OPENPYXL:
                return messagebox.showerror("خطأ", "يرجى تثبيت openpyxl")
            try:
                if path.lower().endswith(".xls"):
                    return messagebox.showerror("خطأ", "ملفات ‎.xls‎ غير مدعومة حاليًا في المستورد. يرجى حفظ كشف Onyx بصيغة ‎.xlsx‎ ثم إعادة الاستيراد.", parent=self)
                wb = openpyxl.load_workbook(path, data_only=True)
                ws = wb.active
                self.extracted_data = []
                header_row, header_map = self._find_header_map(ws)
                start_row = header_row + 1 if header_row else 1

                for row in ws.iter_rows(min_row=start_row, values_only=True):
                    if not row:
                        continue
                    if header_map:
                        dt_raw = row[header_map.get("date", 0)] if len(row) > header_map.get("date", 0) else None
                        desc_raw = row[header_map.get("desc", 0)] if len(row) > header_map.get("desc", 0) else None
                        debit_raw = row[header_map.get("debit", 0)] if "debit" in header_map and len(row) > header_map["debit"] else None
                        credit_raw = row[header_map.get("credit", 0)] if "credit" in header_map and len(row) > header_map["credit"] else None
                    else:
                        if len(row) < 6:
                            continue
                        dt_raw = row[0]
                        desc_raw = row[3] if len(row) > 3 else ""
                        debit_raw = row[5] if len(row) > 5 else 0
                        credit_raw = row[6] if len(row) > 6 else 0

                    rec_date = self._coerce_excel_date(dt_raw)
                    desc = str(desc_raw or "").strip()
                    debit = self._to_amount(debit_raw)
                    credit = self._to_amount(credit_raw)
                    if not rec_date or not desc:
                        continue
                    if any(word in self._normalize_onyx_text(desc) for word in ["رصيد", "الافتتاحي", "opening balance", "اجمالي", "total"]):
                        continue
                    amount = debit if debit > 0 else 0
                    if amount <= 0 and credit < 0:
                        amount = abs(credit)
                    if amount <= 0:
                        continue
                    self.extracted_data.append({
                        "date": rec_date,
                        "desc": desc,
                        "amount": amount,
                        "cat": self._suggest_cost_category(desc),
                    })

                self._refresh_tree()
                if not self.extracted_data:
                    messagebox.showwarning("تنبيه", "لم يتم العثور على أي حركات مالية صالحة في الملف المختار.", parent=self)
            except Exception as e:
                messagebox.showerror("خطأ", f"حدث خطأ أثناء معالجة الملف:\n{e}", parent=self)

        def _refresh_tree(self):
            self.tree.delete(*self.tree.get_children())
            for i, data in enumerate(self.extracted_data):
                self.tree.insert("", "end", iid=str(i), values=(data["date"], data["desc"], fmt_num(data["amount"]), data["cat"]))

        def _apply_cat(self):
            sel = self.tree.selection()
            if not sel:
                return messagebox.showwarning("تنبيه", "اختر سطراً من الجدول أولاً", parent=self)
            new_val = self.v_cat.get()
            if not new_val:
                return
            idx = int(sel[0])
            self.extracted_data[idx]["cat"] = new_val
            self._refresh_tree()
            self.tree.selection_set(str(idx))

        def _save_to_db(self):
            if not self.extracted_data:
                return
            sel_idx = self.v_batch_sel.current()
            if sel_idx < 0:
                return messagebox.showwarning("خطأ", "يرجى اختيار الدفعة المستهدفة", parent=self)
            batch_id = self.batches[sel_idx]["id"]
            consolidated = {}
            rev_types = {v: k for k, v in self.cost_types.items()}
            count = 0
            for data in self.extracted_data:
                cat_name = data["cat"]
                if cat_name == "-- غير مصنف --":
                    continue
                code = rev_types.get(cat_name)
                if code:
                    consolidated[code] = consolidated.get(code, 0) + data["amount"]
                    count += 1
            if not consolidated:
                return messagebox.showwarning("تنبيه", "لم يتم اختيار أي تصنيفات صالحة للحفظ.", parent=self)
            if not messagebox.askyesno("تأكيد", f"سيتم إضافة {count} عملية مجمعة إلى {len(consolidated)} بنود تكاليف في الدفعة.\nهل تريد المتابعة؟", parent=self):
                return
            current_costs = db.get_batch_costs(batch_id)
            for code, amount in consolidated.items():
                old_data = current_costs.get(code, {})
                new_amount = float(old_data.get("amount", 0)) + amount
                db.save_batch_costs(batch_id, {code: {"amount": new_amount, "qty": old_data.get("qty", 0)}})
            messagebox.showinfo("نجاح", "تم استيراد وحفظ التكاليف بنجاح في الدفعة المختارة.", parent=self)
            self.destroy()

    class SystemSettingsWindow(ToplevelBase):
        def __init__(self, master):
            super().__init__(master)
            self.title("⚙️ إعدادات النظام")
            self.geometry("700x750")
            center_window(self)
            if not HAS_TTKB:
                self.configure(bg=CLR["bg"])
            self.grab_set()
            self._build()

        def _build(self):
            hdr = UIFrame(self, bg=CLR["header"], pady=12)
            hdr.pack(fill="x")
            UILabel(hdr, text="⚙️ الإعدادات العامة للنظام", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)

            outer = tk.Frame(self)
            outer.pack(fill="both", expand=True)
            canvas = tk.Canvas(outer, highlightthickness=0)
            vbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
            canvas.configure(yscrollcommand=vbar.set)
            vbar.pack(side="right", fill="y")
            canvas.pack(side="left", fill="both", expand=True)
            inner = tk.Frame(canvas)
            canvas_window = canvas.create_window((0, 0), window=inner, anchor="nw")

            def _on_cfg(_event):
                canvas.configure(scrollregion=canvas.bbox("all"))

            def _resize_inner(event):
                canvas.itemconfig(canvas_window, width=event.width)

            inner.bind("<Configure>", _on_cfg)
            canvas.bind("<Configure>", _resize_inner)

            def _on_scroll(event):
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

            canvas.bind("<MouseWheel>", _on_scroll)
            inner.bind("<MouseWheel>", _on_scroll)

            frm = UILabelFrame(inner, text="بيانات التقارير والعملة", font=FT_HEADER, bg=CLR["bg"], padx=20, pady=10)
            frm.pack(fill="x", padx=15, pady=10)

            def _add_setting(row, label_text, default_val, key):
                UILabel(frm, text=label_text, font=FT_SMALL, bg=CLR["bg"]).grid(row=row, column=0, sticky="e", pady=5, padx=5)
                var = tk.StringVar(value=db.get_setting(key, default_val))
                UIEntry(frm, textvariable=var, width=38, font=FT_BODY).grid(row=row, column=1, pady=5, sticky="w")
                return var

            self.v_company = _add_setting(0, "اسم الشركة:", "شركة جيداء الوطنية للدواجن", "company_name")
            self.v_address = _add_setting(1, "العنوان:", "المملكة العربية السعودية - جدة", "farm_address")
            self.v_contact = _add_setting(2, "رقم التواصل:", "", "contact_number")
            self.v_currency = _add_setting(3, "العملة:", "ريال", "currency")
            self.v_manager = _add_setting(4, "المدير العام:", "", "manager_name")
            self.v_finance = _add_setting(5, "المدير المالي:", "", "finance_name")
            self.v_auditor = _add_setting(6, "المراجع:", "", "auditor_name")

            UIButton(frm, text="💾 حفظ البيانات أعلاه", font=FT_BODY, cursor="hand2", command=self._save, padx=20).grid(row=7, column=1, sticky="e", pady=10)

            db_frm = UILabelFrame(inner, text="💾 إدارة قاعدة البيانات (نسخ واسترجاع)", font=FT_HEADER, bg=CLR["bg"], padx=20, pady=15)
            db_frm.pack(fill="x", padx=15, pady=10)
            UILabel(db_frm, text="تحذير: استرجاع نسخة قديمة سيؤدي لاستبدال كافة البيانات الحالية.", font=FT_TINY, bg=CLR["bg"], fg=CLR["loss"]).pack(pady=(0, 10))

            btn_grid = UIFrame(db_frm, bg=CLR["bg"])
            btn_grid.pack(fill="x")
            UIButton(btn_grid, text="📁 نسخ احتياطي سريع", font=FT_SMALL, cursor="hand2", command=self._backup_fast).pack(side="right", padx=5)
            UIButton(btn_grid, text="📤 تصدير نسخة للخارج", font=FT_SMALL, cursor="hand2", command=self._backup_export).pack(side="right", padx=5)
            UIButton(btn_grid, text="📥 استرجاع نسخة", font=FT_SMALL, cursor="hand2", command=self._restore).pack(side="right", padx=5)

            gdrive_frm = UILabelFrame(inner, text="☁️ النسخ الاحتياطي السحابي (Google Drive)", font=FT_HEADER, bg=CLR["bg"], padx=20, pady=15)
            gdrive_frm.pack(fill="x", padx=15, pady=10)
            UILabel(gdrive_frm, text="معدل النسخ التلقائي (بالأيام):", font=FT_SMALL, bg=CLR["bg"]).grid(row=0, column=0, sticky="e", pady=5, padx=5)
            self.v_gdrive_freq = tk.StringVar(value=db.get_setting("gdrive_backup_freq", "1"))
            UIEntry(gdrive_frm, textvariable=self.v_gdrive_freq, width=10, font=FT_BODY).grid(row=0, column=1, pady=5, sticky="w")
            
            UILabel(gdrive_frm, text="مجلد Google Drive ID (اختياري):", font=FT_SMALL, bg=CLR["bg"]).grid(row=1, column=0, sticky="e", pady=5, padx=5)
            self.v_gdrive_folder = tk.StringVar(value=db.get_setting("gdrive_folder_id", ""))
            UIEntry(gdrive_frm, textvariable=self.v_gdrive_folder, width=38, font=FT_BODY).grid(row=1, column=1, pady=5, sticky="w")
            
            btn_gdrive = UIFrame(gdrive_frm, bg=CLR["bg"])
            btn_gdrive.grid(row=2, column=0, columnspan=2, sticky="ew", pady=10)
            UIButton(btn_gdrive, text="💾 حفظ الإعدادات", font=FT_SMALL, cursor="hand2", command=self._save_gdrive).pack(side="right", padx=5)
            UIButton(btn_gdrive, text="☁️ إجراء نسخ احتياطي سحابي الآن", font=FT_SMALL, cursor="hand2", command=self._trigger_gdrive_backup).pack(side="right", padx=5)

            tg_frm = UILabelFrame(inner, text="📱 تنبيهات Telegram اليومية", font=FT_HEADER, bg=CLR["bg"], padx=20, pady=12)
            tg_frm.pack(fill="x", padx=15, pady=10)
            UILabel(tg_frm, text="أرسل تقريراً يومياً تلقائياً لصاحب المزرعة عبر Telegram.", font=FT_TINY, bg=CLR["bg"], fg=CLR["text2"]).grid(row=0, column=0, columnspan=4, sticky="e", pady=(0, 8))

            UILabel(tg_frm, text="Bot Token:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1, column=0, sticky="e", padx=5, pady=5)
            self.v_tg_token = tk.StringVar(value=db.get_setting("tg_token", ""))
            self.ent_tg_token = UIEntry(tg_frm, textvariable=self.v_tg_token, width=46, font=FT_BODY, relief="solid")
            self.ent_tg_token.grid(row=1, column=1, columnspan=3, padx=4, sticky="ew")
            enable_clipboard_shortcuts(self.ent_tg_token)

            UILabel(tg_frm, text="Chat ID:", font=FT_SMALL, bg=CLR["bg"]).grid(row=2, column=0, sticky="e", padx=5, pady=5)
            self.v_tg_chat = tk.StringVar(value=db.get_setting("tg_chat_id", ""))
            self.ent_tg_chat = UIEntry(tg_frm, textvariable=self.v_tg_chat, width=20, font=FT_BODY, relief="solid")
            self.ent_tg_chat.grid(row=2, column=1, padx=4, sticky="w")
            enable_clipboard_shortcuts(self.ent_tg_chat)

            UILabel(tg_frm, text="إرسال تلقائي:", font=FT_SMALL, bg=CLR["bg"]).grid(row=2, column=2, sticky="e", padx=5)
            self.v_tg_auto = tk.BooleanVar(value=db.get_setting("tg_auto", "0") == "1")
            tk.Checkbutton(tg_frm, variable=self.v_tg_auto, text="تفعيل (عند فتح البرنامج يومياً)", bg=CLR["bg"], font=FT_SMALL).grid(row=2, column=3, sticky="w", padx=4)

            btn_tg = UIFrame(tg_frm, bg=CLR["bg"])
            btn_tg.grid(row=3, column=0, columnspan=4, sticky="e", pady=8)
            UIButton(btn_tg, text="💾 حفظ إعدادات Telegram", font=FT_SMALL, cursor="hand2", command=self._save_telegram).pack(side="right", padx=4)
            UIButton(btn_tg, text="📤 إرسال تقرير تجريبي الآن", font=FT_SMALL, cursor="hand2", command=self._send_test_telegram).pack(side="right", padx=4)

            UILabel(
                tg_frm,
                text="💡 للحصول على Bot Token: افتح @BotFather في Telegram ← /newbot ← انسخ الـ Token\n   للحصول على Chat ID: أرسل رسالة للـ bot ثم افتح: api.telegram.org/bot<TOKEN>/getUpdates",
                font=FT_TINY,
                bg=CLR["bg"],
                fg=CLR["text2"],
            ).grid(row=4, column=0, columnspan=4, sticky="e", pady=(4, 0))

            std_frm = UILabelFrame(inner, text="📈 معايير النمو القياسية", font=FT_HEADER, bg=CLR["bg"], padx=20, pady=15)
            std_frm.pack(fill="x", padx=15, pady=10)
            UILabel(std_frm, text="إدارة معايير النمو القياسية (الحرارة، العلف، الماء) المستخدمة للمقارنة.", font=FT_TINY, bg=CLR["bg"], fg=CLR["text2"]).pack(side="right", padx=5)
            UIButton(std_frm, text="📊 إدارة المعايير العالمية", font=FT_SMALL, command=self._open_standards).pack(side="left", padx=5)

        def _save(self):
            db.set_setting("company_name", self.v_company.get().strip())
            db.set_setting("farm_address", self.v_address.get().strip())
            db.set_setting("contact_number", self.v_contact.get().strip())
            db.set_setting("currency", self.v_currency.get().strip())
            db.set_setting("manager_name", self.v_manager.get().strip())
            db.set_setting("finance_name", self.v_finance.get().strip())
            db.set_setting("auditor_name", self.v_auditor.get().strip())
            show_success(self, "تم حفظ الإعدادات بنجاح.", status_message="تم حفظ الإعدادات العامة")

        def _save_gdrive(self):
            db.set_setting("gdrive_backup_freq", self.v_gdrive_freq.get().strip())
            db.set_setting("gdrive_folder_id", self.v_gdrive_folder.get().strip())
            show_success(self, "تم حفظ إعدادات Google Drive بنجاح", status_message="إعدادات النسخ السحابي محفوظة")
            
        def _trigger_gdrive_backup(self):
            from poultry_app.gdrive_backup import backup_to_gdrive
            path = make_backup()
            if path:
                success, msg = backup_to_gdrive(path, self.v_gdrive_folder.get().strip())
                if success:
                    show_success(self, "تم رفع النسخة الاحتياطية إلى Google Drive بنجاح", title="نجاح", status_message="النسخ السحابي مكتمل")
                else:
                    messagebox.showerror("فشل الرفع السحابي", msg, parent=self)
            else:
                messagebox.showerror("خطأ", "فشل إنشاء النسخة الاحتياطية المحلية", parent=self)

        def _save_telegram(self):
            token = self.v_tg_token.get().strip()
            chat_id = self.v_tg_chat.get().strip()
            db.set_setting("tg_token", token)
            db.set_setting("tg_chat_id", chat_id)
            db.set_setting("tel_token", token)
            db.set_setting("tel_chat_id", chat_id)
            db.set_setting("tg_auto", "1" if self.v_tg_auto.get() else "0")
            show_success(self, "تم حفظ إعدادات Telegram بنجاح.", status_message="تم حفظ إعدادات Telegram")

        def _send_test_telegram(self):
            token = self.v_tg_token.get().strip()
            chat_id = self.v_tg_chat.get().strip()
            if not token or not chat_id:
                return messagebox.showwarning("تنبيه", "يرجى إدخال Bot Token و Chat ID أولاً", parent=self)
            msg = build_daily_telegram_report()
            ok, err = send_telegram(token, chat_id, msg)
            if ok:
                show_success(self, "تم إرسال التقرير التجريبي بنجاح!\nتحقق من محادثة Telegram.", title="تم الإرسال ✅", status_message="تم إرسال تقرير Telegram التجريبي")
            else:
                messagebox.showerror("فشل الإرسال ❌", f"تعذّر الإرسال:\n{err}\n\nتأكد من صحة Token و Chat ID والاتصال بالإنترنت.", parent=self)

        def _backup_fast(self):
            path = make_backup()
            if path:
                show_success(self, f"تم إنشاء نسخة احتياطية سريعة في:\n{path}", title="نجاح", status_message="تم إنشاء نسخة احتياطية سريعة")
            else:
                messagebox.showerror("خطأ", "فشل إنشاء النسخة الاحتياطية", parent=self)

        def _backup_export(self):
            dest = filedialog.asksaveasfilename(defaultextension=".db", filetypes=[("SQLite Database", "*.db")], initialfile=f"poultry_backup_{datetime.now().strftime('%Y%m%d')}.db", parent=self)
            if not dest:
                return
            try:
                with sqlite3.connect(DB_PATH) as src, sqlite3.connect(dest) as dst:
                    src.backup(dst)
                show_success(self, "تم تصدير نسخة من قاعدة البيانات بنجاح", title="نجاح", status_message="تم تصدير نسخة من قاعدة البيانات")
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل التصدير: {e}", parent=self)

        def _restore(self):
            if not messagebox.askyesno("تأكيد خطير", "هل أنت متأكد من استرجاع نسخة احتياطية؟\nسيتم حذف كافة البيانات الحالية واستبدالها بالنسخة المختارة.", parent=self):
                return
            path = filedialog.askopenfilename(filetypes=[("SQLite Database", "*.db")], parent=self)
            if not path:
                return
            success, msg = restore_db(path)
            if success:
                show_success(self, "تم استرجاع البيانات بنجاح.\n\n⚠️ يرجى إغلاق البرنامج الآن وإعادة فتحه لضمان تحديث كافة البيانات.", title="تم الاسترجاع", status_message="تم استرجاع قاعدة البيانات بنجاح")
            else:
                messagebox.showerror("خطأ", f"فشل الاسترجاع: {msg}", parent=self)

        def _open_standards(self):
            if "StandardsWindow" in deps:
                deps["StandardsWindow"](self)
            else:
                messagebox.showerror("خطأ", "فشل تحميل نافذة المعايير.")

    return OnyxImporterWindow, SystemSettingsWindow
