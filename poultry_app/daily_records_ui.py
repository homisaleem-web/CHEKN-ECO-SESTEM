import logging
import os
import tkinter as tk
from datetime import date, datetime, timedelta
from tkinter import filedialog, messagebox, ttk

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


def create_daily_records_window(deps):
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
    center_window = deps["center_window"]
    parse_iso_date = deps["parse_iso_date"]
    bind_numeric_entry = deps["bind_numeric_entry"]
    bind_date_entry = deps["bind_date_entry"]
    push_status = deps["push_status"]
    show_success = deps["show_success"]
    fmt_num = deps["fmt_num"]
    prepare_text = deps["prepare_text"]
    ROSS_DAILY_M = deps["ROSS_DAILY_M"]
    ROSS_DAILY_F = deps["ROSS_DAILY_F"]
    BASE_DIR = deps["BASE_DIR"]
    check_and_send_smart_alert = deps["check_and_send_smart_alert"]

    class DailyRecordsWindow(ToplevelBase):
        def __init__(self, master, batch_id, batch_info):
            super().__init__(master)
            self.batch_id = batch_id
            self.batch_info = batch_info
            b_num = batch_info.get("batch_num") or batch_id
            self.title(f"السجلات اليومية — {batch_info.get('warehouse_name','')} — دفعة {b_num}")
            self.geometry("1300x680")
            center_window(self)
            if not HAS_TTKB:
                self.configure(bg=CLR["bg"])
            self.grab_set()
            self._load_standards()
            self._build()
            self._load()

        def _load_standards(self):
            std_old = db.fetch_one("SELECT target_fcr FROM batch_standards WHERE batch_id=?", (self.batch_id,))
            self.target_fcr = std_old["target_fcr"] if std_old else 1.8
            rows = db.fetch_all("SELECT day_num, mort_std, feed_std, temp_std, water_std FROM batch_daily_standards WHERE batch_id=? ORDER BY day_num", (self.batch_id,))
            if rows:
                self.mort_std = {r["day_num"]: r["mort_std"] for r in rows}
                self.feed_std = {r["day_num"]: r["feed_std"] for r in rows}
                self.temp_std = {r["day_num"]: r["temp_std"] for r in rows}
                self.water_std = {r["day_num"]: r["water_std"] for r in rows}
            else:
                from poultry_app.core import ROSS_DAILY_T, ROSS_DAILY_W
                self.mort_std = dict(ROSS_DAILY_M)
                self.feed_std = dict(ROSS_DAILY_F)
                self.temp_std = dict(ROSS_DAILY_T)
                self.water_std = dict(ROSS_DAILY_W)
                with db.get_conn() as conn:
                    for d in range(1, 66):
                        conn.execute(
                            "INSERT OR IGNORE INTO batch_daily_standards (batch_id, day_num, mort_std, feed_std, temp_std, water_std) VALUES (?, ?, ?, ?, ?, ?)",
                            (self.batch_id, d, self.mort_std.get(d, 0.05), self.feed_std.get(d, 100), self.temp_std.get(d, 0), self.water_std.get(d, 0)),
                        )
                    conn.commit()

        def _get_week(self, day_num):
            return min(max(1, (int(day_num or 1) - 1) // 7 + 1), 8)

        def _recalculate_batch_mortality(self):
            row = db.fetch_one("SELECT SUM(dead_count) AS s FROM daily_records WHERE batch_id=?", (self.batch_id,))
            total_dead = row["s"] if row and row["s"] else 0
            chicks = self.batch_info.get("chicks", 0) or 0
            mort_rate = round(total_dead / chicks * 100, 2) if chicks > 0 else 0
            db.execute("UPDATE batches SET total_dead=?, mort_rate=? WHERE id=?", (total_dead, mort_rate, self.batch_id))
            return total_dead, mort_rate

        def _validate_record_date_in_batch_range(self, rec_date):
            batch_date_in = self.batch_info.get("date_in")
            batch_date_out = self.batch_info.get("date_out")
            rec_dt = parse_iso_date(rec_date, "تاريخ السجل")
            if batch_date_in and rec_dt < parse_iso_date(batch_date_in, "تاريخ دخول الدفعة"):
                raise ValueError("تاريخ السجل لا يمكن أن يكون قبل تاريخ دخول الدفعة")
            if batch_date_out and rec_dt > parse_iso_date(batch_date_out, "تاريخ خروج الدفعة"):
                raise ValueError("تاريخ السجل لا يمكن أن يكون بعد تاريخ خروج الدفعة")
            return rec_dt

        def _calc_active_birds(self, up_to_date):
            try:
                chicks = self.batch_info.get("chicks", 0) or 0
                dead = db.fetch_one("SELECT COALESCE(SUM(dead_count),0) AS d FROM daily_records WHERE batch_id=? AND rec_date<=?", (self.batch_id, up_to_date))["d"]
                consumed = self.batch_info.get("consumed_birds", 0) or 0
                try:
                    farm_sold = db.fetch_one("SELECT COALESCE(SUM(qty),0) AS q FROM farm_sales WHERE batch_id=? AND sale_date!='' AND sale_date<=?", (self.batch_id, up_to_date))["q"]
                    mkt_sold = db.fetch_one("SELECT COALESCE(SUM(qty_sold),0) AS q FROM market_sales WHERE batch_id=? AND sale_date!='' AND sale_date<=?", (self.batch_id, up_to_date))["q"]
                except Exception as e:
                    logger.warning("Failed to load sold quantities for batch %s up to %s: %s", self.batch_id, up_to_date, e)
                    farm_sold = 0
                    mkt_sold = 0
                return max(0, chicks - dead - farm_sold - mkt_sold - consumed)
            except Exception as e:
                logger.warning("Failed to calculate active birds for batch %s: %s", self.batch_id, e)
                return self.batch_info.get("chicks", 0) or 0

        def _build(self):
            hdr = UIFrame(self, bg=CLR["header"], pady=8)
            hdr.pack(fill="x")
            b_num = self.batch_info.get("batch_num") or self.batch_id
            UILabel(hdr, text=f"📅 السجلات اليومية الفنية — الدفعة رقم {b_num}", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)
            UIButton(hdr, text="⚙️ معايير FCR والنافق", font=FT_SMALL, bg="#2c6fad", fg="white", relief="flat", cursor="hand2", command=self._open_standards).pack(side="left", padx=10)

            inp = UILabelFrame(self, text="إضافة / تعديل سجل يومي", font=FT_HEADER, bg=CLR["daily_bg"], fg=CLR["accent"], padx=10, pady=6)
            inp.pack(fill="x", padx=10, pady=6)

            UILabel(inp, text="التاريخ:", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=0, column=0, sticky="e", padx=4)
            self.v_date = tk.StringVar(value=date.today().isoformat())
            e_date = UIEntry(inp, textvariable=self.v_date, width=13, font=FT_BODY, relief="solid")
            e_date.grid(row=0, column=1, padx=4)
            bind_date_entry(e_date)

            UILabel(inp, text="اليوم رقم:", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=0, column=2, sticky="e", padx=4)
            self.v_daynum = tk.StringVar()
            e_daynum = UIEntry(inp, textvariable=self.v_daynum, width=5, font=FT_BODY, relief="solid")
            e_daynum.grid(row=0, column=3, padx=4)
            bind_numeric_entry(e_daynum, allow_float=False)

            UILabel(inp, text="النافق الواقعي:", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=0, column=4, sticky="e", padx=4)
            self.v_dead = tk.StringVar(value="0")
            e_dead = UIEntry(inp, textvariable=self.v_dead, width=7, font=FT_BODY, relief="solid")
            e_dead.grid(row=0, column=5, padx=4)
            bind_numeric_entry(e_dead, allow_float=False)

            UILabel(inp, text="العلف الواقعي (كجم):", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=0, column=6, sticky="e", padx=4)
            self.v_feed = tk.StringVar(value="0")
            e_feed = UIEntry(inp, textvariable=self.v_feed, width=9, font=FT_BODY, relief="solid")
            e_feed.grid(row=0, column=7, padx=4)
            bind_numeric_entry(e_feed)

            UILabel(inp, text="الحرارة:", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=1, column=0, sticky="e", padx=4)
            self.v_temp = tk.StringVar(value="0")
            e_temp = UIEntry(inp, textvariable=self.v_temp, width=7, font=FT_BODY, relief="solid")
            e_temp.grid(row=1, column=1, padx=4)
            bind_numeric_entry(e_temp)

            UILabel(inp, text="الماء (لتر):", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=1, column=2, sticky="e", padx=4)
            self.v_water = tk.StringVar(value="0")
            e_water = UIEntry(inp, textvariable=self.v_water, width=7, font=FT_BODY, relief="solid")
            e_water.grid(row=1, column=3, padx=4)
            bind_numeric_entry(e_water)

            UILabel(inp, text="ملاحظة:", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=1, column=4, sticky="e", padx=4, pady=4)
            self.v_notes = tk.StringVar()
            UIEntry(inp, textvariable=self.v_notes, width=25, font=FT_BODY, relief="solid").grid(row=1, column=5, columnspan=2, padx=4, sticky="ew")

            btn_frm = UIFrame(inp, bg=CLR["daily_bg"])
            btn_frm.grid(row=1, column=7, padx=4)
            UIButton(btn_frm, text="💾 حفظ", font=FT_BODY, bg=CLR["nav"], fg="white", cursor="hand2", relief="flat", padx=8, command=self._save_record).pack(side="right", padx=2)
            UIButton(btn_frm, text="🗑 حذف", font=FT_BODY, bg=CLR["loss_bg"], fg=CLR["loss"], cursor="hand2", relief="flat", padx=8, command=self._del_record).pack(side="right", padx=2)

            cols = ("التاريخ", "اليوم", "الأسبوع", "الكتل النشطة", "نافق واقعي", "نافق طبيعي", "علف واقعي", "علف مطلوب", "حرارة واقعية", "حرارة قياسية", "ماء واقعي", "ماء قياسي", "تراكم النافق", "تراكم العلف", "ملاحظة")
            frm = UIFrame(self, bg=CLR["bg"])
            frm.pack(fill="both", expand=True, padx=10, pady=4)
            self.tree = ttk.Treeview(frm, columns=cols, show="headings", selectmode="browse")
            widths = [90, 45, 55, 80, 75, 75, 75, 75, 75, 75, 75, 75, 85, 85, 120]
            for c, w in zip(cols, widths):
                self.tree.heading(c, text=c, anchor="center")
                self.tree.column(c, width=w, anchor="center")
            self.tree.tag_configure("over_dead", background="#fce4d6")
            self.tree.tag_configure("over_feed", background="#fff2cc")
            self.tree.tag_configure("both_over", background="#f4cccc")
            self.tree.tag_configure("normal", background="#f0f9ea")
            sb = ttk.Scrollbar(frm, command=self.tree.yview)
            self.tree.configure(yscrollcommand=sb.set)
            sb.pack(side="left", fill="y")
            self.tree.pack(fill="both", expand=True)
            self.tree.bind("<<TreeviewSelect>>", self._on_select)

            sumfrm = UIFrame(self, bg=CLR["info_bg"], pady=5, padx=10)
            sumfrm.pack(fill="x", padx=10, pady=3)
            self.lbl_summary = UILabel(sumfrm, text="", font=FT_SMALL, bg=CLR["info_bg"], fg=CLR["accent"])
            self.lbl_summary.pack(side="right")

            bot = UIFrame(self, bg=CLR["bg"], pady=4)
            bot.pack(fill="x")
            UIButton(bot, text="📥 تصدير Excel فني", font=FT_BODY, bg=CLR["profit_bg"], fg=CLR["profit"], cursor="hand2", relief="flat", padx=10, pady=4, command=self._export_excel).pack(side="right", padx=10)
            UIButton(bot, text="📄 تصدير PDF فني", font=FT_BODY, bg=CLR["info_bg"], fg=CLR["accent"], cursor="hand2", relief="flat", padx=10, pady=4, command=self._export_pdf).pack(side="right", padx=5)

        def _load(self, focus_date=None):
            rows = db.fetch_all("SELECT rec_date, day_num, dead_count, feed_kg, temperature, water_ltr, notes FROM daily_records WHERE batch_id=? ORDER BY day_num ASC, rec_date ASC", (self.batch_id,))
            self.tree.delete(*self.tree.get_children())
            chicks = self.batch_info.get("chicks", 0) or 0
            cum_dead = 0
            cum_feed = 0.0
            total_exp_dead = 0
            total_exp_feed = 0.0
            for r in rows:
                day_num = r["day_num"] or 1
                week = self._get_week(day_num)
                active = self._calc_active_birds(r["rec_date"])
                
                exp_dead = round(active * self.mort_std.get(day_num, 0.05) / 100, 1)
                exp_feed = round(active * self.feed_std.get(day_num, 100) / 1000, 1)
                exp_temp = self.temp_std.get(day_num, 0)
                exp_water = round(active * self.water_std.get(day_num, 0) / 1000, 1)

                actual_dead = r["dead_count"]
                actual_feed = r["feed_kg"]
                actual_temp = r["temperature"]
                actual_water = r["water_ltr"]

                cum_dead += actual_dead
                cum_feed += actual_feed
                total_exp_dead += exp_dead
                total_exp_feed += exp_feed

                dead_over = actual_dead > exp_dead
                feed_over = actual_feed > exp_feed
                if dead_over and feed_over: tag = "both_over"
                elif dead_over: tag = "over_dead"
                elif feed_over: tag = "over_feed"
                else: tag = "normal"

                vals = (
                    r["rec_date"], day_num, f"أ{week}", fmt_num(active),
                    actual_dead, f"{exp_dead:.1f}",
                    fmt_num(actual_feed, 1), f"{exp_feed:.1f}",
                    fmt_num(actual_temp, 1), f"{exp_temp:.1f}",
                    fmt_num(actual_water, 1), f"{exp_water:.1f}",
                    cum_dead, fmt_num(cum_feed, 1), r["notes"] or ""
                )
                self.tree.insert("", "end", iid=r["rec_date"], tags=(tag,), values=vals)
            mort_pct = cum_dead / chicks * 100 if chicks > 0 else 0
            feed_eff = f"  |  إجمالي فرق النافق: {cum_dead-total_exp_dead:+.0f}  |  إجمالي فرق العلف: {cum_feed-total_exp_feed:+.0f} كجم"
            self.lbl_summary.config(text=f"النافق الكلي: {cum_dead:,} ({mort_pct:.2f}%)  |  إجمالي العلف: {fmt_num(cum_feed,1)} كجم{feed_eff}")
            if focus_date and self.tree.exists(focus_date):
                self.tree.see(focus_date)
            elif not focus_date and self.tree.get_children():
                self.tree.see(self.tree.get_children()[0])

        def _on_select(self, _=None):
            sel = self.tree.selection()
            if not sel:
                return
            r = db.fetch_one("SELECT * FROM daily_records WHERE batch_id=? AND rec_date=?", (self.batch_id, sel[0]))
            if r:
                self.v_date.set(r["rec_date"])
                self.v_daynum.set(str(r["day_num"] or ""))
                self.v_dead.set(str(r["dead_count"]))
                self.v_feed.set(str(r["feed_kg"]))
                self.v_temp.set(str(r["temperature"]))
                self.v_water.set(str(r["water_ltr"]))
                self.v_notes.set(r["notes"] or "")

        def _save_record(self):
            rec_date = self.v_date.get().strip()
            if not rec_date:
                return messagebox.showwarning("تنبيه", "يرجى إدخال التاريخ", parent=self)
            
            # منع التعديل إذا كانت الدفعة مقفلة
            b_status = db.fetch_one("SELECT is_closed FROM batches WHERE id=?", (self.batch_id,))
            if b_status and b_status["is_closed"]:
                return messagebox.showwarning("تنبيه", "هذه الدفعة مقفلة. لا يمكن تعديل السجلات اليومية.", parent=self)
            try:
                self._validate_record_date_in_batch_range(rec_date)
                dead = int(self.v_dead.get() or 0)
                feed = float(self.v_feed.get() or 0)
                temp = float(self.v_temp.get() or 0)
                water = float(self.v_water.get() or 0)
                daynum = int(self.v_daynum.get() or 0)
            except ValueError as e:
                msg = str(e)
                if "YYYY-MM-DD" in msg:
                    return messagebox.showerror("خطأ", msg, parent=self)
                return messagebox.showerror("خطأ", "القيم المدخلة يجب أن تكون أرقاماً صالحة.", parent=self)
            if dead < 0 or feed < 0 or daynum < 0:
                return messagebox.showerror("خطأ", "لا يمكن إدخال قيم سالبة", parent=self)
            if daynum == 0:
                return messagebox.showerror("خطأ", "رقم اليوم يجب أن يكون أكبر من صفر", parent=self)
            notes_saved = self.v_notes.get()
            db.execute(
                "INSERT INTO daily_records (batch_id, rec_date, day_num, dead_count, feed_kg, temperature, water_ltr, notes) VALUES (?,?,?,?,?,?,?,?) ON CONFLICT(batch_id, rec_date) DO UPDATE SET day_num=excluded.day_num, dead_count=excluded.dead_count, feed_kg=excluded.feed_kg, temperature=excluded.temperature, water_ltr=excluded.water_ltr, notes=excluded.notes",
                (self.batch_id, rec_date, daynum, dead, feed, temp, water, self.v_notes.get()),
            )
            self._recalculate_batch_mortality()
            self._load(focus_date=rec_date)
            push_status(self, f"تم حفظ السجل اليومي بتاريخ {rec_date}", "success")
            try:
                curr = datetime.strptime(rec_date, "%Y-%m-%d")
                self.v_date.set((curr + timedelta(days=1)).strftime("%Y-%m-%d"))
            except Exception as e:
                logger.warning("Failed to advance daily record date for batch %s: %s", self.batch_id, e)
            try:
                self.v_daynum.set(str(daynum + 1))
            except Exception as e:
                logger.warning("Failed to advance daily record day number for batch %s: %s", self.batch_id, e)
            self.v_dead.set("0")
            self.v_feed.set("0")
            self.v_temp.set("0")
            self.v_water.set("0")
            self.v_notes.set("")
            if daynum > 0:
                chicks = self.batch_info.get("chicks", 0) or 0
                active = self._calc_active_birds(rec_date)
                exp_dead = round(active * self.mort_std.get(daynum, 0.05) / 100, 1)
                exp_feed = round(active * self.feed_std.get(daynum, 100) / 1000, 1)
                warnings = []
                total_dead, mort_rate = self._recalculate_batch_mortality()
                if dead > exp_dead * 1.5 and dead > 0:
                    warnings.append(f"⚠️ النافق اليوم ({dead}) أعلى من الطبيعي ({exp_dead:.1f})")
                if feed > 0 and exp_feed > 0 and feed > exp_feed * 1.3:
                    warnings.append(f"⚠️ العلف ({feed:.1f} كجم) أعلى من المطلوب ({exp_feed:.1f} كجم)")
                if chicks > 0 and mort_rate > 8:
                    warnings.append(f"🚨 النافق الكلي ({mort_rate:.1f}%) تجاوز 8%")
                if warnings:
                    messagebox.showwarning("تنبيه فني", "\n".join(warnings) + f"\n\nالكتل النشطة: {active:,} طائر", parent=self)
                check_and_send_smart_alert(self.batch_id, rec_date, daynum, dead, feed, notes_saved)

        def _del_record(self):
            sel = self.tree.selection()
            if not sel:
                return
            if not messagebox.askyesno("تأكيد", f"حذف سجل يوم {sel[0]}؟", parent=self):
                return
            
            b_status = db.fetch_one("SELECT is_closed FROM batches WHERE id=?", (self.batch_id,))
            if b_status and b_status["is_closed"]:
                return messagebox.showwarning("تنبيه", "هذه الدفعة مقفلة. لا يمكن حذف السجلات اليومية.", parent=self)
            db.execute("DELETE FROM daily_records WHERE batch_id=? AND rec_date=?", (self.batch_id, sel[0]))
            self._recalculate_batch_mortality()
            self._load()

        def _open_standards(self):
            win = ToplevelBase(self)
            win.title("⚙️ معايير الأداء اليومي (Ross 308)")
            win.geometry("700x750")
            center_window(win)
            if not HAS_TTKB:
                win.configure(bg=CLR["bg"])
            win.grab_set()
            hdr = UIFrame(win, bg=CLR["header"], pady=8)
            hdr.pack(fill="x")
            UILabel(hdr, text="⚙️ معايير النافق اليومي والعلف المطلوب (1-65 يوم)", font=FT_HEADER, bg=CLR["header"], fg="white").pack(side="right", padx=14)
            main_frm = UIFrame(win, bg=CLR["bg"], padx=10, pady=5)
            main_frm.pack(fill="both", expand=True)
            fcr_frm = UIFrame(main_frm, bg=CLR["bg"])
            fcr_frm.pack(fill="x", pady=5)
            UILabel(fcr_frm, text="FCR المستهدف للدفعة:", font=FT_BODY, bg=CLR["bg"]).pack(side="right", padx=5)
            v_fcr = tk.StringVar(value=str(self.target_fcr))
            UIEntry(fcr_frm, textvariable=v_fcr, width=8, font=FT_BODY, relief="solid").pack(side="right", padx=10)

            def _reset_ross():
                if messagebox.askyesno("تأكيد", "هل تريد حقاً استعادة كافة قيم معايير Ross 308 القياسية؟"):
                    for d in range(1, 66):
                        mort_vars[d].set(str(ROSS_DAILY_M.get(d, 0.05)))
                        feed_vars[d].set(str(ROSS_DAILY_F.get(d, 100)))

            UIButton(fcr_frm, text="♻️ استعادة معايير Ross 308", font=FT_SMALL, command=_reset_ross, bootstyle="outline-primary").pack(side="left", padx=10)
            canvas_frm = UIFrame(main_frm)
            canvas_frm.pack(fill="both", expand=True, pady=10)
            canvas = tk.Canvas(canvas_frm, bg=CLR["bg"], highlightthickness=0)
            scrollbar = ttk.Scrollbar(canvas_frm, orient="vertical", command=canvas.yview)
            scroll_content = UIFrame(canvas, bg=CLR["bg"])
            scroll_content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=scroll_content, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            th_frm = UIFrame(scroll_content, bg="#eef2f7")
            th_frm.pack(fill="x", pady=2)
            UILabel(th_frm, text="العمر (يوم)", font=FT_SMALL, width=10).pack(side="right")
            UILabel(th_frm, text="نافق %", font=FT_SMALL, width=12, fg=CLR["loss"]).pack(side="right")
            UILabel(th_frm, text="علف (غ)", font=FT_SMALL, width=12, fg=CLR["accent"]).pack(side="right")
            UILabel(th_frm, text="حرارة", font=FT_SMALL, width=12, fg="#d35400").pack(side="right")
            UILabel(th_frm, text="ماء (لتر)", font=FT_SMALL, width=12, fg="#2980b9").pack(side="right")
            mort_vars = {}
            feed_vars = {}
            temp_vars = {}
            water_vars = {}
            for d in range(1, 66):
                row_frm = UIFrame(scroll_content, bg=CLR["bg"])
                row_frm.pack(fill="x", pady=1)
                UILabel(row_frm, text=f"اليوم {d}", font=FT_SMALL, width=10, anchor="e").pack(side="right")
                mv = tk.StringVar(value=str(self.mort_std.get(d, 0.05)))
                fv = tk.StringVar(value=str(self.feed_std.get(d, 100)))
                tv = tk.StringVar(value=str(self.temp_std.get(d, 0)))
                wv = tk.StringVar(value=str(self.water_std.get(d, 0)))
                UIEntry(row_frm, textvariable=mv, width=10, font=FT_SMALL, justify="center").pack(side="right", padx=5)
                UIEntry(row_frm, textvariable=fv, width=10, font=FT_SMALL, justify="center").pack(side="right", padx=5)
                UIEntry(row_frm, textvariable=tv, width=10, font=FT_SMALL, justify="center").pack(side="right", padx=5)
                UIEntry(row_frm, textvariable=wv, width=10, font=FT_SMALL, justify="center").pack(side="right", padx=5)
                mort_vars[d] = mv
                feed_vars[d] = fv
                temp_vars[d] = tv
                water_vars[d] = wv

            def _save_std():
                try:
                    fcr = float(v_fcr.get())
                    m_vals = {d: float(mort_vars[d].get()) for d in range(1, 66)}
                    f_vals = {d: float(feed_vars[d].get()) for d in range(1, 66)}
                    t_vals = {d: float(temp_vars[d].get()) for d in range(1, 66)}
                    w_vals = {d: float(water_vars[d].get()) for d in range(1, 66)}
                except ValueError:
                    return messagebox.showerror("خطأ", "يجب إدخال قيم عددية صحيحة لكافة الحقول", parent=win)
                with db.get_conn() as conn:
                    conn.execute(
                        "INSERT INTO batch_standards (batch_id, target_fcr) VALUES (?, ?) ON CONFLICT(batch_id) DO UPDATE SET target_fcr=excluded.target_fcr",
                        (self.batch_id, fcr),
                    )
                    for d in range(1, 66):
                        conn.execute(
                            "INSERT INTO batch_daily_standards (batch_id, day_num, mort_std, feed_std, temp_std, water_std) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(batch_id, day_num) DO UPDATE SET mort_std=excluded.mort_std, feed_std=excluded.feed_std, temp_std=excluded.temp_std, water_std=excluded.water_std",
                            (self.batch_id, d, m_vals[d], f_vals[d], t_vals[d], w_vals[d]),
                        )
                    conn.commit()
                self._load_standards()
                self._load()
                win.destroy()
                show_success(self, "تم حفظ المعايير اليومية بنجاح!", status_message="تم حفظ معايير السجل اليومي")

            UIButton(win, text="💾 حفظ التعديلات", font=FT_HEADER, padding=10, command=_save_std).pack(fill="x", side="bottom")

        def _export_excel(self):
            if not HAS_OPENPYXL:
                return messagebox.showerror("خطأ", "مكتبة openpyxl غير مثبتة", parent=self)
            b_num = self.batch_info.get("batch_num") or self.batch_id
            path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")], initialfile=f"السجل_الفني_دفعة_{str(b_num).replace('/','-')}.xlsx", parent=self)
            if not path:
                return
            rows = db.fetch_all("SELECT rec_date, day_num, dead_count, feed_kg, notes FROM daily_records WHERE batch_id=? ORDER BY rec_date", (self.batch_id,))
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "السجل الفني"
            ws.sheet_view.rightToLeft = True
            hdrs = ["التاريخ", "اليوم", "الأسبوع", "الكتل النشطة", "نافق واقعي", "نافق طبيعي", "فرق النافق", "علف واقعي كجم", "علف مطلوب كجم", "فرق العلف", "تراكم النافق", "تراكم العلف", "ملاحظة"]
            hdr_fill = PatternFill("solid", fgColor="1F4E79")
            red_fill = PatternFill("solid", fgColor="FCE4D6")
            yel_fill = PatternFill("solid", fgColor="FFF2CC")
            grn_fill = PatternFill("solid", fgColor="E2EFDA")
            for ci, h in enumerate(hdrs, 1):
                cell = ws.cell(1, ci, h)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = hdr_fill
                cell.alignment = Alignment(horizontal="center")
                ws.column_dimensions[get_column_letter(ci)].width = 14
            cum_dead = 0
            cum_feed = 0.0
            for ri, r in enumerate(rows, 2):
                day_num = r["day_num"] or 1
                week = self._get_week(day_num)
                active = self._calc_active_birds(r["rec_date"])
                exp_dead = round(active * self.mort_std.get(day_num, 0.05) / 100, 1)
                exp_feed = round(active * self.feed_std.get(day_num, 100) / 1000, 1)
                cum_dead += r["dead_count"]
                cum_feed += r["feed_kg"]
                diff_dead = round(r["dead_count"] - exp_dead, 1)
                diff_feed = round(r["feed_kg"] - exp_feed, 1)
                vals = [r["rec_date"], day_num, f"أسبوع {week}", active, r["dead_count"], exp_dead, diff_dead, round(r["feed_kg"], 1), exp_feed, diff_feed, cum_dead, round(cum_feed, 1), r["notes"] or ""]
                for ci, v in enumerate(vals, 1):
                    ws.cell(ri, ci, v).alignment = Alignment(horizontal="center")
                dead_over = diff_dead > 0
                feed_over = diff_feed > 0
                if dead_over and feed_over:
                    row_fill = red_fill
                elif dead_over:
                    row_fill = PatternFill("solid", fgColor="FCE4D6")
                elif feed_over:
                    row_fill = yel_fill
                else:
                    row_fill = grn_fill
                for ci in range(1, len(vals) + 1):
                    ws.cell(ri, ci).fill = row_fill
            try:
                wb.save(path)
                show_success(self, "تم التصدير الفني بنجاح!", status_message="تم تصدير التقرير الفني إلى Excel")
            except PermissionError:
                messagebox.showerror("خطأ", "الملف مفتوح في Excel! أغلقه أولاً.", parent=self)
            except Exception as ex:
                messagebox.showerror("خطأ", str(ex), parent=self)

        def _export_pdf(self):
            if not HAS_FPDF:
                return messagebox.showerror("خطأ", "مكتبة fpdf غير مثبتة.\nيرجى التثبيت عبر: pip install fpdf2", parent=self)
            b_num = self.batch_info.get("batch_num") or self.batch_id
            path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile=f"السجل_الفني_دفعة_{str(b_num).replace('/','-')}.pdf", parent=self)
            if not path:
                return
            company = db.get_setting("company_name", "شركة آفاق الريف للدواجن")
            font_path = os.path.join(BASE_DIR, "Times-New-Roman.ttf")
            pdf = FPDF(orientation="P", unit="mm", format="A4")
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.set_margins(left=10, top=10, right=10)
            pdf.add_page()
            try:
                pdf.add_font("Arabic", "", font_path, uni=True)
            except Exception as e:
                logger.warning("Failed to load Arabic PDF font from %s: %s", font_path, e)
            logo_path = os.path.join(BASE_DIR, "logo.png")
            if os.path.exists(logo_path):
                pdf.image(logo_path, x=10, y=8, w=22)
            pdf.set_font("Arabic", "", 16)
            pdf.cell(0, 10, prepare_text(company), ln=True, align="C")
            pdf.set_font("Arabic", "", 14)
            pdf.cell(0, 8, prepare_text("السجل الفني اليومي للدفعة"), ln=True, align="C")
            pdf.set_font("Arabic", "", 11)
            wh_name = self.batch_info.get("warehouse_name", "")
            chicks = self.batch_info.get("chicks", 0) or 0
            info_str = f"العنبر: {wh_name}  |  الدفعة: {b_num}  |  العدد: {chicks:,} طائر"
            pdf.cell(0, 7, prepare_text(info_str), ln=True, align="C")
            pdf.ln(4)
            cols = ["علف متراكم (كيس)", "نافق متراكم", "فرق العلف", "علف مطلوب", "علف واقعي", "فرق النافق", "نافق طبيعي", "نافق واقعي", "الكتل النشطة", "أسبوع", "يوم", "التاريخ"]
            widths = [18, 17, 13, 18, 18, 14, 14, 14, 18, 9, 9, 28]

            def draw_header_row():
                pdf.set_fill_color(31, 78, 121)
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arabic", "", 8)
                max_h = 8
                x_start = pdf.get_x()
                y_start = pdf.get_y()
                for w, h in zip(widths, cols):
                    lines = len(pdf.multi_cell(w, 4, prepare_text(h), split_only=True))
                    if lines * 4 > max_h:
                        max_h = lines * 4
                pdf.set_xy(x_start, y_start)
                for w, h in zip(widths, cols):
                    curr_x = pdf.get_x()
                    curr_y = pdf.get_y()
                    line_count = len(pdf.multi_cell(w, 4, prepare_text(h), split_only=True))
                    cell_h = max_h / line_count if line_count > 0 else max_h
                    pdf.multi_cell(w, cell_h, prepare_text(h), 1, "C", True)
                    pdf.set_xy(curr_x + w, curr_y)
                pdf.ln(max_h)
                pdf.set_text_color(0, 0, 0)

            draw_header_row()
            rows = db.fetch_all("SELECT rec_date, day_num, dead_count, feed_kg, notes FROM daily_records WHERE batch_id=? ORDER BY rec_date", (self.batch_id,))
            cum_dead = 0
            cum_feed = 0.0
            tot_active = 0
            tot_diff_dead = 0.0
            tot_diff_feed = 0.0
            count_rows = 0
            for r in rows:
                day_num = r["day_num"] or 1
                week = self._get_week(day_num)
                active = self._calc_active_birds(r["rec_date"])
                exp_dead = round(active * self.mort_std.get(day_num, 0.05) / 100, 1)
                exp_feed = round(active * self.feed_std.get(day_num, 100) / 1000, 1)
                feed_val = r["feed_kg"] or 0
                dead_val = r["dead_count"] or 0
                cum_dead += dead_val
                cum_feed += feed_val
                diff_dead = round(dead_val - exp_dead, 1)
                diff_feed = round(feed_val - exp_feed, 1)
                tot_diff_dead += diff_dead
                tot_diff_feed += diff_feed
                if diff_dead > 0 and diff_feed > 0:
                    pdf.set_fill_color(244, 204, 204)
                elif diff_dead > 0:
                    pdf.set_fill_color(252, 228, 214)
                elif diff_feed > 0:
                    pdf.set_fill_color(255, 242, 204)
                else:
                    pdf.set_fill_color(248, 252, 245)
                vals = [f"{cum_feed/50:,.1f}", f"{cum_dead:,}", f"{diff_feed:+.1f}", f"{exp_feed:.1f}", f"{feed_val:.1f}", f"{diff_dead:+.1f}", f"{exp_dead:.1f}", str(dead_val), f"{active:,}", str(week), str(day_num), str(r["rec_date"])]
                pdf.set_font("Arabic", "", 8)
                for v, w in zip(vals, widths):
                    pdf.cell(w, 7, prepare_text(v), 1, 0, "C", True)
                pdf.ln()
                tot_active += active
                count_rows += 1
            pdf.ln(6)
            if count_rows > 0:
                pdf.set_fill_color(230, 240, 255)
                pdf.set_font("Arabic", "", 12)
                pdf.cell(0, 10, prepare_text("الخلاصة الفنية للدفعة"), 1, 1, "C", True)
                pdf.set_font("Arabic", "", 10)
                mortality_rate = (cum_dead / chicks * 100) if chicks > 0 else 0
                summary_data = [
                    ("إجمالي النافق", f"{cum_dead:,} طائر"),
                    ("إجمالي فرق النافق", f"{tot_diff_dead:+.1f}"),
                    ("إجمالي العلف المستهلك", f"{cum_feed/1000:,.3f} طن"),
                    ("إجمالي فرق العلف", f"{tot_diff_feed:+.1f} كجم"),
                    ("نسبة النافق الكلية", f"{mortality_rate:.2f}%"),
                    ("متوسط استهلاك الطائر اليومي", f"{(cum_feed/tot_active*1000 if tot_active>0 else 0):,.1f} جرام"),
                ]
                for i in range(0, len(summary_data), 2):
                    pdf.set_fill_color(250, 250, 250)
                    lbl, val = summary_data[i + 1]
                    pdf.cell(35, 8, prepare_text(val), 1, 0, "C")
                    pdf.cell(60, 8, prepare_text(lbl), 1, 0, "R", True)
                    lbl, val = summary_data[i]
                    pdf.cell(35, 8, prepare_text(val), 1, 0, "C")
                    pdf.cell(60, 8, prepare_text(lbl), 1, 1, "R", True)
            pdf.set_y(-15)
            pdf.set_font("Arabic", "", 7)
            pdf.set_text_color(120, 120, 120)
            footer_text = f"تاريخ الإصدار: {datetime.now().strftime('%Y-%m-%d %H:%M')} | تم الاستخراج بواسطة نظام إدارة الدواجن المتطور"
            pdf.cell(0, 10, prepare_text(footer_text), 0, 0, "C")
            try:
                # ── تذييل المطوّر ──
                pdf.set_y(-8)
                pdf.set_font("Arial", "", 7)
                pdf.set_text_color(160, 160, 160)
                pdf.cell(0, 5, "Developed & Engineered by: Eng. Saleem Homi  |  Tel: 770199865", 0, 0, 'C')
                pdf.set_text_color(0, 0, 0)
                pdf.output(path)
                show_success(self, "تم تصدير السجل الفني بنجاح!", status_message="تم تصدير السجل الفني إلى PDF")
                try:
                    os.startfile(path)
                except Exception as e:
                    logger.info("Could not auto-open exported PDF %s: %s", path, e)
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل تصدير PDF:\n{str(e)}", parent=self)

    return DailyRecordsWindow
