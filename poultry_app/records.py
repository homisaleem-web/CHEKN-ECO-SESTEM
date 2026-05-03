from .core import *

class DailyRecordsWindow(ToplevelBase):
    def __init__(self, master, batch_id, batch_info):
        super().__init__(master)
        self.batch_id   = batch_id
        self.batch_info = batch_info
        b_num = batch_info.get("batch_num") or batch_id
        self.title(f"ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط© â€” {batch_info.get('warehouse_name','')} â€” ط¯ظپط¹ط© {b_num}")
        self.geometry("1300x680")
        center_window(self)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.grab_set()
        self._load_standards()
        self._build()
        self._load()

    def _load_standards(self):
        # طھط­ظ…ظٹظ„ Target FCR ظ…ظ† ط§ظ„ط¬ط¯ظˆظ„ ط§ظ„ظ‚ط¯ظٹظ… ظ„ظ„طھظˆط§ظپظ‚
        std_old = db.fetch_one("SELECT target_fcr FROM batch_standards WHERE batch_id=?", (self.batch_id,))
        self.target_fcr = std_old["target_fcr"] if std_old else 1.8
        
        # طھط­ظ…ظٹظ„ ط§ظ„ظ…ط¹ط§ظٹظٹط± ط§ظ„ظٹظˆظ…ظٹط©
        rows = db.fetch_all("SELECT day_num, mort_std, feed_std FROM batch_daily_standards WHERE batch_id=? ORDER BY day_num", (self.batch_id,))
        if rows:
            self.mort_std = {r["day_num"]: r["mort_std"] for r in rows}
            self.feed_std = {r["day_num"]: r["feed_std"] for r in rows}
        else:
            # ط¥ط°ط§ ظ„ظ… طھظˆط¬ط¯طŒ ظ†ط³طھط®ط¯ظ… ط§ظ„ط§ظپطھط±ط§ط¶ظٹط§طھ ط§ظ„ط¹ط§ظ„ظ…ظٹط© ظˆظ†ظ‚ظˆظ… ط¨ط­ظپط¸ظ‡ط§ ظ„طھط³ظ‡ظٹظ„ ط§ظ„طھط¹ط¯ظٹظ„
            self.mort_std = dict(ROSS_DAILY_M)
            self.feed_std = dict(ROSS_DAILY_F)
            with db.get_conn() as conn:
                for d in range(1, 66):
                    conn.execute("INSERT OR IGNORE INTO batch_daily_standards (batch_id, day_num, mort_std, feed_std) VALUES (?, ?, ?, ?)",
                                 (self.batch_id, d, self.mort_std.get(d, 0.05), self.feed_std.get(d, 100)))
                conn.commit()

    def _get_week(self, day_num):
        return min(max(1, (int(day_num or 1) - 1) // 7 + 1), 8)

    def _calc_active_birds(self, up_to_date):
        try:
            chicks = self.batch_info.get("chicks", 0) or 0
            dead = db.fetch_one("SELECT COALESCE(SUM(dead_count),0) AS d FROM daily_records WHERE batch_id=? AND rec_date<=?", (self.batch_id, up_to_date))["d"]
            
            # ظ…ط­ط§ظˆظ„ط© ط¬ظ„ط¨ ط§ظ„ظ…ط¨ظٹط¹ط§طھ ظ…ط¹ ط§ظ„طھط¹ط§ظ…ظ„ ظ…ط¹ ط§ط­طھظ…ط§ظ„ ط؛ظٹط§ط¨ ط¹ظ…ظˆط¯ sale_date ظپظٹ ط¨ط¹ط¶ ط§ظ„ظ†ط³ط® ط§ظ„ظ‚ط¯ظٹظ…ط©
            try:
                farm_sold = db.fetch_one("SELECT COALESCE(SUM(qty),0) AS q FROM farm_sales WHERE batch_id=? AND sale_date!='' AND sale_date<=?", (self.batch_id, up_to_date))["q"]
                mkt_sold = db.fetch_one("SELECT COALESCE(SUM(qty_sold),0) AS q FROM market_sales WHERE batch_id=? AND sale_date!='' AND sale_date<=?", (self.batch_id, up_to_date))["q"]
            except:
                # ط¥ط°ط§ ظپط´ظ„ ط§ظ„ط§ط³طھط¹ظ„ط§ظ… ط¨ط³ط¨ط¨ ظ†ظ‚طµ ط§ظ„ط£ط¹ظ…ط¯ط©طŒ ظ†ط¹طھط¨ط± ط§ظ„ظ…ط¨ظٹط¹ط§طھ طµظپط±ط§ظ‹ ظ„ظ‡ط°ط§ ط§ظ„ط­ط³ط§ط¨ ط§ظ„طھظ‚ظ†ظٹ
                farm_sold = 0
                mkt_sold = 0
                
            return max(0, chicks - dead - farm_sold - mkt_sold)
        except:
            return self.batch_info.get("chicks", 0) or 0

    def _build(self):
        hdr = UIFrame(self, bg=CLR["header"], pady=8)
        hdr.pack(fill="x")
        b_num = self.batch_info.get("batch_num") or self.batch_id
        UILabel(hdr, text=f"ًں“… ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط© ط§ظ„ظپظ†ظٹط© â€” ط§ظ„ط¯ظپط¹ط© ط±ظ‚ظ… {b_num}", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)
        UIButton(hdr, text="âڑ™ï¸ڈ ظ…ط¹ط§ظٹظٹط± FCR ظˆط§ظ„ظ†ط§ظپظ‚", font=FT_SMALL, bg="#2c6fad", fg="white", relief="flat", cursor="hand2", command=self._open_standards).pack(side="left", padx=10)

        inp = UILabelFrame(self, text="ط¥ط¶ط§ظپط© / طھط¹ط¯ظٹظ„ ط³ط¬ظ„ ظٹظˆظ…ظٹ", font=FT_HEADER, bg=CLR["daily_bg"], fg=CLR["accent"], padx=10, pady=6)
        inp.pack(fill="x", padx=10, pady=6)

        UILabel(inp, text="ط§ظ„طھط§ط±ظٹط®:", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=0,column=0, sticky="e", padx=4)
        self.v_date = tk.StringVar(value=date.today().isoformat())
        UIEntry(inp, textvariable=self.v_date, width=13, font=FT_BODY, relief="solid").grid(row=0,column=1, padx=4)

        UILabel(inp, text="ط§ظ„ظٹظˆظ… ط±ظ‚ظ…:", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=0,column=2, sticky="e", padx=4)
        self.v_daynum = tk.StringVar()
        UIEntry(inp, textvariable=self.v_daynum, width=5, font=FT_BODY, relief="solid").grid(row=0,column=3, padx=4)

        UILabel(inp, text="ط§ظ„ظ†ط§ظپظ‚ ط§ظ„ظˆط§ظ‚ط¹ظٹ:", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=0,column=4, sticky="e", padx=4)
        self.v_dead = tk.StringVar(value="0")
        UIEntry(inp, textvariable=self.v_dead, width=7, font=FT_BODY, relief="solid").grid(row=0,column=5, padx=4)

        UILabel(inp, text="ط§ظ„ط¹ظ„ظپ ط§ظ„ظˆط§ظ‚ط¹ظٹ (ظƒط¬ظ…):", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=0,column=6, sticky="e", padx=4)
        self.v_feed = tk.StringVar(value="0")
        UIEntry(inp, textvariable=self.v_feed, width=9, font=FT_BODY, relief="solid").grid(row=0,column=7, padx=4)

        UILabel(inp, text="ط§ظ„ظ…ط§ط، (ظ„طھط±):", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=0,column=8, sticky="e", padx=4)
        self.v_water = tk.StringVar(value="0")
        UIEntry(inp, textvariable=self.v_water, width=8, font=FT_BODY, relief="solid").grid(row=0,column=9, padx=4)

        UILabel(inp, text="الحرارة:", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=0,column=10, sticky="e", padx=4)
        self.v_temp = tk.StringVar(value="21")
        UIEntry(inp, textvariable=self.v_temp, width=6, font=FT_BODY, relief="solid").grid(row=0,column=11, padx=4)

        UILabel(inp, text="ظ…ظ„ط§ط­ط¸ط©:", font=FT_SMALL, bg=CLR["daily_bg"]).grid(row=1,column=0, sticky="e", padx=4, pady=4)
        self.v_notes = tk.StringVar()
        UIEntry(inp, textvariable=self.v_notes, width=45, font=FT_BODY, relief="solid").grid(row=1,column=1, columnspan=8, padx=4, sticky="ew")

        btn_frm = UIFrame(inp, bg=CLR["daily_bg"])
        btn_frm.grid(row=1, column=9, columnspan=3, padx=4)
        UIButton(btn_frm, text="ًں’¾ ط­ظپط¸", font=FT_BODY, bg=CLR["nav"], fg="white", cursor="hand2", relief="flat", padx=8, command=self._save_record).pack(side="right", padx=2)
        UIButton(btn_frm, text="ًں—‘ ط­ط°ظپ", font=FT_BODY, bg=CLR["loss_bg"], fg=CLR["loss"], cursor="hand2", relief="flat", padx=8, command=self._del_record).pack(side="right", padx=2)

        cols = ("ط§ظ„طھط§ط±ظٹط®","ط§ظ„ظٹظˆظ…","ط§ظ„ط£ط³ط¨ظˆط¹","ط§ظ„ظƒطھظ„ ط§ظ„ظ†ط´ط·ط©","الحرارة","الماء (لتر)","ظ†ط§ظپظ‚ ظˆط§ظ‚ط¹ظٹ","ظ†ط§ظپظ‚ ط·ط¨ظٹط¹ظٹ","ظپط±ظ‚ ط§ظ„ظ†ط§ظپظ‚","ط¹ظ„ظپ ظˆط§ظ‚ط¹ظٹ ظƒط¬ظ…","ط¹ظ„ظپ ظ…ط·ظ„ظˆط¨ ظƒط¬ظ…","ظپط±ظ‚ ط§ظ„ط¹ظ„ظپ","طھط±ط§ظƒظ… ط§ظ„ظ†ط§ظپظ‚","طھط±ط§ظƒظ… ط§ظ„ط¹ظ„ظپ","ظ…ظ„ط§ط­ط¸ط©")
        frm = UIFrame(self, bg=CLR["bg"])
        frm.pack(fill="both", expand=True, padx=10, pady=4)
        self.tree = ttk.Treeview(frm, columns=cols, show="headings", selectmode="browse")

        widths = [95,45,55,85,60,70,80,80,75,90,90,75,85,85,140]
        for c, w in zip(cols, widths):
            self.tree.heading(c, text=c, anchor="center")
            self.tree.column(c, width=w, anchor="center")

        self.tree.tag_configure("over_dead",  background="#fce4d6")
        self.tree.tag_configure("over_feed",  background="#fff2cc")
        self.tree.tag_configure("both_over",  background="#f4cccc")
        self.tree.tag_configure("normal",     background="#f0f9ea")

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
        UIButton(bot, text="📊 تصدير Excel فني", font=FT_BODY, bg=CLR["profit_bg"], fg=CLR["profit"], cursor="hand2", relief="flat", padx=10, pady=4, command=self._export_excel).pack(side="right", padx=10)
        UIButton(bot, text="📄 تصدير PDF فني", font=FT_BODY, bg=CLR["info_bg"], fg=CLR["accent"], cursor="hand2", relief="flat", padx=10, pady=4, command=self._export_pdf).pack(side="right", padx=5)

    def _load(self, focus_date=None):
        rows = db.fetch_all("SELECT rec_date, day_num, dead_count, feed_kg, water_ltr, temperature, notes FROM daily_records WHERE batch_id=? ORDER BY rec_date", (self.batch_id,))
        self.tree.delete(*self.tree.get_children())

        chicks = self.batch_info.get("chicks", 0) or 0
        cum_dead = 0; cum_feed = 0.0
        total_exp_dead = 0; total_exp_feed = 0.0

        for r in rows:
            day_num = r["day_num"] or 1
            week    = self._get_week(day_num)
            active  = self._calc_active_birds(r["rec_date"])

            exp_dead = round(active * self.mort_std.get(day_num, 0.05) / 100, 1)
            exp_feed = round(active * self.feed_std.get(day_num, 100) / 1000, 1)

            actual_dead = r["dead_count"]
            actual_feed = r["feed_kg"]
            temperature = r["temperature"] if r["temperature"] is not None else 21
            water_ltr   = r["water_ltr"] if r["water_ltr"] is not None else 0

            diff_dead = actual_dead - exp_dead
            diff_feed = round(actual_feed - exp_feed, 1)

            cum_dead += actual_dead
            cum_feed += actual_feed
            total_exp_dead += exp_dead
            total_exp_feed += exp_feed

            dead_over = diff_dead > 0
            feed_over = diff_feed > 0
            if dead_over and feed_over: tag = "both_over"
            elif dead_over:             tag = "over_dead"
            elif feed_over:             tag = "over_feed"
            else:                       tag = "normal"

            diff_dead_str = f"+{diff_dead:.1f}" if diff_dead > 0 else f"{diff_dead:.1f}"
            diff_feed_str = f"+{diff_feed:.1f}" if diff_feed > 0 else f"{diff_feed:.1f}"

            self.tree.insert("", "end", iid=r["rec_date"], tags=(tag,),
                values=(r["rec_date"], day_num, f"ط£{week}", fmt_num(active), f"{temperature:.1f}", fmt_num(water_ltr,1), actual_dead, f"{exp_dead:.1f}", diff_dead_str, fmt_num(actual_feed,1), f"{exp_feed:.1f}", diff_feed_str, cum_dead, fmt_num(cum_feed,1), r["notes"] or ""))

        mort_pct = cum_dead / chicks * 100 if chicks > 0 else 0
        feed_eff = f"  |  ط¥ط¬ظ…ط§ظ„ظٹ ظپط±ظ‚ ط§ظ„ظ†ط§ظپظ‚: {cum_dead-total_exp_dead:+.0f}  |  ط¥ط¬ظ…ط§ظ„ظٹ ظپط±ظ‚ ط§ظ„ط¹ظ„ظپ: {cum_feed-total_exp_feed:+.0f} ظƒط¬ظ…"
        self.lbl_summary.config(text=f"ط§ظ„ظ†ط§ظپظ‚ ط§ظ„ظƒظ„ظٹ: {cum_dead:,} ({mort_pct:.2f}%)  |  ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¹ظ„ظپ: {fmt_num(cum_feed,1)} ظƒط¬ظ…{feed_eff}")
        
        # ط§ظ„طھظ…ط±ظٹط± ط§ظ„طھظ„ظ‚ط§ط¦ظٹ ظ„ظ„ط³ط¬ظ„ ط§ظ„ظ…ط®طھط§ط± ط¯ظˆظ† ط§ط®طھظٹط§ط±ظ‡ (ظ„طھط¬ظ†ط¨ طھظپط¹ظٹظ„ _on_select)
        if focus_date and self.tree.exists(focus_date):
            self.tree.see(focus_date)
        elif not focus_date and self.tree.get_children():
            last_id = self.tree.get_children()[-1]
            self.tree.see(last_id)

    def _on_select(self, _=None):
        sel = self.tree.selection()
        if not sel: return
        r = db.fetch_one("SELECT * FROM daily_records WHERE batch_id=? AND rec_date=?", (self.batch_id, sel[0]))
        if r:
            self.v_date.set(r["rec_date"])
            self.v_daynum.set(str(r["day_num"] or ""))
            self.v_dead.set(str(r["dead_count"]))
            self.v_feed.set(str(r["feed_kg"]))
            self.v_water.set(str(r["water_ltr"] or 0))
            self.v_temp.set(str(r.get("temperature") or "21"))
            self.v_notes.set(r["notes"] or "")

    def _save_record(self):
        rec_date = self.v_date.get().strip()
        if not rec_date: return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ظٹط±ط¬ظ‰ ط¥ط¯ط®ط§ظ„ ط§ظ„طھط§ط±ظٹط®", parent=self)
        try:
            parse_iso_date(rec_date, "طھط§ط±ظٹط® ط§ظ„ط³ط¬ظ„")
            dead   = int(self.v_dead.get() or 0)
            feed   = float(self.v_feed.get() or 0)
            water  = float(self.v_water.get() or 0)
            temp   = float(self.v_temp.get() or 21)
            daynum = int(self.v_daynum.get() or 0)
        except ValueError as e:
            msg = str(e)
            if "YYYY-MM-DD" in msg:
                return messagebox.showerror("ط®ط·ط£", msg, parent=self)
            return messagebox.showerror("ط®ط·ط£", "ط§ظ„ظ‚ظٹظ… ظٹط¬ط¨ ط£ظ† طھظƒظˆظ† ط£ط±ظ‚ط§ظ…ط§ظ‹", parent=self)

        if dead < 0 or feed < 0 or water < 0 or daynum < 0:
            return messagebox.showerror("ط®ط·ط£", "ظ„ط§ ظٹظ…ظƒظ† ط¥ط¯ط®ط§ظ„ ظ‚ظٹظ… ط³ط§ظ„ط¨ط© ظپظٹ ط§ظ„ط³ط¬ظ„ ط§ظ„ظٹظˆظ…ظٹ", parent=self)
        
        notes_saved = self.v_notes.get()

        db.execute("""INSERT INTO daily_records (batch_id, rec_date, day_num, dead_count, feed_kg, water_ltr, temperature, notes) VALUES (?,?,?,?,?,?,?,?) ON CONFLICT(batch_id, rec_date) DO UPDATE SET day_num=excluded.day_num, dead_count=excluded.dead_count, feed_kg=excluded.feed_kg, water_ltr=excluded.water_ltr, temperature=excluded.temperature, notes=excluded.notes""", 
            (self.batch_id, rec_date, daynum, dead, feed, water, temp, self.v_notes.get()))

        row = db.fetch_one("SELECT SUM(dead_count) AS s FROM daily_records WHERE batch_id=?", (self.batch_id,))
        total_dead = row["s"] if row and row["s"] else 0
        chicks = self.batch_info.get("chicks", 0) or 0
        mort_rate = round(total_dead / chicks * 100, 2) if chicks > 0 else 0
        db.execute("UPDATE batches SET total_dead=?, mort_rate=? WHERE id=?", (total_dead, mort_rate, self.batch_id))
        self._load(focus_date=rec_date)

        # â”€â”€ طھط­ط¯ظٹط« ط§ظ„ط­ظ‚ظˆظ„ ظپظˆط±ط§ظ‹ ظ„ظ„ظٹظˆظ… ط§ظ„طھط§ظ„ظٹ â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        try:
            curr = datetime.strptime(rec_date, "%Y-%m-%d")
            self.v_date.set((curr + timedelta(days=1)).strftime("%Y-%m-%d"))
        except: pass
        try: self.v_daynum.set(str(daynum + 1))
        except: pass
        self.v_dead.set("0"); self.v_feed.set("0"); self.v_water.set("0"); self.v_temp.set("21"); self.v_notes.set("")


        # â”€â”€ طھط­ط°ظٹط± ط°ظƒظٹ ط¹ظ†ط¯ طھط¬ط§ظˆط² ط§ظ„ظ…ط¹ط¯ظ„ ط§ظ„ط·ط¨ظٹط¹ظٹ â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        if daynum > 0:
            active  = self._calc_active_birds(rec_date)
            exp_dead = round(active * self.mort_std.get(daynum, 0.05) / 100, 1)
            exp_feed = round(active * self.feed_std.get(daynum, 100) / 1000, 1)
            warnings = []
            if dead > exp_dead * 1.5 and dead > 0:
                warnings.append(f"âڑ ï¸ڈ ط§ظ„ظ†ط§ظپظ‚ ط§ظ„ظٹظˆظ… ({dead}) ط£ط¹ظ„ظ‰ ظ…ظ† ط§ظ„ط·ط¨ظٹط¹ظٹ ({exp_dead:.1f})")
            if feed > 0 and exp_feed > 0 and feed > exp_feed * 1.3:
                warnings.append(f"âڑ ï¸ڈ ط§ظ„ط¹ظ„ظپ ({feed:.1f} ظƒط¬ظ…) ط£ط¹ظ„ظ‰ ظ…ظ† ط§ظ„ظ…ط·ظ„ظˆط¨ ({exp_feed:.1f} ظƒط¬ظ…)")
            if chicks > 0 and mort_rate > 8:
                warnings.append(f"ًںڑ¨ ط§ظ„ظ†ط§ظپظ‚ ط§ظ„ظƒظ„ظٹ ({mort_rate:.1f}%) طھط¬ط§ظˆط² 8%")
            
            if warnings:
                messagebox.showwarning("طھظ†ط¨ظٹظ‡ ظپظ†ظٹ",
                    "\n".join(warnings) + f"\n\nط§ظ„ظƒطھظ„ ط§ظ„ظ†ط´ط·ط©: {active:,} ط·ط§ط¦ط±",
                    parent=self)
            
            # ط¥ط±ط³ط§ظ„ طھظ†ط¨ظٹظ‡ طھظ„ظٹط¬ط±ط§ظ… ط°ظƒظٹ
            check_and_send_smart_alert(self.batch_id, rec_date, daynum, dead, feed, notes_saved)

    def _del_record(self):
        sel = self.tree.selection()
        if not sel: return
        if not messagebox.askyesno("طھط£ظƒظٹط¯", f"ط­ط°ظپ ط³ط¬ظ„ ظٹظˆظ… {sel[0]}طں", parent=self): return
        db.execute("DELETE FROM daily_records WHERE batch_id=? AND rec_date=?", (self.batch_id, sel[0]))
        self._load()

    def _open_standards(self):
        win = ToplevelBase(self)
        win.title("âڑ™ï¸ڈ ظ…ط¹ط§ظٹظٹط± ط§ظ„ط£ط¯ط§ط، ط§ظ„ظٹظˆظ…ظٹ (Ross 308)")
        win.geometry("700x750")
        center_window(win)
        if not HAS_TTKB: win.configure(bg=CLR["bg"])
        win.grab_set()

        hdr = UIFrame(win, bg=CLR["header"], pady=8); hdr.pack(fill="x")
        UILabel(hdr, text="âڑ™ï¸ڈ ظ…ط¹ط§ظٹظٹط± ط§ظ„ظ†ط§ظپظ‚ ط§ظ„ظٹظˆظ…ظٹ ظˆط§ظ„ط¹ظ„ظپ ط§ظ„ظ…ط·ظ„ظˆط¨ (1-65 ظٹظˆظ…)", font=FT_HEADER, bg=CLR["header"], fg="white").pack(side="right", padx=14)
        
        main_frm = UIFrame(win, bg=CLR["bg"], padx=10, pady=5); main_frm.pack(fill="both", expand=True)

        # FCR ط§ظ„ظ…ط³طھظ‡ط¯ظپ
        fcr_frm = UIFrame(main_frm, bg=CLR["bg"])
        fcr_frm.pack(fill="x", pady=5)
        UILabel(fcr_frm, text="FCR ط§ظ„ظ…ط³طھظ‡ط¯ظپ ظ„ظ„ط¯ظپط¹ط©:", font=FT_BODY, bg=CLR["bg"]).pack(side="right", padx=5)
        v_fcr = tk.StringVar(value=str(self.target_fcr))
        UIEntry(fcr_frm, textvariable=v_fcr, width=8, font=FT_BODY, relief="solid").pack(side="right", padx=10)
        
        def _reset_ross():
            if messagebox.askyesno("طھط£ظƒظٹط¯", "ظ‡ظ„ طھط±ظٹط¯ ط­ظ‚ط§ظ‹ ط§ط³طھط¹ط§ط¯ط© ظƒط§ظپط© ظ‚ظٹظ… ظ…ط¹ط§ظٹظٹط± Ross 308 ط§ظ„ظ‚ظٹط§ط³ظٹط©طں"):
                for d in range(1, 66):
                    mort_vars[d].set(str(ROSS_DAILY_M.get(d, 0.05)))
                    feed_vars[d].set(str(ROSS_DAILY_F.get(d, 100)))

        UIButton(fcr_frm, text="â™»ï¸ڈ ط§ط³طھط¹ط§ط¯ط© ظ…ط¹ط§ظٹظٹط± Ross 308", font=FT_SMALL, command=_reset_ross, bootstyle="outline-primary").pack(side="left", padx=10)

        # ط­ط§ظˆظٹط© ط§ظ„طھظ…ط±ظٹط± ظ„ظ„ط£ظٹط§ظ…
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

        # ط§ظ„ط¹ظ†ط§ظˆظٹظ†
        th_frm = UIFrame(scroll_content, bg="#eef2f7")
        th_frm.pack(fill="x", pady=2)
        UILabel(th_frm, text="ط§ظ„ط¹ظ…ط± (ظٹظˆظ…)", font=FT_SMALL, width=12).pack(side="right")
        UILabel(th_frm, text="ظ†ط§ظپظ‚ ط·ط¨ظٹط¹ظٹ %", font=FT_SMALL, width=18, fg=CLR["loss"]).pack(side="right")
        UILabel(th_frm, text="ط¹ظ„ظپ ظ…ط·ظ„ظˆط¨ (ط؛ط±ط§ظ…)", font=FT_SMALL, width=22, fg=CLR["accent"]).pack(side="right")

        mort_vars = {}; feed_vars = {}
        for d in range(1, 66):
            row_frm = UIFrame(scroll_content, bg=CLR["bg"])
            row_frm.pack(fill="x", pady=1)
            UILabel(row_frm, text=f"ط§ظ„ظٹظˆظ… {d}", font=FT_SMALL, width=12, anchor="e").pack(side="right")
            
            mv = tk.StringVar(value=str(self.mort_std.get(d, 0.05)))
            fv = tk.StringVar(value=str(self.feed_std.get(d, 100)))
            
            UIEntry(row_frm, textvariable=mv, width=12, font=FT_SMALL, justify="center").pack(side="right", padx=15)
            UIEntry(row_frm, textvariable=fv, width=15, font=FT_SMALL, justify="center").pack(side="right", padx=10)
            
            mort_vars[d] = mv; feed_vars[d] = fv

        def _save_std():
            try:
                fcr = float(v_fcr.get())
                m_vals = {d: float(mort_vars[d].get()) for d in range(1, 66)}
                f_vals = {d: float(feed_vars[d].get()) for d in range(1, 66)}
            except ValueError:
                return messagebox.showerror("ط®ط·ط£", "ظٹط¬ط¨ ط¥ط¯ط®ط§ظ„ ظ‚ظٹظ… ط¹ط¯ط¯ظٹط© طµط­ظٹط­ط© ظ„ظƒط§ظپط© ط§ظ„ط­ظ‚ظˆظ„", parent=win)

            with db.get_conn() as conn:
                # ط­ظپط¸ FCR
                conn.execute("""INSERT INTO batch_standards (batch_id, target_fcr)
                    VALUES (?, ?)
                    ON CONFLICT(batch_id) DO UPDATE SET target_fcr=excluded.target_fcr
                """, (self.batch_id, fcr))
                
                # ط­ظپط¸ ط§ظ„ظ…ط¹ط§ظٹظٹط± ط§ظ„ظٹظˆظ…ظٹط©
                for d in range(1, 66):
                    conn.execute("""INSERT INTO batch_daily_standards (batch_id, day_num, mort_std, feed_std) 
                        VALUES (?, ?, ?, ?) ON CONFLICT(batch_id, day_num) 
                        DO UPDATE SET mort_std=excluded.mort_std, feed_std=excluded.feed_std""",
                        (self.batch_id, d, m_vals[d], f_vals[d]))
                conn.commit()

            self._load_standards()
            self._load()
            win.destroy()
            messagebox.showinfo("طھظ…", "طھظ… ط­ظپط¸ ط§ظ„ظ…ط¹ط§ظٹظٹط± ط§ظ„ظٹظˆظ…ظٹط© ط¨ظ†ط¬ط§ط­!", parent=self)

        UIButton(win, text="ًں’¾ ط­ظپط¸ ط§ظ„طھط¹ط¯ظٹظ„ط§طھ", font=FT_HEADER, padding=10, command=_save_std).pack(fill="x", side="bottom")

    def _export_excel(self):
        if not HAS_OPENPYXL: return messagebox.showerror("ط®ط·ط£", "ظ…ظƒطھط¨ط© openpyxl ط؛ظٹط± ظ…ط«ط¨طھط©", parent=self)
        b_num = self.batch_info.get("batch_num") or self.batch_id
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel","*.xlsx")], initialfile=f"ط§ظ„ط³ط¬ظ„_ط§ظ„ظپظ†ظٹ_ط¯ظپط¹ط©_{str(b_num).replace("/","-")}.xlsx", parent=self)
        if not path: return

        rows = db.fetch_all("SELECT rec_date, day_num, dead_count, feed_kg, water_ltr, notes FROM daily_records WHERE batch_id=? ORDER BY rec_date", (self.batch_id,))
        wb = openpyxl.Workbook(); ws = wb.active
        ws.title = "ط§ظ„ط³ط¬ظ„ ط§ظ„ظپظ†ظٹ"; ws.sheet_view.rightToLeft = True

        hdrs = ["ط§ظ„طھط§ط±ظٹط®","ط§ظ„ظٹظˆظ…","ط§ظ„ط£ط³ط¨ظˆط¹","ط§ظ„ظƒطھظ„ ط§ظ„ظ†ط´ط·ط©","ظ†ط§ظپظ‚ ظˆط§ظ‚ط¹ظٹ","ظ†ط§ظپظ‚ ط·ط¨ظٹط¹ظٹ","ظپط±ظ‚ ط§ظ„ظ†ط§ظپظ‚","ط¹ظ„ظپ ظˆط§ظ‚ط¹ظٹ ظƒط¬ظ…","ط¹ظ„ظپ ظ…ط·ظ„ظˆط¨ ظƒط¬ظ…","ظپط±ظ‚ ط§ظ„ط¹ظ„ظپ","ط§ظ„ظ…ط§ط، ظ„طھط±","طھط±ط§ظƒظ… ط§ظ„ظ†ط§ظپظ‚","طھط±ط§ظƒظ… ط§ظ„ط¹ظ„ظپ","ظ…ظ„ط§ط­ط¸ط©"]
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

        chicks = self.batch_info.get("chicks", 0) or 0
        cum_dead = 0; cum_feed = 0.0

        for ri, r in enumerate(rows, 2):
            day_num = r["day_num"] or 1
            week    = self._get_week(day_num)
            active  = self._calc_active_birds(r["rec_date"])
            exp_dead = round(active * self.mort_std.get(day_num, 0.05) / 100, 1)
            exp_feed = round(active * self.feed_std.get(day_num, 100) / 1000, 1)
            cum_dead += r["dead_count"]; cum_feed += r["feed_kg"]
            diff_dead = round(r["dead_count"] - exp_dead, 1)
            diff_feed = round(r["feed_kg"] - exp_feed, 1)

            vals = [r["rec_date"], day_num, f"ط£ط³ط¨ظˆط¹ {week}", active, r["dead_count"], exp_dead, diff_dead, round(r["feed_kg"],1), exp_feed, diff_feed, round(r["water_ltr"] or 0, 1), cum_dead, round(cum_feed,1), r["notes"] or ""]
            for ci, v in enumerate(vals, 1):
                cell = ws.cell(ri, ci, v)
                cell.alignment = Alignment(horizontal="center")

            dead_over = diff_dead > 0; feed_over = diff_feed > 0
            if dead_over and feed_over: row_fill = red_fill
            elif dead_over:             row_fill = PatternFill("solid", fgColor="FCE4D6")
            elif feed_over:             row_fill = yel_fill
            else:                       row_fill = grn_fill
            for ci in range(1, len(vals)+1):
                ws.cell(ri, ci).fill = row_fill

        try:
            wb.save(path)
            messagebox.showinfo("طھظ…", "طھظ… ط§ظ„طھطµط¯ظٹط± ط§ظ„ظپظ†ظٹ ط¨ظ†ط¬ط§ط­!", parent=self)
        except PermissionError:
            messagebox.showerror("ط®ط·ط£", "ط§ظ„ظ…ظ„ظپ ظ…ظپطھظˆط­ ظپظٹ Excel! ط£ط؛ظ„ظ‚ظ‡ ط£ظˆظ„ط§ظ‹.", parent=self)
        except Exception as _ex:
            messagebox.showerror("ط®ط·ط£", str(_ex), parent=self)

    def _export_pdf(self):
        if not HAS_FPDF:
            return messagebox.showerror("ط®ط·ط£", "ظ…ظƒطھط¨ط© fpdf ط؛ظٹط± ظ…ط«ط¨طھط©.\nظٹط±ط¬ظ‰ ط§ظ„طھط«ط¨ظٹطھ ط¹ط¨ط±: pip install fpdf2", parent=self)
        
        b_num = self.batch_info.get("batch_num") or self.batch_id
        path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF","*.pdf")], initialfile=f"ط§ظ„ط³ط¬ظ„_ط§ظ„ظپظ†ظٹ_ط¯ظپط¹ط©_{str(b_num).replace('/','-')}.pdf", parent=self)
        if not path: return

        company  = db.get_setting("company_name", "ط´ط±ظƒط© ط¢ظپط§ظ‚ ط§ظ„ط±ظٹظپ ظ„ظ„ط¯ظˆط§ط¬ظ†")
        font_path = os.path.join(BASE_DIR, "Times-New-Roman.ttf")

        # ط¥ط¹ط¯ط§ط¯ ظ…ظ„ظپ PDF (P: Portrait, unit: mm, format: A4)
        pdf = FPDF(orientation="P", unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.set_margins(left=10, top=10, right=10)
        pdf.add_page()
        
        try:
            pdf.add_font("Arabic", "", font_path, uni=True)
        except: pass
            
        # â”€â”€ ط§ظ„ط±ط£ط³ â”€â”€
        logo_path = os.path.join(BASE_DIR, "logo.png")
        if os.path.exists(logo_path):
            pdf.image(logo_path, x=10, y=8, w=22)
        
        pdf.set_font("Arabic", "", 16)
        pdf.cell(0, 10, prepare_text(company), ln=True, align="C")
        pdf.set_font("Arabic", "", 14)
        pdf.cell(0, 8, prepare_text("ط§ظ„ط³ط¬ظ„ ط§ظ„ظپظ†ظٹ ط§ظ„ظٹظˆظ…ظٹ ظ„ظ„ط¯ظپط¹ط©"), ln=True, align="C")
        
        pdf.set_font("Arabic", "", 11)
        wh_name = self.batch_info.get("warehouse_name", "")
        chicks = self.batch_info.get("chicks", 0) or 0
        info_str = f"ط§ظ„ط¹ظ†ط¨ط±: {wh_name}  |  ط§ظ„ط¯ظپط¹ط©: {b_num}  |  ط§ظ„ط¹ط¯ط¯: {chicks:,} ط·ط§ط¦ط±"
        pdf.cell(0, 7, prepare_text(info_str), ln=True, align="C")
        pdf.ln(4)

        # â”€â”€ ط¥ط¹ط¯ط§ط¯ط§طھ ط§ظ„ط£ط¹ظ…ط¯ط© (RTL ط¨طھط±طھظٹط¨ ظ…ظ† ط§ظ„ظٹط³ط§ط± ظ„ظ„ظٹظ…ظٹظ† ط¹ظ„ظ‰ ط§ظ„ظˆط±ظ‚ط© ظ„ظٹط¸ظ‡ط± ط§ظ„طھط§ط±ظٹط® ظٹظ…ظٹظ†ط§ظ‹) â”€â”€
        # ط§ظ„ط£ط¹ظ…ط¯ط© ط§ظ„ظ…ط·ظ„ظˆط¨ط©: ط¹ظ„ظپ ظ…طھط±ط§ظƒظ…طŒ ظ†ط§ظپظ‚ ظ…طھط±ط§ظƒظ…طŒ ظپط±ظ‚ ط§ظ„ط¹ظ„ظپطŒ ط¹ظ„ظپ ظ…ط·ظ„ظˆط¨طŒ ط¹ظ„ظپ ظˆط§ظ‚ط¹ظٹطŒ ظپط±ظ‚ ط§ظ„ظ†ط§ظپظ‚طŒ ظ†ط§ظپظ‚ ط·ط¨ظٹط¹ظٹطŒ ظ†ط§ظپظ‚ ظˆط§ظ‚ط¹ظٹطŒ ظƒطھظ„ ظ†ط´ط·ط©طŒ ط£ط³ط¨ظˆط¹طŒ ظٹظˆظ…طŒ ط§ظ„طھط§ط±ظٹط®
        cols   = ["ط¹ظ„ظپ ظ…طھط±ط§ظƒظ… (ظƒظٹط³)", "ظ†ط§ظپظ‚ ظ…طھط±ط§ظƒظ…", "ظپط±ظ‚ ط§ظ„ط¹ظ„ظپ", "ط¹ظ„ظپ ظ…ط·ظ„ظˆط¨", "ط¹ظ„ظپ ظˆط§ظ‚ط¹ظٹ", "ظپط±ظ‚ ط§ظ„ظ†ط§ظپظ‚", "ظ†ط§ظپظ‚ ط·ط¨ظٹط¹ظٹ", "ظ†ط§ظپظ‚ ظˆط§ظ‚ط¹ظٹ", "ط§ظ„ظƒطھظ„ ط§ظ„ظ†ط´ط·ط©", "ط£ط³ط¨ظˆط¹", "ظٹظˆظ…", "ط§ظ„طھط§ط±ظٹط®"]
        widths = [18, 17, 13, 18, 18, 14, 14, 14, 18, 9, 9, 28] # ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ 190mm
        
        # ط¯ط§ظ„ط© ظ„ط·ط¨ط§ط¹ط© طµظپ ط¨ط¹ظ†ط§ظˆظٹظ† ظ…ظ„طھظپط© (Multi-line Headers)
        def draw_header_row():
            pdf.set_fill_color(31, 78, 121); pdf.set_text_color(255, 255, 255)
            pdf.set_font("Arabic", "", 8)
            
            # ط­ط³ط§ط¨ ط£ظ‚طµظ‰ ط§ط±طھظپط§ط¹ ظ…ط­طھظ…ظ„ ظ„ظ„ط¹ظ†ط§ظˆظٹظ†
            max_h = 8
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # ط±ط³ظ… ط§ظ„ط¹ظ†ط§ظˆظٹظ† ظˆط­ط³ط§ط¨ ط§ظ„ط§ط±طھظپط§ط¹
            for w, h in zip(widths, cols):
                # ظ†ط³طھط®ط¯ظ… ط±ظˆطھظٹظ† ظ…ط¤ظ‚طھ ظ„ط­ط³ط§ط¨ ط¹ط¯ط¯ ط§ظ„ط£ط³ط·ط±
                lines = len(pdf.multi_cell(w, 4, prepare_text(h), split_only=True))
                if lines * 4 > max_h: max_h = lines * 4
            
            # ط§ظ„ط¢ظ† ظ†ظ‚ظˆظ… ط¨ط§ظ„ط±ط³ظ… ط§ظ„ظپط¹ظ„ظٹ ط¨ط§ط±طھظپط§ط¹ ظ…ظˆط­ط¯
            pdf.set_xy(x_start, y_start)
            for w, h in zip(widths, cols):
                curr_x = pdf.get_x()
                curr_y = pdf.get_y()
                pdf.multi_cell(w, max_h/len(pdf.multi_cell(w, 4, prepare_text(h), split_only=True)) if len(pdf.multi_cell(w, 4, prepare_text(h), split_only=True))>0 else max_h, prepare_text(h), 1, "C", True)
                pdf.set_xy(curr_x + w, curr_y)
            pdf.ln(max_h)
            pdf.set_text_color(0, 0, 0)

        draw_header_row()
        
        # ط¬ظ„ط¨ ط§ظ„ط¨ظٹط§ظ†ط§طھ
        rows = db.fetch_all("SELECT rec_date, day_num, dead_count, feed_kg, notes FROM daily_records WHERE batch_id=? ORDER BY rec_date", (self.batch_id,))
        
        cum_dead = 0; cum_feed = 0.0
        tot_active = 0
        tot_diff_dead = 0.0; tot_diff_feed = 0.0
        count_rows = 0

        for r in rows:
            day_num = r["day_num"] or 1
            week    = self._get_week(day_num)
            active  = self._calc_active_birds(r["rec_date"])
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
            
            # ط§ظ„طھظ„ظˆظٹظ†
            if diff_dead > 0 and diff_feed > 0: pdf.set_fill_color(244, 204, 204)
            elif diff_dead > 0: pdf.set_fill_color(252, 228, 214)
            elif diff_feed > 0: pdf.set_fill_color(255, 242, 204)
            else: pdf.set_fill_color(248, 252, 245)

            # ط§ظ„ظ‚ظٹظ… ط¨طھط±طھظٹط¨ ط§ظ„ط¹ط±ط¶ (ظٹط³ط§ط± -> ظٹظ…ظٹظ† ط¹ظ„ظ‰ ط§ظ„ظˆط±ظ‚)
            vals = [
                f"{cum_feed/50:,.1f}",
                f"{cum_dead:,}",
                f"{diff_feed:+.1f}",
                f"{exp_feed:.1f}",
                f"{feed_val:.1f}",
                f"{diff_dead:+.1f}",
                f"{exp_dead:.1f}",
                str(dead_val),
                f"{active:,}",
                str(week),
                str(day_num),
                str(r["rec_date"])
            ]
            
            pdf.set_font("Arabic", "", 8)
            for v, w in zip(vals, widths):
                pdf.cell(w, 7, prepare_text(v), 1, 0, "C", True)
            pdf.ln()
            
            tot_active += active
            count_rows += 1

        # â”€â”€ ط§ظ„ط®ظ„ط§طµط© ط§ظ„ظ†ظ‡ط§ط¦ظٹط© â”€â”€
        pdf.ln(6)
        if count_rows > 0:
            pdf.set_fill_color(230, 240, 255)
            pdf.set_font("Arabic", "", 12)
            pdf.cell(0, 10, prepare_text("ط§ظ„ط®ظ„ط§طµط© ط§ظ„ظپظ†ظٹط© ظ„ظ„ط¯ظپط¹ط©"), 1, 1, "C", True)
            
            pdf.set_font("Arabic", "", 10)
            avg_active = tot_active / count_rows
            mortality_rate = (cum_dead / chicks * 100) if chicks > 0 else 0
            fcr_approx = (cum_feed / (chicks - cum_dead) / 1.8) if (chicks - cum_dead) > 0 else 0 # ظ…ط¬ط±ط¯ ظ…ط«ط§ظ„
            
            summary_data = [
                ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظ†ط§ظپظ‚", f"{cum_dead:,} ط·ط§ط¦ط±"),
                ("ط¥ط¬ظ…ط§ظ„ظٹ ظپط±ظ‚ ط§ظ„ظ†ط§ظپظ‚", f"{tot_diff_dead:+.1f}"),
                ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¹ظ„ظپ ط§ظ„ظ…ط³طھظ‡ظ„ظƒ", f"{cum_feed/1000:,.3f} ط·ظ†"),
                ("ط¥ط¬ظ…ط§ظ„ظٹ ظپط±ظ‚ ط§ظ„ط¹ظ„ظپ", f"{tot_diff_feed:+.1f} ظƒط¬ظ…"),
                ("ظ†ط³ط¨ط© ط§ظ„ظ†ط§ظپظ‚ ط§ظ„ظƒظ„ظٹط©", f"{mortality_rate:.2f}%"),
                ("ظ…طھظˆط³ط· ط§ط³طھظ‡ظ„ط§ظƒ ط§ظ„ط·ط§ط¦ط± ط§ظ„ظٹظˆظ…ظٹ", f"{(cum_feed/tot_active*1000 if tot_active>0 else 0):,.1f} ط¬ط±ط§ظ…")
            ]
            
            # ط±ط³ظ… ط§ظ„ط®ظ„ط§طµط© ظپظٹ ط³ط·ط±ظٹظ† ط£ظˆ ط¹ظ…ظˆط¯ظٹظ†
            col_w = 95
            for i in range(0, len(summary_data), 2):
                pdf.set_fill_color(250, 250, 250)
                # Left item
                lbl, val = summary_data[i+1]
                pdf.cell(35, 8, prepare_text(val), 1, 0, "C")
                pdf.cell(60, 8, prepare_text(lbl), 1, 0, "R", True)
                # Right item
                lbl, val = summary_data[i]
                pdf.cell(35, 8, prepare_text(val), 1, 0, "C")
                pdf.cell(60, 8, prepare_text(lbl), 1, 1, "R", True)

        # â”€â”€ ط§ظ„طھط°ظٹظٹظ„ â”€â”€
        pdf.set_y(-15)
        pdf.set_font("Arabic", "", 7)
        pdf.set_text_color(120, 120, 120)
        footer_text = f"طھط§ط±ظٹط® ط§ظ„ط¥طµط¯ط§ط±: {datetime.now().strftime('%Y-%m-%d %H:%M')} | طھظ… ط§ظ„ط§ط³طھط®ط±ط§ط¬ ط¨ظˆط§ط³ط·ط© ظ†ط¸ط§ظ… ط¥ط¯ط§ط±ط© ط§ظ„ط¯ظˆط§ط¬ظ† ط§ظ„ظ…طھط·ظˆط±"
        pdf.cell(0, 10, prepare_text(footer_text), 0, 0, "C")

        try:
            # ── تذييل المطوّر ──
            pdf.set_y(-8)
            pdf.set_font("Arial", "", 7)
            pdf.set_text_color(160, 160, 160)
            pdf.cell(0, 5, "Developed & Engineered by: Eng. Saleem Homi  |  Tel: 770199865", 0, 0, 'C')
            pdf.set_text_color(0, 0, 0)
            pdf.output(path)
            messagebox.showinfo("طھظ…", "طھظ… طھطµط¯ظٹط± ط§ظ„ط³ط¬ظ„ ط§ظ„ظپظ†ظٹ ط¨ظ†ط¬ط§ط­!", parent=self)
            try: os.startfile(path)
            except: pass
        except Exception as e:
            messagebox.showerror("ط®ط·ط£", f"ظپط´ظ„ طھطµط¯ظٹط± PDF:\n{str(e)}", parent=self)

# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
# ظ†ط§ظپط°ط© ط¥ط¯ط®ط§ظ„ / طھط¹ط¯ظٹظ„ ط¯ظپط¹ط©
# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
class BatchForm(ToplevelBase):
    def __init__(self, master, batch_id=None, on_save=None):
        super().__init__(master)
        self.batch_id = batch_id
        self.on_save  = on_save
        self.title("ط¥ط¯ط®ط§ظ„ ط¯ظپط¹ط© ط¬ط¯ظٹط¯ط©" if not batch_id else "طھط¹ط¯ظٹظ„ ط¯ظپط¹ط©")
        self.geometry("1250x820")
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.resizable(True, True)
        self.grab_set()

        self._vars = {}
        self._farm_sales = []
        self._market_sales = []
        self._modified = False
        self._build_ui()
        if batch_id: self._load_batch()
        center_window(self)
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(300, self._start_tracking)

    def _start_tracking(self):
        for v in self._vars.values():
            try: v.trace_add("write", lambda *a: setattr(self, "_modified", True))
            except: pass

    def _on_close(self):
        if self._modified and self.batch_id:
            ans = messagebox.askyesnocancel(
                "تنبيه", "توجد تعديلات غير محفوظة. هل تريد الحفظ؟",
                parent=self)
            if ans is True:
                self._save(); return
            elif ans is None:
                return
        self.destroy()

    def _build_ui(self):
        hdr = UIFrame(self, bg=CLR["header"], pady=12)
        hdr.pack(fill="x")
        UILabel(hdr, text="ط§ظ„ظ…ظ„ظپ ط§ظ„ظ…ط§ظ„ظٹ ظ„ظ„ط¯ظپط¹ط©", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)

        btn_frm = UIFrame(self, bg=CLR["bg"], pady=10)
        btn_frm.pack(side="bottom", fill="x")
        UIButton(btn_frm, text="ًں’¾ ط­ظپط¸ ط§ظ„ط¯ظپط¹ط©", font=FT_HEADER, bg=CLR["nav"], fg="white", padx=30, pady=8, cursor="hand2", relief="flat", command=self._save).pack(side="right", padx=20)
        if self.batch_id:
            UIButton(btn_frm, text="ًں“… ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط©", font=FT_BODY, bg=CLR["daily_bg"], fg=CLR["accent"], padx=20, pady=8, cursor="hand2", relief="flat", bd=1, command=self._open_daily).pack(side="right", padx=4)
        UIButton(btn_frm, text="ط¥ظ„ط؛ط§ط، ظˆط¥ط؛ظ„ط§ظ‚", font=FT_BODY, bg="#e0e0e0", fg=CLR["text"], padx=20, pady=8, cursor="hand2", relief="solid", bd=1, command=self.destroy).pack(side="left", padx=20)

        style = ttk.Style()
        if not HAS_TTKB: style.theme_use('default')
        style.configure('TNotebook.Tab', font=FT_HEADER, padding=[15, 5])

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(side="top", fill="both", expand=True, padx=10, pady=10)

        self.tab_basic   = UIFrame(self.notebook, bg=CLR["bg"], padx=20, pady=20)
        self.tab_costs   = UIFrame(self.notebook, bg=CLR["bg"], padx=20, pady=10)
        self.tab_sales   = UIFrame(self.notebook, bg=CLR["bg"], padx=20, pady=10)
        self.tab_results = UIFrame(self.notebook, bg=CLR["bg"], padx=20, pady=20)

        self.notebook.add(self.tab_basic,   text="ًں“‹ ط§ظ„ط¨ظٹط§ظ†ط§طھ ط§ظ„ط£ط³ط§ط³ظٹط©")
        self.notebook.add(self.tab_costs,   text="ًں’° ط³ط¬ظ„ ط§ظ„طھظƒط§ظ„ظٹظپ")
        self.notebook.add(self.tab_sales,   text="ًں“ˆ ط³ط¬ظ„ ط§ظ„ظ…ط¨ظٹط¹ط§طھ")
        self.notebook.add(self.tab_results, text="ًں“ٹ ط§ظ„ط®ظ„ط§طµط© ظˆط§ظ„ظ†طھط§ط¦ط¬")

        self._build_basic_tab(self.tab_basic)
        self._build_costs_tab(self.tab_costs)
        self._build_sales_tab(self.tab_sales)
        self._build_results_tab(self.tab_results)

    def _suggest_batch_num(self):
        """ط§ظ‚طھط±ط§ط­ ط±ظ‚ظ… ط¯ظپط¹ط© طھظ„ظ‚ط§ط¦ظٹ ط¨طµظٹط؛ط©: 2026-001 ظ„ظƒظ„ ط¹ظ†ط¨ط± ط¹ظ„ظ‰ ط­ط¯ظ‡"""
        try:
            fy = int(self.v_fiscal_year.get())
        except:
            fy = date.today().year
        
        wh_name = self.wh_var.get().strip()
        if not wh_name:
            # ط¥ط°ط§ ظ„ظ… ظٹطھظ… ط§ط®طھظٹط§ط± ط¹ظ†ط¨ط±طŒ ظ†طھط±ظƒ ط§ظ„طھط±ظ‚ظٹظ… ظ…ظپطھظˆط­ط§ظ‹ ط£ظˆ ظ†ط³طھط®ط¯ظ… ط§ظ„طھظ†ط³ظٹظ‚ ط§ظ„ط£ط³ط§ط³ظٹ
            self._vars["batch_num"].set(f"{fy}-???")
            return

        # ط¬ظ„ط¨ ID ط§ظ„ط¹ظ†ط¨ط± ط§ظ„ظ…ط®طھط§ط±
        wh = db.fetch_one("SELECT id FROM warehouses WHERE name=?", (wh_name,))
        if not wh:
            # ط¥ط°ط§ ظƒط§ظ† ط¹ظ†ط¨ط±ط§ظ‹ ط¬ط¯ظٹط¯ط§ظ‹ ظ„ظ… ظٹظڈط­ظپط¸ ط¨ط¹ط¯ ظپظٹ ط§ظ„ط¯ظپط¹ط©
            self._vars["batch_num"].set(f"{fy}-001")
            return

        # ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ ظ„ظ‡ط°ط§ ط§ظ„ط¹ظ†ط¨ط± ظپظٹ ظ‡ط°ظ‡ ط§ظ„ط³ظ†ط© ط§ظ„ظ…ط§ظ„ظٹط© (ط¨ط§ط³طھط«ظ†ط§ط، ط§ظ„ط¯ظپط¹ط© ط§ظ„ط­ط§ظ„ظٹط© ط¹ظ†ط¯ ط§ظ„طھط¹ط¯ظٹظ„)
        row = db.fetch_one(
            "SELECT COUNT(*) AS c FROM batches WHERE fiscal_year=? AND warehouse_id=? AND id!=?",
            (fy, wh["id"], self.batch_id or 0))
        count = (row["c"] if row else 0) + 1
        suggested = f"{fy}-{count:03d}"
        self._vars["batch_num"].set(suggested)

    def _open_daily(self):
        if not self.batch_id: return
        batch = db.fetch_one("SELECT * FROM v_batches WHERE id=?", (self.batch_id,))
        if batch: DailyRecordsWindow(self, self.batch_id, dict(batch))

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
            if not ro: v.trace_add("write", lambda *a: self._auto_calc())

        UILabel(F, text="ط§ط³ظ… ط§ظ„ط¹ظ†ط¨ط± *", font=FT_SMALL, bg=CLR["bg"], fg=CLR["text2"]).grid(row=0, column=0, sticky="e", padx=(8,2), pady=10)
        
        wh_frm = UIFrame(F, bg=CLR["bg"])
        wh_frm.grid(row=0, column=1, sticky="ew", padx=(0,20), pady=10)
        self.wh_var = tk.StringVar()
        self.wh_combo = ttk.Combobox(wh_frm, textvariable=self.wh_var, width=18, font=FT_BODY)
        self.wh_combo["values"] = [r["name"] for r in db.fetch_all("SELECT name FROM warehouses ORDER BY name")]
        self.wh_combo.pack(side="right", fill="x", expand=True)
        self.wh_combo.bind("<<ComboboxSelected>>", lambda e: self._suggest_batch_num())
        UIButton(wh_frm, text="ًں—‘", font=FT_SMALL, cursor="hand2", command=self._delete_selected_wh).pack(side="left", padx=5)

        _l_e("ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©", "batch_num", 0, 2)

        # â”€â”€ ط§ظ„ط³ظ†ط© ط§ظ„ظ…ط§ظ„ظٹط© ط¨ط¬ط§ظ†ط¨ ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط© â”€â”€
        UILabel(F, text="ط§ظ„ط³ظ†ط© ط§ظ„ظ…ط§ظ„ظٹط©:", font=FT_SMALL, bg=CLR["bg"], fg=CLR["text2"]).grid(
            row=0, column=4, sticky="e", padx=(8,2), pady=10)
        self.v_fiscal_year = tk.StringVar(value=str(date.today().year))
        fy_vals = [str(y) for y in range(date.today().year + 2, date.today().year - 6, -1)]
        self.fy_combo = ttk.Combobox(F, textvariable=self.v_fiscal_year,
                                      values=fy_vals, width=7, font=FT_BODY)
        self.fy_combo.grid(row=0, column=5, sticky="w", padx=(2,4), pady=10)
        self.fy_combo.bind("<<ComboboxSelected>>", lambda e: self._suggest_batch_num())
        UIButton(F, text="â†؛ طھط±ظ‚ظٹظ… طھظ„ظ‚ط§ط¦ظٹ", font=FT_TINY, padx=6, cursor="hand2",
                 command=self._suggest_batch_num).grid(row=0, column=6, padx=(0,8), pady=10)

        _l_e("طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„ *", "date_in", 1, 0)
        _l_e("طھط§ط±ظٹط® ط§ظ„ط®ط±ظˆط¬ *", "date_out", 1, 2)
        _l_e("ط¹ط¯ط¯ ط§ظ„ط£ظٹط§ظ…", "days", 1, 4, 10, ro=True)
        _l_e("ط¹ط¯ط¯ ط§ظ„ظƒطھط§ظƒظٹطھ ط§ظ„ظ…ط³طھظ„ظ…ط© *", "chicks", 2, 0)
        _l_e("ط¥ط¬ظ…ط§ظ„ظٹ ظ‚ظٹظ…ط© ط§ظ„ظƒطھط§ظƒظٹطھ", "chick_val", 2, 2)
        _l_e("ظ…طھظˆط³ط· ظˆط²ظ† ط§ظ„ط·ط§ط¦ط± (ظƒط¬ظ…)", "avg_weight", 3, 0)
        _l_e("ظ…ط¹ط¯ظ„ ط§ظ„طھط­ظˆظٹظ„ (FCR)", "fcr", 3, 2, 16, ro=True)

    def _delete_selected_wh(self):
        wh_name = self.wh_var.get().strip()
        if not wh_name: return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ط§ط®طھط± ط¹ظ†ط¨ط±ط§ظ‹ ط£ظˆظ„ط§ظ‹ ظ„ط­ط°ظپظ‡", parent=self)
        wh = db.fetch_one("SELECT id FROM warehouses WHERE name=?", (wh_name,))
        if not wh: return
        cnt = db.fetch_one("SELECT COUNT(*) AS c FROM batches WHERE warehouse_id=?", (wh["id"],))["c"]
        if cnt > 0:
            return messagebox.showerror("ط®ط·ط£", f"ظ„ط§ ظٹظ…ظƒظ† ط­ط°ظپ ط§ظ„ط¹ظ†ط¨ط± ظ„ط£ظ†ظ‡ ظ…ط±طھط¨ط· ط¨ظ€ {cnt} ط¯ظپط¹ط©", parent=self)
        if messagebox.askyesno("طھط£ظƒظٹط¯", f"ط­ط°ظپ ط§ظ„ط¹ظ†ط¨ط± '{wh_name}' ظ†ظ‡ط§ط¦ظٹط§ظ‹طں", parent=self):
            db.execute("DELETE FROM warehouses WHERE id=?", (wh["id"],))
            self.wh_combo["values"] = [r["name"] for r in db.fetch_all("SELECT name FROM warehouses ORDER BY name")]
            self.wh_var.set("")
            if hasattr(self.master, '_load_batches'):
                self.master._load_batches()
            messagebox.showinfo("طھظ…", "طھظ… ط­ط°ظپ ط§ظ„ط¹ظ†ط¨ط± ط¨ظ†ط¬ط§ط­", parent=self)

    def _build_costs_tab(self, F):
        """
        ظٹط¨ظ†ظٹ طھط¨ظˆظٹط¨ ط§ظ„طھظƒط§ظ„ظٹظپ ط¯ظٹظ†ط§ظ…ظٹظƒظٹط§ظ‹ ظ…ظ† ط¬ط¯ظˆظ„ cost_types ظپظٹ ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ.
        ط£ظٹ طھط؛ظٹظٹط± ظپظٹ ط¥ط¯ط§ط±ط© ط§ظ„طھظƒط§ظ„ظٹظپ ظٹظ†ط¹ظƒط³ ظپظˆط±ط§ظ‹ ط¹ظ†ط¯ ظپطھط­ ظ†ط§ظپط°ط© ط¯ظپط¹ط© ط¬ط¯ظٹط¯ط©.
        """
        v = self._vars
        # طھظ†ط¸ظٹظپ ظ…ط­طھظˆظ‰ ط§ظ„طھط¨ظˆظٹط¨ (ظپظٹ ط­ط§ظ„ ط¥ط¹ط§ط¯ط© ط§ظ„ط¨ظ†ط§ط،)
        for widget in F.winfo_children():
            widget.destroy()

        # ط¬ظ„ط¨ ط£ظ†ظˆط§ط¹ ط§ظ„طھظƒط§ظ„ظٹظپ ط§ظ„ظ†ط´ط·ط© ظ…ظ† ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ
        active_costs = db.get_cost_types(active_only=True)

        # ط¨ظ†ط§ط، ظ‚ط§ط¦ظ…ط© ط§ظ„ط­ظ‚ظˆظ„: ط§ظ„ط«ط§ط¨طھط© (ظƒظ…ظٹط©+ظ‚ظٹظ…ط©) + ط§ظ„ط¯ظٹظ†ط§ظ…ظٹظƒظٹط©
        cost_fields = []
        STATIC_QTY = {
            "feed_val":    ("feed_qty",    "ط¹ظ„ظپâ€”ظƒظ…ظٹط©(ط·ظ†)"),
            "sawdust_val": ("sawdust_qty", "ظ†ط´ط§ط±ط©â€”ظƒظ…ظٹط©"),
            "gas_val":     ("gas_qty",     "ط؛ط§ط²â€”ظƒظ…ظٹط©"),
        }
        shown_qty_keys = set()

        for ct in active_costs:
            code = ct["code"]
            if code == "chick_val": continue  # ظ…ظˆط¬ظˆط¯ ظ…ط³ط¨ظ‚ط§ظ‹ ظپظٹ ط§ظ„ط¨ظٹط§ظ†ط§طھ ط§ظ„ط£ط³ط§ط³ظٹط©
            # ط¥ط°ط§ ظƒط§ظ† ظ„ظ‡ ظƒظ…ظٹط© ط«ط§ط¨طھط© ظ…ط±طھط¨ط·ط© ط£ط¶ظپظ‡ط§ ط£ظˆظ„ط§ظ‹
            if code in STATIC_QTY:
                qty_key, qty_lbl = STATIC_QTY[code]
                if qty_key not in shown_qty_keys:
                    cost_fields.append((qty_key, qty_lbl))
                    shown_qty_keys.add(qty_key)
            cost_fields.append((code, ct["name_ar"]))

        # ط¥ط¶ط§ظپط© ط£ط¹ظ…ط¯ط© ط§ظ„ظƒظ…ظٹط© ط§ظ„ط¨ط§ظ‚ظٹط© ط¥ط°ط§ ظ„ظ… طھظڈط¹ط±ط¶
        for qty_key, qty_lbl in [("feed_qty","ط¹ظ„ظپâ€”ظƒظ…ظٹط©(ط·ظ†)"),("sawdust_qty","ظ†ط´ط§ط±ط©â€”ظƒظ…ظٹط©"),("gas_qty","ط؛ط§ط²â€”ظƒظ…ظٹط©")]:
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
            v[key].trace_add("write", lambda *a: self._auto_calc())
            col += 2

        frm_tc = UIFrame(F, bg=CLR["loss_bg"], pady=8, padx=15, bd=1, relief="solid")
        frm_tc.grid(row=row+1, column=0, columnspan=6, sticky="ew", pady=(20,0))
        UILabel(frm_tc, text="ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ ظˆط§ظ„ظ…طµط±ظˆظپط§طھ:", font=FT_HEADER,
                bg=CLR["loss_bg"], fg=CLR["loss"]).pack(side="right")
        self.lbl_total_cost = UILabel(frm_tc, text="0", font=("Arial",16,"bold"),
                                       bg=CLR["loss_bg"], fg=CLR["loss"])
        self.lbl_total_cost.pack(side="right", padx=15)

    def _build_sales_tab(self, F):
        canvas = tk.Canvas(F, bg=CLR["bg"], highlightthickness=0)
        v_scroll = ttk.Scrollbar(F, orient="vertical", command=canvas.yview)
        scroll_frm = UIFrame(canvas, bg=CLR["bg"])
        canvas.configure(yscrollcommand=v_scroll.set)
        canvas.pack(side="right", fill="both", expand=True)
        v_scroll.pack(side="left", fill="y")
        
        # ط¥ظ†ط´ط§ط، ظ†ط§ظپط°ط© ط§ظ„ط¥ط·ط§ط± ط¯ط§ط®ظ„ ط§ظ„ظƒط§ظ†ظپط§ط³ ط¨ط¯ظˆظ† ط¹ط±ط¶ ط«ط§ط¨طھ
        inner_id = canvas.create_window((0,0), window=scroll_frm, anchor="nw")

        def _on_cfg(e):
            # طھط­ط¯ظٹط« ظ…ظ†ط·ظ‚ط© ط§ظ„طھظ…ط±ظٹط±
            canvas.configure(scrollregion=canvas.bbox("all"))
            # طھط­ط¯ظٹط« ط¹ط±ط¶ ط§ظ„ط¥ط·ط§ط± ط§ظ„ط¯ط§ط®ظ„ظٹ ظ„ظٹط·ط§ط¨ظ‚ ط¹ط±ط¶ ط§ظ„ظƒط§ظ†ظپط§ط³ (ظٹط³ط§ط¹ط¯ ظپظٹ ط§ظ„طھظˆط³ظٹط·)
            canvas.itemconfig(inner_id, width=e.width)
            
        canvas.bind("<Configure>", _on_cfg)

        f_frm = UILabelFrame(scroll_frm, text="ًںگ“ ط¨ظٹط§ظ† ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط±", font=FT_HEADER, bg=CLR["bg"], fg=CLR["nav"], padx=10, pady=10)
        f_frm.pack(fill="x", pady=(0,15), padx=20)

        inp_f = UIFrame(f_frm, bg=CLR["bg"])
        inp_f.pack(fill="x", pady=5)

        # ط§ظ„ط­ظ‚ظˆظ„ ط§ظ„ظ…ط´طھط±ظƒط©
        UILabel(inp_f, text="طھط§ط±ظٹط® ط§ظ„ط¨ظٹط¹:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=0, padx=2, pady=2)
        self.v_fs_date = tk.StringVar(value=date.today().isoformat())
        UIEntry(inp_f, textvariable=self.v_fs_date, width=12, font=FT_BODY, relief="solid").grid(row=0,column=1, padx=2, pady=2)

        UILabel(inp_f, text="ط§ظ„ظ†ظˆط¹:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=2, padx=2, pady=2)
        self.v_fs_type = tk.StringVar(value="ط¢ط¬ظ„")
        cbo_type = ttk.Combobox(inp_f, textvariable=self.v_fs_type, values=["ط¢ط¬ظ„", "ظ†ظ‚ط¯ط§ظ‹"], width=8, font=FT_BODY, state="readonly")
        cbo_type.grid(row=0,column=3, padx=2, pady=2)

        UILabel(inp_f, text="ط§ط³ظ… ط§ظ„ط¹ظ…ظٹظ„:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=4, padx=2, pady=2)
        self.v_fs_cust = tk.StringVar()
        UIEntry(inp_f, textvariable=self.v_fs_cust, width=18, font=FT_BODY, relief="solid").grid(row=0,column=5, padx=2, pady=2)

        UILabel(inp_f, text="ط±ظ‚ظ… ط§ظ„ظپط§طھظˆط±ط©:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1,column=0, padx=2, pady=2)
        self.v_fs_inv = tk.StringVar()
        UIEntry(inp_f, textvariable=self.v_fs_inv, width=12, font=FT_BODY, relief="solid").grid(row=1,column=1, padx=2, pady=2)

        UILabel(inp_f, text="ط³ظ†ط¯ ط¥ط®ط±ط§ط¬:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1,column=2, padx=2, pady=2)
        self.v_fs_deliv = tk.StringVar()
        UIEntry(inp_f, textvariable=self.v_fs_deliv, width=8, font=FT_BODY, relief="solid").grid(row=1,column=3, padx=2, pady=2)

        # طµظپظˆظپ ط§ظ„ط¥ط¯ط®ط§ظ„ ط§ظ„ط«ظ„ط§ط«ط©
        self.v_fs_qty1 = tk.StringVar(); self.v_fs_price1 = tk.StringVar()
        self.v_fs_qty2 = tk.StringVar(); self.v_fs_price2 = tk.StringVar()
        self.v_fs_qty3 = tk.StringVar(); self.v_fs_price3 = tk.StringVar()

        for r_idx, (q_var, p_var) in enumerate([(self.v_fs_qty1, self.v_fs_price1), (self.v_fs_qty2, self.v_fs_price2), (self.v_fs_qty3, self.v_fs_price3)], 2):
            UILabel(inp_f, text=f"ظƒظ…ظٹط© {r_idx-1}:", font=FT_SMALL, bg=CLR["bg"]).grid(row=r_idx,column=0, padx=2, pady=2)
            UIEntry(inp_f, textvariable=q_var, width=12, font=FT_BODY, justify="right", relief="solid").grid(row=r_idx,column=1, padx=2, pady=2)
            UILabel(inp_f, text=f"ط³ط¹ط± {r_idx-1}:", font=FT_SMALL, bg=CLR["bg"]).grid(row=r_idx,column=2, padx=2, pady=2)
            UIEntry(inp_f, textvariable=p_var, width=15, font=FT_BODY, justify="right", relief="solid").grid(row=r_idx,column=3, padx=2, pady=2)

        btn_f_frm = UIFrame(f_frm, bg=CLR["bg"])
        btn_f_frm.pack(fill="x", pady=(8,0))

        UIButton(btn_f_frm, text="â‍• ط¥ط¶ط§ظپط©", font=FT_BODY, bg=CLR["nav"], fg="white", relief="flat", cursor="hand2", command=self._add_farm_sale).pack(side="right", padx=4)
        UIButton(btn_f_frm, text="âœڈï¸ڈ طھط¹ط¯ظٹظ„", font=FT_BODY, relief="flat", cursor="hand2", command=self._edit_farm_sale).pack(side="right", padx=4)
        UIButton(btn_f_frm, text="ًں—‘ ط­ط°ظپ", font=FT_BODY, bg=CLR["loss_bg"], fg=CLR["loss"], relief="flat", cursor="hand2", command=self._del_farm_sale).pack(side="right", padx=4)

        f_cols = ("ظ…", "طھط§ط±ظٹط® ط§ظ„ط¨ظٹط¹", "ظ†ظˆط¹ ط§ظ„ط¨ظٹط¹", "ط§ط³ظ… ط§ظ„ط¹ظ…ظٹظ„", "ط±ظ‚ظ… ط§ظ„ظپط§طھظˆط±ط©", "ط³ظ†ط¯ ط§ظ„ط¥ط®ط±ط§ط¬", "ط§ظ„ظƒظ…ظٹط©", "ط§ظ„ط³ط¹ط±", "ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ")
        self.tv_farm = ttk.Treeview(f_frm, columns=f_cols, show="headings", selectmode="browse", height=8)
        widths_f = [35, 100, 70, 160, 90, 80, 70, 70, 90]
        for c, w in zip(f_cols, widths_f):
            self.tv_farm.heading(c, text=c, anchor="center")
            self.tv_farm.column(c, width=w, anchor="center")
        self.tv_farm.pack(fill="both", expand=True, pady=5)

        sum_f = UIFrame(f_frm, bg=CLR["profit_bg"], pady=5, padx=15)
        sum_f.pack(fill="x")
        self.lbl_cust_tot = UILabel(sum_f, text="ط¥ط¬ظ…ط§ظ„ظٹ ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط±: 0 ط·ط§ط¦ط± | 0", font=FT_BODY, bg=CLR["profit_bg"], fg=CLR["profit"])
        self.lbl_cust_tot.pack(side="right")

        m_frm = UILabelFrame(scroll_frm, text="ًںڈ¢ ط¨ظٹط§ظ† ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚ (ط§ظ„ظ…ظƒط§طھط¨)", font=FT_HEADER, bg=CLR["bg"], fg=CLR["accent"], padx=10, pady=10)
        m_frm.pack(fill="x", pady=15, padx=20)

        inp_m = UIFrame(m_frm, bg=CLR["bg"])
        inp_m.pack(fill="x", pady=5)
        
        UILabel(inp_m, text="طھط§ط±ظٹط® ط§ظ„ط¨ظٹط¹:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=0, padx=2, pady=2)
        self.v_ms_date = tk.StringVar(value=date.today().isoformat())
        UIEntry(inp_m, textvariable=self.v_ms_date, width=12, font=FT_BODY, relief="solid").grid(row=0,column=1, padx=2, pady=2)

        UILabel(inp_m, text="ط§ظ„ظ…ظƒطھط¨:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=2, padx=2, pady=2)
        self.v_ms_office = tk.StringVar()
        UIEntry(inp_m, textvariable=self.v_ms_office, width=15, font=FT_BODY, relief="solid").grid(row=0,column=3, padx=2, pady=2)

        UILabel(inp_m, text="ط±ظ‚ظ… ط§ظ„ظپط§طھظˆط±ط©:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=4, padx=2, pady=2)
        self.v_ms_inv = tk.StringVar()
        UIEntry(inp_m, textvariable=self.v_ms_inv, width=12, font=FT_BODY, relief="solid").grid(row=0,column=5, padx=2, pady=2)

        UILabel(inp_m, text="ط§ظ„ظƒظ…ظٹط©:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1,column=0, padx=2, pady=2)
        self.v_ms_qty = tk.StringVar()
        UIEntry(inp_m, textvariable=self.v_ms_qty, width=12, font=FT_BODY, justify="right", relief="solid").grid(row=1,column=1, padx=2, pady=2)

        UILabel(inp_m, text="ط§ظ„ظˆظپظٹط§طھ:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1,column=2, padx=2, pady=2)
        self.v_ms_dead = tk.StringVar(value="0")
        UIEntry(inp_m, textvariable=self.v_ms_dead, width=15, font=FT_BODY, justify="right", relief="solid").grid(row=1,column=3, padx=2, pady=2)

        UILabel(inp_m, text="طµط§ظپظٹ ط§ظ„ظپط§طھظˆط±ط©:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1,column=4, padx=2, pady=2)
        self.v_ms_net = tk.StringVar()
        UIEntry(inp_m, textvariable=self.v_ms_net, width=12, font=FT_BODY, justify="right", relief="solid").grid(row=1,column=5, padx=2, pady=2)

        btn_m_frm = UIFrame(inp_m, bg=CLR["bg"])
        btn_m_frm.grid(row=2, column=0, columnspan=6, sticky="w", pady=(8,0))
        UIButton(btn_m_frm, text="â‍• ط¥ط¶ط§ظپط©", font=FT_BODY, bg=CLR["nav"], fg="white", relief="flat", cursor="hand2", command=self._add_market_sale).pack(side="right", padx=4)
        UIButton(btn_m_frm, text="âœڈï¸ڈ طھط¹ط¯ظٹظ„", font=FT_BODY, relief="flat", cursor="hand2", command=self._edit_market_sale).pack(side="right", padx=4)
        UIButton(btn_m_frm, text="ًں—‘ ط­ط°ظپ", font=FT_BODY, bg=CLR["loss_bg"], fg=CLR["loss"], relief="flat", cursor="hand2", command=self._del_market_sale).pack(side="right", padx=4)

        m_cols = ("ظ…", "طھط§ط±ظٹط® ط§ظ„ط¨ظٹط¹", "ظ…ظƒطھط¨ ط§ظ„طھط³ظˆظٹظ‚", "ط§ظ„ظƒظ…ظٹط©", "ط§ظ„ظˆظپظٹط§طھ", "ط§ظ„ظ…ط¨ط§ط¹", "طµط§ظپظٹ ط§ظ„ظپط§طھظˆط±ط©", "ط±ظ‚ظ… ط§ظ„ظپط§طھظˆط±ط©")
        self.tv_mkt = ttk.Treeview(m_frm, columns=m_cols, show="headings", selectmode="browse", height=6)
        widths_m = [35, 100, 170, 70, 70, 70, 100, 100]
        for c, w in zip(m_cols, widths_m):
            self.tv_mkt.heading(c, text=c, anchor="center")
            self.tv_mkt.column(c, width=w, anchor="center")
        self.tv_mkt.pack(fill="both", expand=True, pady=5)

        sum_m = UIFrame(m_frm, bg=CLR["profit_bg"], pady=5, padx=15)
        sum_m.pack(fill="x")
        self.lbl_mkt_tot = UILabel(sum_m, text="ط¥ط¬ظ…ط§ظ„ظٹ ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚: 0 ط·ط§ط¦ط± | 0", font=FT_BODY, bg=CLR["profit_bg"], fg=CLR["profit"])
        self.lbl_mkt_tot.pack(side="right")

        o_frm = UILabelFrame(scroll_frm, text="ًں’° ط¥ظٹط±ط§ط¯ط§طھ ظˆط¶ط¨ط· ظ…ط§ظ„ظٹ ط¥ط¶ط§ظپظٹ", font=FT_HEADER, bg=CLR["bg"], fg="#607d8b", padx=10, pady=10)
        o_frm.pack(fill="x", pady=(15,0))

        v = self._vars
        def _l_e_o(txt, key, r, c):
            UILabel(o_frm, text=txt, font=FT_SMALL, bg=CLR["bg"]).grid(row=r, column=c, sticky="e", padx=(8,2), pady=8)
            v[key] = tk.StringVar()
            e = UIEntry(o_frm, textvariable=v[key], width=14, font=FT_BODY, relief="solid")
            e.grid(row=r, column=c+1, sticky="w", padx=(0,15), pady=8); e.configure(justify="right")
            v[key].trace_add("write", lambda *a: self._auto_calc())

        _l_e_o("ظ…ط¨ظٹط¹ط§طھ ط°ط¨ظٹظ„ (ظ‚ظٹظ…ط©):", "offal_val", 0, 0)
        _l_e_o("ظ…ط±طھط¬ط¹ ط¹ظ„ط§ط¬ط§طھ (ظ‚ظٹظ…ط©):", "drug_return", 0, 2)
        _l_e_o("ظ†ظ‚ظ„ ط؛ط§ط²/ظ†ط´ط§ط±ط© (ظ‚ظٹظ…ط©):", "gas_return", 0, 4)
        _l_e_o("ظ…ط¨ظٹط¹ط§طھ ط¹ظ„ظپ (ظƒظ…ظٹط©/ظƒظٹط³):", "feed_sale_qty", 1, 0)
        _l_e_o("ظ…ط¨ظٹط¹ط§طھ ط¹ظ„ظپ (ظ‚ظٹظ…ط©):", "feed_sale", 1, 2)
        _l_e_o("ط¹ظ„ظپ ظ…ظ†ظ‚ظˆظ„ ظ„ط¹ظ†ط§ط¨ط± (ظƒظ…ظٹط©/ظƒظٹط³):", "feed_trans_r_qty", 2, 0)
        _l_e_o("ط¹ظ„ظپ ظ…ظ†ظ‚ظˆظ„ ظ„ط¹ظ†ط§ط¨ط± (ظ‚ظٹظ…ط©):", "feed_trans_r", 2, 2)
        _l_e_o("ط¹ظ„ظپ ظ…طھط¨ظ‚ظٹ (ظƒظ…ظٹط©/ظƒظٹط³):", "feed_rem_qty", 3, 0)
        _l_e_o("ط¹ظ„ظپ ظ…طھط¨ظ‚ظٹ (ظ‚ظٹظ…ط©):", "feed_rem_val", 3, 2)

        sum_total = UIFrame(F, bg=CLR["profit_bg"], pady=10, padx=20, bd=1, relief="ridge")
        sum_total.pack(fill="x", side="bottom")
        UILabel(sum_total, text="ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ظˆط§ظ„ظ…ط¨ظٹط¹ط§طھ (ط¨ظٹط§ظ† ظ…ظˆط­ط¯):", font=FT_HEADER, bg=CLR["profit_bg"], fg=CLR["profit"]).pack(side="right")
        self.lbl_total_rev = UILabel(sum_total, text="0", font=("Arial",18,"bold"), bg=CLR["profit_bg"], fg=CLR["profit"])
        self.lbl_total_rev.pack(side="right", padx=20)

    def _add_farm_sale(self):
        t  = self.v_fs_type.get().strip()
        c  = self.v_fs_cust.get().strip()
        sd = self.v_fs_date.get().strip()
        inv= self.v_fs_inv.get().strip()
        dlv= self.v_fs_deliv.get().strip()

        if not c or not sd:
            return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ظٹط±ط¬ظ‰ ط¥ط¯ط®ط§ظ„ ط§ط³ظ… ط§ظ„ط¹ظ…ظٹظ„ ظˆط§ظ„طھط§ط±ظٹط®", parent=self)

        added_any = False
        rows_to_check = [
            (self.v_fs_qty1.get(), self.v_fs_price1.get()),
            (self.v_fs_qty2.get(), self.v_fs_price2.get()),
            (self.v_fs_qty3.get(), self.v_fs_price3.get())
        ]

        # ط­ط³ط§ط¨ ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظ…طھط§ط­ ظ‚ط¨ظ„ ط§ظ„ط¨ط¯ط،
        active = 999999
        if self.batch_id:
            try:
                chicks = int(self._n("chicks") or 0)
                already_sold_farm = sum(s.get("qty",0) for s in self._farm_sales)
                already_sold_mkt  = sum(s.get("qty_sold",0) for s in self._market_sales)
                total_dead = int(self._n("total_dead") or 0)
                consumed   = int(self._n("consumed_birds") or 0)
                active = max(0, chicks - total_dead - already_sold_farm - already_sold_mkt - consumed)
            except: pass

        for q_str, p_str in rows_to_check:
            q_str = q_str.strip() if q_str else ""
            p_str = p_str.strip() if p_str else ""
            if not q_str: continue

            try:
                q = int(q_str)
                p = float(p_str or 0)
            except ValueError:
                continue

            if q > active:
                messagebox.showerror("طھط¬ط§ظˆط² ط§ظ„ظ…طھط§ط­", f"ط§ظ„ظƒظ…ظٹط© {q} طھطھط¬ط§ظˆط² ط§ظ„ظ…طھط§ط­ {active}")
                break

            self._farm_sales.append({
                "sale_date": sd, "sale_type": t, "customer": c, 
                "qty": q, "price": p, "total_val": q * p,
                "inv_num": inv, "deliv_num": dlv
            })
            active -= q
            added_any = True

        if added_any:
            # طھظپط±ظٹط؛ ط§ظ„ط­ظ‚ظˆظ„ ط¨ط¹ط¯ ط§ظ„ط¥ط¶ط§ظپط©
            self.v_fs_cust.set(""); self.v_fs_inv.set(""); self.v_fs_deliv.set("")
            self.v_fs_qty1.set(""); self.v_fs_price1.set("")
            self.v_fs_qty2.set(""); self.v_fs_price2.set("")
            self.v_fs_qty3.set(""); self.v_fs_price3.set("")
            self._refresh_sales_views(); self._auto_calc()
        else:
            messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ظٹط±ط¬ظ‰ ط¥ط¯ط®ط§ظ„ ظƒظ…ظٹط© ظˆط§ط­ط¯ط© ط¹ظ„ظ‰ ط§ظ„ط£ظ‚ظ„", parent=self)

    def _del_farm_sale(self):
        sel = self.tv_farm.selection()
        if not sel: return
        idx = self.tv_farm.index(sel[0])
        del self._farm_sales[idx]
        self._refresh_sales_views(); self._auto_calc()

    def _edit_farm_sale(self):
        sel = self.tv_farm.selection()
        if not sel: return
        idx = self.tv_farm.index(sel[0])
        item = self._farm_sales[idx]
        
        # طھط­ظ…ظٹظ„ ط§ظ„ط¨ظٹط§ظ†ط§طھ ط§ظ„ظ…ط´طھط±ظƒط©
        self.v_fs_date.set(item.get("sale_date", ""))
        self.v_fs_type.set(item.get("sale_type", "ط¢ط¬ظ„"))
        self.v_fs_cust.set(item["customer"])
        self.v_fs_inv.set(item.get("inv_num", ""))
        self.v_fs_deliv.set(item.get("deliv_num", ""))
        
        # طھط­ظ…ظٹظ„ ط§ظ„ط¨ظٹط§ظ†ط§طھ ط§ظ„ظ…ط­ط¯ط¯ط© ظپظٹ ط§ظ„طµظپ ط§ظ„ط£ظˆظ„
        self.v_fs_qty1.set(str(item["qty"]))
        self.v_fs_price1.set(str(item["price"]))
        
        del self._farm_sales[idx]
        self._refresh_sales_views(); self._auto_calc()

    def _add_market_sale(self):
        off = self.v_ms_office.get().strip()
        sd  = self.v_ms_date.get().strip()
        try:
            q = int(self.v_ms_qty.get() or 0)
            d = int(self.v_ms_dead.get() or 0)
            n_val = float(self.v_ms_net.get() or 0)
        except ValueError:
            return messagebox.showerror("ط®ط·ط£", "ط§ظ„ظƒظ…ظٹط©طŒ ط§ظ„ظˆظپظٹط§طھطŒ ظˆطµط§ظپظٹ ط§ظ„ظپط§طھظˆط±ط© ظٹط¬ط¨ ط£ظ† طھظƒظˆظ† ط£ط±ظ‚ط§ظ…ط§ظ‹", parent=self)
        if not off or q <= 0:
            return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ظٹط±ط¬ظ‰ ط¥ط¯ط®ط§ظ„ ظ…ظƒطھط¨ ط§ظ„طھط³ظˆظٹظ‚ ظˆط§ظ„ظƒظ…ظٹط©", parent=self)
        if d > q:
            return messagebox.showerror("ط®ط·ط£", "ط§ظ„ظˆظپظٹط§طھ ظ„ط§ ظٹظ…ظƒظ† ط£ظ† طھطھط¬ط§ظˆط² ط§ظ„ظƒظ…ظٹط© ط§ظ„ظ…ط±ط³ظ„ط©", parent=self)

        # â”€â”€ طھط­ظ‚ظ‚ ظ…ظ† ط§ظ„ظƒطھظ„ ط§ظ„ظ†ط´ط·ط© â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        if self.batch_id:
            chicks = int(self._n("chicks"))
            already_sold_farm = sum(s.get("qty",0) for s in self._farm_sales)
            already_sold_mkt  = sum(s.get("qty_sold",0) for s in self._market_sales)
            total_dead = int(self._n("total_dead") or 0)
            consumed   = int(self._n("consumed_birds") or 0)
            active = max(0, chicks - total_dead - already_sold_farm - already_sold_mkt - consumed)
            sold_new = q - d
            if q > active:
                return messagebox.showerror(
                    "âڑ ï¸ڈ طھط¬ط§ظˆط² ط§ظ„ظƒطھظ„ ط§ظ„ظ†ط´ط·ط©",
                    f"ط§ظ„ظƒظ…ظٹط© ط§ظ„ظ…ط±ط³ظ„ط© ({q:,}) ط£ظƒط¨ط± ظ…ظ† ط§ظ„ظƒطھظ„ ط§ظ„ظ†ط´ط·ط© ط§ظ„ظ…طھط§ط­ط© ({active:,})\n\n"
                    f"ط§ظ„ظƒطھط§ظƒظٹطھ: {chicks:,}  |  ط§ظ„ظ†ط§ظپظ‚: {total_dead:,}\n"
                    f"ظ…ط¨ط§ط¹ ط¹ظ†ط¨ط±: {already_sold_farm:,}  |  ظ…ط¨ط§ط¹ ط³ظˆظ‚: {already_sold_mkt:,}\n"
                    f"ط§ظ„ظ…طھط§ط­ ط§ظ„ط¢ظ†: {active:,}",
                    parent=self)

        sold = q - d
        self._market_sales.append({"sale_date": sd, "office": off, "qty_sent": q, "deaths": d, "qty_sold": sold, "net_val": n_val, "inv_num": self.v_ms_inv.get().strip()})
        self.v_ms_office.set(""); self.v_ms_qty.set(""); self.v_ms_dead.set("0"); self.v_ms_net.set(""); self.v_ms_inv.set("")
        self._refresh_sales_views(); self._auto_calc()

    def _del_market_sale(self):
        sel = self.tv_mkt.selection()
        if not sel: return
        idx = self.tv_mkt.index(sel[0])
        del self._market_sales[idx]
        self._refresh_sales_views(); self._auto_calc()

    def _edit_market_sale(self):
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
                i, s.get("sale_date",""), s.get("sale_type", "ط¢ط¬ظ„"), s["customer"],
                s.get("inv_num",""), s.get("deliv_num",""),
                fmt_num(s["qty"]), fmt_num(s["price"],2), fmt_num(s["total_val"])
            ))
        self.tv_mkt.delete(*self.tv_mkt.get_children())
        for i, s in enumerate(self._market_sales, 1):
            self.tv_mkt.insert("", "end", values=(i, s.get("sale_date",""), s["office"], fmt_num(s["qty_sent"]), fmt_num(s["deaths"]), fmt_num(s["qty_sold"]), fmt_num(s["net_val"]), s.get("inv_num","")))

    def _build_results_tab(self, F):
        def _l_e(txt, key, r, c, w=16, ro=False, cs=1):
            UILabel(F, text=txt, font=FT_SMALL, bg=CLR["bg"]).grid(row=r, column=c, sticky="e", padx=(8,2), pady=8)
            v = tk.StringVar(); self._vars[key] = v
            e = UIEntry(F, textvariable=v, width=w, font=FT_BODY, state="readonly" if ro else "normal", relief="solid")
            e.grid(row=r, column=c+1, sticky="ew", padx=(2,15), pady=8, columnspan=cs); e.configure(justify="right")
            if not ro: v.trace_add("write", lambda *a: self._auto_calc())

        _l_e("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط·ظٹظˆط± ط§ظ„ظ…ط¨ط§ط¹ط© (ط­ط¨ط©)", "total_sold", 0, 0, ro=True)
        _l_e("ط§ظ„ظ†ط§ظپظ‚ ط§ظ„ظƒظ„ظٹ (ط­ط¨ط©)", "total_dead", 0, 2)
        _l_e("ظ†ط³ط¨ط© ط§ظ„ظ†ط§ظپظ‚ ط§ظ„ظƒظ„ظٹط© %", "mort_rate", 0, 4, ro=True)
        _l_e("ط·ظٹظˆط± ط¶ظٹط§ظپط© / ظ…ط³طھظ‡ظ„ظƒط© (ط­ط¨ط©)", "consumed_birds", 1, 0)
        _l_e("ظ…طھظˆط³ط· ط³ط¹ط± ط§ظ„ط¨ظٹط¹ ظ„ظ„ط·ط§ط¦ط±", "avg_price", 1, 2, ro=True)
        _l_e("ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط© ظ…ظ† ط§ظ„ط£ط±ط¨ط§ط­ %", "share_pct", 2, 0); self._vars["share_pct"].set("65")
        _l_e("ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط© (ط±ظٹط§ظ„)", "share_val", 2, 2, ro=True)
        _l_e("ط§ط³ظ… ط§ظ„ط´ط±ظٹظƒ", "partner_name", 3, 0)
        _l_e("ظ…ظ„ط§ط­ط¸ط§طھ ط¥ط¶ط§ظپظٹط© ط¹ظ„ظ‰ ط§ظ„ط¯ظپط¹ط©", "notes", 4, 0, w=40, cs=5)

        frm_epef = UIFrame(F, pady=5, padx=20, bg=CLR["info_bg"])
        frm_epef.grid(row=5, column=0, columnspan=6, sticky="ew", pady=(10,0))
        UILabel(frm_epef, text="ظ…ط¤ط´ط± ط§ظ„ظƒظپط§ط،ط© ط§ظ„ط£ظˆط±ظˆط¨ظٹ (EPEF):", font=("Arial",12,"bold"), bg=CLR["info_bg"]).pack(side="right")
        self.lbl_epef = UILabel(frm_epef, text="0", font=("Arial",14,"bold"), bg=CLR["info_bg"], fg=CLR["accent"])
        self.lbl_epef.pack(side="right", padx=20)

        frm_net = UIFrame(F, pady=15, padx=20, bd=2, relief="groove")
        frm_net.grid(row=6, column=0, columnspan=6, sticky="ew", pady=(20,0))
        UILabel(frm_net, text="طµط§ظپظٹ ط§ظ„ظ†طھظٹط¬ط© ظ„ظ„ط¯ظپط¹ط©:", font=("Arial",18,"bold")).pack(side="right")
        self.lbl_net = UILabel(frm_net, text="0", font=("Arial",24,"bold"))
        self.lbl_net.pack(side="right", padx=20)
        self._net_frame = frm_net

    def _n(self, key):
        try: return float(self._vars[key].get()) if self._vars.get(key) and self._vars[key].get() else 0.0
        except: return 0.0

    def _auto_calc(self):
        v = self._vars
        curr = db.get_setting("currency", "ط±ظٹط§ظ„")
        
        d_in, d_out = None, None
        for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%d/%m/%Y"):
            if not d_in:
                try: d_in = datetime.strptime(v.get("date_in", tk.StringVar()).get().strip(), fmt)
                except: pass
            if not d_out:
                try: d_out = datetime.strptime(v.get("date_out", tk.StringVar()).get().strip(), fmt)
                except: pass
        if d_in and d_out:
            days = (d_out - d_in).days
            v["days"].set(days if days > 0 else "")
        else: v["days"].set("")

        chick_val = self._n("chick_val")
        # ظ‚ط±ط§ط،ط© ط§ظ„طھظƒط§ظ„ظٹظپ ط¯ظٹظ†ط§ظ…ظٹظƒظٹط§ظ‹ ظ…ظ† ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ (طھط¹ظƒط³ ط§ظ„طھط؛ظٹظٹط±ط§طھ ظپظˆط±ط§ظ‹)
        active_cost_codes = [ct["code"] for ct in db.get_cost_types(active_only=True) if ct["code"] != "chick_val"]
        static_extra = ["feed_trans"]  # ط£ط¬ظˆط± ظ†ظ‚ظ„ ط¹ظ„ظپ â€” ظ‚ط¯ ظ„ط§ طھظƒظˆظ† ظپظٹ cost_types
        all_cost_keys = list(set(active_cost_codes + static_extra))
        total_cost = chick_val + sum(self._n(k) for k in all_cost_keys)
        if hasattr(self, 'lbl_total_cost'): self.lbl_total_cost.config(text=f"{fmt_num(total_cost)} {curr}")

        total_cust_qty = sum(float(x.get('qty', 0)) for x in self._farm_sales)
        total_cust_val = sum(float(x.get('total_val', 0)) for x in self._farm_sales)
        total_mkt_qty  = sum(float(x.get('qty_sold', 0)) for x in self._market_sales)
        total_mkt_val  = sum(float(x.get('net_val', 0)) for x in self._market_sales)

        if hasattr(self, 'lbl_cust_tot'): self.lbl_cust_tot.config(text=f"ط¥ط¬ظ…ط§ظ„ظٹ ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط±: {fmt_num(total_cust_qty)} ط·ط§ط¦ط± | {fmt_num(total_cust_val)} {curr}")
        if hasattr(self, 'lbl_mkt_tot'): self.lbl_mkt_tot.config(text=f"ط¥ط¬ظ…ط§ظ„ظٹ ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚: {fmt_num(total_mkt_qty)} ط·ط§ط¦ط± | {fmt_num(total_mkt_val)} {curr}")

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
            try: self._net_frame.config(bg=CLR["profit_bg"] if net >= 0 else CLR["loss_bg"])
            except: pass
        try: v["share_val"].set(fmt_num(net * float(v["share_pct"].get()) / 100))
        except: pass

    def _load_batch(self):
        row = db.fetch_one("SELECT * FROM v_batches WHERE id=?", (self.batch_id,))
        if not row: return
        self.wh_var.set(row["warehouse_name"])
        # ط§ط³طھط±ط¯ط§ط¯ ط§ظ„ط³ظ†ط© ط§ظ„ظ…ط§ظ„ظٹط©
        fy = row["fiscal_year"] if "fiscal_year" in row.keys() and row["fiscal_year"] else 0
        if not fy:
            try: fy = int(str(row["date_in"])[:4])
            except: fy = date.today().year
        if hasattr(self, 'v_fiscal_year'): self.v_fiscal_year.set(str(fy))
        for k in [x for x in row.keys() if x in self._vars]:
            val = row[k]
            if val is not None:
                # طھط­ظˆظٹظ„ ط§ظ„ط·ظ† ط¥ظ„ظ‰ ط£ظƒظٹط§ط³ ط¹ظ†ط¯ ط§ظ„ط¹ط±ط¶ ظپظٹ ط§ظ„ظˆط§ط¬ظ‡ط© (ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط¹ظ„ظپ ظپظ‚ط·)
                if k in ["feed_sale_qty", "feed_trans_r_qty", "feed_rem_qty"]:
                    try: val = float(val) * 20
                    except: pass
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
            self._farm_sales.append({"sale_date":"", "sale_type":"ط¢ط¬ظ„", "customer": "ظ…ط¨ظٹط¹ط§طھ ط³ط§ط¨ظ‚ط© (ظ…ط±ط­ظ„ط©)", "qty": old_qty, "price": (row["cust_val"]/old_qty) if old_qty else 0, "total_val": row["cust_val"] or 0})

        m_sales = db.fetch_all("SELECT * FROM market_sales WHERE batch_id=?", (self.batch_id,))
        if m_sales:
            self._market_sales = [dict(r) for r in m_sales]
            for s in self._market_sales:
                if "sale_date" not in s: s["sale_date"] = ""
        elif row["mkt_qty"] or row["mkt_val"]:
            old_m_qty = row["mkt_qty"] or 0
            self._market_sales.append({"sale_date":"", "office": "ظ…ط¨ظٹط¹ط§طھ ط³ط§ط¨ظ‚ط© (ظ…ط±ط­ظ„ط©)", "qty_sent": old_m_qty, "deaths": 0, "qty_sold": old_m_qty, "net_val": row["mkt_val"] or 0, "inv_num": ""})

        self._refresh_sales_views(); self._auto_calc()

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
            # طھط­ظˆظٹظ„ ط§ظ„ط£ظƒظٹط§ط³ ط¥ظ„ظ‰ ط£ط·ظ†ط§ظ† ظ‚ط¨ظ„ ط§ظ„ط­ظپط¸ ظپظٹ ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ
            "feed_sale_qty": n("feed_sale_qty") / 20, 
            "feed_trans_r_qty": n("feed_trans_r_qty") / 20, 
            "feed_rem_qty": n("feed_rem_qty") / 20, 
            "feed_rem_val": n("feed_rem_val"),
            "fiscal_year": int(self.v_fiscal_year.get()) if hasattr(self, 'v_fiscal_year') else date.today().year,
        }

    def _save(self):
        wh_name = self.wh_var.get().strip()
        if not wh_name: return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ظٹط±ط¬ظ‰ طھط­ط¯ظٹط¯ ط§ط³ظ… ط§ظ„ط¹ظ†ط¨ط±", parent=self)
        try:
            d = self._collect()
            date_in = parse_iso_date(d["date_in"], "طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„")
            date_out = parse_iso_date(d["date_out"], "طھط§ط±ظٹط® ط§ظ„ط®ط±ظˆط¬")
        except ValueError as e:
            msg = str(e)
            if msg.startswith("invalid_numeric:"):
                msg = "ظٹظˆط¬ط¯ ط­ظ‚ظ„ ط±ظ‚ظ…ظٹ ظٹط­طھظˆظٹ ظ‚ظٹظ…ط© ط؛ظٹط± طµط­ظٹط­ط©. ظٹط±ط¬ظ‰ ظ…ط±ط§ط¬ط¹ط© ط§ظ„ط£ط±ظ‚ط§ظ… ط«ظ… ط¥ط¹ط§ط¯ط© ط§ظ„ط­ظپط¸."
            return messagebox.showerror("ط®ط·ط£", msg, parent=self)
        if not d["date_in"] or not d["date_out"] or not d["chicks"]: return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ظٹط±ط¬ظ‰ ظ…ظ„ط،: طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„ ظˆط§ظ„ط®ط±ظˆط¬ ظˆط¹ط¯ط¯ ط§ظ„ظƒطھط§ظƒظٹطھ", parent=self)
        if date_out < date_in:
            return messagebox.showerror("ط®ط·ط£", "طھط§ط±ظٹط® ط§ظ„ط®ط±ظˆط¬ ظٹط¬ط¨ ط£ظ† ظٹظƒظˆظ† ط¨ط¹ط¯ طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„ ط£ظˆ ظ…ط³ط§ظˆظٹظ‹ط§ ظ„ظ‡", parent=self)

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
                    parse_iso_date(sale_date, "طھط§ط±ظٹط® ط¨ظٹط¹ ط§ظ„ط¹ظ†ط¨ط±")
                conn.execute("INSERT INTO farm_sales (batch_id, sale_date, sale_type, customer, qty, price, total_val, inv_num, deliv_num) VALUES (?,?,?,?,?,?,?,?,?)",
                             (b_id, sale_date, fs.get("sale_type", "ط¢ط¬ظ„"), fs["customer"], fs["qty"], fs["price"], fs["total_val"], fs.get("inv_num",""), fs.get("deliv_num","")))

            conn.execute("DELETE FROM market_sales WHERE batch_id=?", (b_id,))
            for ms in self._market_sales:
                sale_date = ms.get("sale_date", "")
                if sale_date:
                    parse_iso_date(sale_date, "طھط§ط±ظٹط® ط¨ظٹط¹ ط§ظ„ط³ظˆظ‚")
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

        messagebox.showinfo("طھظ…", "طھظ… ط­ظپط¸ ط§ظ„ط¯ظپط¹ط© ط¨ظ†ط¬ط§ط­", parent=self)
        if self.on_save: self.on_save()
        self.destroy()



# ════════════════════════════════════════════════════════════════
# نافذة الإدخال اليومي الجماعي — كل العنابر النشطة في تاريخ واحد
# ════════════════════════════════════════════════════════════════
class BulkDailyEntryWindow(ToplevelBase):
    """
    نافذة واحدة لإدخال السجل اليومي لكل العنابر النشطة في تاريخ محدد.
    صف لكل عنبر: نافق + علف + ماء + ملاحظة، مع عرض المعدل الطبيعي والكتل النشطة.
    """
    def __init__(self, master):
        super().__init__(master)
        self.title("📋 إدخال السجل اليومي الجماعي — كل العنابر النشطة")
        self.geometry("1250x700")
        center_window(self)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.grab_set()
        self._rows = {}   # batch_id -> {"dead":Var, "feed":Var, "water":Var, "notes":Var}
        self._build()
        self._load()

    def _build(self):
        hdr = UIFrame(self, bg=CLR["header"], pady=10); hdr.pack(fill="x")
        UILabel(hdr, text="📋 إدخال السجل اليومي الجماعي",
                font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)
        UILabel(hdr, text="صف واحد لكل عنبر نشط — أدخل النافق والعلف ثم اضغط حفظ الكل",
                font=FT_SMALL, bg=CLR["header"], fg="#cfe2f3").pack(side="right", padx=8)

        # ── شريط التاريخ والإجراءات ──
        bar = UIFrame(self, bg=CLR["info_bg"], pady=8, padx=12); bar.pack(fill="x")
        UILabel(bar, text="تاريخ السجل:", font=FT_BODY, bg=CLR["info_bg"]).pack(side="right", padx=4)
        self.v_date = tk.StringVar(value=date.today().isoformat())
        ent_date = UIEntry(bar, textvariable=self.v_date, width=14, font=FT_BODY,
                           justify="center", relief="solid")
        ent_date.pack(side="right", padx=4)
        bind_date_entry(ent_date)

        UIButton(bar, text="🔄 تحميل العنابر النشطة لهذا اليوم",
                 font=FT_BODY, cursor="hand2", relief="flat",
                 command=self._load).pack(side="right", padx=10)

        UIButton(bar, text="💾 حفظ الكل", font=FT_HEADER, cursor="hand2",
                 relief="flat", padx=18, pady=4, bg="#28a745", fg="white",
                 command=self._save_all).pack(side="left", padx=8)
        UIButton(bar, text="❌ إغلاق", font=FT_BODY, cursor="hand2",
                 relief="flat", padx=12, command=self.destroy).pack(side="left", padx=4)

        # ── شريط المجاميع ──
        self.lbl_summary = UILabel(self, text="", font=FT_BODY,
                                    bg="#fff8e1", fg="#5d4037", pady=6)
        self.lbl_summary.pack(fill="x")

        # ── جدول الإدخال ──
        outer = UIFrame(self, bg=CLR["bg"]); outer.pack(fill="both", expand=True, padx=8, pady=6)
        canvas = tk.Canvas(outer, bg=CLR["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="left", fill="y"); canvas.pack(side="right", fill="both", expand=True)

        self.inner = tk.Frame(canvas, bg=CLR["bg"])
        canvas.create_window((0,0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind_all("<MouseWheel>",
            lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        self._canvas = canvas

    def _load(self):
        # تحقق من التاريخ
        try: parse_iso_date(self.v_date.get(), "تاريخ السجل")
        except ValueError as e:
            return messagebox.showerror("خطأ", str(e), parent=self)

        rec_date = self.v_date.get().strip()
        for w in self.inner.winfo_children(): w.destroy()
        self._rows = {}

        active = db.fetch_all("""
            SELECT b.id, b.batch_num, b.date_in, b.date_out, b.chicks,
                   w.name AS warehouse_name
            FROM batches b JOIN warehouses w ON b.warehouse_id=w.id
            WHERE b.date_in <= ?
              AND (b.date_out='' OR b.date_out IS NULL OR b.date_out >= ?)
              AND COALESCE(b.is_closed, 0) = 0
            ORDER BY w.name
        """, (rec_date, rec_date))

        if not active:
            tk.Label(self.inner, text="⚠ لا توجد عنابر نشطة في هذا التاريخ",
                     font=FT_HEADER, bg=CLR["bg"], fg="#c0392b",
                     pady=40).pack()
            self.lbl_summary.config(text="")
            return

        # ── رؤوس الجدول ──
        hdrs = ["#", "العنبر", "رقم الدفعة", "اليوم",
                "الكتل النشطة", "نافق طبيعي", "النافق",
                "علف مطلوب", "العلف (كجم)",
                "الحرارة", "الماء (لتر)", "ملاحظة"]
        widths = [3, 16, 12, 6, 11, 10, 8, 10, 9, 8, 8, 16]
        hdr_row = tk.Frame(self.inner, bg="#1F4E79")
        hdr_row.pack(fill="x", padx=2, pady=(0,1))
        for col, (h, w) in enumerate(zip(hdrs, widths)):
            tk.Label(hdr_row, text=h, font=("Arial", 9, "bold"),
                     bg="#1F4E79", fg="white", width=w, padx=4, pady=6,
                     borderwidth=1, relief="solid").pack(side="right")

        # ── صف لكل عنبر ──
        for i, b in enumerate(active, 1):
            bid = b["id"]; chicks = b["chicks"] or 0
            try:
                d_in  = datetime.strptime(b["date_in"], "%Y-%m-%d").date()
                d_rec = datetime.strptime(rec_date, "%Y-%m-%d").date()
                day_num = (d_rec - d_in).days + 1
            except: day_num = 0

            active_birds = calc_active_birds_for_batch(bid, chicks, rec_date)
            exp_dead = round(active_birds * ROSS_DAILY_M.get(day_num, 0.05) / 100, 1)
            exp_feed = round(active_birds * ROSS_DAILY_F.get(day_num, 100) / 1000, 1)

            # هل سُجل بالفعل؟
            existing = db.fetch_one(
                "SELECT dead_count, feed_kg, water_ltr, temperature, notes FROM daily_records "
                "WHERE batch_id=? AND rec_date=?", (bid, rec_date))

            row_bg = "#f0f9ea" if existing else ("#ffffff" if i%2 else "#f5f5f5")
            row = tk.Frame(self.inner, bg=row_bg)
            row.pack(fill="x", padx=2, pady=1)

            v_dead  = tk.StringVar(value=str(existing["dead_count"]) if existing else "0")
            v_feed  = tk.StringVar(value=f"{existing['feed_kg']:.1f}" if existing else "0")
            v_temp  = tk.StringVar(value=f"{existing['temperature']:.1f}" if existing else "21")
            v_water = tk.StringVar(value=f"{existing['water_ltr']:.0f}" if existing else "0")
            v_notes = tk.StringVar(value=existing["notes"] if existing else "")

            self._rows[bid] = {
                "dead": v_dead, "feed": v_feed, "temp": v_temp, "water": v_water,
                "notes": v_notes, "day_num": day_num,
                "active": active_birds, "chicks": chicks,
                "warehouse": b["warehouse_name"],
                "existing": bool(existing)
            }

            # # — الترقيم
            tk.Label(row, text=str(i), bg=row_bg, width=widths[0],
                     font=FT_SMALL, padx=4, pady=4,
                     borderwidth=1, relief="solid").pack(side="right")
            # العنبر
            tk.Label(row, text=b["warehouse_name"], bg=row_bg,
                     width=widths[1], font=("Arial",10,"bold"),
                     padx=4, pady=4, borderwidth=1, relief="solid",
                     anchor="e").pack(side="right")
            # رقم الدفعة
            tk.Label(row, text=b["batch_num"] or str(bid),
                     bg=row_bg, width=widths[2], font=FT_SMALL,
                     padx=4, pady=4, borderwidth=1, relief="solid").pack(side="right")
            # اليوم
            tk.Label(row, text=str(day_num), bg=row_bg, width=widths[3],
                     font=("Arial",10,"bold"), fg="#1F4E79",
                     padx=4, pady=4, borderwidth=1, relief="solid").pack(side="right")
            # الكتل النشطة
            tk.Label(row, text=f"{active_birds:,}", bg=row_bg,
                     width=widths[4], font=("Arial",10,"bold"),
                     fg="#27680a", padx=4, pady=4,
                     borderwidth=1, relief="solid").pack(side="right")
            # نافق طبيعي
            tk.Label(row, text=f"{exp_dead}", bg=row_bg, width=widths[5],
                     font=FT_SMALL, fg="#888", padx=4, pady=4,
                     borderwidth=1, relief="solid").pack(side="right")
            # النافق
            e_dead = tk.Entry(row, textvariable=v_dead, width=widths[6],
                              font=("Arial",10,"bold"), justify="center",
                              relief="solid", borderwidth=1)
            e_dead.pack(side="right", ipady=3)
            bind_numeric_entry(e_dead, allow_float=False)
            # علف مطلوب
            tk.Label(row, text=f"{exp_feed}", bg=row_bg, width=widths[7],
                     font=FT_SMALL, fg="#888", padx=4, pady=4,
                     borderwidth=1, relief="solid").pack(side="right")
            # العلف
            e_feed = tk.Entry(row, textvariable=v_feed, width=widths[8],
                              font=("Arial",10), justify="center",
                              relief="solid", borderwidth=1)
            e_feed.pack(side="right", ipady=3)
            bind_numeric_entry(e_feed, allow_float=True)
            # الحرارة
            e_temp = tk.Entry(row, textvariable=v_temp, width=widths[9],
                               font=FT_SMALL, justify="center",
                               relief="solid", borderwidth=1)
            e_temp.pack(side="right", ipady=3)
            bind_numeric_entry(e_temp, allow_float=True)
            # الماء
            e_water = tk.Entry(row, textvariable=v_water, width=widths[10],
                               font=FT_SMALL, justify="center",
                               relief="solid", borderwidth=1)
            e_water.pack(side="right", ipady=3)
            bind_numeric_entry(e_water, allow_float=True)
            # ملاحظة
            e_notes = tk.Entry(row, textvariable=v_notes, width=widths[11],
                               font=FT_SMALL, relief="solid", borderwidth=1)
            e_notes.pack(side="right", ipady=3)

        self._update_summary()

    def _update_summary(self):
        n = len(self._rows)
        already = sum(1 for r in self._rows.values() if r["existing"])
        self.lbl_summary.config(
            text=f"  📊 العنابر النشطة: {n}  |  مسجل بالفعل: {already}  |  جديد: {n-already}  "
                 f"—  الصفوف ذات الخلفية الخضراء = سجل سابق سيُحدَّث")

    def _save_all(self):
        rec_date = self.v_date.get().strip()
        try: parse_iso_date(rec_date, "تاريخ السجل")
        except ValueError as e:
            return messagebox.showerror("خطأ", str(e), parent=self)

        if not self._rows:
            return messagebox.showinfo("تنبيه", "لا توجد عنابر للحفظ", parent=self)

        saved = 0; warnings = []
        for bid, r in self._rows.items():
            try:
                dead  = int(r["dead"].get() or 0)
                feed  = float(r["feed"].get() or 0)
                temp  = float(r["temp"].get() or 0)
                water = float(r["water"].get() or 0)
                notes = r["notes"].get().strip()
            except ValueError:
                warnings.append(f"• {r['warehouse']}: قيم غير صحيحة — تم التخطي")
                continue

            if dead < 0 or feed < 0 or water < 0:
                warnings.append(f"• {r['warehouse']}: قيم سالبة — تم التخطي")
                continue

            db.execute("""INSERT INTO daily_records
                (batch_id, rec_date, day_num, dead_count, feed_kg, water_ltr, temperature, notes)
                VALUES (?,?,?,?,?,?,?,?)
                ON CONFLICT(batch_id, rec_date) DO UPDATE SET
                    day_num=excluded.day_num,
                    dead_count=excluded.dead_count,
                    feed_kg=excluded.feed_kg,
                    water_ltr=excluded.water_ltr,
                    temperature=excluded.temperature,
                    notes=excluded.notes""",
                (bid, rec_date, r["day_num"], dead, feed, water, temp, notes))

            # حدّث total_dead و mort_rate
            row = db.fetch_one(
                "SELECT SUM(dead_count) AS s FROM daily_records WHERE batch_id=?", (bid,))
            total_dead = row["s"] if row and row["s"] else 0
            chicks = r["chicks"]
            mort_rate = round(total_dead/chicks*100, 2) if chicks > 0 else 0
            db.execute("UPDATE batches SET total_dead=?, mort_rate=? WHERE id=?",
                       (total_dead, mort_rate, bid))
            saved += 1

        msg = f"✅ تم حفظ {saved} سجل لتاريخ {rec_date}"
        if warnings:
            msg += "\n\nتحذيرات:\n" + "\n".join(warnings)
        messagebox.showinfo("تم الحفظ", msg, parent=self)
        self._load()


