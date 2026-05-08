from .core import *
from .records import DailyRecordsWindow, BatchForm
from .reports import DashboardWindow, WarehousesReportWindow, AdvancedAnalyticsWindow, BatchSalesReportWindow

class DataEntryHub(ToplevelBase):
    """
    ظ…ط±ظƒط² ط§ظ„ط¥ط¯ط®ط§ظ„ط§طھ ط§ظ„ظ…ظˆط­ط¯ â€” ظٹط¶ظ…:
      - ط¥ط¯ط§ط±ط© ط§ظ„ط¯ظپط¹ط§طھ (ط¬ط¯ظٹط¯ / طھط¹ط¯ظٹظ„ / ط­ط°ظپ)
      - ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط©
      - ط¥ط¯ط§ط±ط© ط§ظ„ط¹ظ†ط§ط¨ط±
      - ط¥ط¯ط§ط±ط© ط£ظ†ظˆط§ط¹ ط§ظ„طھظƒط§ظ„ظٹظپ ظˆط§ظ„ط¥ظٹط±ط§ط¯ط§طھ
    """
    def __init__(self, master, on_refresh=None):
        super().__init__(master)
        self.on_refresh = on_refresh
        self.title("ًں“‌ ظ…ط±ظƒط² ط§ظ„ط¥ط¯ط®ط§ظ„ط§طھ")
        self.geometry("1350x800")
        center_window(self)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.resizable(True, True)
        self._build()

    def _build(self):
        # â”€â”€ ط±ط£ط³ â”€â”€
        hdr = UIFrame(self, bg=CLR["header"], pady=10)
        hdr.pack(fill="x")
        UILabel(hdr, text="ًں“‌ ظ…ط±ظƒط² ط§ظ„ط¥ط¯ط®ط§ظ„ط§طھ â€” ط§ظ„ط¯ظپط¹ط§طھ ظˆط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط© ظˆط¥ط¯ط§ط±ط© ط§ظ„ظ†ط¸ط§ظ…",
                font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)

        style = ttk.Style()
        if not HAS_TTKB: style.theme_use("default")
        style.configure("TNotebook.Tab", font=FT_HEADER, padding=[16, 7])

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=8, pady=8)

        self.tab_batches  = UIFrame(nb, bg=CLR["bg"])
        self.tab_daily    = UIFrame(nb, bg=CLR["bg"])
        self.tab_wh       = UIFrame(nb, bg=CLR["bg"])
        self.tab_costs    = UIFrame(nb, bg=CLR["bg"])

        nb.add(self.tab_batches, text="ًںگ” ط§ظ„ط¯ظپط¹ط§طھ")
        nb.add(self.tab_daily,   text="ًں“… ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط©")
        nb.add(self.tab_wh,      text="ًںڈڑ ط¥ط¯ط§ط±ط© ط§ظ„ط¹ظ†ط§ط¨ط±")
        nb.add(self.tab_costs,   text="ًں’° ط£ظ†ظˆط§ط¹ ط§ظ„طھظƒط§ظ„ظٹظپ ظˆط§ظ„ط¥ظٹط±ط§ط¯ط§طھ")

        self._build_batches_tab()
        self._build_daily_tab()
        self._build_wh_tab()
        self._build_costs_tab()

    # â•گâ•گ طھط¨ظˆظٹط¨ ط§ظ„ط¯ظپط¹ط§طھ â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _build_batches_tab(self):
        F = self.tab_batches

        # ط´ط±ظٹط· ط§ظ„ط£ط¯ظˆط§طھ
        tb = UIFrame(F, bg=CLR["nav"], pady=6)
        tb.pack(fill="x")
        for txt, cmd, bg in [
            ("ï¼‹ ط¯ظپط¹ط© ط¬ط¯ظٹط¯ط©", self._new_batch,  "#ffffff"),
            ("âœڈ طھط¹ط¯ظٹظ„",       self._edit_batch, "#d0e8ff"),
            ("ًں—‘ ط­ط°ظپ ط¯ظپط¹ط©",  self._del_batch,   "#fce4d6"),
            ("ًں“… ط³ط¬ظ„ ظٹظˆظ…ظٹ",  self._open_daily,  "#fff2cc"),
        ]:
            UIButton(tb, text=txt, command=cmd, font=FT_SMALL, bg=bg,
                     fg=CLR["text"], padx=10, pady=5, cursor="hand2",
                     relief="flat").pack(side="right", padx=3)

        # ظپظ„طھط±
        fbar = UIFrame(F, bg=CLR["bg"], pady=4)
        fbar.pack(fill="x", padx=8)
        UILabel(fbar, text="ظپظ„طھط± ط§ظ„ط¹ظ†ط¨ط±:", font=FT_SMALL, bg=CLR["bg"]).pack(side="right", padx=4)
        self.filter_wh_hub = ttk.Combobox(fbar, width=18, font=FT_BODY)
        self.filter_wh_hub.pack(side="right", padx=4)
        self.filter_wh_hub.bind("<<ComboboxSelected>>", lambda e: self._load_batches())
        UILabel(fbar, text="ط§ظ„ط³ظ†ط©:", font=FT_SMALL, bg=CLR["bg"]).pack(side="right", padx=(8,2))
        self.filter_fy_hub = ttk.Combobox(fbar, width=8, font=FT_BODY, state="readonly")
        self.filter_fy_hub.pack(side="right", padx=2)
        self.filter_fy_hub.bind("<<ComboboxSelected>>", lambda e: self._load_batches())
        UIButton(fbar, text="ط¹ط±ط¶ ط§ظ„ظƒظ„", font=FT_SMALL,
                 command=lambda: [self.filter_wh_hub.set(""), self.filter_fy_hub.set(""), self._load_batches()],
                 bg=CLR["bg"], relief="flat").pack(side="right", padx=4)

        # ط¬ط¯ظˆظ„ ط§ظ„ط¯ظپط¹ط§طھ
        frm = UIFrame(F, bg=CLR["bg"])
        frm.pack(fill="both", expand=True, padx=8, pady=4)
        cols = ("رقم الدفعة","العنبر","الحالة","السنة المالية","تاريخ الدخول","تاريخ الخروج",
                "الأيام","الكتاكيت","التكاليف","الإيرادات","صافي النتيجة","النافق%","FCR","نصيب الشركة")
        self.tree_b = ttk.Treeview(frm, columns=cols, show="headings", selectmode="browse")
        widths = [90,140,80,90,100,100,50,85,110,110,120,70,75,110]
        for c, w in zip(cols, widths):
            self.tree_b.heading(c, text=c, anchor="center")
            self.tree_b.column(c, width=w, anchor="center")
        self.tree_b.tag_configure("profit", background="#f0f9ea")
        self.tree_b.tag_configure("loss",   background="#fff0f0")
        self.tree_b.bind("<Double-1>", lambda e: self._edit_batch())
        sb = ttk.Scrollbar(frm, command=self.tree_b.yview)
        self.tree_b.configure(yscrollcommand=sb.set)
        sb.pack(side="left", fill="y"); self.tree_b.pack(fill="both", expand=True)

        # ط´ط±ظٹط· ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹط§طھ
        self.kpi_hub = UIFrame(F, bg=CLR["info_bg"], pady=6, padx=10)
        self.kpi_hub.pack(fill="x")

        self._load_batches()

    def _load_batches(self):
        wh_filter = self.filter_wh_hub.get().strip()
        fy_filter = self.filter_fy_hub.get().strip()

        self.filter_wh_hub["values"] = [""] + [r["name"] for r in db.fetch_all("SELECT name FROM warehouses ORDER BY name")]
        fy_rows = db.fetch_all("SELECT DISTINCT COALESCE(fiscal_year,CAST(strftime('%Y',date_in) AS INTEGER)) AS fy FROM batches ORDER BY fy DESC")
        self.filter_fy_hub["values"] = [""] + [str(r["fy"]) for r in fy_rows if r["fy"]]

        where, params = [], []
        if wh_filter: where.append("warehouse_name=?"); params.append(wh_filter)
        if fy_filter:
            where.append("COALESCE(fiscal_year,CAST(strftime('%Y',date_in) AS INTEGER))=?")
            params.append(int(fy_filter))
        q = "SELECT * FROM v_batches" + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY date_in DESC"
        rows = db.fetch_all(q, params)

        self.tree_b.delete(*self.tree_b.get_children())
        T = {"cost":0,"rev":0,"net":0,"chicks":0,"share":0}
        for b in rows:
            profit = (b["net_result"] or 0) >= 0
            fy = b["fiscal_year"] if "fiscal_year" in b.keys() and b["fiscal_year"] else ""
            status = "🔒 مغلقة" if b.get("is_closed") else "🔓 نشطة"
            self.tree_b.insert("", "end", iid=str(b["id"]),
                tags=("closed" if b.get("is_closed") else ("profit" if profit else "loss"),),
                values=(b["batch_num"] or str(b["id"]), b["warehouse_name"], status, fy,
                        b["date_in"], b["date_out"], b["days"],
                        f"{b['chicks']:,}" if b["chicks"] else "",
                        f"{b['total_cost']:,.0f}" if b["total_cost"] else "0",
                        f"{b['total_rev']:,.0f}"  if b["total_rev"]  else "0",
                        f"{'+' if profit else ''}{b['net_result']:,.0f}" if b["net_result"] is not None else "0",
                        f"{b['mort_rate']:.1f}%" if b["mort_rate"] else "0%",
                        f"{b['fcr']:.3f}" if b["fcr"] else "—",
                        f"{b['share_val']:,.0f}" if b["share_val"] else "0"))
            T["cost"]   += b["total_cost"]  or 0
            T["rev"]    += b["total_rev"]   or 0
            T["net"]    += b["net_result"]  or 0
            T["chicks"] += b["chicks"]      or 0
            T["share"]  += b["share_val"]   or 0

        for w in self.kpi_hub.winfo_children(): w.destroy()
        sign = "+" if T["net"] >= 0 else ""
        for lbl, val, bg, fg in [
            ("ط§ظ„ط¯ظپط¹ط§طھ",          str(len(rows)),             "#dce6f1", CLR["header"]),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظƒطھط§ظƒظٹطھ", f"{T['chicks']:,}",         "#dce6f1", CLR["header"]),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ", f"{T['cost']:,.0f}",        CLR["loss_bg"],   CLR["loss"]),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ",f"{T['rev']:,.0f}",         CLR["profit_bg"], CLR["profit"]),
            ("طµط§ظپظٹ ط§ظ„ظ†طھظٹط¬ط©",    f"{sign}{T['net']:,.0f}",
             CLR["profit_bg"] if T["net"]>=0 else CLR["loss_bg"],
             CLR["profit"]    if T["net"]>=0 else CLR["loss"]),
            ("ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©",    f"{T['share']:,.0f}",        "#fff2cc", CLR["warn"]),
        ]:
            f = UIFrame(self.kpi_hub, bg=bg, padx=12, pady=5, relief="solid", bd=1)
            f.pack(side="right", padx=3)
            UILabel(f, text=lbl, font=FT_TINY,  bg=bg, fg=CLR["text2"]).pack()
            UILabel(f, text=val, font=("Arial",11,"bold"), bg=bg, fg=fg).pack()

        if self.on_refresh: self.on_refresh()

    def _selected_batch_id(self):
        sel = self.tree_b.selection()
        if not sel: messagebox.showwarning("طھظ†ط¨ظٹظ‡","ظٹط±ط¬ظ‰ طھط­ط¯ظٹط¯ ط¯ظپط¹ط© ط£ظˆظ„ط§ظ‹",parent=self); return None
        return int(sel[0])

    def _new_batch(self):  BatchForm(self, on_save=self._load_batches)
    def _edit_batch(self):
        bid = self._selected_batch_id()
        if bid: BatchForm(self, batch_id=bid, on_save=self._load_batches)
    def _del_batch(self):
        bid = self._selected_batch_id()
        if bid and messagebox.askyesno("طھط£ظƒظٹط¯", f"ط­ط°ظپ ط§ظ„ط¯ظپط¹ط© {bid} ظ†ظ‡ط§ط¦ظٹط§ظ‹طں", parent=self):
            db.execute("DELETE FROM batches WHERE id=?", (bid,)); self._load_batches()
    def _open_daily(self):
        bid = self._selected_batch_id()
        if bid:
            b = db.fetch_one("SELECT * FROM v_batches WHERE id=?", (bid,))
            if b: DailyRecordsWindow(self, bid, dict(b))

    def _toggle_lock(self):
        bid = self._selected_batch_id()
        if not bid: return
        b = db.fetch_one("SELECT is_closed FROM batches WHERE id=?", (bid,))
        if not b: return
        if not b["is_closed"]:
            if messagebox.askyesno("تأكيد", "إقفال الدفعة؟ سيتم منع التعديل.", parent=self):
                db.close_batch(bid); self._load_batches()
        else:
            if messagebox.askyesno("تأكيد", "إعادة فتح الدفعة؟", parent=self):
                db.reopen_batch(bid); self._load_batches()

    # â•گâ•گ طھط¨ظˆظٹط¨ ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط© â€” ط§ط®طھطµط§ط± ظٹظپطھط­ ظ†ط§ظپط°ط© ظپط±ط¹ظٹط© â•گâ•گâ•گâ•گâ•گâ•گ
    def _build_daily_tab(self):
        F = self.tab_daily
        UILabel(F, text="ًں“… ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط©", font=FT_TITLE, bg=CLR["bg"]).pack(pady=20)
        UILabel(F, text="ط­ط¯ط¯ ط¯ظپط¹ط© ظ…ظ† طھط¨ظˆظٹط¨ آ«ط§ظ„ط¯ظپط¹ط§طھآ» ط«ظ… ط§ط¶ط؛ط· ط§ظ„ط²ط± ط£ط¯ظ†ط§ظ‡", font=FT_BODY, bg=CLR["bg"], fg=CLR["text2"]).pack()
        UIButton(F, text="ًں“… ظپطھط­ ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط© ظ„ظ„ط¯ظپط¹ط© ط§ظ„ظ…ط­ط¯ط¯ط©",
                 font=FT_HEADER, cursor="hand2", relief="flat", pady=12,
                 command=self._open_daily_from_tab).pack(pady=20)
        # ظ‚ط§ط¦ظ…ط© ط³ط±ظٹط¹ط© ط¨ط¢ط®ط± ط§ظ„ط³ط¬ظ„ط§طھ
        UILabel(F, text="ط¢ط®ط± ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظ…ط¯ط®ظ„ط©:", font=FT_HEADER, bg=CLR["bg"]).pack(anchor="e", padx=20)
        frm = UIFrame(F, bg=CLR["bg"]); frm.pack(fill="both", expand=True, padx=16, pady=8)
        r_cols = ("ط§ظ„ط¹ظ†ط¨ط±","ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©","ط§ظ„طھط§ط±ظٹط®","ط§ظ„ظٹظˆظ… ط±ظ‚ظ…","ط§ظ„ظ†ط§ظپظ‚","ط§ظ„ط¹ظ„ظپ ظƒط¬ظ…","ظ…ظ„ط§ط­ط¸ط©")
        self.tree_recent = ttk.Treeview(frm, columns=r_cols, show="headings", height=18)
        for c,w in zip(r_cols,[130,100,100,80,80,90,200]):
            self.tree_recent.heading(c,text=c,anchor="center")
            self.tree_recent.column(c,width=w,anchor="center")
        sb=ttk.Scrollbar(frm,command=self.tree_recent.yview); self.tree_recent.configure(yscrollcommand=sb.set)
        sb.pack(side="left",fill="y"); self.tree_recent.pack(fill="both",expand=True)
        self._load_recent_records()

    def _load_recent_records(self):
        self.tree_recent.delete(*self.tree_recent.get_children())
        rows = db.fetch_all(""" SELECT dr.*, b.batch_num, w.name AS wh_name
            FROM daily_records dr
            JOIN batches b ON dr.batch_id=b.id
            JOIN warehouses w ON b.warehouse_id=w.id
            ORDER BY dr.rec_date DESC, dr.id DESC LIMIT 80""")
        for r in rows:
            self.tree_recent.insert("","end",values=(
                r["wh_name"], r["batch_num"] or str(r["batch_id"]),
                r["rec_date"], r["day_num"] or "",
                r["dead_count"], f"{r['feed_kg']:.1f}", r["notes"] or ""))

    def _open_daily_from_tab(self):
        self._open_daily()
        self._load_recent_records()

    # â•گâ•گ طھط¨ظˆظٹط¨ ط¥ط¯ط§ط±ط© ط§ظ„ط¹ظ†ط§ط¨ط± â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _build_wh_tab(self):
        F = self.tab_wh
        UILabel(F, text="ًںڈڑ ط¥ط¯ط§ط±ط© ط§ظ„ط¹ظ†ط§ط¨ط±", font=FT_TITLE, bg=CLR["bg"]).pack(pady=10)

        inp = UILabelFrame(F, text="ط¥ط¶ط§ظپط© ط¹ظ†ط¨ط± ط¬ط¯ظٹط¯", font=FT_HEADER, bg=CLR["bg"], padx=15, pady=10)
        inp.pack(fill="x", padx=20, pady=8)
        UILabel(inp, text="ط§ط³ظ… ط§ظ„ط¹ظ†ط¨ط±:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=0,sticky="e",padx=6)
        self.v_wh_name = tk.StringVar()
        UIEntry(inp, textvariable=self.v_wh_name, width=24, font=FT_BODY, relief="solid").grid(row=0,column=1,padx=6)
        UILabel(inp, text="ظ…ظ„ط§ط­ط¸ط§طھ:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0,column=2,sticky="e",padx=6)
        self.v_wh_notes = tk.StringVar()
        UIEntry(inp, textvariable=self.v_wh_notes, width=30, font=FT_BODY, relief="solid").grid(row=0,column=3,padx=6)
        UIButton(inp, text="â‍• ط¥ط¶ط§ظپط© ط¹ظ†ط¨ط±", font=FT_BODY, cursor="hand2", command=self._add_wh).grid(row=0,column=4,padx=10)

        frm = UIFrame(F, bg=CLR["bg"]); frm.pack(fill="both", expand=True, padx=20, pady=6)
        wh_cols = ("ط§ظ„ط§ط³ظ…","ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ","ظ…ظ„ط§ط­ط¸ط§طھ")
        self.tree_wh = ttk.Treeview(frm, columns=wh_cols, show="headings", selectmode="browse")
        for c,w in zip(wh_cols,[200,100,300]):
            self.tree_wh.heading(c,text=c,anchor="center")
            self.tree_wh.column(c,width=w,anchor="center")
        sb=ttk.Scrollbar(frm,command=self.tree_wh.yview); self.tree_wh.configure(yscrollcommand=sb.set)
        sb.pack(side="left",fill="y"); self.tree_wh.pack(fill="both",expand=True)

        btn_frm = UIFrame(F, bg=CLR["bg"], pady=6); btn_frm.pack(fill="x", padx=20)
        UIButton(btn_frm, text="ًں—‘ ط­ط°ظپ ط§ظ„ط¹ظ†ط¨ط± ط§ظ„ظ…ط­ط¯ط¯", font=FT_BODY,
                 cursor="hand2", command=self._del_wh).pack(side="right", padx=4)
        UIButton(btn_frm, text="ًں”„ طھط­ط¯ظٹط«", font=FT_SMALL,
                 cursor="hand2", command=self._load_wh).pack(side="right", padx=4)
        self._load_wh()

    def _load_wh(self):
        self.tree_wh.delete(*self.tree_wh.get_children())
        rows = db.fetch_all("""SELECT w.id, w.name, w.notes, COUNT(b.id) AS bc FROM warehouses w LEFT JOIN batches b ON b.warehouse_id=w.id
            GROUP BY w.id ORDER BY w.name""")
        for r in rows:
            self.tree_wh.insert("","end",iid=str(r["id"]),
                values=(r["name"], r["bc"], r["notes"] or ""))

    def _add_wh(self):
        name = self.v_wh_name.get().strip()
        if not name: return messagebox.showwarning("طھظ†ط¨ظٹظ‡","ط§ط³ظ… ط§ظ„ط¹ظ†ط¨ط± ظ…ط·ظ„ظˆط¨",parent=self)
        try:
            db.execute("INSERT INTO warehouses (name,notes) VALUES (?,?)",
                       (name, self.v_wh_notes.get().strip()))
            self.v_wh_name.set(""); self.v_wh_notes.set("")
            self._load_wh(); self._load_batches()
            messagebox.showinfo("طھظ…",f"طھظ…طھ ط¥ط¶ط§ظپط© ط§ظ„ط¹ظ†ط¨ط± آ«{name}آ» ط¨ظ†ط¬ط§ط­",parent=self)
        except Exception as e:
            messagebox.showerror("ط®ط·ط£", f"ط§ظ„ط§ط³ظ… ظ…ط³طھط®ط¯ظ… ظ…ط³ط¨ظ‚ط§ظ‹: {e}", parent=self)

    def _del_wh(self):
        sel = self.tree_wh.selection()
        if not sel: return messagebox.showwarning("طھظ†ط¨ظٹظ‡","ط§ط®طھط± ط¹ظ†ط¨ط±ط§ظ‹ ط£ظˆظ„ط§ظ‹",parent=self)
        wid = int(sel[0])
        r = db.fetch_one("SELECT name FROM warehouses WHERE id=?",(wid,))
        cnt = db.fetch_one("SELECT COUNT(*) AS c FROM batches WHERE warehouse_id=?",(wid,))["c"]
        wn = r["name"] if r else "طں"
        if cnt > 0:
            return messagebox.showerror("ظ„ط§ ظٹظ…ظƒظ† ط§ظ„ط­ط°ظپ",
                f"ط§ظ„ط¹ظ†ط¨ط± آ«{wn}آ» ظ…ط±طھط¨ط· ط¨ظ€ {cnt} ط¯ظپط¹ط©\nط§ط­ط°ظپ ط§ظ„ط¯ظپط¹ط§طھ ط£ظˆظ„ط§ظ‹", parent=self)
        if messagebox.askyesno("طھط£ظƒظٹط¯",f"ط­ط°ظپ آ«{wn}آ» ظ†ظ‡ط§ط¦ظٹط§ظ‹طں",parent=self):
            db.execute("DELETE FROM warehouses WHERE id=?",(wid,))
            self._load_wh(); self._load_batches()

    # â•گâ•گ طھط¨ظˆظٹط¨ ط§ظ„طھظƒط§ظ„ظٹظپ ظˆط§ظ„ط¥ظٹط±ط§ط¯ط§طھ â€” ظٹط¶ظ…ظ‘ظ† CostTypesManager â•گâ•گâ•گâ•گ
    def _build_costs_tab(self):
        F = self.tab_costs
        UILabel(F, text="ًں’° ط¥ط¯ط§ط±ط© ط£ظ†ظˆط§ط¹ ط§ظ„طھظƒط§ظ„ظٹظپ ظˆط§ظ„ط¥ظٹط±ط§ط¯ط§طھ",
                font=FT_TITLE, bg=CLR["bg"]).pack(pady=8)
        UILabel(F, text="ط£ظٹ طھط؛ظٹظٹط± ظ‡ظ†ط§ ظٹظ†ط¹ظƒط³ ظپظˆط±ط§ظ‹ ط¹ظ„ظ‰ ظ†ظ…ظˆط°ط¬ ط¥ط¯ط®ط§ظ„ ط§ظ„ط¯ظپط¹ط©",
                font=FT_SMALL, bg=CLR["bg"], fg=CLR["text2"]).pack()
        UIButton(F, text="âڑ™ï¸ڈ ظپطھط­ ظ…ط¯ظٹط± ط§ظ„طھظƒط§ظ„ظٹظپ ظˆط§ظ„ط¥ظٹط±ط§ط¯ط§طھ",
                 font=FT_HEADER, cursor="hand2", relief="flat", pady=12,
                 command=lambda: CostTypesManager(self)).pack(pady=16)


# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
# ظ…ط±ظƒط² ط§ظ„طھظ‚ط§ط±ظٹط± â€” ظƒظ„ ط§ظ„طھظ‚ط§ط±ظٹط± ظˆط§ظ„طھطµط¯ظٹط±ط§طھ ظپظٹ ظ†ط§ظپط°ط© ظˆط§ط­ط¯ط©
# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
class ReportsHub(ToplevelBase):
    """
    ظ…ط±ظƒط² ط§ظ„طھظ‚ط§ط±ظٹط± ط§ظ„ظ…ظˆط­ط¯ â€” ظٹط¶ظ…:
      - طھطµط¯ظٹط± Excel ط§ظ„ط´ط§ظ…ظ„
      - ط§ظ„طھط­ظ„ظٹظ„ط§طھ ط§ظ„ظ…طھظ‚ط¯ظ…ط© (ظ…ظ‚ط§ط±ظ†ط© / ط³ظ†ظˆظٹ / ظ…ظˆط³ظ…ظٹ / ط±ط³ظˆظ… ط¨ظٹط§ظ†ظٹط©)
      - طھظ‚ط±ظٹط± ظ…ظ„ط®طµ ط§ظ„ط¹ظ†ط§ط¨ط±
      - PDF طھطµظپظٹط© ط§ظ„ط¯ظپط¹ط©
      - PDF ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¯ظپط¹ط©
      - PDF ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ظٹظˆظ…ظٹ
      - ط¥ط±ط³ط§ظ„ Telegram
    """
    def __init__(self, master):
        super().__init__(master)
        self.title("ًں“ٹ ظ…ط±ظƒط² ط§ظ„طھظ‚ط§ط±ظٹط± ظˆط§ظ„طھطµط¯ظٹط±ط§طھ")
        self.geometry("1350x820")
        center_window(self)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.resizable(True, True)
        self._build()

    def _build(self):
        hdr = UIFrame(self, bg=CLR["header"], pady=10)
        hdr.pack(fill="x")
        UILabel(hdr, text="ًں“ٹ ظ…ط±ظƒط² ط§ظ„طھظ‚ط§ط±ظٹط± ظˆط§ظ„طھط­ظ„ظٹظ„ط§طھ â€” ط¬ظ…ظٹط¹ ط§ظ„طھطµط¯ظٹط±ط§طھ ظپظٹ ظ…ظƒط§ظ† ظˆط§ط­ط¯",
                font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)

        style = ttk.Style()
        if not HAS_TTKB: style.theme_use("default")
        style.configure("TNotebook.Tab", font=FT_HEADER, padding=[14, 7])

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=8, pady=8)

        self.tab_overview   = UIFrame(nb, bg=CLR["bg"])
        self.tab_analytics  = UIFrame(nb, bg=CLR["bg"])
        self.tab_batch_rpt  = UIFrame(nb, bg=CLR["bg"])
        self.tab_daily_rpt  = UIFrame(nb, bg=CLR["bg"])
        self.tab_export     = UIFrame(nb, bg=CLR["bg"])
        self.tab_telegram   = UIFrame(nb, bg=CLR["bg"])

        nb.add(self.tab_overview,  text="ًں“‹ ظ…ظ„ط®طµ ط§ظ„ط¹ظ†ط§ط¨ط±")
        nb.add(self.tab_analytics, text="ًں”¬ ط§ظ„طھط­ظ„ظٹظ„ط§طھ ط§ظ„ظ…طھظ‚ط¯ظ…ط©")
        nb.add(self.tab_batch_rpt, text="ًں–¨ طھظ‚ط§ط±ظٹط± ط§ظ„ط¯ظپط¹ط© PDF")
        nb.add(self.tab_daily_rpt, text="ًں“„ ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ظٹظˆظ…ظٹ PDF")
        nb.add(self.tab_export,    text="ًں“¥ طھطµط¯ظٹط± Excel")
        nb.add(self.tab_telegram,  text="ًں“± Telegram")

        self._build_overview_tab()
        self._build_analytics_tab()
        self._build_batch_rpt_tab()
        self._build_daily_rpt_tab()
        self._build_export_tab()
        self._build_telegram_tab()

    # â•گâ•گ طھط¨ظˆظٹط¨ ظ…ظ„ط®طµ ط§ظ„ط¹ظ†ط§ط¨ط± â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _build_overview_tab(self):
        F = self.tab_overview
        # ظٹظڈط¶ظ…ظ‘ظ† ظ…ط­طھظˆظ‰ WarehousesReportWindow ظ…ط¨ط§ط´ط±ط©
        UILabel(F, text="ًں“‹ ظ…ظ„ط®طµ ط§ظ„ط¹ظ†ط§ط¨ط± ط§ظ„ط´ط§ظ…ظ„", font=FT_TITLE, bg=CLR["bg"]).pack(pady=8)

        nb2 = ttk.Notebook(F); nb2.pack(fill="both", expand=True, padx=6, pady=4)
        tab_wh   = UIFrame(nb2, bg=CLR["bg"])
        tab_all  = UIFrame(nb2, bg=CLR["bg"])
        nb2.add(tab_wh,  text="ًں“¦ ظ…ظ„ط®طµ ط­ط³ط¨ ط§ظ„ط¹ظ†ط¨ط±")
        nb2.add(tab_all, text="ًںڈ­ ظƒظ„ ط§ظ„ط¯ظپط¹ط§طھ")

        cols_wh = ("ط§ظ„ط¹ظ†ط¨ط±","ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظƒطھط§ظƒظٹطھ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ","طµط§ظپظٹ ط§ظ„ط±ط¨ط­/ط§ظ„ط®ط³ط§ط±ط©","ظ…طھظˆط³ط· ط§ظ„ظ†ط§ظپظ‚%")
        self.tree_ov_wh = ttk.Treeview(tab_wh, columns=cols_wh, show="headings")
        for c,w in zip(cols_wh,[160,100,130,140,140,150,120]):
            self.tree_ov_wh.heading(c,text=c,anchor="center"); self.tree_ov_wh.column(c,width=w,anchor="center")
        self.tree_ov_wh.tag_configure("profit",background="#f0f9ea"); self.tree_ov_wh.tag_configure("loss",background="#fff0f0")
        sb=ttk.Scrollbar(tab_wh,command=self.tree_ov_wh.yview); self.tree_ov_wh.configure(yscrollcommand=sb.set)
        sb.pack(side="left",fill="y"); self.tree_ov_wh.pack(fill="both",expand=True)

        cols_all = ("ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©","ط§ظ„ط¹ظ†ط¨ط±","ط§ظ„ط³ظ†ط©","طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„","طھط§ط±ظٹط® ط§ظ„ط®ط±ظˆط¬","ط§ظ„ط£ظٹط§ظ…","ط§ظ„ظƒطھط§ظƒظٹطھ","ط§ظ„طھظƒط§ظ„ظٹظپ","ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ","ط§ظ„ط±ط¨ط­/ط§ظ„ط®ط³ط§ط±ط©","ط§ظ„ظ†ط§ظپظ‚%","FCR","ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©")
        self.tree_ov_all = ttk.Treeview(tab_all, columns=cols_all, show="headings")
        for c,w in zip(cols_all,[85,130,70,95,95,50,80,110,110,120,65,70,110]):
            self.tree_ov_all.heading(c,text=c,anchor="center"); self.tree_ov_all.column(c,width=w,anchor="center")
        self.tree_ov_all.tag_configure("profit",background="#f0f9ea"); self.tree_ov_all.tag_configure("loss",background="#fff0f0")
        sb2=ttk.Scrollbar(tab_all,command=self.tree_ov_all.yview); self.tree_ov_all.configure(yscrollcommand=sb2.set)
        sb2.pack(side="left",fill="y"); self.tree_ov_all.pack(fill="both",expand=True)

        self.sum_ov = UIFrame(F, bg=CLR["info_bg"], pady=6, padx=10); self.sum_ov.pack(fill="x")
        UIButton(F, text="ًں”„ طھط­ط¯ظٹط« ط§ظ„ط¨ظٹط§ظ†ط§طھ", font=FT_SMALL, cursor="hand2",
                 command=self._load_overview, relief="flat").pack(pady=4)
        self._load_overview()

    def _load_overview(self):
        batches = db.fetch_all("SELECT * FROM v_batches ORDER BY warehouse_name, date_in")
        wh_data = {}
        for b in batches:
            wh = b["warehouse_name"]
            if wh not in wh_data:
                wh_data[wh]={"count":0,"chicks":0,"cost":0,"rev":0,"net":0,"mort_sum":0,"sold":0}
            d=wh_data[wh]; d["count"]+=1; d["chicks"]+=b["chicks"] or 0
            d["cost"]+=b["total_cost"] or 0; d["rev"]+=b["total_rev"] or 0
            d["net"]+=b["net_result"] or 0; d["mort_sum"]+=b["mort_rate"] or 0
            d["sold"]+=b["total_sold"] or 0

        self.tree_ov_wh.delete(*self.tree_ov_wh.get_children())
        for wh,d in wh_data.items():
            cnt=d["count"] or 1
            self.tree_ov_wh.insert("","end",tags=("profit" if d["net"]>=0 else "loss",),
                values=(wh,d["count"],f"{d['chicks']:,}",f"{d['cost']:,.0f}",f"{d['rev']:,.0f}",
                        f"{'+' if d['net']>=0 else ''}{d['net']:,.0f}",f"{d['mort_sum']/cnt:.1f}%"))

        self.tree_ov_all.delete(*self.tree_ov_all.get_children())
        T={"chicks":0,"cost":0,"rev":0,"net":0,"share":0}
        for b in batches:
            fy = b["fiscal_year"] if "fiscal_year" in b.keys() and b["fiscal_year"] else ""
            net=b["net_result"] or 0
            self.tree_ov_all.insert("","end",iid=str(b["id"]),
                tags=("profit" if net>=0 else "loss",),
                values=(b["batch_num"] or str(b["id"]),b["warehouse_name"],fy,
                        b["date_in"],b["date_out"],b["days"] or "",
                        f"{b['chicks']:,}" if b["chicks"] else "",
                        f"{b['total_cost']:,.0f}" if b["total_cost"] else "0",
                        f"{b['total_rev']:,.0f}"  if b["total_rev"]  else "0",
                        f"{'+' if net>=0 else ''}{net:,.0f}",
                        f"{b['mort_rate'] or 0:.1f}%",f"{b['fcr'] or 0:.3f}",
                        f"{b['share_val'] or 0:,.0f}"))
            T["chicks"]+=b["chicks"] or 0; T["cost"]+=b["total_cost"] or 0
            T["rev"]+=b["total_rev"] or 0; T["net"]+=b["net_result"] or 0; T["share"]+=b["share_val"] or 0

        for w in self.sum_ov.winfo_children(): w.destroy()
        sign="+" if T["net"]>=0 else ""
        for lbl,val,bg,fg in [
            ("ط§ظ„ط¯ظپط¹ط§طھ",str(len(batches)),"#dce6f1",CLR["header"]),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظƒطھط§ظƒظٹطھ",f"{T['chicks']:,}","#dce6f1",CLR["header"]),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ",f"{T['cost']:,.0f}",CLR["loss_bg"],CLR["loss"]),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ",f"{T['rev']:,.0f}",CLR["profit_bg"],CLR["profit"]),
            ("طµط§ظپظٹ ط§ظ„ظ†طھظٹط¬ط©",f"{sign}{T['net']:,.0f}",
             CLR["profit_bg"] if T["net"]>=0 else CLR["loss_bg"],
             CLR["profit"] if T["net"]>=0 else CLR["loss"]),
            ("ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©",f"{T['share']:,.0f}","#fff2cc",CLR["warn"]),
        ]:
            fr=UIFrame(self.sum_ov,bg=bg,padx=12,pady=4,relief="solid",bd=1); fr.pack(side="right",padx=3)
            UILabel(fr,text=lbl,font=FT_TINY,bg=bg,fg=CLR["text2"]).pack()
            UILabel(fr,text=val,font=("Arial",11,"bold"),bg=bg,fg=fg).pack()

    # â•گâ•گ طھط¨ظˆظٹط¨ ط§ظ„طھط­ظ„ظٹظ„ط§طھ ط§ظ„ظ…طھظ‚ط¯ظ…ط© â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _build_analytics_tab(self):
        F = self.tab_analytics
        UILabel(F, text="ًں”¬ ط§ظ„طھط­ظ„ظٹظ„ط§طھ ط§ظ„ظ…طھظ‚ط¯ظ…ط©", font=FT_TITLE, bg=CLR["bg"]).pack(pady=8)
        UILabel(F, text="طھط­ظ„ظٹظ„ط§طھ ط´ط§ظ…ظ„ط©: ظ…ظ‚ط§ط±ظ†ط© ط§ظ„ط¹ظ†ط§ط¨ط± â€” طھط­ظ„ظٹظ„ ط³ظ†ظˆظٹ â€” ط±ط³ظˆظ… ط¨ظٹط§ظ†ظٹط©",
                font=FT_BODY, bg=CLR["bg"], fg=CLR["text2"]).pack()
        UIButton(F, text="ًں”¬ ظپطھط­ ظ†ط§ظپط°ط© ط§ظ„طھط­ظ„ظٹظ„ط§طھ ط§ظ„ظ…طھظ‚ط¯ظ…ط©",
                 font=FT_HEADER, cursor="hand2", relief="flat", pady=12,
                 command=lambda: AdvancedAnalyticsWindow(self)).pack(pady=20)

    # â•گâ•گ طھط¨ظˆظٹط¨ طھظ‚ط§ط±ظٹط± ط§ظ„ط¯ظپط¹ط© PDF â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _build_batch_rpt_tab(self):
        F = self.tab_batch_rpt

        hdr2 = UIFrame(F, bg=CLR["info_bg"], pady=8, padx=14)
        hdr2.pack(fill="x")
        UILabel(hdr2, text="ط§ط®طھط± ط¯ظپط¹ط© ظ…ظ† ط§ظ„ظ‚ط§ط¦ظ…ط© ط£ط¯ظ†ط§ظ‡ ط«ظ… ط§ط¶ط؛ط· ظ†ظˆط¹ ط§ظ„طھظ‚ط±ظٹط±",
                font=FT_BODY, bg=CLR["info_bg"], fg=CLR["text2"]).pack(side="right")

        # ظ‚ط§ط¦ظ…ط© ط§ظ„ط¯ظپط¹ط§طھ
        frm = UIFrame(F, bg=CLR["bg"]); frm.pack(fill="both", expand=True, padx=8, pady=6)
        cols = ("ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©","ط§ظ„ط¹ظ†ط¨ط±","ط§ظ„ط³ظ†ط©","طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„","طھط§ط±ظٹط® ط§ظ„ط®ط±ظˆط¬","طµط§ظپظٹ ط§ظ„ظ†طھظٹط¬ط©","ط§ظ„ظ†ط§ظپظ‚%")
        self.tree_batch_rpt = ttk.Treeview(frm, columns=cols, show="headings", selectmode="browse")
        for c,w in zip(cols,[100,150,70,110,110,120,80]):
            self.tree_batch_rpt.heading(c,text=c,anchor="center")
            self.tree_batch_rpt.column(c,width=w,anchor="center")
        self.tree_batch_rpt.tag_configure("profit",background="#f0f9ea")
        self.tree_batch_rpt.tag_configure("loss",  background="#fff0f0")
        sb=ttk.Scrollbar(frm,command=self.tree_batch_rpt.yview)
        self.tree_batch_rpt.configure(yscrollcommand=sb.set)
        sb.pack(side="left",fill="y"); self.tree_batch_rpt.pack(fill="both",expand=True)

        # ط£ط²ط±ط§ط± ط§ظ„طھظ‚ط§ط±ظٹط±
        btn_frm = UIFrame(F, bg=CLR["bg"], pady=10); btn_frm.pack(fill="x", padx=8)
        UIButton(btn_frm, text="ًں–¨ PDF طھطµظپظٹط© ط§ظ„ط¯ظپط¹ط©",
                 font=FT_BODY, cursor="hand2", relief="flat", padx=16, pady=8,
                 command=self._rpt_pdf_tafyia).pack(side="right", padx=6)
        UIButton(btn_frm, text="ًں“‹ PDF ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¯ظپط¹ط©",
                 font=FT_BODY, cursor="hand2", relief="flat", padx=16, pady=8,
                 command=self._rpt_pdf_sales).pack(side="right", padx=6)
        UIButton(btn_frm, text="ًں“ٹ طھظ‚ط±ظٹط± ط§ظ„ظ…ط¨ظٹط¹ط§طھ ط§ظ„طھط­ظ„ظٹظ„ظٹ",
                 font=FT_BODY, cursor="hand2", relief="flat", padx=14, pady=8,
                 command=self._open_sales_report_win).pack(side="right", padx=6)
        UIButton(btn_frm, text="ًں”„ طھط­ط¯ظٹط«", font=FT_SMALL, cursor="hand2",
                 command=self._load_batch_rpt_list).pack(side="left", padx=6)

        self._load_batch_rpt_list()

    def _load_batch_rpt_list(self):
        self.tree_batch_rpt.delete(*self.tree_batch_rpt.get_children())
        for b in db.fetch_all("SELECT * FROM v_batches ORDER BY date_in DESC"):
            fy = b["fiscal_year"] if "fiscal_year" in b.keys() and b["fiscal_year"] else ""
            net = b["net_result"] or 0
            self.tree_batch_rpt.insert("","end",iid=str(b["id"]),
                tags=("profit" if net>=0 else "loss",),
                values=(b["batch_num"] or str(b["id"]),b["warehouse_name"],fy,
                        b["date_in"],b["date_out"],
                        f"{'+' if net>=0 else ''}{net:,.0f}",
                        f"{b['mort_rate'] or 0:.1f}%"))

    def _get_selected_batch_for_rpt(self):
        sel = self.tree_batch_rpt.selection()
        if not sel:
            messagebox.showwarning("طھظ†ط¨ظٹظ‡","ط§ط®طھط± ط¯ظپط¹ط© ظ…ظ† ط§ظ„ظ‚ط§ط¦ظ…ط© ط£ظˆظ„ط§ظ‹",parent=self)
            return None, None
        bid = int(sel[0])
        b = db.fetch_one("SELECT * FROM v_batches WHERE id=?",(bid,))
        return bid, dict(b) if b else None

    def _rpt_pdf_tafyia(self):
        bid, b = self._get_selected_batch_for_rpt()
        if not bid: return
        # ط§ط³طھط¯ط¹ط§ط، ظ…ط¨ط§ط´ط± ظ„ظ„ط¯ط§ظ„ط© ظپظٹ MainWindow
        self.master._export_pdf_for_batch(bid, b)

    def _rpt_pdf_sales(self):
        bid, b = self._get_selected_batch_for_rpt()
        if not bid: return
        self.master._export_sales_pdf_for_batch(bid, b)

    def _open_sales_report_win(self):
        sel = self.tree_batch_rpt.selection()
        bid = int(sel[0]) if sel else None
        BatchSalesReportWindow(self.master, batch_id=bid)

    # â•گâ•گ طھط¨ظˆظٹط¨ ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ظٹظˆظ…ظٹ PDF â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _build_daily_rpt_tab(self):
        F = self.tab_daily_rpt
        UILabel(F, text="ًں“„ ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ظپظ†ظٹ ط§ظ„ظٹظˆظ…ظٹ", font=FT_TITLE, bg=CLR["bg"]).pack(pady=16)
        UILabel(F,
            text="طھظ‚ط±ظٹط± PDF ظٹط¹ط±ط¶ ظ„ظƒظ„ ط¹ظ†ط¨ط± ظ†ط´ط·: ط§ظ„ظƒطھظ„ ط§ظ„ظ†ط´ط·ط© â€” ط§ظ„ظ†ط§ظپظ‚ (ظˆط§ظ‚ط¹ظٹ/ط·ط¨ظٹط¹ظٹ/ظپط±ظ‚) â€” ط§ظ„ط¹ظ„ظپ (ظˆط§ظ‚ط¹ظٹ/ظ…ط·ظ„ظˆط¨/ظپط±ظ‚). ظ…ظ†ط§ط³ط¨ ظ„ظ„ط¥ط¯ط§ط±ط© ط§ظ„ظپظ†ظٹط© ظ„ط§طھط®ط§ط° ط§ظ„ظ‚ط±ط§ط±.",
            font=FT_BODY, bg=CLR["bg"], fg=CLR["text2"], justify="center").pack(padx=30)
        UIButton(F, text="ًں“„ ط¥ظ†ط´ط§ط، ظˆطھطµط¯ظٹط± ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ظپظ†ظٹ ط§ظ„ظٹظˆظ…ظٹ",
                 font=FT_HEADER, cursor="hand2", relief="flat", pady=14,
                 command=self.master._export_daily_pdf).pack(pady=24)

    # â•گâ•گ طھط¨ظˆظٹط¨ طھطµط¯ظٹط± Excel â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _build_export_tab(self):
        F = self.tab_export
        UILabel(F, text="ًں“¥ طھطµط¯ظٹط± Excel ط§ظ„ط´ط§ظ…ظ„", font=FT_TITLE, bg=CLR["bg"]).pack(pady=12)

        cards = [
            ("ًں“ٹ ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ط´ط§ظ…ظ„ ظ„ظ„ط¯ظپط¹ط§طھ (4 ط£ظˆط±ط§ظ‚: ظ…ظ„ط®طµ + طھظƒط§ظ„ظٹظپ + ظ…ط¨ظٹط¹ط§طھ ط¹ظ†ط¨ط± + ظ…ط¨ظٹط¹ط§طھ ط³ظˆظ‚)",
             self.master._export_wh_excel, CLR["info_bg"]),
            ("ًں”¬ طھطµط¯ظٹط± ط§ظ„طھط­ظ„ظٹظ„ط§طھ ط§ظ„ظ…طھظ‚ط¯ظ…ط© (ظ…ظ‚ط§ط±ظ†ط© ط¯ظپط¹ط§طھ + طھط­ظ„ظٹظ„ ط´ظ‡ط±ظٹ + ظ…ظˆط³ظ…ظٹ)",
             self._export_analytics, CLR["profit_bg"]),
            ("ًں“… طھطµط¯ظٹط± ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط© ظ„ط¯ظپط¹ط© (ط§ط®طھط± ط§ظ„ط¯ظپط¹ط© ظ…ظ† طھط¨ظˆظٹط¨ طھظ‚ط§ط±ظٹط± ط§ظ„ط¯ظپط¹ط©)",
             self._export_daily_records, "#f0f7ff"),
            ("ًں“¦ طھطµط¯ظٹط± ط§ظ„ط¯ظپط¹ط© ط¨ط§ظ„ظƒط§ظ…ظ„ ظ„ظ„ظ†ظ‚ظ„ (ط§ط®طھط± ط§ظ„ط¯ظپط¹ط© ظ…ظ† طھط¨ظˆظٹط¨ طھظ‚ط§ط±ظٹط± ط§ظ„ط¯ظپط¹ط©)",
             self._export_batch_portable, CLR["warn_bg"]),
            ("ًں“¥ ط§ط³طھظٹط±ط§ط¯ ط¯ظپط¹ط© ظƒط§ظ…ظ„ط© ظ…ظ† ظ…ظ„ظپ Excel",
             self.master._import_batch_full_excel, CLR["profit_bg"]),
        ]
        for lbl, cmd, bg in cards:
            f = UIFrame(F, bg=bg, pady=16, padx=20, relief="solid", bd=1)
            f.pack(fill="x", padx=30, pady=8)
            UILabel(f, text=lbl, font=FT_BODY, bg=bg, justify="right").pack(side="right")
            UIButton(f, text="ًں“¥ طھطµط¯ظٹط±", font=FT_BODY, cursor="hand2",
                     relief="flat", padx=16, command=cmd).pack(side="left")

    def _do_wh_excel(self):
        """ظٹظپطھط­ ظ†ط§ظپط°ط© طھظ‚ط±ظٹط± ط§ظ„ط¹ظ†ط§ط¨ط± ظ…ط¨ط§ط´ط±ط© ط«ظ… ظٹط´ط؛ظ„ ط§ظ„طھطµط¯ظٹط±"""
        win = WarehousesReportWindow(self.master)
        self.after(300, win._export_excel)

    def _export_analytics(self):
        AdvancedAnalyticsWindow(self)

    def _export_daily_records(self):
        bid, b = self._get_selected_batch_for_rpt()
        if not bid: return
        if not HAS_OPENPYXL:
            return messagebox.showerror("ط®ط·ط£","ظٹط±ط¬ظ‰ طھط«ط¨ظٹطھ openpyxl",parent=self)
        b_num = b.get("batch_num") or str(bid)
        path = filedialog.asksaveasfilename(defaultextension=".xlsx",
            filetypes=[("Excel","*.xlsx")],
            initialfile=f"ط³ط¬ظ„_ظٹظˆظ…ظٹ_ط¯ظپط¹ط©_{str(b_num).replace("/","-")}.xlsx", parent=self)
        if not path: return
        rows = db.fetch_all(
            "SELECT rec_date,day_num,dead_count,feed_kg,notes FROM daily_records WHERE batch_id=? ORDER BY rec_date",
            (bid,))
        hdr_fill = PatternFill("solid",fgColor="1F4E79")
        wb=openpyxl.Workbook(); ws=wb.active; ws.title="ط§ظ„ط³ط¬ظ„ ط§ظ„ظٹظˆظ…ظٹ"; ws.sheet_view.rightToLeft=True
        hdrs=["التاريخ","اليوم","النافق","تراكم النافق","العلف (كيس 50كجم)","إجمالي العلف (كيس)","ملاحظة"]
        for ci,h in enumerate(hdrs,1):
            cell=ws.cell(1,ci,h); cell.font=Font(bold=True,color="FFFFFF")
            cell.fill=hdr_fill; cell.alignment=Alignment(horizontal="center")
        cum_dead=cum_feed=0
        for ri,r in enumerate(rows,2):
            cum_dead+=r["dead_count"]; cum_feed+=r["feed_kg"]
            for ci,v in enumerate([r["rec_date"],r["day_num"],r["dead_count"],
                cum_dead, round(r["feed_kg"]/50, 2), round(cum_feed/50, 2), r["notes"] or ""],1):
                ws.cell(ri,ci,v).alignment=Alignment(horizontal="center")
        for col in ws.columns: ws.column_dimensions[col[0].column_letter].width=14
        try:
            wb.save(path)
            messagebox.showinfo("طھظ…","طھظ… طھطµط¯ظٹط± ط§ظ„ط³ط¬ظ„ ط§ظ„ظٹظˆظ…ظٹ ط¨ظ†ط¬ط§ط­!",parent=self)
            try: os.startfile(path)
            except: pass
        except PermissionError:
            messagebox.showerror("ط®ط·ط£","ط§ظ„ظ…ظ„ظپ ظ…ظپطھظˆط­! ط£ط؛ظ„ظ‚ظ‡ ط£ظˆظ„ط§ظ‹.",parent=self)

    def _export_batch_portable(self):
        bid, b = self._get_selected_batch_for_rpt()
        if not bid: return
        self.master._export_batch_full_excel(bid)

    # â•گâ•گ طھط¨ظˆظٹط¨ Telegram â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _build_telegram_tab(self):
        F = self.tab_telegram
        UILabel(F, text="ًں“± طھظ†ط¨ظٹظ‡ط§طھ Telegram", font=FT_TITLE, bg=CLR["bg"]).pack(pady=12)

        cards2 = [
            ("ًں“¤ ط¥ط±ط³ط§ظ„ طھظ‚ط±ظٹط± ظٹظˆظ…ظٹ ط§ظ„ط¢ظ† ظٹط±ط³ظ„ ظ…ظ„ط®طµ ظƒظ„ ط§ظ„ط¹ظ†ط§ط¨ط± ط§ظ„ظ†ط´ط·ط© ظپظˆط±ط§ظ‹",
             self.master._send_telegram_now, CLR["info_bg"]),
            ("âڑ™ ط¥ط¹ط¯ط§ط¯ط§طھ Telegram (Bot Token, Chat ID, ط§ظ„ط¥ط±ط³ط§ظ„ ط§ظ„طھظ„ظ‚ط§ط¦ظٹ)",
             self.master._open_settings, "#ede7f6"),
        ]
        for lbl, cmd, bg in cards2:
            f = UIFrame(F, bg=bg, pady=14, padx=20, relief="solid", bd=1)
            f.pack(fill="x", padx=30, pady=8)
            UILabel(f, text=lbl, font=FT_BODY, bg=bg, justify="right").pack(side="right")
            UIButton(f, text="طھظ†ظپظٹط°", font=FT_BODY, cursor="hand2",
                     relief="flat", padx=16, command=cmd).pack(side="left")

        UILabel(F,
            text="ًں’، ط§ظ„طھظ‚ط±ظٹط± ط§ظ„طھظ„ظ‚ط§ط¦ظٹ ظٹظڈط±ط³ظ„ ظ…ط±ط© ظˆط§ط­ط¯ط© ظٹظˆظ…ظٹط§ظ‹ ط¹ظ†ط¯ ظپطھط­ ط§ظ„ط¨ط±ظ†ط§ظ…ط¬ ط¥ط°ط§ ظƒط§ظ† ظ…ظپط¹ظ„ط§ظ‹ ظپظٹ ط§ظ„ط¥ط¹ط¯ط§ط¯ط§طھ",
            font=FT_TINY, bg=CLR["bg"], fg=CLR["text2"]).pack(pady=10)

        # â•گâ•گ ظ‚ط³ظ… ط§ظ„ط§ط³طھظٹط±ط§ط¯ ظ…ظ† OnyxPro â•گâ•گ
        sep = ttk.Separator(F, orient="horizontal")
        sep.pack(fill="x", padx=40, pady=20)
        
        UILabel(F, text="ًں”— ط§ظ„ط±ط¨ط· ظ…ط¹ OnyxPro ERP", font=FT_HEADER, bg=CLR["bg"]).pack()
        f_onyx = UIFrame(F, bg="#fffde7", pady=16, padx=20, relief="solid", bd=1)
        f_onyx.pack(fill="x", padx=30, pady=10)
        UILabel(f_onyx, text="ًں“¥ ط§ط³طھظٹط±ط§ط¯ ظƒط´ظپ ط­ط³ط§ط¨ ط£ظˆظ†ظƒط³ ط¨ط±ظˆ (Excel)\nظ„ط¬ظ„ط¨ ط§ظ„ظ…طµط§ط±ظٹظپ ط¢ظ„ظٹط§ظ‹ ظˆطھظˆط²ظٹط¹ظ‡ط§ ط¹ظ„ظ‰ ط§ظ„ط¯ظپط¹ط©",
                font=FT_BODY, bg="#fffde7", justify="right").pack(side="right")
        UIButton(f_onyx, text="ط§ط³طھظٹط±ط§ط¯ ط§ظ„ط¢ظ†", font=FT_BODY, cursor="hand2",
                 relief="flat", padx=16, command=self.master._open_onyx_importer).pack(side="left")


class CostTypesManager(ToplevelBase):
    CATEGORIES_COST = ["ظ…ظˆط§ط¯", "ظ†ظ‚ظ„", "ظ…ط±ط§ظپظ‚", "طµط­ط©", "طھط´ط؛ظٹظ„", "ط±ظˆط§طھط¨", "ط¥ط´ط±ط§ظپ", "ط¥ط¯ط§ط±ط©", "ط¹ظ‚ط§ط±ط§طھ", "ط£ط®ط±ظ‰"]
    CATEGORIES_REV  = ["ظ…ط¨ظٹط¹ط§طھ", "طھط­ظˆظٹظ„", "ظ…ط®ط²ظˆظ†", "ظ…ط±طھط¬ط¹ط§طھ", "ط£ط®ط±ظ‰"]
    UNITS           = ["", "ط·ظ†", "ظƒط¬ظ…", "ط­ط¨ط©", "ظƒظٹط³", "ط£ط³ط·ظˆط§ظ†ط©", "ظ…آ³", "ظ„طھط±", "ط±ط­ظ„ط©", "ظٹظˆظ…"]

    def __init__(self, master):
        super().__init__(master)
        self.title("âڑ™ï¸ڈ ط¥ط¯ط§ط±ط© ط£ظ†ظˆط§ط¹ ط§ظ„طھظƒط§ظ„ظٹظپ ظˆط§ظ„ط¥ظٹط±ط§ط¯ط§طھ")
        self.geometry("900x600")
        center_window(self)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.resizable(True, True)
        self.grab_set()
        self._mode = "cost"
        self._build()
        self._load()

    def _build(self):
        hdr = UIFrame(self, bg=CLR["header"], pady=10)
        hdr.pack(fill="x")
        UILabel(hdr, text="âڑ™ï¸ڈ ط¥ط¯ط§ط±ط© ط£ظ†ظˆط§ط¹ ط§ظ„طھظƒط§ظ„ظٹظپ ظˆط§ظ„ط¥ظٹط±ط§ط¯ط§طھ", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)
        UILabel(hdr, text="ط£ط¶ظپ ط£ظˆ ط¹ط¯ظ‘ظ„ ط£ظ†ظˆط§ط¹ ط§ظ„طھظƒط§ظ„ظٹظپ ط§ظ„طھظٹ طھط¸ظ‡ط± ظپظٹ ظ†ظ…ظˆط°ط¬ ط§ظ„ط¯ظپط¹ط©", font=FT_SMALL, bg=CLR["header"], fg="#aad4f5").pack(side="right", padx=4)

        tab_bar = UIFrame(self, bg=CLR["nav"], pady=4)
        tab_bar.pack(fill="x")
        self.btn_cost = UIButton(tab_bar, text="ًں’° ط£ظ†ظˆط§ط¹ ط§ظ„طھظƒط§ظ„ظٹظپ", font=FT_BODY, bg=CLR["white"], fg=CLR["header"], relief="flat", padx=14, pady=4, cursor="hand2", command=lambda: self._switch("cost"))
        self.btn_cost.pack(side="right", padx=4)
        self.btn_rev = UIButton(tab_bar, text="ًں“ˆ ط£ظ†ظˆط§ط¹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط¥ط¶ط§ظپظٹط©", font=FT_BODY, bg=CLR["nav"], fg=CLR["white"], relief="flat", padx=14, pady=4, cursor="hand2", command=lambda: self._switch("revenue"))
        self.btn_rev.pack(side="right", padx=4)

        inp = UILabelFrame(self, text="ط¥ط¶ط§ظپط© / طھط¹ط¯ظٹظ„ ظ†ظˆط¹", font=FT_HEADER, bg=CLR["bg"], padx=12, pady=8)
        inp.pack(fill="x", padx=10, pady=8)

        UILabel(inp, text="ط§ظ„ط§ط³ظ… ط§ظ„ط¹ط±ط¨ظٹ *:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0, column=0, sticky="e", padx=4, pady=6)
        self.v_name = tk.StringVar()
        UIEntry(inp, textvariable=self.v_name, width=20, font=FT_BODY, relief="solid").grid(row=0, column=1, padx=4, sticky="ew")

        UILabel(inp, text="ط§ظ„ط±ظ…ط² ط§ظ„ط¨ط±ظ…ط¬ظٹ *:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0, column=2, sticky="e", padx=4)
        self.v_code = tk.StringVar()
        UIEntry(inp, textvariable=self.v_code, width=16, font=FT_BODY, relief="solid").grid(row=0, column=3, padx=4, sticky="ew")

        UILabel(inp, text="ط§ظ„طھطµظ†ظٹظپ:", font=FT_SMALL, bg=CLR["bg"]).grid(row=0, column=4, sticky="e", padx=4)
        self.v_cat = tk.StringVar()
        self.cbo_cat = ttk.Combobox(inp, textvariable=self.v_cat, width=12, font=FT_BODY, state="readonly", values=self.CATEGORIES_COST)
        self.cbo_cat.grid(row=0, column=5, padx=4)
        self.cbo_cat.set(self.CATEGORIES_COST[0])

        UILabel(inp, text="ظ„ظ‡ ظƒظ…ظٹط©طں:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1, column=0, sticky="e", padx=4, pady=6)
        self.v_has_qty = tk.BooleanVar(value=False)
        chk = tk.Checkbutton(inp, variable=self.v_has_qty, bg=CLR["bg"], activebackground=CLR["bg"], command=self._toggle_unit)
        chk.grid(row=1, column=1, sticky="w", padx=4)

        UILabel(inp, text="ط§ظ„ظˆط­ط¯ط©:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1, column=2, sticky="e", padx=4)
        self.v_unit = tk.StringVar()
        self.cbo_unit = ttk.Combobox(inp, textvariable=self.v_unit, width=10, font=FT_BODY, values=self.UNITS, state="disabled")
        self.cbo_unit.grid(row=1, column=3, padx=4)

        btn_frm = UIFrame(inp, bg=CLR["bg"])
        btn_frm.grid(row=1, column=4, columnspan=2, padx=4)
        UIButton(btn_frm, text="â‍• ط¥ط¶ط§ظپط© ط¬ط¯ظٹط¯", font=FT_BODY, padx=8, cursor="hand2", command=self._add).pack(side="right", padx=3)
        UIButton(btn_frm, text="ًں’¾ ط­ظپط¸ طھط¹ط¯ظٹظ„", font=FT_BODY, padx=8, cursor="hand2", command=self._update).pack(side="right", padx=3)
        UIButton(btn_frm, text="ًں—‘ ط­ط°ظپ", font=FT_BODY, padx=8, cursor="hand2", command=self._delete).pack(side="right", padx=3)
        UIButton(btn_frm, text="ًں”„ طھظپط±ظٹط؛", font=FT_BODY, padx=8, cursor="hand2", command=self._clear).pack(side="right", padx=3)

        tbl_frm = UIFrame(self, bg=CLR["bg"])
        tbl_frm.pack(fill="both", expand=True, padx=10, pady=(0, 6))

        cols = ("ط§ظ„طھط±طھظٹط¨", "ط§ظ„ط±ظ…ط²", "ط§ظ„ط§ط³ظ… ط§ظ„ط¹ط±ط¨ظٹ", "ط§ظ„طھطµظ†ظٹظپ", "ظ„ظ‡ ظƒظ…ظٹط©", "ط§ظ„ظˆط­ط¯ط©", "ط§ظ„ط­ط§ظ„ط©")
        self.tree = ttk.Treeview(tbl_frm, columns=cols, show="headings", selectmode="browse")
        widths = [60, 130, 180, 100, 70, 80, 70]
        for c, w in zip(cols, widths):
            self.tree.heading(c, text=c, anchor="center")
            self.tree.column(c, width=w, anchor="center")
        self.tree.tag_configure("inactive", foreground="#aaaaaa")

        sb = ttk.Scrollbar(tbl_frm, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="left", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        bot = UIFrame(self, bg=CLR["bg"], pady=6)
        bot.pack(fill="x", padx=10)
        UIButton(bot, text="â¬† ط£ط¹ظ„ظ‰", font=FT_SMALL, padx=8, cursor="hand2", command=self._move_up).pack(side="right", padx=3)
        UIButton(bot, text="â¬‡ ط£ط³ظپظ„", font=FT_SMALL, padx=8, cursor="hand2", command=self._move_down).pack(side="right", padx=3)
        UIButton(bot, text="âœ… طھظپط¹ظٹظ„ / ط¥ظٹظ‚ط§ظپ", font=FT_SMALL, padx=8, cursor="hand2", command=self._toggle_active).pack(side="right", padx=3)
        UILabel(bot, text="ًں’، ط§ظ„ط£ظ†ظˆط§ط¹ ط§ظ„ظ…ظڈظˆظ‚ظپط© ظ„ط§ طھط¸ظ‡ط± ظپظٹ ظ†ظ…ظˆط°ط¬ ط§ظ„ط¯ظپط¹ط©", font=FT_TINY, bg=CLR["bg"], fg=CLR["text2"]).pack(side="left", padx=6)

    def _switch(self, mode):
        self._mode = mode
        is_cost = (mode == "cost")
        if HAS_TTKB:
            self.btn_cost.configure(bootstyle="primary" if is_cost else "secondary-outline")
            self.btn_rev.configure(bootstyle="secondary-outline" if is_cost else "primary")
        else:
            self.btn_cost.configure(bg=CLR["white"] if is_cost else CLR["nav"], fg=CLR["header"] if is_cost else CLR["white"])
            self.btn_rev.configure(bg=CLR["nav"] if is_cost else CLR["white"], fg=CLR["white"] if is_cost else CLR["header"])
        cats = self.CATEGORIES_COST if is_cost else self.CATEGORIES_REV
        self.cbo_cat["values"] = cats
        self.cbo_cat.set(cats[0])
        self._clear()
        self._load()

    def _load(self):
        self.tree.delete(*self.tree.get_children())
        tbl = "cost_types" if self._mode == "cost" else "revenue_types"
        rows = db.fetch_all(f"SELECT * FROM {tbl} ORDER BY sort_order")
        for r in rows:
            active_lbl = "âœ… ظ†ط´ط·" if r["is_active"] else "â›” ظ…ظˆظ‚ظپ"
            has_qty_lbl = "ظ†ط¹ظ…" if r["has_qty"] else "â€”"
            tag = "" if r["is_active"] else "inactive"
            self.tree.insert("", "end", iid=str(r["id"]), tags=(tag,), values=(r["sort_order"], r["code"], r["name_ar"], r["category"], has_qty_lbl, r["unit"] or "â€”", active_lbl))

    def _on_select(self, _=None):
        sel = self.tree.selection()
        if not sel: return
        rid = int(sel[0])
        tbl = "cost_types" if self._mode == "cost" else "revenue_types"
        r = db.fetch_one(f"SELECT * FROM {tbl} WHERE id=?", (rid,))
        if not r: return
        self.v_name.set(r["name_ar"])
        self.v_code.set(r["code"])
        self.v_cat.set(r["category"])
        self.v_has_qty.set(bool(r["has_qty"]))
        self.v_unit.set(r["unit"] or "")
        self._toggle_unit()

    def _toggle_unit(self):
        state = "readonly" if self.v_has_qty.get() else "disabled"
        self.cbo_unit.configure(state=state)
        if not self.v_has_qty.get(): self.v_unit.set("")

    def _validate(self):
        name = self.v_name.get().strip()
        code = self.v_code.get().strip().replace(" ", "_")
        if not name:
            messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ط§ظ„ط§ط³ظ… ط§ظ„ط¹ط±ط¨ظٹ ظ…ط·ظ„ظˆط¨", parent=self)
            return None, None
        if not code:
            messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ط§ظ„ط±ظ…ط² ط§ظ„ط¨ط±ظ…ط¬ظٹ ظ…ط·ظ„ظˆط¨\nظ…ط«ط§ظ„: solar_val", parent=self)
            return None, None
        import re
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*$', code):
            messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ط§ظ„ط±ظ…ط² ط§ظ„ط¨ط±ظ…ط¬ظٹ ظٹط¬ط¨ ط£ظ† ظٹط¨ط¯ط£ ط¨ط­ط±ظپ ط¥ظ†ط¬ظ„ظٹط²ظٹ\nظˆظٹط­طھظˆظٹ ط£ط­ط±ظپ ظˆط£ط±ظ‚ط§ظ… ظˆط´ط±ط·ط© ط³ظپظ„ظٹط© ظپظ‚ط·", parent=self)
            return None, None
        return name, code

    def _add(self):
        name, code = self._validate()
        if not name: return
        tbl = "cost_types" if self._mode == "cost" else "revenue_types"
        exists = db.fetch_one(f"SELECT id FROM {tbl} WHERE code=?", (code,))
        if exists:
            messagebox.showwarning("طھظ†ط¨ظٹظ‡", f"ط§ظ„ط±ظ…ط² آ«{code}آ» ظ…ظˆط¬ظˆط¯ ظ…ط³ط¨ظ‚ط§ظ‹", parent=self)
            return
        max_sort = db.fetch_one(f"SELECT COALESCE(MAX(sort_order),0)+1 AS s FROM {tbl}")["s"]
        db.execute(f"INSERT INTO {tbl} (code, name_ar, category, has_qty, unit, sort_order, is_active) VALUES (?,?,?,?,?,?,1)", (code, name, self.v_cat.get(), int(self.v_has_qty.get()), self.v_unit.get() or None, max_sort))
        self._load()
        self._clear()
        messagebox.showinfo("طھظ…", f"طھظ…طھ ط¥ط¶ط§ظپط© آ«{name}آ» ط¨ظ†ط¬ط§ط­", parent=self)

    def _update(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ط­ط¯ط¯ ظ†ظˆط¹ط§ظ‹ ظ…ظ† ط§ظ„ظ‚ط§ط¦ظ…ط© ط£ظˆظ„ط§ظ‹", parent=self)
        name, code = self._validate()
        if not name: return
        rid = int(sel[0])
        tbl = "cost_types" if self._mode == "cost" else "revenue_types"
        exists = db.fetch_one(f"SELECT id FROM {tbl} WHERE code=? AND id!=?", (code, rid))
        if exists: return messagebox.showwarning("طھظ†ط¨ظٹظ‡", f"ط§ظ„ط±ظ…ط² آ«{code}آ» ظ…ط³طھط®ط¯ظ… ظپظٹ ط³ط¬ظ„ ط¢ط®ط±", parent=self)
        db.execute(f"UPDATE {tbl} SET name_ar=?, code=?, category=?, has_qty=?, unit=? WHERE id=?", (name, code, self.v_cat.get(), int(self.v_has_qty.get()), self.v_unit.get() or None, rid))
        self._load()
        self._refresh_open_batch_forms()
        messagebox.showinfo("طھظ…", "طھظ… ط­ظپط¸ ط§ظ„طھط¹ط¯ظٹظ„ ط¨ظ†ط¬ط§ط­", parent=self)

    def _delete(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ط­ط¯ط¯ ظ†ظˆط¹ط§ظ‹ ظ…ظ† ط§ظ„ظ‚ط§ط¦ظ…ط© ط£ظˆظ„ط§ظ‹", parent=self)
        rid = int(sel[0])
        tbl     = "cost_types"    if self._mode == "cost" else "revenue_types"
        link_tbl = "batch_costs"  if self._mode == "cost" else "batch_revenues"
        fk_col  = "cost_type_id"  if self._mode == "cost" else "revenue_type_id"
        used = db.fetch_one(f"SELECT COUNT(*) AS c FROM {link_tbl} WHERE {fk_col}=?", (rid,))
        if used and used["c"] > 0:
            if messagebox.askyesno("طھط­ط°ظٹط±", f"ظ‡ط°ط§ ط§ظ„ظ†ظˆط¹ ظ…ط±طھط¨ط· ط¨ظ€ {used['c']} ط¯ظپط¹ط©.\nظ‡ظ„ طھط±ظٹط¯ ط¥ظٹظ‚ط§ظپ طھط´ط؛ظٹظ„ظ‡ ط¨ط¯ظ„ط§ظ‹ ظ…ظ† ط§ظ„ط­ط°ظپطں", parent=self):
                db.execute(f"UPDATE {tbl} SET is_active=0 WHERE id=?", (rid,))
                self._load()
            return
        if not messagebox.askyesno("طھط£ظƒظٹط¯", "ط­ط°ظپ ظ‡ط°ط§ ط§ظ„ظ†ظˆط¹ ظ†ظ‡ط§ط¦ظٹط§ظ‹طں", parent=self): return
        db.execute(f"DELETE FROM {tbl} WHERE id=?", (rid,))
        self._load()
        self._clear()

    def _toggle_active(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ط­ط¯ط¯ ظ†ظˆط¹ط§ظ‹ ط£ظˆظ„ط§ظ‹", parent=self)
        rid = int(sel[0])
        tbl = "cost_types" if self._mode == "cost" else "revenue_types"
        r = db.fetch_one(f"SELECT is_active FROM {tbl} WHERE id=?", (rid,))
        db.execute(f"UPDATE {tbl} SET is_active=? WHERE id=?", (0 if r["is_active"] else 1, rid))
        self._load()
        self._refresh_open_batch_forms()

    def _move_up(self):
        sel = self.tree.selection()
        if not sel: return
        rid = int(sel[0])
        tbl = "cost_types" if self._mode == "cost" else "revenue_types"
        r = db.fetch_one(f"SELECT sort_order FROM {tbl} WHERE id=?", (rid,))
        if not r or r["sort_order"] <= 1: return
        prev = db.fetch_one(f"SELECT id, sort_order FROM {tbl} WHERE sort_order < ? ORDER BY sort_order DESC LIMIT 1", (r["sort_order"],))
        if prev:
            db.execute(f"UPDATE {tbl} SET sort_order=? WHERE id=?", (r["sort_order"], prev["id"]))
            db.execute(f"UPDATE {tbl} SET sort_order=? WHERE id=?", (prev["sort_order"], rid))
        self._load()
        self.tree.selection_set(str(rid))

    def _move_down(self):
        sel = self.tree.selection()
        if not sel: return
        rid = int(sel[0])
        tbl = "cost_types" if self._mode == "cost" else "revenue_types"
        r = db.fetch_one(f"SELECT sort_order FROM {tbl} WHERE id=?", (rid,))
        if not r: return
        nxt = db.fetch_one(f"SELECT id, sort_order FROM {tbl} WHERE sort_order > ? ORDER BY sort_order ASC LIMIT 1", (r["sort_order"],))
        if nxt:
            db.execute(f"UPDATE {tbl} SET sort_order=? WHERE id=?", (r["sort_order"], nxt["id"]))
            db.execute(f"UPDATE {tbl} SET sort_order=? WHERE id=?", (nxt["sort_order"], rid))
        self._load()
        self.tree.selection_set(str(rid))

    def _refresh_open_batch_forms(self):
        """طھط­ط¯ظٹط« طھط¨ظˆظٹط¨ ط§ظ„طھظƒط§ظ„ظٹظپ ظپظٹ ظƒظ„ ظ†ظˆط§ظپط° BatchForm ط§ظ„ظ…ظپطھظˆط­ط© ط­ط§ظ„ظٹط§ظ‹"""
        try:
            for widget in self.master.winfo_children():
                if isinstance(widget, BatchForm) and hasattr(widget, "tab_costs"):
                    widget._build_costs_tab(widget.tab_costs)
                    # طھط­ط¯ظٹط« ط§ظ„ظ‚ظٹظ… ط§ظ„ظ…ط­ظپظˆط¸ط©
                    if widget.batch_id:
                        widget._load_batch()
        except Exception:
            pass

    def _clear(self):
        self.v_name.set(""); self.v_code.set(""); self.v_has_qty.set(False); self.v_unit.set("")
        self._toggle_unit()
        self.tree.selection_remove(*self.tree.selection())

class OnyxImporterWindow(ToplevelBase):
    """ظ†ط§ظپط°ط© ط§ط³طھظٹط±ط§ط¯ ظƒط´ظˆظپ ط§ظ„ط­ط³ط§ط¨ ظ…ظ† ظ†ط¸ط§ظ… OnyxPro"""
    AUTO_MAP = {
        'feed_val': ['ط¹ظ„ظپ', 'ط¨ط§ط¯ظٹ', 'ظ†ط§ظ…ظٹ', 'ظ†ط§ظ‡ظٹ', 'ظ…ط±ظƒط²', 'طµظˆظ…ط¹ط©', 'ظƒظٹط³'],
        'chick_val': ['طµظˆطµ', 'ظƒطھظƒظˆطھ', 'ظƒطھط§ظƒظٹطھ', 'ظپظ‚ط§ط³ط©'],
        'drugs_val': ['ط£ط¯ظˆظٹط©', 'ط¹ظ„ط§ط¬', 'ط¹ظ„ط§ط¬ط§طھ', 'ظ„ظ‚ط§ط­', 'طھط­طµظٹظ†', 'ظپظٹطھط§ظ…ظٹظ†', 'ظ…ط¶ط§ط¯', 'ط¬ط§ظ„ظٹظ…ظٹط³ظٹظ†', 'ط£ظˆظƒط³ظٹ'],
        'gas_val': ['ط؛ط§ط²', 'ط¯ظٹط²ظ„', 'ظˆظ‚ظˆط¯', 'ط¨طھط±ظˆظ„', 'ط£ط³ط·ظˆط§ظ†ط©'],
        'sawdust_val': ['ظ†ط´ط§ط±ط©', 'ط®ط´ط¨'],
        'water_val': ['ظ…ط§ط،', 'ظˆط§ظٹطھ', 'طھط­ظ„ظٹط©'],
        'breeders_pay': ['ط£ط¬ظˆط±', 'ط±ط§طھط¨', 'ط±ظˆط§طھط¨', 'ط­ط³ط§ط¨ ط§ظ„ظ…ط±ط¨ظٹ', 'ط¹ط§ظ…ظ„'],
        'rent_val': ['ط¥ظٹط¬ط§ط±', 'ط§ظٹط¬ط§ط±'],
    }

    def __init__(self, master):
        super().__init__(master)
        self.title("ًں“¥ ظ…ط³طھظˆط±ط¯ ط£ظˆظ†ظƒط³ ط¨ط±ظˆ (OnyxPro Importer)")
        self.geometry("1100x700")
        center_window(self)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.grab_set()
        
        # ط¨ظٹط§ظ†ط§طھ ط§ظ„ط¹ظ…ظ„ ط§ظ„ط­ط§ظ„ظٹط©
        self.cost_types = {ct['code']: ct['name_ar'] for ct in db.get_cost_types()}
        self.cost_codes = list(self.cost_types.keys())
        self.extracted_data = [] # [(date, desc, amount, suggested_code)]
        
        self._build()

    def _build(self):
        # Header
        hdr = UIFrame(self, bg=CLR["header"], pady=12)
        hdr.pack(fill="x")
        UILabel(hdr, text="ًں“¥ ط§ط³طھظٹط±ط§ط¯ ظƒط´ظپ ط­ط³ط§ط¨ OnyxPro", font=FT_TITLE, bg=CLR["header"], fg="white").pack()

        # Step 1: File & Batch Selection
        top = UIFrame(self, padding=20, relief="solid", bd=1)
        top.pack(fill="x", padx=15, pady=10)
        
        UILabel(top, text="1ï¸ڈâƒ£ ط¥ط¹ط¯ط§ط¯ط§طھ ط§ظ„ط§ط³طھظٹط±ط§ط¯:", font=FT_HEADER).pack(pady=(0,10))
        
        row1 = UIFrame(top)
        row1.pack(fill="x", pady=5)
        self.v_file = tk.StringVar(value="ظ„ظ… ظٹطھظ… ط§ط®طھظٹط§ط± ظ…ظ„ظپ")
        UILabel(row1, text="ط§ظ„ظ…ظ„ظپ ط§ظ„ظ…ط®طھط§ط±ط©:", font=FT_SMALL).pack(side="right", padx=5)
        UILabel(row1, textvariable=self.v_file, font=FT_TINY, fg=CLR["info"]).pack(side="right", padx=10)
        tk.Button(row1, text="ًں“پ ط§ط®طھظٹط§ط± ظ…ظ„ظپ ط§ظ„ط¥ظƒط³ظ„...", command=self._pick_file,
                  font=FT_SMALL, cursor="hand2", relief="flat",
                  bg="#17a2b8", fg="white", padx=10, pady=4).pack(side="left", padx=5)

        row2 = UIFrame(top)
        row2.pack(fill="x", pady=5)
        UILabel(row2, text="ط§ظ„ط¯ظپط¹ط© ط§ظ„ظ…ط³طھظ‡ط¯ظپط©:", font=FT_SMALL).pack(side="right", padx=5)
        self.batches = db.fetch_all("SELECT id, batch_num, warehouse_name FROM v_batches ORDER BY date_in DESC LIMIT 50")
        self.batch_options = [f"{b['batch_num']} - {b['warehouse_name']} (ID:{b['id']})" for b in self.batches]
        self.v_batch_sel = ttk.Combobox(row2, values=self.batch_options, width=50, font=FT_SMALL, state="readonly")
        self.v_batch_sel.pack(side="right", padx=10)
        if self.batch_options: self.v_batch_sel.current(0)

        # Step 2: Review Table
        mid = UIFrame(self, padding=15)
        mid.pack(fill="both", expand=True)
        UILabel(mid, text="2ï¸ڈâƒ£ ظ…ط±ط§ط¬ط¹ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ ط§ظ„ظ…ظƒطھط´ظپط© ظˆطھطµظ†ظٹظپظ‡ط§:", font=FT_HEADER).pack(anchor="w", pady=(0,5))
        
        cols = ("ط§ظ„طھط§ط±ظٹط®", "ط§ظ„ط¨ظٹط§ظ†", "ط§ظ„ظ…ط¨ظ„ط؛", "ط§ظ„طھطµظ†ظٹظپ ط§ظ„ظ…ظ‚طھط±ط­")
        self.tree = ttk.Treeview(mid, columns=cols, show="headings", selectmode="browse")
        for c, w in zip(cols, [100, 500, 100, 150]):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor="center" if c != "ط§ظ„ط¨ظٹط§ظ†" else "e")
        
        sb = ttk.Scrollbar(mid, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        # Tool Section (Category Assignment)
        tool = UIFrame(self, padding=10, relief="solid", bd=1)
        tool.pack(fill="x", padx=15, pady=10)
        
        UILabel(tool, text="طھط¹ط¯ظٹظ„ ط§ظ„طھطµظ†ظٹظپ ظ„ظ„ط³ط·ط± ط§ظ„ظ…ط®طھط§ط±:", font=FT_SMALL).pack(side="right", padx=10)
        self.v_cat = ttk.Combobox(tool, values=["-- ط؛ظٹط± ظ…طµظ†ظپ --"] + list(self.cost_types.values()), state="readonly", width=30)
        self.v_cat.pack(side="right", padx=5)
        UIButton(tool, text="âœ… ط§ط¹طھظ…ط§ط¯ ط§ظ„طھطµظ†ظٹظپ", command=self._apply_cat).pack(side="right", padx=5)
        
        # Step 3: Save
        bot = UIFrame(self, padding=15)
        bot.pack(fill="x")
        tk.Button(bot, text="ًں’¾ ط­ظپط¸ ط§ظ„طھظƒط§ظ„ظٹظپ ط§ظ„ظ…ط®طھط§ط±ط© ظپظٹ ط§ظ„ط¯ظپط¹ط©", command=self._save_to_db,
                  font=FT_BODY, cursor="hand2", relief="flat",
                  bg="#28a745", fg="white", padx=14, pady=6).pack(side="left", padx=10)
        UIButton(bot, text="â‌Œ ط¥ظ„ط؛ط§ط،", command=self.destroy).pack(side="left")

    def _pick_file(self):
        path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")])
        if not path: return
        self.v_file.set(path)
        self._process_file(path)

    def _process_file(self, path):
        if not HAS_OPENPYXL: return messagebox.showerror("ط®ط·ط£", "ظٹط±ط¬ظ‰ طھط«ط¨ظٹطھ openpyxl")
        try:
            wb = openpyxl.load_workbook(path, data_only=True)
            ws = wb.active
            self.extracted_data = []
            
            # ظ…ط­ط§ظˆظ„ط© ط§ظ„ط¹ط«ظˆط± ط¹ظ„ظ‰ ط¨ط¯ط§ظٹط© ط§ظ„ط¨ظٹط§ظ†ط§طھ (ط§ظ„ط¨ط­ط« ط¹ظ† طھط§ط±ظٹط® ظپظٹ ط£ظˆظ„ ط¹ظ…ظˆط¯)
            for ri, row in enumerate(ws.iter_rows(values_only=True), 1):
                if not row or len(row) < 7: continue
                # Onyx Excel ط¹ط§ط¯ط© ظٹط¨ط¯ط£ ط¨ظˆطµظپ ط§ظ„طھط§ط±ظٹط® ظپظٹ ط§ظ„ط¹ظ…ظˆط¯ ط§ظ„ط£ظˆظ„ ظƒظƒط§ط¦ظ† datetime ط£ظˆ ظ†طµ طھط§ط±ظٹط®
                dt = row[0]
                if isinstance(dt, (datetime, date)) or (isinstance(dt, str) and "/" in dt):
                    try:
                        desc = str(row[3] or "")
                        debit = float(row[5] or 0)
                        if debit > 0:
                            # ط§ظ‚طھط±ط§ط­ طھطµظ†ظٹظپ
                            suggested = "-- ط؛ظٹط± ظ…طµظ†ظپ --"
                            for code, keys in self.AUTO_MAP.items():
                                if any(k in desc for k in keys):
                                    suggested = self.cost_types.get(code, suggested)
                                    break
                            
                            self.extracted_data.append({
                                'date': dt if isinstance(dt, str) else dt.strftime("%Y-%m-%d"),
                                'desc': desc,
                                'amount': debit,
                                'cat': suggested
                            })
                    except: continue
            
            self._refresh_tree()
            if not self.extracted_data:
                messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ظ„ظ… ظٹطھظ… ط§ظ„ط¹ط«ظˆط± ط¹ظ„ظ‰ ط£ظٹ ط­ط±ظƒط§طھ ظ…ط§ظ„ظٹط© (ظ…ط¯ظٹظ†) ظپظٹ ط§ظ„ظ…ظ„ظپ ط§ظ„ظ…ط®طھط§ط±.")

        except Exception as e:
            messagebox.showerror("ط®ط·ط£", f"ط­ط¯ط« ط®ط·ط£ ط£ط«ظ†ط§ط، ظ…ط¹ط§ظ„ط¬ط© ط§ظ„ظ…ظ„ظپ:\n{e}")

    def _refresh_tree(self):
        self.tree.delete(*self.tree.get_children())
        for i, d in enumerate(self.extracted_data):
            self.tree.insert("", "end", iid=str(i), values=(d['date'], d['desc'], fmt_num(d['amount']), d['cat']))

    def _apply_cat(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ط§ط®طھط± ط³ط·ط±ط§ظ‹ ظ…ظ† ط§ظ„ط¬ط¯ظˆظ„ ط£ظˆظ„ط§ظ‹")
        new_val = self.v_cat.get()
        if not new_val: return
        
        idx = int(sel[0])
        self.extracted_data[idx]['cat'] = new_val
        self._refresh_tree()
        self.tree.selection_set(str(idx))

    def _save_to_db(self):
        if not self.extracted_data: return
        sel_idx = self.v_batch_sel.current()
        if sel_idx < 0: return messagebox.showwarning("ط®ط·ط£", "ظٹط±ط¬ظ‰ ط§ط®طھظٹط§ط± ط§ظ„ط¯ظپط¹ط© ط§ظ„ظ…ط³طھظ‡ط¯ظپط©")
        batch_id = self.batches[sel_idx]['id']
        
        # طھط¬ظ…ظٹط¹ ط§ظ„ظ…ط¨ط§ظ„ط؛ ط­ط³ط¨ ط§ظ„ظپط¦ط©
        consolidated = {} # {code: sum}
        rev_types = {v: k for k, v in self.cost_types.items()}
        
        count = 0
        for d in self.extracted_data:
            cat_name = d['cat']
            if cat_name == "-- ط؛ظٹط± ظ…طµظ†ظپ --": continue
            
            code = rev_types.get(cat_name)
            if code:
                consolidated[code] = consolidated.get(code, 0) + d['amount']
                count += 1
        
        if not consolidated:
            return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ظ„ظ… ظٹطھظ… ط§ط®طھظٹط§ط± ط£ظٹ طھطµظ†ظٹظپط§طھ طµط§ظ„ط­ط© ظ„ظ„ط­ظپط¸.")
            
        if not messagebox.askyesno("طھط£ظƒظٹط¯", f"ط³ظٹطھظ… ط¥ط¶ط§ظپط© {count} ط¹ظ…ظ„ظٹط© ظ…ط¬ظ…ط¹ط© ط¥ظ„ظ‰ {len(consolidated)} ط¨ظ†ظˆط¯ طھظƒط§ظ„ظٹظپ ظپظٹ ط§ظ„ط¯ظپط¹ط©.\nظ‡ظ„ طھط±ظٹط¯ ط§ظ„ظ…طھط§ط¨ط¹ط©طں"):
            return
            
        # طھط­ط¯ظٹط« ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ
        current_costs = db.get_batch_costs(batch_id)
        for code, amount in consolidated.items():
            old_data = current_costs.get(code, {})
            new_amount = float(old_data.get('amount', 0)) + amount
            db.save_batch_costs(batch_id, {code: {'amount': new_amount, 'qty': old_data.get('qty', 0)}})
            
        messagebox.showinfo("ظ†ط¬ط§ط­", "طھظ… ط§ط³طھظٹط±ط§ط¯ ظˆط­ظپط¸ ط§ظ„طھظƒط§ظ„ظٹظپ ط¨ظ†ط¬ط§ط­ ظپظٹ ط§ظ„ط¯ظپط¹ط© ط§ظ„ظ…ط®طھط§ط±ط©.")
        self.destroy()



class SystemSettingsWindow(ToplevelBase):
    def __init__(self, master):
        super().__init__(master)
        self.title("âڑ™ï¸ڈ ط¥ط¹ط¯ط§ط¯ط§طھ ط§ظ„ظ†ط¸ط§ظ…")
        self.geometry("700x750")
        center_window(self)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.grab_set()
        self._build()

    def _build(self):
        hdr = UIFrame(self, bg=CLR["header"], pady=12)
        hdr.pack(fill="x")
        UILabel(hdr, text="âڑ™ï¸ڈ ط§ظ„ط¥ط¹ط¯ط§ط¯ط§طھ ط§ظ„ط¹ط§ظ…ط© ظ„ظ„ظ†ط¸ط§ظ…", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)

        # â”€â”€ Canvas + Scrollbar ظ„ط¯ط¹ظ… ط§ظ„طھظ…ط±ظٹط± â”€â”€
        # â”€â”€ ط¥ط·ط§ط± ظ‚ط§ط¨ظ„ ظ„ظ„طھظ…ط±ظٹط± ظٹط¹ظ…ظ„ ظ…ط¹ ttkbootstrap ظˆط§ظ„ظˆط¶ط¹ ط§ظ„ظƒظ„ط§ط³ظٹظƒظٹ â”€â”€
        outer = tk.Frame(self)
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, highlightthickness=0)
        vbar   = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vbar.set)
        vbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        inner = tk.Frame(canvas)
        canvas_window = canvas.create_window((0,0), window=inner, anchor="nw")
        def _on_cfg(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
        def _resize_inner(e):
            canvas.itemconfig(canvas_window, width=e.width)
        inner.bind("<Configure>", _on_cfg)
        canvas.bind("<Configure>", _resize_inner)
        def _on_scroll(e):
            canvas.yview_scroll(int(-1*(e.delta/120)), "units")
        canvas.bind("<MouseWheel>", _on_scroll)
        inner.bind("<MouseWheel>", _on_scroll)

        # â”€â”€â”€ ظ†ظ…ظˆط°ط¬ ط§ظ„ط¥ط¹ط¯ط§ط¯ط§طھ â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        frm = UILabelFrame(inner, text="ط¨ظٹط§ظ†ط§طھ ط§ظ„طھظ‚ط§ط±ظٹط± ظˆط§ظ„ط¹ظ…ظ„ط©", font=FT_HEADER, bg=CLR["bg"], padx=20, pady=10)
        frm.pack(fill="x", padx=15, pady=10)

        def _add_setting(row, label_text, default_val, key):
            UILabel(frm, text=label_text, font=FT_SMALL, bg=CLR["bg"]).grid(row=row, column=0, sticky="e", pady=5, padx=5)
            var = tk.StringVar(value=db.get_setting(key, default_val))
            UIEntry(frm, textvariable=var, width=38, font=FT_BODY).grid(row=row, column=1, pady=5, sticky="w")
            return var

        self.v_company  = _add_setting(0, "ط§ط³ظ… ط§ظ„ط´ط±ظƒط©:", "ط´ط±ظƒط© ط¬ظٹط¯ط§ط، ط§ظ„ظˆط·ظ†ظٹط© ظ„ظ„ط¯ظˆط§ط¬ظ†", "company_name")
        self.v_address  = _add_setting(1, "ط§ظ„ط¹ظ†ظˆط§ظ†:", "ط§ظ„ظ…ظ…ظ„ظƒط© ط§ظ„ط¹ط±ط¨ظٹط© ط§ظ„ط³ط¹ظˆط¯ظٹط© - ط¬ط¯ط©", "farm_address")
        self.v_contact  = _add_setting(2, "ط±ظ‚ظ… ط§ظ„طھظˆط§طµظ„:", "", "contact_number")
        self.v_currency = _add_setting(3, "ط§ظ„ط¹ظ…ظ„ط©:", "ط±ظٹط§ظ„", "currency")
        self.v_manager  = _add_setting(4, "ط§ظ„ظ…ط¯ظٹط± ط§ظ„ط¹ط§ظ…:", "", "manager_name")
        self.v_finance  = _add_setting(5, "ط§ظ„ظ…ط¯ظٹط± ط§ظ„ظ…ط§ظ„ظٹ:", "", "finance_name")
        self.v_auditor  = _add_setting(6, "ط§ظ„ظ…ط±ط§ط¬ط¹:", "", "auditor_name")

        UIButton(frm, text="ًں’¾ ط­ظپط¸ ط§ظ„ط¨ظٹط§ظ†ط§طھ ط£ط¹ظ„ط§ظ‡", font=FT_BODY, cursor="hand2", command=self._save, padx=20).grid(row=7, column=1, sticky="e", pady=10)

        # â”€â”€â”€ ط¥ط¯ط§ط±ط© ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        db_frm = UILabelFrame(inner, text="ًں’¾ ط¥ط¯ط§ط±ط© ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ (ظ†ط³ط® ظˆط§ط³طھط±ط¬ط§ط¹)", font=FT_HEADER, bg=CLR["bg"], padx=20, pady=15)
        db_frm.pack(fill="x", padx=15, pady=10)

        UILabel(db_frm, text="طھط­ط°ظٹط±: ط§ط³طھط±ط¬ط§ط¹ ظ†ط³ط®ط© ظ‚ط¯ظٹظ…ط© ط³ظٹط¤ط¯ظٹ ظ„ط§ط³طھط¨ط¯ط§ظ„ ظƒط§ظپط© ط§ظ„ط¨ظٹط§ظ†ط§طھ ط§ظ„ط­ط§ظ„ظٹط©.", font=FT_TINY, bg=CLR["bg"], fg=CLR["loss"]).pack(pady=(0,10))

        btn_grid = UIFrame(db_frm, bg=CLR["bg"])
        btn_grid.pack(fill="x")

        UIButton(btn_grid, text="ًں“پ ظ†ط³ط® ط§ط­طھظٹط§ط·ظٹ ط³ط±ظٹط¹", font=FT_SMALL, cursor="hand2", command=self._backup_fast).pack(side="right", padx=5)
        UIButton(btn_grid, text="ًں“¤ طھطµط¯ظٹط± ظ†ط³ط®ط© ظ„ظ„ط®ط§ط±ط¬", font=FT_SMALL, cursor="hand2", command=self._backup_export).pack(side="right", padx=5)
        UIButton(btn_grid, text="ًں“¥ ط§ط³طھط±ط¬ط§ط¹ ظ†ط³ط®ط©", font=FT_SMALL, cursor="hand2", command=self._restore).pack(side="right", padx=5)

        # â”€â”€â”€ ط¥ط¹ط¯ط§ط¯ط§طھ Telegram â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        tg_frm = UILabelFrame(inner, text="ًں“± طھظ†ط¨ظٹظ‡ط§طھ Telegram ط§ظ„ظٹظˆظ…ظٹط©", font=FT_HEADER, bg=CLR["bg"], padx=20, pady=12)
        tg_frm.pack(fill="x", padx=15, pady=10)

        UILabel(tg_frm, text="ط£ط±ط³ظ„ طھظ‚ط±ظٹط±ط§ظ‹ ظٹظˆظ…ظٹط§ظ‹ طھظ„ظ‚ط§ط¦ظٹط§ظ‹ ظ„طµط§ط­ط¨ ط§ظ„ظ…ط²ط±ط¹ط© ط¹ط¨ط± Telegram.",
                font=FT_TINY, bg=CLR["bg"], fg=CLR["text2"]).grid(row=0, column=0, columnspan=4, sticky="e", pady=(0,8))

        UILabel(tg_frm, text="Bot Token:", font=FT_SMALL, bg=CLR["bg"]).grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.v_tg_token = tk.StringVar(value=db.get_setting("tg_token",""))
        UIEntry(tg_frm, textvariable=self.v_tg_token, width=46, font=FT_BODY, relief="solid").grid(row=1, column=1, columnspan=3, padx=4, sticky="ew")

        UILabel(tg_frm, text="Chat ID:", font=FT_SMALL, bg=CLR["bg"]).grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.v_tg_chat = tk.StringVar(value=db.get_setting("tg_chat_id",""))
        UIEntry(tg_frm, textvariable=self.v_tg_chat, width=20, font=FT_BODY, relief="solid").grid(row=2, column=1, padx=4, sticky="w")

        UILabel(tg_frm, text="ط¥ط±ط³ط§ظ„ طھظ„ظ‚ط§ط¦ظٹ:", font=FT_SMALL, bg=CLR["bg"]).grid(row=2, column=2, sticky="e", padx=5)
        self.v_tg_auto = tk.BooleanVar(value=db.get_setting("tg_auto","0")=="1")
        tk.Checkbutton(tg_frm, variable=self.v_tg_auto, text="طھظپط¹ظٹظ„ (ط¹ظ†ط¯ ظپطھط­ ط§ظ„ط¨ط±ظ†ط§ظ…ط¬ ظٹظˆظ…ظٹط§ظ‹)",
                       bg=CLR["bg"], font=FT_SMALL).grid(row=2, column=3, sticky="w", padx=4)

        btn_tg = UIFrame(tg_frm, bg=CLR["bg"])
        btn_tg.grid(row=3, column=0, columnspan=4, sticky="e", pady=8)
        UIButton(btn_tg, text="ًں’¾ ط­ظپط¸ ط¥ط¹ط¯ط§ط¯ط§طھ Telegram", font=FT_SMALL, cursor="hand2",
                 command=self._save_telegram).pack(side="right", padx=4)
        UIButton(btn_tg, text="ًں“¤ ط¥ط±ط³ط§ظ„ طھظ‚ط±ظٹط± طھط¬ط±ظٹط¨ظٹ ط§ظ„ط¢ظ†", font=FT_SMALL, cursor="hand2",
                 command=self._send_test_telegram).pack(side="right", padx=4)

        UILabel(tg_frm,
                text="ًں’، ظ„ظ„ط­طµظˆظ„ ط¹ظ„ظ‰ Bot Token: ط§ظپطھط­ @BotFather ظپظٹ Telegram â†گ /newbot â†گ ط§ظ†ط³ط® ط§ظ„ظ€ Token\n"
                     "   ظ„ظ„ط­طµظˆظ„ ط¹ظ„ظ‰ Chat ID: ط£ط±ط³ظ„ ط±ط³ط§ظ„ط© ظ„ظ„ظ€ bot ط«ظ… ط§ظپطھط­: api.telegram.org/bot<TOKEN>/getUpdates",
                font=FT_TINY, bg=CLR["bg"], fg=CLR["text2"]).grid(row=4, column=0, columnspan=4, sticky="e", pady=(4,0))

    def _save(self):
        db.set_setting("company_name", self.v_company.get().strip())
        db.set_setting("farm_address", self.v_address.get().strip())
        db.set_setting("contact_number", self.v_contact.get().strip())
        db.set_setting("currency", self.v_currency.get().strip())
        db.set_setting("manager_name", self.v_manager.get().strip())
        db.set_setting("finance_name", self.v_finance.get().strip())
        db.set_setting("auditor_name", self.v_auditor.get().strip())
        messagebox.showinfo("طھظ…", "طھظ… ط­ظپط¸ ط§ظ„ط¥ط¹ط¯ط§ط¯ط§طھ ط¨ظ†ط¬ط§ط­.", parent=self)

    def _save_telegram(self):
        token = self.v_tg_token.get().strip()
        chat_id = self.v_tg_chat.get().strip()
        db.set_setting("tg_token", token)
        db.set_setting("tg_chat_id", chat_id)
        db.set_setting("tel_token", token)
        db.set_setting("tel_chat_id", chat_id)
        db.set_setting("tg_auto",    "1" if self.v_tg_auto.get() else "0")
        messagebox.showinfo("طھظ…", "طھظ… ط­ظپط¸ ط¥ط¹ط¯ط§ط¯ط§طھ Telegram ط¨ظ†ط¬ط§ط­.", parent=self)

    def _send_test_telegram(self):
        token   = self.v_tg_token.get().strip()
        chat_id = self.v_tg_chat.get().strip()
        if not token or not chat_id:
            return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ظٹط±ط¬ظ‰ ط¥ط¯ط®ط§ظ„ Bot Token ظˆ Chat ID ط£ظˆظ„ط§ظ‹", parent=self)
        msg = build_daily_telegram_report()
        ok, err = send_telegram(token, chat_id, msg)
        if ok:
            messagebox.showinfo("طھظ… ط§ظ„ط¥ط±ط³ط§ظ„ âœ…",
                "طھظ… ط¥ط±ط³ط§ظ„ ط§ظ„طھظ‚ط±ظٹط± ط§ظ„طھط¬ط±ظٹط¨ظٹ ط¨ظ†ط¬ط§ط­!\nطھط­ظ‚ظ‚ ظ…ظ† ظ…ط­ط§ط¯ط«ط© Telegram.", parent=self)
        else:
            messagebox.showerror("ظپط´ظ„ ط§ظ„ط¥ط±ط³ط§ظ„ â‌Œ",
                f"طھط¹ط°ظ‘ط± ط§ظ„ط¥ط±ط³ط§ظ„:\n{err}\n\nطھط£ظƒط¯ ظ…ظ† طµط­ط© Token ظˆ Chat ID ظˆط§ظ„ط§طھطµط§ظ„ ط¨ط§ظ„ط¥ظ†طھط±ظ†طھ.",
                parent=self)

    def _backup_fast(self):
        path = make_backup()
        if path:
            messagebox.showinfo("ظ†ط¬ط§ط­", f"طھظ… ط¥ظ†ط´ط§ط، ظ†ط³ط®ط© ط§ط­طھظٹط§ط·ظٹط© ط³ط±ظٹط¹ط© ظپظٹ:\n{path}", parent=self)
        else:
            messagebox.showerror("ط®ط·ط£", "ظپط´ظ„ ط¥ظ†ط´ط§ط، ط§ظ„ظ†ط³ط®ط© ط§ظ„ط§ط­طھظٹط§ط·ظٹط©", parent=self)

    def _backup_export(self):
        dest = filedialog.asksaveasfilename(defaultextension=".db", filetypes=[("SQLite Database","*.db")], 
                                          initialfile=f"poultry_backup_{datetime.now().strftime('%Y%m%d')}.db", parent=self)
        if not dest: return
        try:
            with sqlite3.connect(DB_PATH) as src, sqlite3.connect(dest) as dst:
                src.backup(dst)
            messagebox.showinfo("ظ†ط¬ط§ط­", "طھظ… طھطµط¯ظٹط± ظ†ط³ط®ط© ظ…ظ† ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ ط¨ظ†ط¬ط§ط­", parent=self)
        except Exception as e:
            messagebox.showerror("ط®ط·ط£", f"ظپط´ظ„ ط§ظ„طھطµط¯ظٹط±: {e}", parent=self)

    def _restore(self):
        if not messagebox.askyesno("طھط£ظƒظٹط¯ ط®ط·ظٹط±", "ظ‡ظ„ ط£ظ†طھ ظ…طھط£ظƒط¯ ظ…ظ† ط§ط³طھط±ط¬ط§ط¹ ظ†ط³ط®ط© ط§ط­طھظٹط§ط·ظٹط©طں\nط³ظٹطھظ… ط­ط°ظپ ظƒط§ظپط© ط§ظ„ط¨ظٹط§ظ†ط§طھ ط§ظ„ط­ط§ظ„ظٹط© ظˆط§ط³طھط¨ط¯ط§ظ„ظ‡ط§ ط¨ط§ظ„ظ†ط³ط®ط© ط§ظ„ظ…ط®طھط§ط±ط©.", parent=self):
            return
        
        path = filedialog.askopenfilename(filetypes=[("SQLite Database","*.db")], parent=self)
        if not path: return
        
        success, msg = restore_db(path)
        if success:
            messagebox.showinfo("طھظ… ط§ظ„ط§ط³طھط±ط¬ط§ط¹", "طھظ… ط§ط³طھط±ط¬ط§ط¹ ط§ظ„ط¨ظٹط§ظ†ط§طھ ط¨ظ†ط¬ط§ط­.\n\nâڑ ï¸ڈ ظٹط±ط¬ظ‰ ط¥ط؛ظ„ط§ظ‚ ط§ظ„ط¨ط±ظ†ط§ظ…ط¬ ط§ظ„ط¢ظ† ظˆط¥ط¹ط§ط¯ط© ظپطھط­ظ‡ ظ„ط¶ظ…ط§ظ† طھط­ط¯ظٹط« ظƒط§ظپط© ط§ظ„ط¨ظٹط§ظ†ط§طھ.", parent=self)
        else:
            messagebox.showerror("ط®ط·ط£", f"ظپط´ظ„ ط§ظ„ط§ط³طھط±ط¬ط§ط¹: {msg}", parent=self)


# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
# ط´ط§ط´ط© ط§ظ„ط¨ط¯ط§ظٹط© â€” Splash Screen
# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
class SplashScreen(tk.Toplevel):
    """ط´ط§ط´ط© ط¨ط¯ط§ظٹط© طھط¸ظ‡ط± 3 ط«ظˆط§ظ†ظٹ ط¹ظ†ط¯ ظپطھط­ ط§ظ„ط¨ط±ظ†ط§ظ…ط¬"""
    DEV_NAME = "Eng. Saleem Homi"
    DEV_PHONE = "770199865"

    def __init__(self, master):
        super().__init__(master)
        self.overrideredirect(True)          # ط¨ط¯ظˆظ† ط´ط±ظٹط· ط¹ظ†ظˆط§ظ†
        self.resizable(False, False)
        self.configure(bg="#1F4E79")

        # â”€â”€ طھظ…ط±ظƒط² ظپظٹ ظ…ظ†طھطµظپ ط§ظ„ط´ط§ط´ط© â”€â”€
        w, h = 480, 300
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.lift(); self.attributes("-topmost", True)

        # â”€â”€ ط´ط¹ط§ط± / ط£ظٹظ‚ظˆظ†ط© â”€â”€
        tk.Label(self, text="ًںگ”", font=("Arial",52),
                 bg="#1F4E79", fg="white").pack(pady=(30,5))

        # â”€â”€ ط§ط³ظ… ط§ظ„ظ†ط¸ط§ظ… â”€â”€
        tk.Label(self,
                 text="ظ†ط¸ط§ظ… ط¥ط¯ط§ط±ط© ط¹ظ†ط§ط¨ط± ط§ظ„ط¯ط¬ط§ط¬ ط§ظ„ظ„ط§ط­ظ…",
                 font=("Arial",16,"bold"),
                 bg="#1F4E79", fg="white").pack()
        tk.Label(self,
                 text="Poultry Farm Management System",
                 font=("Arial",11),
                 bg="#1F4E79", fg="#aad4f5").pack(pady=(2,16))

        # â”€â”€ ط®ط· ظپط§طµظ„ â”€â”€
        tk.Frame(self, bg="#2e6da4", height=1).pack(fill="x", padx=40)

        # â”€â”€ ط¨ظٹط§ظ†ط§طھ ط§ظ„ظ…ط·ظˆظ‘ط± â”€â”€
        tk.Label(self,
                 text=f"Developed & Engineered by:  {self.DEV_NAME}",
                 font=("Arial",10),
                 bg="#1F4E79", fg="#ffd966").pack(pady=(14,2))
        tk.Label(self,
                 text=f"ًں“‍  {self.DEV_PHONE}",
                 font=("Arial",10),
                 bg="#1F4E79", fg="#aad4f5").pack()

        # â”€â”€ ط´ط±ظٹط· طھط­ظ…ظٹظ„ ط¨طµط±ظٹ â”€â”€
        self._bar_frm = tk.Frame(self, bg="#1F4E79")
        self._bar_frm.pack(pady=(18,0))
        tk.Label(self._bar_frm, text="Loading...",
                 font=("Arial",8), bg="#1F4E79", fg="#6699bb").pack(side="right", padx=6)
        self._bar_bg = tk.Frame(self._bar_frm, bg="#2e6da4",
                                width=260, height=5)
        self._bar_bg.pack(side="right")
        self._bar_fg = tk.Frame(self._bar_bg, bg="#ffd966",
                                width=0, height=5)
        self._bar_fg.place(x=0, y=0, height=5)
        self._step = 0
        self._animate()

        # â”€â”€ ط¥ط؛ظ„ط§ظ‚ طھظ„ظ‚ط§ط¦ظٹ ط¨ط¹ط¯ 3 ط«ظˆط§ظ†ظٹ â”€â”€
        self.after(3000, self.destroy)

    def _animate(self):
        self._step += 1
        w = min(260, self._step * 9)
        self._bar_fg.place(x=0, y=0, width=w, height=5)
        if w < 260:
            self.after(100, self._animate)


# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
# ظ†ط§ظپط°ط© "ط­ظˆظ„ ط§ظ„ط¨ط±ظ†ط§ظ…ط¬" â€” About
# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
class AboutWindow(ToplevelBase):
    DEV_NAME  = "ط§ظ„ظ…ظ‡ظ†ط¯ط³ ط³ظ„ظٹظ… ط­ظˆظ…ظٹ  /  Eng. Saleem Homi"
    DEV_PHONE = "770199865"

    def __init__(self, master):
        super().__init__(master)
        self.title("ط­ظˆظ„ ط§ظ„ط¨ط±ظ†ط§ظ…ط¬ â€” About")
        self.geometry("440x360")
        self.resizable(False, False)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.grab_set()
        self._build()

    def _build(self):
        # â”€â”€ ط±ط£ط³ ظ…ظ„ظˆظ‘ظ† â”€â”€
        hdr = tk.Frame(self, bg="#1F4E79", pady=18)
        hdr.pack(fill="x")
        tk.Label(hdr, text="ًںگ”", font=("Arial",36),
                 bg="#1F4E79", fg="white").pack()
        tk.Label(hdr,
                 text="ظ†ط¸ط§ظ… ط¥ط¯ط§ط±ط© ط¹ظ†ط§ط¨ط± ط§ظ„ط¯ط¬ط§ط¬ ط§ظ„ظ„ط§ط­ظ…",
                 font=("Arial",13,"bold"),
                 bg="#1F4E79", fg="white").pack(pady=(4,2))
        tk.Label(hdr,
                 text="Poultry Farm Management System  v4.6",
                 font=("Arial",9),
                 bg="#1F4E79", fg="#aad4f5").pack()

        # â”€â”€ طھظپط§طµظٹظ„ â”€â”€
        body = UIFrame(self, bg=CLR["bg"], pady=16)
        body.pack(fill="both", expand=True)

        rows = [
            ("ط§ظ„طھطµظ…ظٹظ… ظˆط§ظ„طھط·ظˆظٹط±:", "ط§ظ„ظ…ظ‡ظ†ط¯ط³ ط³ظ„ظٹظ… ط­ظˆظ…ظٹ"),
            ("Developed by:",      "Eng. Saleem Homi"),
            ("ط±ظ‚ظ… ط§ظ„طھظˆط§طµظ„:",       self.DEV_PHONE),
            ("Contact:",           self.DEV_PHONE),
            ("ط§ظ„ط¥طµط¯ط§ط±:",           "4.6  â€”  2025"),
            ("ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ:",    "SQLite 3  (WAL Mode)"),
            ("ظˆط§ط¬ظ‡ط© ط§ظ„ظ…ط³طھط®ط¯ظ…:",   "Python / Tkinter / ttkbootstrap"),
        ]
        for lbl, val in rows:
            row_frm = UIFrame(body, bg=CLR["bg"])
            row_frm.pack(fill="x", padx=30, pady=3)
            UILabel(row_frm, text=val, font=("Arial",10,"bold"),
                    bg=CLR["bg"], fg=CLR["header"]).pack(side="right")
            UILabel(row_frm, text=lbl, font=("Arial",9),
                    bg=CLR["bg"], fg=CLR["text2"]).pack(side="right", padx=(0,8))

        tk.Frame(self, bg="#dddddd", height=1).pack(fill="x", padx=20, pady=(0,8))
        UIButton(self, text="ط¥ط؛ظ„ط§ظ‚", font=FT_BODY,
                 cursor="hand2", command=self.destroy).pack(pady=8)

class MainWindow(WindowBase):
    def __init__(self):
        saved_theme = db.get_setting("theme", "lumen")
        if HAS_TTKB:
            try: super().__init__(themename=saved_theme)
            except: super().__init__()
        else: super().__init__()
        self.title("ظ†ط¸ط§ظ… ط¥ط¯ط§ط±ط© ط¹ظ†ط§ط¨ط± ط§ظ„ط¯ط¬ط§ط¬ ط§ظ„ظ„ط§ط­ظ… â€” ط§ظ„ظ†ط³ط®ط© ط§ظ„ظ…ط·ظˆط±ط© 4.6")
        self.geometry("1200x700")
        center_window(self)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.resizable(True, True)
        self._build(); self._load_batches()
        # ط¥ط±ط³ط§ظ„ طھظ‚ط±ظٹط± Telegram طھظ„ظ‚ط§ط¦ظٹ (ط¥ط°ط§ ظƒط§ظ† ظ…ظپط¹ظ„ط§ظ‹)
        self.after(3000, self._auto_telegram)

    def _change_theme(self, event):
        if HAS_TTKB:
            try: 
                new_theme = self.theme_cbo.get()
                self.style.theme_use(new_theme)
                db.set_setting("theme", new_theme)
            except: pass

    def _build(self):
        if HAS_TTKB:
            hdr = ttkb.Frame(self, padding=10, bootstyle="primary")
            hdr.pack(fill="x")
            ttkb.Label(hdr, text="ًںگ” ظ†ط¸ط§ظ… ط¥ط¯ط§ط±ط© ط¹ظ†ط§ط¨ط± ط§ظ„ط¯ط¬ط§ط¬ ط§ظ„ظ„ط§ط­ظ…", font=("Arial",16,"bold"), bootstyle="inverse-primary").pack(side="right", padx=20)
            self.lbl_count = ttkb.Label(hdr, text="", font=FT_BODY, bootstyle="inverse-primary"); self.lbl_count.pack(side="right", padx=20)
            self.theme_cbo = ttkb.Combobox(hdr, values=self.style.theme_names() if hasattr(self, 'style') else ttkb.Style().theme_names(), width=15, state="readonly", bootstyle="primary")
            self.theme_cbo.pack(side="left", padx=10)
            
            saved_theme = db.get_setting("theme", "lumen")
            self.theme_cbo.set(saved_theme)
            
            self.theme_cbo.bind("<<ComboboxSelected>>", self._change_theme)
            ttkb.Label(hdr, text="ط§ظ„ظ…ط¸ظ‡ط± (Theme):", font=FT_SMALL, bootstyle="inverse-primary").pack(side="left", padx=5)

            # â”€â”€ ط´ط±ظٹط· ط§ظ„ط£ط¯ظˆط§طھ ط§ظ„ظ…ط¨ط³ط· â€” ظ†ط§ظپط°طھط§ظ† ط±ط¦ظٹط³ظٹطھط§ظ† â”€â”€
            tb1 = ttkb.Frame(self, padding=(8,6), bootstyle="secondary"); tb1.pack(fill="x")
            ttkb.Button(tb1, text="ًں“‌  ظ…ط±ظƒط² ط§ظ„ط¥ط¯ط®ط§ظ„ط§طھ  â€” ط§ظ„ط¯ظپط¹ط§طھ ظˆط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط© ظˆط§ظ„ط¹ظ†ط§ط¨ط±",
                command=self._open_entry_hub, bootstyle="success",
                cursor="hand2", padding=(20,8)).pack(side="right", padx=6)
            ttkb.Button(tb1, text="ًں“ٹ  ظ…ط±ظƒط² ط§ظ„طھظ‚ط§ط±ظٹط±  â€” ط§ظ„طھطµط¯ظٹط± ظˆط§ظ„طھط­ظ„ظٹظ„ط§طھ ظˆط§ظ„ظ€ PDF",
                command=self._open_reports_hub, bootstyle="primary",
                cursor="hand2", padding=(20,8)).pack(side="right", padx=6)
            ttkb.Separator(tb1, orient="vertical").pack(side="right", fill="y", padx=10, pady=2)
            for txt, cmd, bstyle in [
                ("ًں“± Telegram",   self._send_telegram_now, "info-outline"),
                ("âڑ™ ط§ظ„ط¥ط¹ط¯ط§ط¯ط§طھ",  self._open_settings,     "dark"),
                ("â„¹ ط­ظˆظ„ ط§ظ„ط¨ط±ظ†ط§ظ…ط¬", self._open_about,       "secondary"),
            ]:
                ttkb.Button(tb1, text=txt, command=cmd, bootstyle=bstyle,
                            cursor="hand2", padding=(10,6)).pack(side="right", padx=3)

            fbar = ttkb.Frame(self, padding=4); fbar.pack(fill="x", padx=8)
            self.filter_wh = ttkb.Combobox(fbar, width=20, font=FT_BODY); self.filter_wh.pack(side="right", padx=4); self.filter_wh.bind("<<ComboboxSelected>>", lambda e: self._load_batches())
            ttkb.Label(fbar, text="ط§ظ„ط³ظ†ط© ط§ظ„ظ…ط§ظ„ظٹط©:", font=FT_SMALL, bootstyle="secondary").pack(side="right", padx=(8,2))
            self.filter_fy = ttkb.Combobox(fbar, width=8, font=FT_BODY, state="readonly"); self.filter_fy.pack(side="right", padx=2); self.filter_fy.bind("<<ComboboxSelected>>", lambda e: self._load_batches())
            ttkb.Button(fbar, text="ط¹ط±ط¶ ط§ظ„ظƒظ„", command=lambda: [self.filter_wh.set(""), self.filter_fy.set(""), self._load_batches()], bootstyle="link").pack(side="right", padx=4)

            self.kpi_frame = ttkb.Frame(self); self.kpi_frame.pack(fill="x", padx=8, pady=4)
            frm = ttkb.Frame(self); frm.pack(fill="both", expand=True, padx=8, pady=(0,8))
            cols = ("ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©","ط§ظ„ط¹ظ†ط¨ط±","طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„","طھط§ط±ظٹط® ط§ظ„ط®ط±ظˆط¬","ط§ظ„ط£ظٹط§ظ…","ط§ظ„ظƒطھط§ظƒظٹطھ","ط§ظ„طھظƒط§ظ„ظٹظپ","ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ","طµط§ظپظٹ ط§ظ„ظ†طھظٹط¬ط©","ط§ظ„ظ†ط§ظپظ‚%","ظ…ط¹ط¯ظ„ FCR","ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©")
            self.tree = ttkb.Treeview(frm, columns=cols, show="headings", selectmode="browse", bootstyle="primary")
        else:
            hdr = UIFrame(self, bg=CLR["header"], pady=10); hdr.pack(fill="x")
            UILabel(hdr, text="ًںگ” ظ†ط¸ط§ظ… ط¥ط¯ط§ط±ط© ط¹ظ†ط§ط¨ط± ط§ظ„ط¯ط¬ط§ط¬ ط§ظ„ظ„ط§ط­ظ…", font=("Arial",16,"bold"), bg=CLR["header"], fg="white").pack(side="right", padx=20)
            self.lbl_count = UILabel(hdr, text="", font=FT_BODY, bg=CLR["header"], fg="#aad4f5"); self.lbl_count.pack(side="left", padx=20)

            tb = UIFrame(self, bg=CLR["nav"], pady=8); tb.pack(fill="x")
            UIButton(tb, text="ًں“‌  ظ…ط±ظƒط² ط§ظ„ط¥ط¯ط®ط§ظ„ط§طھ  â€” ط§ظ„ط¯ظپط¹ط§طھ ظˆط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط© ظˆط§ظ„ط¹ظ†ط§ط¨ط±",
                command=self._open_entry_hub, font=FT_BODY,
                bg="#e8f5e9", fg="#27680a", padx=20, pady=8,
                cursor="hand2", relief="flat").pack(side="right", padx=8)
            UIButton(tb, text="ًں“ٹ  ظ…ط±ظƒط² ط§ظ„طھظ‚ط§ط±ظٹط±  â€” ط§ظ„طھطµط¯ظٹط± ظˆط§ظ„طھط­ظ„ظٹظ„ط§طھ ظˆط§ظ„ظ€ PDF",
                command=self._open_reports_hub, font=FT_BODY,
                bg="#e3f2fd", fg="#1F4E79", padx=20, pady=8,
                cursor="hand2", relief="flat").pack(side="right", padx=8)
            UIFrame(tb, bg="#1a5296", width=2).pack(side="right", fill="y", padx=8, pady=4)
            for txt, cmd, bg in [("ًں“± Telegram",self._send_telegram_now,"#e1f5fe"),
                                  ("âڑ™ ط§ظ„ط¥ط¹ط¯ط§ط¯ط§طھ",self._open_settings,"#cfd8dc"),
                                  ("â„¹ ط­ظˆظ„",self._open_about,"#e8eaf6")]:
                UIButton(tb, text=txt, command=cmd, font=FT_SMALL, bg=bg,
                         fg=CLR["text"], padx=10, pady=6,
                         cursor="hand2", relief="flat").pack(side="right", padx=4)

            fbar = UIFrame(self, bg=CLR["bg"], pady=4); fbar.pack(fill="x", padx=8)
            self.filter_wh = ttk.Combobox(fbar, width=20, font=FT_BODY); self.filter_wh.pack(side="right", padx=4); self.filter_wh.bind("<<ComboboxSelected>>", lambda e: self._load_batches())
            UILabel(fbar, text="ط§ظ„ط³ظ†ط©:", font=FT_SMALL, bg=CLR["bg"]).pack(side="right", padx=(8,2))
            self.filter_fy = ttk.Combobox(fbar, width=8, font=FT_BODY, state="readonly"); self.filter_fy.pack(side="right", padx=2); self.filter_fy.bind("<<ComboboxSelected>>", lambda e: self._load_batches())
            UIButton(fbar, text="ط¹ط±ط¶ ط§ظ„ظƒظ„", font=FT_SMALL, command=lambda: [self.filter_wh.set(""), self.filter_fy.set(""), self._load_batches()], bg=CLR["bg"], relief="flat").pack(side="right", padx=4)

            self.kpi_frame = UIFrame(self, bg=CLR["bg"]); self.kpi_frame.pack(fill="x", padx=8, pady=4)
            frm = UIFrame(self, bg=CLR["bg"]); frm.pack(fill="both", expand=True, padx=8, pady=(0,8))
            cols = ("ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©","ط§ظ„ط¹ظ†ط¨ط±","طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„","طھط§ط±ظٹط® ط§ظ„ط®ط±ظˆط¬","ط§ظ„ط£ظٹط§ظ…","ط§ظ„ظƒطھط§ظƒظٹطھ","ط§ظ„طھظƒط§ظ„ظٹظپ","ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ","طµط§ظپظٹ ط§ظ„ظ†طھظٹط¬ط©","ط§ظ„ظ†ط§ظپظ‚%","ظ…ط¹ط¯ظ„ FCR","ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©")
            self.tree = ttk.Treeview(frm, columns=cols, show="headings", selectmode="browse")

        for c, w in zip(cols, [80, 150, 100, 100, 50, 90, 110, 110, 120, 70, 80, 110]):
            self.tree.heading(c, text=c, anchor="center"); self.tree.column(c, width=w, anchor="e" if c=="ط§ظ„ط¹ظ†ط¨ط±" else "center")

        if not HAS_TTKB:
            self.tree.tag_configure("profit", background="#f0f9ea"); self.tree.tag_configure("loss", background="#fff0f0")

        self.tree.bind("<Double-1>", lambda e: self._edit_batch())
        sb_y = ttk.Scrollbar(frm, command=self.tree.yview); self.tree.configure(yscrollcommand=sb_y.set); sb_y.pack(side="left", fill="y"); self.tree.pack(fill="both", expand=True)

    def _load_batches(self):
        wh_filter = self.filter_wh.get().strip()
        fy_filter = self.filter_fy.get().strip() if hasattr(self, "filter_fy") else ""

        # طھط­ط¯ظٹط« ظ‚ظˆط§ط¦ظ… ط§ظ„ظپظ„ط§طھط±
        self.filter_wh["values"] = [""] + [r["name"] for r in db.fetch_all("SELECT name FROM warehouses ORDER BY name")]
        # ط¬ظ„ط¨ ط§ظ„ط³ظ†ظˆط§طھ ط§ظ„ظ…ط§ظ„ظٹط© ط§ظ„ظ…طھط§ط­ط©
        fy_rows = db.fetch_all(
            "SELECT DISTINCT COALESCE(fiscal_year, CAST(strftime('%Y',date_in) AS INTEGER)) AS fy "
            "FROM batches ORDER BY fy DESC")
        fy_vals = [""] + [str(r["fy"]) for r in fy_rows if r["fy"]]
        if hasattr(self, "filter_fy"): self.filter_fy["values"] = fy_vals

        # ط¨ظ†ط§ط، ط§ظ„ط§ط³طھط¹ظ„ط§ظ… ط­ط³ط¨ ط§ظ„ظپظ„ط§طھط±
        where, params = [], []
        if wh_filter:
            where.append("warehouse_name=?"); params.append(wh_filter)
        if fy_filter:
            where.append("COALESCE(fiscal_year, CAST(strftime('%Y',date_in) AS INTEGER))=?")
            params.append(int(fy_filter))
        q = "SELECT * FROM v_batches"
        if where: q += " WHERE " + " AND ".join(where)
        q += " ORDER BY date_in DESC"
        rows = db.fetch_all(q, params)

        self.tree.delete(*self.tree.get_children())

        T = {"cost":0,"rev":0,"net":0,"chicks":0,"share":0}
        for b in rows:
            profit = (b["net_result"] or 0) >= 0; mort = b["mort_rate"] or 0; b_num = b["batch_num"] if b["batch_num"] else str(b["id"])
            self.tree.insert("", "end", iid=str(b["id"]), tags=("profit" if profit else "loss",), values=(b_num, b["warehouse_name"], b["date_in"], b["date_out"], b["days"], fmt_num(b["chicks"]), fmt_num(b["total_cost"]), fmt_num(b["total_rev"]), f"{'+' if profit else ''}{fmt_num(b['net_result'])}", f"{mort:.1f}%", b["fcr"] or "0", fmt_num(b["share_val"])))
            T["cost"] += b["total_cost"] or 0; T["rev"] += b["total_rev"] or 0; T["net"] += b["net_result"] or 0; T["chicks"] += b["chicks"] or 0; T["share"] += b["share_val"] or 0

        for w in self.kpi_frame.winfo_children(): w.destroy()
        sign_net = "+" if T['net'] >= 0 else ""

        if HAS_TTKB:
            for lbl, val, val_bstyle, frm_bstyle in [("ط§ظ„ط¯ظپط¹ط§طھ", str(len(rows)), "primary", "secondary"), ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظƒطھط§ظƒظٹطھ", fmt_num(T["chicks"]), "info", "secondary"), ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ", fmt_num(T["cost"]), "danger", "secondary"), ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ",fmt_num(T["rev"]), "success", "secondary"), ("طµط§ظپظٹ ط§ظ„ظ†طھظٹط¬ط©", f"{sign_net}{fmt_num(T['net'])}", "success" if T["net"]>=0 else "danger", "success" if T["net"]>=0 else "danger"), ("ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©", fmt_num(T["share"]), "warning", "secondary")]:
                lfrm = ttkb.Frame(self.kpi_frame, padding=8); lfrm.pack(side="right", padx=5)
                ttkb.Label(lfrm, text=lbl, font=FT_SMALL, bootstyle=frm_bstyle).pack()
                ttkb.Label(lfrm, text=val, font=("Arial",14,"bold"), bootstyle=val_bstyle).pack()
        else:
            for lbl, val, bg, fg in [("ط§ظ„ط¯ظپط¹ط§طھ", str(len(rows)), "#dce6f1", CLR["header"]), ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظƒطھط§ظƒظٹطھ", fmt_num(T["chicks"]), "#dce6f1", CLR["header"]), ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ", fmt_num(T["cost"]), CLR["loss_bg"], CLR["loss"]), ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ",fmt_num(T["rev"]), CLR["profit_bg"], CLR["profit"]), ("طµط§ظپظٹ ط§ظ„ظ†طھظٹط¬ط©", f"{sign_net}{fmt_num(T['net'])}", CLR["profit_bg"] if T["net"]>=0 else CLR["loss_bg"], CLR["profit"] if T["net"]>=0 else CLR["loss"]), ("ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©", fmt_num(T["share"]), "#fff2cc", CLR["warn"])]:
                frm = UIFrame(self.kpi_frame, bg=bg, padx=12, pady=6, relief="solid", bd=1); frm.pack(side="right", padx=3)
                UILabel(frm, text=lbl, font=FT_SMALL, bg=bg, fg=CLR["text2"]).pack()
                UILabel(frm, text=val, font=("Arial",12,"bold"), bg=bg, fg=fg).pack()
        self.lbl_count.config(text=f"{len(rows)} ط¯ظپط¹ط© ظ…ط³ط¬ظ„ط©")

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ظٹط±ط¬ظ‰ طھط­ط¯ظٹط¯ ط¯ظپط¹ط© ظ…ظ† ط§ظ„ط¬ط¯ظˆظ„ ط£ظˆظ„ط§ظ‹")
            return None
        return int(sel[0])

    def _new_batch(self): BatchForm(self, on_save=self._load_batches)
    def _edit_batch(self):
        bid = self._selected_id()
        if bid: BatchForm(self, batch_id=bid, on_save=self._load_batches)
    def _del_batch(self):
        bid = self._selected_id()
        if bid and messagebox.askyesno("طھط£ظƒظٹط¯", f"ط­ط°ظپ ط§ظ„ط¯ظپط¹ط© ط±ظ‚ظ… {bid} ظ†ظ‡ط§ط¦ظٹط§ظ‹طں"):
            db.execute("DELETE FROM batches WHERE id=?", (bid,)); self._load_batches()
    def _del_warehouse(self):
        win = ToplevelBase(self)
        win.title("ًں—‘ ط­ط°ظپ ط¹ظ†ط¨ط±")
        win.geometry("500x400")
        if not HAS_TTKB: win.configure(bg=CLR["bg"])
        win.grab_set()
        hdr = UIFrame(win, bg=CLR["header"], pady=8); hdr.pack(fill="x")
        UILabel(hdr, text="ًں—‘ ط­ط°ظپ / ط¥ط¯ط§ط±ط© ط§ظ„ط¹ظ†ط§ط¨ط±", font=FT_HEADER, bg=CLR["header"], fg="white").pack(side="right", padx=14)
        frm = UIFrame(win, bg=CLR["bg"], padx=15, pady=10); frm.pack(fill="both", expand=True)
        UILabel(frm, text="ط§ط®طھط± ط§ظ„ط¹ظ†ط¨ط±:", font=FT_BODY, bg=CLR["bg"]).pack(anchor="e", pady=(0,4))
        whs = db.fetch_all("SELECT w.id, w.name, COUNT(b.id) AS batch_count FROM warehouses w LEFT JOIN batches b ON b.warehouse_id=w.id GROUP BY w.id ORDER BY w.name")
        cols = ("ط§ظ„ط§ط³ظ…", "ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ")
        tree = ttk.Treeview(frm, columns=cols, show="headings", selectmode="browse", height=10)
        tree.heading("ط§ظ„ط§ط³ظ…", text="ط§ظ„ط§ط³ظ…", anchor="center")
        tree.heading("ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ", text="ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ", anchor="center")
        tree.column("ط§ظ„ط§ط³ظ…", width=250, anchor="center")
        tree.column("ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ", width=120, anchor="center")
        for w in whs:
            tree.insert("", "end", iid=str(w["id"]), values=(w["name"], w["batch_count"]))
        tree.pack(fill="both", expand=True)
        def _do_del():
            sel = tree.selection()
            if not sel: return messagebox.showwarning("طھظ†ط¨ظٹظ‡", "ط§ط®طھط± ط¹ظ†ط¨ط±ط§ظ‹ ط£ظˆظ„ط§ظ‹", parent=win)
            wid = int(sel[0])
            wrow = db.fetch_one("SELECT name FROM warehouses WHERE id=?", (wid,))
            cnt  = db.fetch_one("SELECT COUNT(*) AS c FROM batches WHERE warehouse_id=?", (wid,))["c"]
            wh_name_str = wrow['name'] if wrow else "ط؛ظٹط± ظ…ط¹ط±ظˆظپ"
            if cnt > 0:
                messagebox.showerror("ظ„ط§ ظٹظ…ظƒظ† ط§ظ„ط­ط°ظپ", f"ط§ظ„ط¹ظ†ط¨ط± آ«{wh_name_str}آ» ظ…ط±طھط¨ط· ط¨ظ€ {cnt} ط¯ظپط¹ط©.\nط§ط­ط°ظپ ط§ظ„ط¯ظپط¹ط§طھ ط£ظˆظ„ط§ظ‹ ط«ظ… ط§ط­ط°ظپ ط§ظ„ط¹ظ†ط¨ط±.", parent=win)
                return
            if messagebox.askyesno("طھط£ظƒظٹط¯", f"ط­ط°ظپ ط§ظ„ط¹ظ†ط¨ط± آ«{wh_name_str}آ» ظ†ظ‡ط§ط¦ظٹط§ظ‹طں", parent=win):
                db.execute("DELETE FROM warehouses WHERE id=?", (wid,))
                self._load_batches()
                win.destroy()
                messagebox.showinfo("طھظ…", "طھظ… ط­ط°ظپ ط§ظ„ط¹ظ†ط¨ط± ط¨ظ†ط¬ط§ط­")
        UIButton(frm, text="ًں—‘ ط­ط°ظپ ط§ظ„ط¹ظ†ط¨ط± ط§ظ„ظ…ط­ط¯ط¯", font=FT_BODY, cursor="hand2", command=_do_del).pack(pady=10)
        
    def _open_daily(self):
        bid = self._selected_id()
        if bid:
            batch = db.fetch_one("SELECT * FROM v_batches WHERE id=?", (bid,))
            if batch: DailyRecordsWindow(self, bid, dict(batch))
            
    def _send_telegram_now(self):
        """ط¥ط±ط³ط§ظ„ طھظ‚ط±ظٹط± Telegram ظپظˆط±ظٹ ط¨ط¶ط؛ط·ط© ط²ط±"""
        token, chat_id = get_telegram_settings()
        if not token or not chat_id:
            return messagebox.showwarning("طھظ†ط¨ظٹظ‡",
                "ظٹط±ط¬ظ‰ ط¥ط¹ط¯ط§ط¯ Bot Token ظˆ Chat ID ظپظٹ\nâڑ™ï¸ڈ ط§ظ„ط¥ط¹ط¯ط§ط¯ط§طھ â†’ Telegram ط£ظˆظ„ط§ظ‹")
        msg = build_daily_telegram_report()
        ok, err = send_telegram(token, chat_id, msg)
        if ok:
            messagebox.showinfo("طھظ… âœ…", "طھظ… ط¥ط±ط³ط§ظ„ ط§ظ„طھظ‚ط±ظٹط± ط¥ظ„ظ‰ Telegram ط¨ظ†ط¬ط§ط­!")
        else:
            messagebox.showerror("ظپط´ظ„ â‌Œ",
                f"طھط¹ط°ظ‘ط± ط§ظ„ط¥ط±ط³ط§ظ„:\n{err}\n\nطھط­ظ‚ظ‚ ظ…ظ† ط§ظ„ط¥ظ†طھط±ظ†طھ ظˆط§ظ„ط¥ط¹ط¯ط§ط¯ط§طھ.")

    def _auto_telegram(self):
        """ط¥ط±ط³ط§ظ„ طھظ‚ط±ظٹط± Telegram طھظ„ظ‚ط§ط¦ظٹ ط¹ظ†ط¯ ط¨ط¯ط، ط§ظ„ط¨ط±ظ†ط§ظ…ط¬ ط¥ط°ط§ ظƒط§ظ† ط§ظ„ط¥ط±ط³ط§ظ„ ظ…ظپط¹ظ„ط§ظ‹"""
        if db.get_setting("tg_auto", "0") != "1": return
        token, chat_id = get_telegram_settings()
        if not token or not chat_id: return
        # طھط­ظ‚ظ‚: ظ‡ظ„ ط£ظڈط±ط³ظ„ ط§ظ„ظٹظˆظ… ظ…ط³ط¨ظ‚ط§ظ‹طں
        today = date.today().isoformat()
        if db.get_setting("tg_last_sent", "") == today: return
        msg = build_daily_telegram_report()
        ok, _ = send_telegram(token, chat_id, msg)
        if ok:
            db.set_setting("tg_last_sent", today)


    def _export_daily_pdf(self):
        """طھظ‚ط±ظٹط± PDF ظٹظˆظ…ظٹ ظ„ط­ط±ظƒط© ظƒظ„ ط§ظ„ط¹ظ†ط§ط¨ط± ط§ظ„ظ†ط´ط·ط© â€” ظ„ظ„ط¥ط¯ط§ط±ط© ط§ظ„ظپظ†ظٹط©"""
        if not HAS_FPDF:
            messagebox.showerror("ط®ط·ط£", "ظ…ظƒطھط¨ط© fpdf ط؛ظٹط± ظ…ط«ط¨طھط©.\nظ†ظپظ‘ط°: pip install fpdf2")
            return
        font_path = os.path.join(BASE_DIR, "Amiri-Regular.ttf")
        if not os.path.exists(font_path):
            messagebox.showerror("ط®ط·ط£", "ظ…ظ„ظپ ط§ظ„ط®ط· Amiri-Regular.ttf ط؛ظٹط± ظ…ظˆط¬ظˆط¯!")
            return

        # ط§ط®طھظٹط§ط± طھط§ط±ظٹط® ط§ظ„طھظ‚ط±ظٹط±
        from tkinter.simpledialog import askstring
        report_date = askstring("طھط§ط±ظٹط® ط§ظ„طھظ‚ط±ظٹط±",
            "ط£ط¯ط®ظ„ ط§ظ„طھط§ط±ظٹط® (YYYY-MM-DD)\nط§طھط±ظƒظ‡ ظپط§ط±ط؛ط§ظ‹ ظ„ظ„ظٹظˆظ… ط§ظ„ط­ط§ظ„ظٹ:",
            initialvalue=date.today().isoformat())
        if report_date is None: return
        report_date = report_date.strip() or date.today().isoformat()
        try:
            datetime.strptime(report_date, "%Y-%m-%d")
        except:
            return messagebox.showerror("ط®ط·ط£", "طµظٹط؛ط© ط§ظ„طھط§ط±ظٹط® ط؛ظٹط± طµط­ظٹط­ط©. ط§ط³طھط®ط¯ظ…: YYYY-MM-DD")

        # ط¬ظ„ط¨ ط§ظ„ط¯ظپط¹ط§طھ ط§ظ„ظ†ط´ط·ط© ظپظٹ ط°ظ„ظƒ ط§ظ„طھط§ط±ظٹط®
        active_batches = db.fetch_all(
            "SELECT * FROM v_batches WHERE date_in<=? AND (date_out IS NULL OR date_out='' OR date_out>=?) ORDER BY date_in DESC, warehouse_name",
            (report_date, report_date))

        company  = db.get_setting("company_name", "ط´ط±ظƒط© ط¢ظپط§ظ‚ ط§ظ„ط±ظٹظپ ظ„ظ„ط¯ظˆط§ط¬ظ†")
        currency = db.get_setting("currency", "ط±ظٹط§ظ„")

        pdf = FPDF(orientation="P", unit="mm", format="A4")
        pdf.add_page()
        pdf.add_font("Arabic", "", font_path, uni=True)

        # â”€â”€ ط±ط£ط³ ط§ظ„طµظپط­ط© â”€â”€
        logo_path = os.path.join(BASE_DIR, "logo.png")
        if os.path.exists(logo_path):
            pdf.image(logo_path, x=10, y=5, w=25)

        pdf.set_font("Arabic","",16)
        pdf.cell(0,10,prepare_text(company),ln=True,align="C")
        pdf.set_font("Arabic","",13)
        pdf.cell(0,8,prepare_text("ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ظپظ†ظٹ ط§ظ„ظٹظˆظ…ظٹ ظ„ظ„ط¹ظ†ط§ط¨ط±"),ln=True,align="C")
        pdf.set_font("Arabic","",11)
        pdf.cell(0,7,prepare_text(f"طھط§ط±ظٹط® ط§ظ„طھظ‚ط±ظٹط±: {report_date}    |    ط¹ط¯ط¯ ط§ظ„ط¹ظ†ط§ط¨ط± ط§ظ„ظ†ط´ط·ط©: {len(active_batches)}"),ln=True,align="C")
        pdf.ln(2)

        if not active_batches:
            pdf.set_font("Arabic","",12)
            pdf.cell(0,10,prepare_text("ظ„ط§ طھظˆط¬ط¯ ط¹ظ†ط§ط¨ط± ظ†ط´ط·ط© ظپظٹ ظ‡ط°ط§ ط§ظ„طھط§ط±ظٹط®"),ln=True,align="C")
        else:
            # ── رؤوس الجدول (RTL) ──
            widths_rtl = [35, 12, 16, 14, 12, 15, 14, 17, 10, 15, 30]
            header1_rtl = ["الملاحظات", "فرق", "علف", "علف", "فرق", "نافق", "نافق", "طيور", "", "", ""]
            header2_rtl = ["", "علف", "مطلوب", "فعلي", "نافق", "طبيعي", "فعلي", "نشطة", "يوم", "الدفعة", "العنبر"]

            pdf.set_fill_color(31,78,121); pdf.set_text_color(255,255,255)
            pdf.set_font("Arabic","",8)
            y_start = pdf.get_y()
            for w, h1, h2 in zip(widths_rtl, header1_rtl, header2_rtl):
                x_start = pdf.get_x()
                pdf.cell(w, 10, "", 1, 0, "C", True) # draw background & full border
                if h2:
                    pdf.set_xy(x_start, y_start + 1)
                    pdf.cell(w, 4, prepare_text(h1), 0, 0, "C")
                    pdf.set_xy(x_start, y_start + 5)
                    pdf.cell(w, 4, prepare_text(h2), 0, 0, "C")
                else:
                    pdf.set_xy(x_start, y_start + 3)
                    pdf.cell(w, 4, prepare_text(h1), 0, 0, "C")
                pdf.set_xy(x_start + w, y_start)
            pdf.ln(10); pdf.set_text_color(0,0,0)

            # معدلات النافق والعلف الافتراضية (أسبوع 1-8)
            MORT_STD = {1:0.15,2:0.08,3:0.06,4:0.05,5:0.05,6:0.05,7:0.05,8:0.05}
            FEED_STD = {1:20,2:45,3:80,4:115,5:145,6:165,7:175,8:180}

            total_dead_all=0; total_exp_dead_all=0
            total_feed_all=0; total_exp_feed_all=0
            total_active_all=0

            for i, b in enumerate(active_batches):
                bid    = b["id"]
                chicks = b["chicks"] or 0
                # حساب رقم اليوم
                try:
                    d_in = datetime.strptime(b["date_in"],"%Y-%m-%d")
                    d_rep= datetime.strptime(report_date,"%Y-%m-%d")
                    day_num = (d_rep - d_in).days + 1
                except: day_num = 0

                week = min(max(1,(day_num-1)//7+1),8)

                # الكتل النشطة حتى تاريخ التقرير
                active = calc_active_birds_for_batch(bid, chicks, report_date)

                # جلب سجل ذلك اليوم
                rec = db.fetch_one(
                    "SELECT dead_count, feed_kg, notes FROM daily_records WHERE batch_id=? AND rec_date=?",
                    (bid, report_date))
                dead_actual = rec["dead_count"] if rec else None
                feed_actual = rec["feed_kg"]    if rec else None
                notes_day   = rec["notes"]      if rec else ""

                # المعدل الطبيعي
                exp_dead = round(active * MORT_STD[week] / 100, 1)
                exp_feed = round(active * FEED_STD[week] / 1000, 1)

                # الفرق
                if dead_actual is not None:
                    diff_dead = round(dead_actual - exp_dead, 1)
                    diff_feed = round((feed_actual or 0) - exp_feed, 1)
                    dead_str = str(dead_actual)
                    feed_str = f"{feed_actual:.1f}" if feed_actual else "—"
                    diff_d_str = f"{'+' if diff_dead>0 else ''}{diff_dead:.1f}"
                    diff_f_str = f"{'+' if diff_feed>0 else ''}{diff_feed:.1f}"
                    # تلوين حسب الحالة
                    dead_alert = diff_dead > exp_dead * 0.5 and diff_dead > 0
                    feed_alert = diff_feed > exp_feed * 0.3 and diff_feed > 0
                    if dead_alert and feed_alert: pdf.set_fill_color(252,228,214)
                    elif dead_alert:              pdf.set_fill_color(252,228,214)
                    elif feed_alert:              pdf.set_fill_color(255,242,204)
                    else:                         pdf.set_fill_color(226,239,218)
                    fill=True
                    total_dead_all  += dead_actual
                    total_feed_all  += feed_actual or 0
                else:
                    diff_d_str = "—"; diff_f_str = "—"
                    dead_str = "لم يُسجل"; feed_str = "لم يُسجل"
                    pdf.set_fill_color(245,245,245); fill=True

                total_exp_dead_all += exp_dead
                total_exp_feed_all += exp_feed
                total_active_all   += active

                pdf.set_font("Arabic","",8)
                row_vals = [
                    notes_day or "",
                    diff_f_str,
                    f"{exp_feed:.1f}",
                    feed_str,
                    diff_d_str,
                    f"{exp_dead:.1f}",
                    dead_str,
                    f"{active:,}",
                    str(day_num),
                    b["batch_num"] or str(bid),
                    b["warehouse_name"]
                ]
                for w, v in zip(widths_rtl, row_vals):
                    pdf.cell(w,8,prepare_text(str(v)),1,0,"C",fill)
                pdf.ln()

            # ── سطر المجاميع ──
            pdf.set_fill_color(31,78,121); pdf.set_text_color(255,255,255)
            pdf.set_font("Arabic","",9)
            diff_dead_total = round(total_dead_all - total_exp_dead_all, 1)
            diff_feed_total = round(total_feed_all - total_exp_feed_all, 1)
            totals = [
                "",
                f"{'+' if diff_feed_total>0 else ''}{diff_feed_total:.1f}",
                f"{total_exp_feed_all:.1f}",
                f"{total_feed_all:.1f}",
                f"{'+' if diff_dead_total>0 else ''}{diff_dead_total:.1f}",
                f"{total_exp_dead_all:.1f}",
                str(total_dead_all),
                f"{total_active_all:,}",
                "","",
                "الإجمالي"
            ]
            for w,v in zip(widths_rtl, totals):
                pdf.cell(w,9,prepare_text(v),1,0,"C",True)
            pdf.ln()
            pdf.set_text_color(0,0,0)

            # â”€â”€ ظ…ظپطھط§ط­ ط§ظ„ط£ظ„ظˆط§ظ† â”€â”€
            pdf.ln(4)
            pdf.set_font("Arabic","",9)
            pdf.cell(35,5,"",0,0)
            pdf.set_fill_color(226,239,218); pdf.cell(6,5,"",1,0,"C",True)
            pdf.cell(22,5," " + prepare_text("ط£ط¯ط§ط، ط·ط¨ظٹط¹ظٹ"),0,0,"L")
            pdf.set_fill_color(255,242,204); pdf.cell(6,5,"",1,0,"C",True)
            pdf.cell(22,5," " + prepare_text("ط¹ظ„ظپ ظ…ط±طھظپط¹"),0,0,"L")
            pdf.set_fill_color(252,228,214); pdf.cell(6,5,"",1,0,"C",True)
            pdf.cell(32,5," " + prepare_text("ظ†ط§ظپظ‚ ظ…ط±طھظپط¹ / ظƒظ„ط§ظ‡ظ…ط§"),0,0,"L")
            pdf.set_fill_color(245,245,245); pdf.cell(6,5,"",1,0,"C",True)
            pdf.cell(22,5," " + prepare_text("ظ„ظ… ظٹظڈط³ط¬ظ„ ط¨ط¹ط¯"),0,0,"L")
            pdf.ln(8)

        # â”€â”€ ط§ظ„طھظˆظ‚ظٹط¹ط§طھ â”€â”€
        pdf.set_font("Arabic","",10)
        pdf.set_fill_color(240,240,240)
        pdf.cell(0,7,prepare_text("ط§ظ„طھظˆظ‚ظٹط¹ط§طھ"),1,1,"C",True)
        pdf.cell(63,12,prepare_text("ط§ظ„ظ…ط´ط±ظپ ط§ظ„ظپظ†ظٹ"),1,0,"C")
        pdf.cell(63,12,prepare_text("ظ…ط¯ظٹط± ط§ظ„ط¥ظ†طھط§ط¬"),1,0,"C")
        pdf.cell(64,12,prepare_text("ط§ظ„ظ…ط¯ظٹط± ط§ظ„طھظ†ظپظٹط°ظٹ"),1,1,"C")

        # â”€â”€ طھط°ظٹظٹظ„ ط§ظ„ظ…ط·ظˆظ‘ط± â”€â”€
        pdf.set_y(-10)
        pdf.set_font("Arabic", "", 7)
        pdf.set_text_color(150, 150, 150)
        pdf.cell(0, 5, "Developed & Engineered by: Eng. Saleem Homi  |  Tel: 770199865", 0, 0, 'C')
        pdf.set_text_color(0, 0, 0)
        save_path = filedialog.asksaveasfilename(
            defaultextension=".pdf", filetypes=[("PDF","*.pdf")],
            initialfile=f"ط§ظ„طھظ‚ط±ظٹط±_ط§ظ„ظٹظˆظ…ظٹ_{report_date}.pdf",
            title="ط­ظپط¸ ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ظپظ†ظٹ ط§ظ„ظٹظˆظ…ظٹ")
        if save_path:
            pdf.output(save_path)
            messagebox.showinfo("طھظ… âœ…", f"طھظ… طھطµط¯ظٹط± ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ظپظ†ظٹ ط§ظ„ظٹظˆظ…ظٹ ط¨ظ†ط¬ط§ط­!\n{save_path}")
            try: os.startfile(save_path)
            except: pass

    def _open_entry_hub(self):
        DataEntryHub(self, on_refresh=self._load_batches)

    def _open_reports_hub(self):
        ReportsHub(self)

    def _export_wh_excel(self):
        """طھطµط¯ظٹط± ط´ط§ظ…ظ„ ظ„ظƒظ„ ط§ظ„ط¯ظپط¹ط§طھ â€” ط³ط·ط± ظˆط§ط­ط¯ ظ„ظƒظ„ ط¯ظپط¹ط©"""
        if not HAS_OPENPYXL:
            return messagebox.showerror("ط®ط·ط£", "ظٹط±ط¬ظ‰ طھط«ط¨ظٹطھ openpyxl:\npip install openpyxl")
        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx", filetypes=[("Excel","*.xlsx")],
            initialfile=f"طھظ‚ط±ظٹط±_ط§ظ„ط¯ظپط¹ط§طھ_{datetime.now().strftime('%Y%m%d')}.xlsx")
        if not path: return
        try:
            wb = openpyxl.Workbook()
            ws = wb.active; ws.title = "ط§ظ„ط¯ظپط¹ط§طھ ط§ظ„ط´ط§ظ…ظ„ط©"
            ws.sheet_view.rightToLeft = True
            ws.freeze_panes = "F3"

            H  = PatternFill("solid", fgColor="1F4E79")
            CF = PatternFill("solid", fgColor="FCE4D6")
            RF = PatternFill("solid", fgColor="E2EFDA")
            PF = PatternFill("solid", fgColor="E2EFDA")
            LF = PatternFill("solid", fgColor="FCE4D6")
            BF = PatternFill("solid", fgColor="FFF2CC")
            GF = {
                "info": PatternFill("solid", fgColor="2E75B6"),
                "cost": PatternFill("solid", fgColor="C00000"),
                "rev":  PatternFill("solid", fgColor="375623"),
                "net":  PatternFill("solid", fgColor="7030A0"),
                "bird": PatternFill("solid", fgColor="833C00"),
            }
            ctr = Alignment(horizontal="center", vertical="center", wrap_text=True)
            brd = Border(left=Side(style="thin",color="CCCCCC"),right=Side(style="thin",color="CCCCCC"),
                         top=Side(style="thin",color="CCCCCC"),bottom=Side(style="thin",color="CCCCCC"))
            hf  = Font(bold=True, color="FFFFFF", size=9)
            gf  = Font(bold=True, color="FFFFFF", size=10)
            pf  = Font(bold=True, color="375623")
            lf  = Font(bold=True, color="C00000")

            cost_types = db.get_cost_types(active_only=True)
            rev_types  = db.get_revenue_types(active_only=True)
            def col_count(types): return sum(2 if t["has_qty"] else 1 for t in types)
            cc = col_count(cost_types); rc = col_count(rev_types)

            # طµظپ 1 â€” ظ…ط¬ظ…ظˆط¹ط§طھ
            groups = [
                ("ظ…ط¹ظ„ظˆظ…ط§طھ ط§ظ„ط¯ظپط¹ط©",5,"info"),("ط§ظ„طھظƒط§ظ„ظٹظپ ط§ظ„طھط­ظ„ظٹظ„ظٹط©",cc,"cost"),
                ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ",1,"cost"),("ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„طھط­ظ„ظٹظ„ظٹط©",rc,"rev"),
                ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط£ط®ط±ظ‰",1,"rev"),("ط§ظ„ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط±ط¦ظٹط³ظٹط©",4,"rev"),
                ("ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ظˆط§ظ„ظ†طھط§ط¦ط¬",3,"net"),("ط­ط±ظƒط© ط§ظ„ط·ظٹظˆط±",4,"bird")
            ]
            for grp, span, key in groups:
                if span == 0: continue
                col = 1 + sum(s for _,s,_ in groups[:groups.index((grp,span,key))])
                ws.merge_cells(start_row=1,start_column=col,end_row=1,end_column=col+span-1)
                c = ws.cell(1,col,grp); c.font=gf; c.fill=GF[key]; c.alignment=ctr

            # طµظپ 2 â€” ط±ط¤ظˆط³
            hdrs=["ط§ظ„ط¹ظ†ط¨ط±","ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©","طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„","طھط§ط±ظٹط® ط§ظ„ط®ط±ظˆط¬","ط§ظ„ط£ظٹط§ظ…"]
            wdths=[18,14,13,13,7]
            for ct in cost_types:
                if ct["has_qty"]: hdrs.append(f"{ct['name_ar']}\n({ct['unit'] or 'ظƒظ…ظٹط©'})"); wdths.append(11)
                hdrs.append(ct["name_ar"]); wdths.append(max(len(ct["name_ar"])+2,12))
            hdrs.append("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ"); wdths.append(16)
            for rt in rev_types:
                if rt["has_qty"]: hdrs.append(f"{rt['name_ar']}\n({rt['unit'] or 'ظƒظ…ظٹط©'})"); wdths.append(11)
                hdrs.append(rt["name_ar"]); wdths.append(max(len(rt["name_ar"])+2,12))
            hdrs.append("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط£ط®ط±ظ‰"); wdths.append(17)
            hdrs += ["ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط± (ظƒظ…ظٹط©)", "ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط± (ظ‚ظٹظ…ط©)", "ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚ (ظƒظ…ظٹط©)", "ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚ (ظ‚ظٹظ…ط©)"]
            wdths += [15, 15, 15, 15]
            hdrs += ["ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط¹ط§ظ…", "ظ†طھظٹط¬ط© ط§ظ„ط¯ظپط¹ط©", "ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©", "ظ…ط¨ط§ط¹ ط§ظ„ط¹ظ†ط¨ط±", "ظ…ط¨ط§ط¹ ط§ظ„ط³ظˆظ‚", "ط§ظ„ظˆظپظٹط§طھ", "ط§ظ„ط§ط³طھظ‡ظ„ط§ظƒ"]
            wdths += [18, 16, 14, 13, 13, 12, 12]
            for ci,(h,w) in enumerate(zip(hdrs,wdths),1):
                c=ws.cell(2,ci,h); c.font=hf; c.fill=H; c.alignment=ctr
                ws.column_dimensions[get_column_letter(ci)].width=w
            ws.row_dimensions[1].height=22; ws.row_dimensions[2].height=36

            # ط­ط¯ظˆط¯ ط§ظ„ط£ط¹ظ…ط¯ط©
            cs=6; ce=cs+cc; rs=ce+1; re=rs+rc; nc=re+1

            batches=db.fetch_all("SELECT * FROM v_batches ORDER BY warehouse_name, date_in")
            for ri,b in enumerate(batches,3):
                bid=b["id"]; net=b["net_result"] or 0; share=b["share_val"] or 0
                fs=db.fetch_one("SELECT COALESCE(SUM(qty),0) AS q, COALESCE(SUM(total_val),0) AS v FROM farm_sales WHERE batch_id=?",(bid,))
                ms=db.fetch_one("SELECT COALESCE(SUM(qty_sold),0) AS q, COALESCE(SUM(net_val),0) AS v, COALESCE(SUM(deaths),0) AS d FROM market_sales WHERE batch_id=?",(bid,))
                fq=fs["q"] if fs else 0; mq=ms["q"] if ms else 0; md=ms["d"] if ms else 0
                td=(b["total_dead"] or 0)+md; co=b["consumed_birds"] or 0
                bc=db.get_batch_costs(bid); br=db.get_batch_revenues(bid)
                row=[b["warehouse_name"],b["batch_num"] or str(bid),b["date_in"],b["date_out"],b["days"] or 0]
                for ct in cost_types:
                    rec=bc.get(ct["code"],{}); amt=rec.get("amount",0) or (b[ct["code"]] if ct["code"] in b.keys() else 0) or 0
                    if ct["has_qty"]:
                        qty=rec.get("qty",0) or 0
                        if not qty:
                            qk=ct["code"].replace("_val","_qty").replace("_pay","_qty")
                            qty=b[qk] if qk in b.keys() else 0
                        row.append(qty or 0)
                    row.append(amt or 0)
                row.append(b["total_cost"] or 0)
                for rt in rev_types:
                    rec=br.get(rt["code"],{}); amt=rec.get("amount",0) or 0
                    if rt["has_qty"]: row.append(rec.get("qty",0) or 0)
                    row.append(amt or 0)
                f_val = fs["v"] if fs else 0; m_val = ms["v"] if ms else 0
                other_rev = sum(br.get(rt["code"],{}).get("amount",0) for rt in rev_types)
                row.append(other_rev)
                row += [fq, f_val, mq, m_val]
                row.append(b["total_rev"] or 0)
                row += [net, share, fq, mq, td, co]
                for ci,v in enumerate(row,1):
                    c=ws.cell(ri,ci,v); c.alignment=ctr; c.border=brd
                    if ci>5: 
                        c.number_format="#,##0"
                        if ci == nc: # طھظ„ظˆظٹظ† ط®ظ„ظٹط© ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¹ط§ظ…
                            c.fill = PatternFill("solid", fgColor="C6EFCE")
                            c.font = pf
                for ci in range(cs,ce): ws.cell(ri,ci).fill=CF
                ws.cell(ri,ce).fill=PatternFill("solid",fgColor="F4CCCC")
                for ci in range(rs,re): ws.cell(ri,ci).fill=RF
                ws.cell(ri,re).fill=PatternFill("solid",fgColor="DCE6F1") # ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط£ط®ط±ظ‰
                for ci in range(re+1, re+5): ws.cell(ri,ci).fill=PatternFill("solid",fgColor="FFF2CC") # ط§ظ„ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط±ط¦ظٹط³ظٹط©
                ws.cell(ri,nc).fill=PatternFill("solid",fgColor="C6EFCE") # ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط¹ط§ظ…
                ws.cell(ri,nc+1).fill=PF if net>=0 else LF
                ws.cell(ri,nc+1).font=pf if net>=0 else lf
                ws.cell(ri,nc+2).fill=PF if net>=0 else LF
                for ci in range(nc+3,len(row)+1): ws.cell(ri,ci).fill=BF

            # طµظپ ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹط§طھ
            lr=len(batches)+3
            ws.cell(lr,1,"ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ").font=Font(bold=True); ws.cell(lr,1).alignment=ctr
            for ci in [ce,re,nc,nc+1,nc+2,nc+3,nc+4,nc+5]:
                if ci<=len(hdrs):
                    cl=get_column_letter(ci)
                    ws.cell(lr,ci,f"=SUM({cl}3:{cl}{lr-1})")
                    ws.cell(lr,ci).number_format="#,##0"
                    ws.cell(lr,ci).font=Font(bold=True)
                    ws.cell(lr,ci).fill=PatternFill("solid",fgColor="FFFACD")
                    ws.cell(lr,ci).alignment=ctr

            wb.save(path)
            messagebox.showinfo("طھظ… âœ…", f"طھظ… ط§ظ„طھطµط¯ظٹط±!\n{len(batches)} ط¯ظپط¹ط© | {len(hdrs)} ط¹ظ…ظˆط¯\n{path}")
            try: os.startfile(path)
            except: pass
        except PermissionError:
            messagebox.showerror("ط®ط·ط£", f"ط§ظ„ظ…ظ„ظپ ظ…ظپطھظˆط­ ظپظٹ Excel! ط£ط؛ظ„ظ‚ظ‡ ط£ظˆظ„ط§ظ‹.")
        except Exception as ex:
            messagebox.showerror("ط®ط·ط£", f"{type(ex).__name__}: {ex}")

    def _export_pdf_for_batch(self, batch_id, b):
        """طھطµط¯ظٹط± PDF طھطµظپظٹط© â€” ظٹط¹ظ…ظ„ ظ…ط¨ط§ط´ط±ط© ط¨ط¯ظˆظ† ط§ظ„ط§ط¹طھظ…ط§ط¯ ط¹ظ„ظ‰ tree"""
        # ظ†ظڈط¶ظٹظپ ط§ظ„ط¯ظپط¹ط© ظ„ظ„ط¬ط¯ظˆظ„ ظ…ط¤ظ‚طھط§ظ‹ ط¥ظ† ظ„ظ… طھظƒظ† ظ…ظˆط¬ظˆط¯ط© ط«ظ… ظ†ط³طھط¯ط¹ظٹ ط§ظ„ط¯ط§ظ„ط©
        existing = self.tree.exists(str(batch_id))
        if not existing:
            # ط£ط¶ظپ ط³ط·ط±ط§ظ‹ ظ…ط¤ظ‚طھط§ظ‹ ط­طھظ‰ ظٹط¹ظ…ظ„ _selected_id
            b_row = db.fetch_one("SELECT * FROM v_batches WHERE id=?", (batch_id,))
            if b_row:
                net = b_row["net_result"] or 0
                self.tree.insert("", "end", iid=str(batch_id),
                    tags=("profit" if net >= 0 else "loss",),
                    values=(b_row["batch_num"] or str(batch_id), b_row["warehouse_name"],
                            "", b_row["date_in"], b_row["date_out"], "", "", "", "", "", "", ""))
        self.tree.selection_set(str(batch_id))
        self._export_pdf()
        if not existing:
            try: self.tree.delete(str(batch_id))
            except: pass

    def _export_sales_pdf_for_batch(self, batch_id, b):
        self._export_sales_pdf(_batch_id=batch_id)

    def _open_wh_report(self): WarehousesReportWindow(self)
    def _open_analytics(self): AdvancedAnalyticsWindow(self)
    def _open_cost_manager(self): CostTypesManager(self)
    def _open_about(self): AboutWindow(self)
    def _open_settings(self): SystemSettingsWindow(self)
    def _open_onyx_importer(self): OnyxImporterWindow(self)
    def _backup(self): make_backup(); messagebox.showinfo("ظ†ط³ط® ط§ط­طھظٹط§ط·ظٹ", "طھظ… ط­ظپط¸ ط§ظ„ظ†ط³ط®ط© ط§ظ„ط§ط­طھظٹط§ط·ظٹط© ط¨ظ†ط¬ط§ط­")

    # â•گâ•گ ظ…ظٹط²ط© ظ†ظ‚ظ„ ط§ظ„ط¯ظپط¹ط© (Batch Portability) â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _export_batch_full_excel(self, batch_id):
        """طھطµط¯ظٹط± ظƒط§ظپط© ط¨ظٹط§ظ†ط§طھ ط§ظ„ط¯ظپط¹ط© ط¥ظ„ظ‰ ظ…ظ„ظپ ط¥ظƒط³ظ„ ظˆط§ط­ط¯ ظ…طھط¹ط¯ط¯ ط§ظ„طµظپط­ط§طھ"""
        if not HAS_OPENPYXL:
            return messagebox.showerror("ط®ط·ط£", "ظٹط±ط¬ظ‰ طھط«ط¨ظٹطھ openpyxl", parent=self)
            
        b = db.fetch_one("SELECT * FROM v_batches WHERE id=?", (batch_id,))
        if not b: return
        
        b_num = str(b['batch_num'] or b['id']).replace('/', '-')
        path = filedialog.asksaveasfilename(defaultextension=".xlsx",
            filetypes=[("Excel Portability File", "*.xlsx")],
            initialfile=f"ظ†ظ‚ظ„_ط¯ظپط¹ط©_{b_num}.xlsx", parent=self)
        if not path: return
        
        wb = openpyxl.Workbook()
        hdr_fill = PatternFill("solid", fgColor="1F4E79")
        font_white = Font(bold=True, color="FFFFFF")
        center_align = Alignment(horizontal="center")
        
        # 1. ط§ظ„ظˆط±ظ‚ط© ط§ظ„ط¹ط§ظ…ط© (ط§ظ„ط¨ظٹط§ظ†ط§طھ ط§ظ„ط£ط³ط§ط³ظٹط©)
        ws_gen = wb.active; ws_gen.title = "BatchInfo"; ws_gen.sheet_view.rightToLeft = True
        cols_b = [k for k in b.keys() if k not in ['id', 'warehouse_id', 'fy']]
        for ci, h in enumerate(cols_b, 1):
            cell = ws_gen.cell(1, ci, h); cell.fill = hdr_fill; cell.font = font_white
            ws_gen.cell(2, ci, b[h])
            
        # 2. ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط©
        ws_daily = wb.create_sheet("DailyRecords"); ws_daily.sheet_view.rightToLeft = True
        daily = db.fetch_all("SELECT rec_date, day_num, dead_count, feed_kg, water_ltr, notes FROM daily_records WHERE batch_id=? ORDER BY day_num", (batch_id,))
        if daily:
            hdrs = list(daily[0].keys())
            for ci, h in enumerate(hdrs, 1):
                cell = ws_daily.cell(1, ci, h); cell.fill = hdr_fill; cell.font = font_white
            for ri, row in enumerate(daily, 2):
                for ci, h in enumerate(hdrs, 1): ws_daily.cell(ri, ci, row[h])
                
        # 3. ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط±
        ws_fs = wb.create_sheet("FarmSales"); ws_fs.sheet_view.rightToLeft = True
        fs = db.fetch_all("SELECT sale_date, sale_type, customer, qty, price, total_val FROM farm_sales WHERE batch_id=?", (batch_id,))
        if fs:
            hdrs = list(fs[0].keys())
            for ci, h in enumerate(hdrs, 1):
                cell = ws_fs.cell(1, ci, h); cell.fill = hdr_fill; cell.font = font_white
            for ri, row in enumerate(fs, 2):
                for ci, h in enumerate(hdrs, 1): ws_fs.cell(ri, ci, row[h])
                
        # 4. ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚
        ws_ms = wb.create_sheet("MarketSales"); ws_ms.sheet_view.rightToLeft = True
        ms = db.fetch_all("SELECT sale_date, office, qty_sent, deaths, qty_sold, net_val, inv_num FROM market_sales WHERE batch_id=?", (batch_id,))
        if ms:
            hdrs = list(ms[0].keys())
            for ci, h in enumerate(hdrs, 1):
                cell = ws_ms.cell(1, ci, h); cell.fill = hdr_fill; cell.font = font_white
            for ri, row in enumerate(ms, 2):
                for ci, h in enumerate(hdrs, 1): ws_ms.cell(ri, ci, row[h])
                
        # 5. ط§ظ„طھظƒط§ظ„ظٹظپ ط§ظ„ط¥ط¶ط§ظپظٹط©
        ws_c = wb.create_sheet("Costs"); ws_c.sheet_view.rightToLeft = True
        costs = db.fetch_all("SELECT ct.code, bc.qty, bc.amount, bc.notes FROM batch_costs bc JOIN cost_types ct ON bc.cost_type_id=ct.id WHERE bc.batch_id=?", (batch_id,))
        if costs:
            hdrs = ["code", "qty", "amount", "notes"]
            for ci, h in enumerate(hdrs, 1):
                cell = ws_c.cell(1, ci, h); cell.fill = hdr_fill; cell.font = font_white
            for ri, row in enumerate(costs, 2):
                for ci, h in enumerate(hdrs, 1): ws_c.cell(ri, ci, row[h])
                
        # 6. ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط¥ط¶ط§ظپظٹط©
        ws_r = wb.create_sheet("Revenues"); ws_r.sheet_view.rightToLeft = True
        revs = db.fetch_all("SELECT rt.code, br.qty, br.amount, br.notes FROM batch_revenues br JOIN revenue_types rt ON br.revenue_type_id=rt.id WHERE br.batch_id=?", (batch_id,))
        if revs:
            hdrs = ["code", "qty", "amount", "notes"]
            for ci, h in enumerate(hdrs, 1):
                cell = ws_r.cell(1, ci, h); cell.fill = hdr_fill; cell.font = font_white
            for ri, row in enumerate(revs, 2):
                for ci, h in enumerate(hdrs, 1): ws_r.cell(ri, ci, row[h])
                
        for s in wb.worksheets:
            for col in s.columns: s.column_dimensions[col[0].column_letter].width = 15

        try:
            wb.save(path)
            messagebox.showinfo("طھظ… ط§ظ„طھطµط¯ظٹط±", f"طھظ… طھطµط¯ظٹط± ط§ظ„ط¯ظپط¹ط© ط¨ظ†ط¬ط§ط­ ط¥ظ„ظ‰:\n{path}", parent=self)
        except Exception as e:
            messagebox.showerror("ط®ط·ط£", f"ظپط´ظ„ ط§ظ„ط­ظپط¸: {e}", parent=self)

    def _import_batch_full_excel(self):
        """ط§ط³طھظٹط±ط§ط¯ ط¯ظپط¹ط© ظƒط§ظ…ظ„ط© ظ…ظ† ظ…ظ„ظپ ط¥ظƒط³ظ„"""
        if not HAS_OPENPYXL:
            return messagebox.showerror("ط®ط·ط£", "ظٹط±ط¬ظ‰ طھط«ط¨ظٹطھ openpyxl", parent=self)
            
        path = filedialog.askopenfilename(filetypes=[("Excel Portability File", "*.xlsx")], parent=self)
        if not path: return
        
        try:
            wb = openpyxl.load_workbook(path)
            if "BatchInfo" not in wb.sheetnames:
                return messagebox.showerror("ط®ط·ط£", "ط§ظ„ظ…ظ„ظپ ط؛ظٹط± ظ…طھظˆط§ظپظ‚ (طµظپط­ط© BatchInfo ظ…ظپظ‚ظˆط¯ط©)", parent=self)
                
            # 1. ظ‚ط±ط§ط،ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ ط§ظ„ط£ط³ط§ط³ظٹط©
            ws_gen = wb["BatchInfo"]; hdrs_gen = [c.value for c in ws_gen[1]]
            vals_gen = [c.value for c in ws_gen[2]]
            b_data = dict(zip(hdrs_gen, vals_gen))
            
            wh_name = b_data.pop('warehouse_name', 'ظ…ط³طھظˆط¯ط¹ ظ…ط³طھظˆط±ط¯')
            # ط§ظ„ط¨ط­ط« ط¹ظ† ط§ظ„ظ…ط³طھظˆط¯ط¹ ط£ظˆ ط¥ظ†ط´ط§ط¤ظ‡
            wh = db.fetch_one("SELECT id FROM warehouses WHERE name=?", (wh_name,))
            if wh: wh_id = wh['id']
            else: wh_id = db.execute("INSERT INTO warehouses (name) VALUES (?)", (wh_name,))
            
            b_data['warehouse_id'] = wh_id
            b_data.pop('id', None); b_data.pop('fy', None)
            
            # ظ…ط¹ط§ظ„ط¬ط© طھظƒط±ط§ط± ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©
            orig_num = b_data.get('batch_num', '')
            if db.fetch_one("SELECT id FROM batches WHERE batch_num=? AND warehouse_id=?", (orig_num, wh_id)):
                b_data['batch_num'] = f"{orig_num}_ظ…ط³طھظˆط±ط¯_{datetime.now().strftime('%H%M')}"

            with db.get_conn() as conn:
                # ط¥ط¯ط±ط§ط¬ ط§ظ„ط¯ظپط¹ط©
                keys = list(b_data.keys()); placeholders = ",".join(["?"]*len(keys))
                cur = conn.execute(f"INSERT INTO batches ({','.join(keys)}) VALUES ({placeholders})", tuple(b_data.values()))
                new_bid = cur.lastrowid

                # 2. ط§ظ„ط³ط¬ظ„ط§طھ ط§ظ„ظٹظˆظ…ظٹط©
                if "DailyRecords" in wb.sheetnames:
                    ws = wb["DailyRecords"]; hdrs = [c.value for c in ws[1]]
                    for ri in range(2, ws.max_row + 1):
                        row_vals = [c.value for c in ws[ri]]
                        if not any(row_vals): continue
                        d = dict(zip(hdrs, row_vals)); d['batch_id'] = new_bid
                        ks = list(d.keys()); ps = ",".join(["?"]*len(ks))
                        conn.execute(f"INSERT OR IGNORE INTO daily_records ({','.join(ks)}) VALUES ({ps})", tuple(d.values()))

                # 3. ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط±
                if "FarmSales" in wb.sheetnames:
                    ws = wb["FarmSales"]; hdrs = [c.value for c in ws[1]]
                    for ri in range(2, ws.max_row + 1):
                        row_vals = [c.value for c in ws[ri]]
                        if not any(row_vals): continue
                        d = dict(zip(hdrs, row_vals)); d['batch_id'] = new_bid
                        ks = list(d.keys()); ps = ",".join(["?"]*len(ks))
                        conn.execute(f"INSERT INTO farm_sales ({','.join(ks)}) VALUES ({ps})", tuple(d.values()))

                # 4. ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚
                if "MarketSales" in wb.sheetnames:
                    ws = wb["MarketSales"]; hdrs = [c.value for c in ws[1]]
                    for ri in range(2, ws.max_row + 1):
                        row_vals = [c.value for c in ws[ri]]
                        if not any(row_vals): continue
                        d = dict(zip(hdrs, row_vals)); d['batch_id'] = new_bid
                        ks = list(d.keys()); ps = ",".join(["?"]*len(ks))
                        conn.execute(f"INSERT INTO market_sales ({','.join(ks)}) VALUES ({ps})", tuple(d.values()))

                # 5. ط§ظ„طھظƒط§ظ„ظٹظپ ط§ظ„ط¥ط¶ط§ظپظٹط©
                if "Costs" in wb.sheetnames:
                    ws = wb["Costs"]; hdrs = [c.value for c in ws[1]]
                    for ri in range(2, ws.max_row + 1):
                        row_vals = [c.value for c in ws[ri]]
                        if not any(row_vals): continue
                        d = dict(zip(hdrs, row_vals))
                        ct = conn.execute("SELECT id FROM cost_types WHERE code=?", (d['code'],)).fetchone()
                        if ct:
                            conn.execute("INSERT OR REPLACE INTO batch_costs (batch_id, cost_type_id, qty, amount, notes) VALUES (?,?,?,?,?)",
                                         (new_bid, ct['id'], d.get('qty', 0), d.get('amount', 0), d.get('notes', '')))

                # 6. ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط¥ط¶ط§ظپظٹط©
                if "Revenues" in wb.sheetnames:
                    ws = wb["Revenues"]; hdrs = [c.value for c in ws[1]]
                    for ri in range(2, ws.max_row + 1):
                        row_vals = [c.value for c in ws[ri]]
                        if not any(row_vals): continue
                        d = dict(zip(hdrs, row_vals))
                        rt = conn.execute("SELECT id FROM revenue_types WHERE code=?", (d['code'],)).fetchone()
                        if rt:
                            conn.execute("INSERT OR REPLACE INTO batch_revenues (batch_id, revenue_type_id, qty, amount, notes) VALUES (?,?,?,?,?)",
                                         (new_bid, rt['id'], d.get('qty', 0), d.get('amount', 0), d.get('notes', '')))

                conn.commit()
            
            messagebox.showinfo("طھظ… ط§ظ„ط§ط³طھظٹط±ط§ط¯", "طھظ… ط§ط³طھظٹط±ط§ط¯ ط§ظ„ط¯ظپط¹ط© ط¨ظ†ط¬ط§ط­.\nظٹط±ط¬ظ‰ طھط­ط¯ظٹط« ط§ظ„ظ‚ط§ط¦ظ…ط© ظ„ط±ط¤ظٹطھظ‡ط§.", parent=self)
            if hasattr(self, '_load_batches'): self._load_batches()
            
        except Exception as e:
            messagebox.showerror("ط®ط·ط£", f"ظپط´ظ„ ط§ظ„ط§ط³طھظٹط±ط§ط¯: {e}", parent=self)

    def _export_pdf(self):
        if not HAS_FPDF:
            messagebox.showerror("ط®ط·ط£", "ظ…ظƒطھط¨ط© fpdf ط؛ظٹط± ظ…ط«ط¨طھط©.\nظ†ظپظ‘ط°: pip install fpdf2", parent=self)
            return
        batch_id = self._selected_id()
        if not batch_id: return
        batch_row = db.fetch_one("SELECT * FROM v_batches WHERE id=?", (batch_id,))
        if not batch_row: return
        b = dict(batch_row)
        pdf = FPDF()
        pdf.add_page()
        font_path = os.path.join(BASE_DIR, "Amiri-Regular.ttf")
        if not os.path.exists(font_path):
            messagebox.showerror("ط®ط·ط£", "ظ…ظ„ظپ ط§ظ„ط®ط· Amiri-Regular.ttf ط؛ظٹط± ظ…ظˆط¬ظˆط¯!", parent=self)
            return
        pdf.add_font('Arabic', '', font_path, uni=True)
        logo_path = os.path.join(BASE_DIR, 'logo.png')
        if os.path.exists(logo_path):
            pdf.image(logo_path, x=10, y=5, w=30)
            
        curr = db.get_setting("currency", "ط±ظٹط§ظ„")
        company_name = db.get_setting("company_name", "ط´ط±ظƒط© ط¬ظٹط¯ط§ط، ط§ظ„ظˆط·ظ†ظٹط© ظ„ظ„ط¯ظˆط§ط¬ظ†")
        farm_address = db.get_setting("farm_address", "ط§ظ„ظ…ظ…ظ„ظƒط© ط§ظ„ط¹ط±ط¨ظٹط© ط§ظ„ط³ط¹ظˆط¯ظٹط© - ط¬ط¯ط©")
        contact_number = db.get_setting("contact_number", "")
        
        pdf.set_font('Arabic', '', 18)
        pdf.cell(0, 10, prepare_text(company_name), ln=True, align='C')
        pdf.set_font('Arabic', '', 11)
        if farm_address or contact_number:
            addr_str = f"{farm_address}" + (f" | ظ‡ط§طھظپ: {contact_number}" if contact_number else "")
            pdf.cell(0, 6, prepare_text(addr_str), ln=True, align='C')
            
        pdf.ln(1)
        pdf.set_font('Arabic', '', 14)
        b_num = b.get('batch_num') or str(b.get('id', ''))
        title_text = f"طھظ‚ط±ظٹط± ط§ظ„طھطµظپظٹط© ط§ظ„ظ…ط§ظ„ظٹط© â€” ط¯ظپط¹ط© ط±ظ‚ظ… ({b_num}) â€” {b.get('warehouse_name', '')}"
        pdf.cell(0, 8, prepare_text(title_text), ln=True, align='C')
        pdf.set_font('Arabic', '', 11)
        info1 = f"طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„: {b.get('date_in', '')}  |  طھط§ط±ظٹط® ط§ظ„ط®ط±ظˆط¬: {b.get('date_out', '')}  |  ط¹ط¯ط¯ ط§ظ„ط£ظٹط§ظ…: {b.get('days', 0)}  |  ط§ظ„ظƒطھط§ظƒظٹطھ: {int(b.get('chicks') or 0):,}"
        pdf.cell(0, 7, prepare_text(info1), ln=True, align='C')
        info2 = f"ط§ظ„ظ†ط§ظپظ‚: {int(b.get('total_dead') or 0):,} ({(b.get('mort_rate') or 0):.2f}%)  |  ط§ظ„ظ…ط¨ط§ط¹: {int(b.get('total_sold') or 0):,}  |  ظ…طھظˆط³ط· ط§ظ„ط³ط¹ط±: {fmt_num(b.get('avg_price'))} {curr}"
        pdf.cell(0, 7, prepare_text(info2), ln=True, align='C')
        pdf.ln(2)
        
        pdf.set_font('Arabic', '', 12)
        pdf.set_fill_color(31, 78, 121)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(198, 8, prepare_text("ظ…ط·ط§ط¨ظ‚ط© ط­ط±ظƒط© ط§ظ„ط·ظٹظˆط± (ط¨ط§ظ„ط¹ط¯ط¯)"), 1, 1, 'C', True)
        pdf.set_font('Arabic', '', 10)
        pdf.set_text_color(0, 0, 0)
        headers_birds = ["ط§ظ„ظپط§ط±ظ‚ (ظ†ظ‚طµ/ط²ظٹط§ط¯ط©)", "ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظ…ظ†طµط±ظپ", "ط¶ظٹط§ظپط©/ط§ط³طھظ‡ظ„ط§ظƒ", "ظˆظپظٹط§طھ ط§ظ„ط³ظˆظ‚", "ظˆظپظٹط§طھ ط§ظ„ط¹ظ†ط¨ط±", "ظ…ط¨ط§ط¹ ط§ظ„ط³ظˆظ‚", "ظ…ط¨ط§ط¹ ط§ظ„ط¹ظ†ط¨ط±", "ط§ظ„ظƒطھط§ظƒظٹطھ"]
        w_b = [24.75, 24.75, 24.75, 24.75, 24.75, 24.75, 24.75, 24.75]
        pdf.set_fill_color(240, 246, 255)
        for w, h in zip(w_b, headers_birds):
            pdf.cell(w, 8, prepare_text(h), 1, 0, 'C', True)
        pdf.ln()
        f_sales_records = db.fetch_all("SELECT * FROM farm_sales WHERE batch_id=?", (batch_id,))
        f_sold_ajl = 0; f_val_ajl = 0; f_sold_cash = 0; f_val_cash = 0
        for r_obj in f_sales_records:
            r = dict(r_obj)
            stype = r.get('sale_type') or 'ط¢ط¬ظ„'
            if '(ظ†ظ‚ط¯ط§ظ‹)' in str(r.get('customer', '')) and stype == 'ط¢ط¬ظ„': stype = 'ظ†ظ‚ط¯ط§ظ‹'
            if stype == 'ظ†ظ‚ط¯ط§ظ‹':
                f_sold_cash += r.get('qty') or 0; f_val_cash += r.get('total_val') or 0
            else:
                f_sold_ajl += r.get('qty') or 0; f_val_ajl += r.get('total_val') or 0
        f_sold_total = f_sold_ajl + f_sold_cash
        m_sales = db.fetch_one("SELECT SUM(qty_sold) as qs, SUM(deaths) as md FROM market_sales WHERE batch_id=?", (batch_id,))
        m_sold = m_sales['qs'] if m_sales and m_sales['qs'] else 0
        m_dead = m_sales['md'] if m_sales and m_sales['md'] else 0
        chicks = b.get('chicks') or 0; f_dead = b.get('total_dead') or 0; consumed_birds = b.get('consumed_birds') or 0
        total_out = f_sold_total + m_sold + f_dead + m_dead + consumed_birds
        variance = chicks - total_out
        vals_birds = [fmt_num(variance), fmt_num(total_out), fmt_num(consumed_birds), fmt_num(m_dead), fmt_num(f_dead), fmt_num(m_sold), fmt_num(f_sold_total), fmt_num(chicks)]
        for w, v in zip(w_b, vals_birds):
            pdf.cell(w, 8, prepare_text(v), 1, 0, 'C')
        pdf.ln(5)
        pdf.set_font('Arabic', '', 12)
        pdf.set_fill_color(31, 78, 121)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(198, 8, prepare_text("ط­ط±ظƒط© ط§ظ„ط¹ظ„ظپ (ط¨ط§ظ„ظƒظٹط³) - ط§ظ„ط·ظ† = 20 ظƒظٹط³ / ط§ظ„ظƒظٹط³ = 50 ظƒط¬ظ…"), 1, 1, 'C', True)
        pdf.set_font('Arabic', '', 10)
        pdf.set_text_color(0, 0, 0)
        headers_feed = ["ط§ظ„ظپط§ط±ظ‚", "ط§ظ„ط±طµظٹط¯ ط§ظ„ظ…طھط¨ظ‚ظٹ", "ط§ظ„ظ…ط¨ط§ط¹ / ط§ظ„ظ…ظ†ظ‚ظˆظ„", "ط§ظ„ظ…ط³طھظ‡ظ„ظƒ (ظٹظˆظ…ظٹ)", "ط§ظ„ظˆط§ط±ط¯ ظ„ظ„ط¹ظ†ط¨ط±"]
        w_f = [39.6, 39.6, 39.6, 39.6, 39.6]
        pdf.set_fill_color(240, 246, 255)
        for w, h in zip(w_f, headers_feed):
            pdf.cell(w, 8, prepare_text(h), 1, 0, 'C', True)
        pdf.ln()
        feed_in_tons = b.get('feed_qty') or 0
        feed_in_bags = feed_in_tons * 20
        daily = db.fetch_one("SELECT SUM(feed_kg) as fk FROM daily_records WHERE batch_id=?", (batch_id,))
        consumed_kg = daily['fk'] if daily and daily['fk'] else 0
        consumed_bags = consumed_kg / 50
        sold_trans_tons = (b.get('feed_sale_qty') or 0) + (b.get('feed_trans_r_qty') or 0)
        sold_bags = sold_trans_tons * 20
        
        # الحساب الصحيح للمتبقي والفارق
        theoretical_rem = feed_in_bags - consumed_bags - sold_bags
        actual_rem_bags = (b.get('feed_rem_qty') or 0) * 20
        diff_bags = actual_rem_bags - theoretical_rem
        
        vals_feed = [
            f"{'+' if diff_bags > 0 else ''}{fmt_num(diff_bags, 1)}",
            fmt_num(actual_rem_bags, 1),
            fmt_num(sold_bags, 1),
            fmt_num(consumed_bags, 1),
            fmt_num(feed_in_bags, 1)
        ]
        for w, v in zip(w_f, vals_feed):
            pdf.cell(w, 8, prepare_text(v), 1, 0, 'C')
        pdf.ln(5)
        pdf.set_font('Arabic', '', 12)
        pdf.set_fill_color(31, 78, 121)
        pdf.set_text_color(255,255,255)
        pdf.cell(198, 8, prepare_text(f"ط§ظ„ظ…ظ„ط®طµ ط§ظ„ظ…ط§ظ„ظٹ ط§ظ„طھظپطµظٹظ„ظٹ (ط§ظ„طھظƒط§ظ„ظٹظپ ظˆط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط¨ظ€ {curr})"), 1, 1, 'C', True)
        pdf.set_text_color(0,0,0)
        costs = []
        if b.get('chicks'):    costs.append(("ط§ظ„ظƒطھط§ظƒظٹطھ",    b.get('chicks'),      b.get('chick_val')))
        if b.get('feed_val'):  costs.append(("ط§ظ„ط¹ظ„ظپ",        b.get('feed_qty'),    b.get('feed_val')))
        if b.get('feed_trans'): costs.append(("ط£ط¬ظˆط± ظ†ظ‚ظ„ ط¹ظ„ظپ", "", b.get('feed_trans')))
        if b.get('sawdust_val'):costs.append(("ط§ظ„ظ†ط´ط§ط±ط©",     b.get('sawdust_qty'), b.get('sawdust_val')))
        if b.get('gas_val'):   costs.append(("ط§ظ„ط؛ط§ط²",        b.get('gas_qty'),     b.get('gas_val')))
        if b.get('water_val'): costs.append(("ط§ظ„ظ…ط§ط،",        "",                   b.get('water_val')))
        if b.get('drugs_val'): costs.append(("ط§ظ„ط¹ظ„ط§ط¬ط§طھ",     "",                   b.get('drugs_val')))
        if b.get('wh_expenses'):costs.append(("ظ…طµط§ط±ظٹظپ ط¹ظ†ط¨ط±","",                   b.get('wh_expenses')))
        if b.get('house_exp'): costs.append(("ظ…طµط§ط±ظٹظپ ط¨ظٹطھ",  "",                   b.get('house_exp')))
        if b.get('breeders_pay'):costs.append(("ط£ط¬ظˆط± ظ…ط±ط¨ظٹظٹظ†","",                  b.get('breeders_pay')))
        if b.get('qat_pay'):   costs.append(("ظ‚ط§طھ ظ…ط±ط¨ظٹظٹظ†",   "",                   b.get('qat_pay')))
        if b.get('rent_val'):  costs.append(("ط¥ظٹط¬ط§ط± ط¹ظ†ط¨ط±",   "",                   b.get('rent_val')))
        if b.get('light_val'): costs.append(("ط¥ط¶ط§ط،ط©",        "",                   b.get('light_val')))
        sup_tot = (b.get('sup_wh_pay') or 0) + (b.get('sup_co_pay') or 0) + (b.get('sup_sale_pay') or 0)
        if sup_tot: costs.append(("ط¥ط´ط±ط§ظپ ظˆطھط³ظˆظٹظ‚", "", sup_tot))
        if b.get('admin_val'): costs.append(("ط¥ط¯ط§ط±ط© ظˆط­ط³ط§ط¨ط§طھ","",                  b.get('admin_val')))
        if b.get('vaccine_pay'):costs.append(("ظ„ظ‚ط§ط­ط§طھ",       "",                  b.get('vaccine_pay')))
        oth_tot = (b.get('delivery_val') or 0) + (b.get('mixing_val') or 0) + (b.get('wash_val') or 0) + (b.get('other_costs') or 0)
        if oth_tot: costs.append(("ظ…طµط§ط±ظٹظپ ط£ط®ط±ظ‰ ظ…طھظ†ظˆط¹ط©", "", oth_tot))
        revs = []
        if f_sold_ajl > 0: revs.append(("ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط± (ط¢ط¬ظ„)", f_sold_ajl, f_val_ajl))
        if f_sold_cash > 0: revs.append(("ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط± (ظ†ظ‚ط¯ظٹ)", f_sold_cash, f_val_cash))
        if m_sold > 0: revs.append(("ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚",  m_sold, (b.get('mkt_val') or 0)))
        if b.get('offal_val'): revs.append(("ظ…ط¨ظٹط¹ط§طھ ط°ط¨ظٹظ„", "", b.get('offal_val')))
        fs_qty = b.get('feed_sale_qty') or 0; fs_val = b.get('feed_sale') or 0
        if fs_qty or fs_val: revs.append(("مبيعات علف", fs_qty * 20 if fs_qty else "", fs_val))
        ft_qty = b.get('feed_trans_r_qty') or 0; ft_val = b.get('feed_trans_r') or 0
        if ft_qty or ft_val: revs.append(("علف منقول لعنابر", ft_qty * 20 if ft_qty else "", ft_val))
        fr_qty = b.get('feed_rem_qty') or 0; fr_val = b.get('feed_rem_val') or 0
        if fr_qty or fr_val: revs.append(("علف متبقي", fr_qty * 20 if fr_qty else "", fr_val))
        if b.get('drug_return'): revs.append(("ظ…ط±طھط¬ط¹ ط¹ظ„ط§ط¬ط§طھ", "", b.get('drug_return')))
        if b.get('gas_return'): revs.append(("ظ†ظ‚ظ„ ط؛ط§ط²/ظ†ط´ط§ط±ط©", "", b.get('gas_return')))
        max_len = max(len(costs), len(revs), 1)
        costs += [("", "", "")] * (max_len - len(costs))
        revs  += [("", "", "")] * (max_len - len(revs))
        pdf.set_font('Arabic', '', 10)
        pdf.set_fill_color(31, 78, 121)
        pdf.set_text_color(255,255,255)
        pdf.cell(27, 8, prepare_text("ط§ظ„ظ‚ظٹظ…ط©"), 1, 0, 'C', True)
        pdf.cell(22, 8, prepare_text("ط§ظ„ظƒظ…ظٹط©"), 1, 0, 'C', True)
        pdf.cell(50, 8, prepare_text("ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ"), 1, 0, 'C', True)
        pdf.cell(27, 8, prepare_text("ط§ظ„ظ‚ظٹظ…ط©"), 1, 0, 'C', True)
        pdf.cell(22, 8, prepare_text("ط§ظ„ظƒظ…ظٹط©"), 1, 0, 'C', True)
        pdf.cell(50, 8, prepare_text("ط§ظ„طھظƒط§ظ„ظٹظپ"), 1, 1, 'C', True)
        pdf.set_text_color(0,0,0)
        for i in range(max_len):
            r_name, r_qty, r_val = revs[i]; c_name, c_qty, c_val = costs[i]
            fill = (i % 2 == 0)
            if fill: pdf.set_fill_color(240,246,255)
            else: pdf.set_fill_color(255,255,255)
            pdf.cell(27, 7, prepare_text(fmt_num(r_val) if r_val else ""), 1, 0, 'C', fill)
            pdf.cell(22, 7, prepare_text(fmt_num(r_qty) if r_qty else ""), 1, 0, 'C', fill)
            pdf.cell(50, 7, prepare_text(r_name), 1, 0, 'R', fill)
            pdf.cell(27, 7, prepare_text(fmt_num(c_val) if c_val else ""), 1, 0, 'C', fill)
            pdf.cell(22, 7, prepare_text(fmt_num(c_qty) if c_qty else ""), 1, 0, 'C', fill)
            pdf.cell(50, 7, prepare_text(c_name), 1, 1, 'R', fill)
        pdf.ln(2)
        def draw_row(label, value, bg=(240,240,240), fg=(0,0,0)):
            pdf.set_fill_color(*bg); pdf.set_text_color(*fg)
            pdf.cell(27, 8, prepare_text(fmt_num(value)), 1, 0, 'C', True)
            pdf.cell(171, 8, prepare_text(label), 1, 1, 'R', True)
            pdf.set_text_color(0,0,0)
        # ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ طھط­طھ ط¹ظ…ظˆط¯ ط§ظ„طھظƒط§ظ„ظٹظپ ظˆط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ طھط­طھ ط¹ظ…ظˆط¯ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ â€” ط³ط·ط± ظˆط§ط­ط¯
        # ظ‡ظٹظƒظ„ ط§ظ„ط¬ط¯ظˆظ„: [27ظ‚ظٹظ…ط©_ط¥ظٹط±][22ظƒظ…ظٹط©_ط¥ظٹط±][50ط§ط³ظ…_ط¥ظٹط±][27ظ‚ظٹظ…ط©_طھظƒظ„][22ظƒظ…ظٹط©_طھظƒظ„][50ط§ط³ظ…_طھظƒظ„] = 198
        pdf.set_font('Arabic', '', 10)
        pdf.set_fill_color(226,239,218); pdf.set_text_color(39,104,10)
        pdf.cell(27, 8, prepare_text(fmt_num(b.get("total_rev") or 0)), 1, 0, 'C', True)
        pdf.cell(72, 8, prepare_text("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ"), 1, 0, 'R', True)
        pdf.set_fill_color(252,228,214); pdf.set_text_color(192,0,0)
        pdf.cell(27, 8, prepare_text(fmt_num(b.get("total_cost") or 0)), 1, 0, 'C', True)
        pdf.cell(72, 8, prepare_text("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ"), 1, 1, 'R', True)
        pdf.set_text_color(0,0,0)
        net = b.get("net_result") or 0
        net_bg = (226,239,218) if net >= 0 else (252,228,214)
        net_fg = (39,104,10) if net >= 0 else (192,0,0)
        w_status = "ط±ط¨ط­" if net >= 0 else "ط®ط³ط§ط±ط©"
        # ط§ظ„طھظپظ‚ظٹط· (ط§ظ„طھط­ظˆظٹظ„ ظ„ظ…ط¨ظ„ط؛ ظ†طµظٹ)
        words = num_to_words_ar(net)
        label = f"ظ†طھظٹط¬ط© ط§ظ„ط¯ظپط¹ط© ({w_status}) â€” ظپظ‚ط·: {words} {curr}"
        draw_row(label, abs(net), net_bg, net_fg)
        # ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط© ظˆظ†طµظٹط¨ ط§ظ„ط´ط±ظٹظƒ ظپظٹ ط³ط·ط± ظˆط§ط­ط¯ ظ…ظ‚ط³ظ‘ظ… ط¨ط§ظ„طھط³ط§ظˆظٹ
        pct = b.get('share_pct') or 65
        share_v = b.get("share_val") or 0
        partner_pct = 100 - int(pct)
        partner_v = net - share_v
        p_name = b.get("partner_name", "")
        p_str = f" ({p_name})" if p_name else ""
        pdf.set_font('Arabic', '', 10)
        pdf.set_fill_color(255,242,204); pdf.set_text_color(191,144,0)
        pdf.cell(27, 8, prepare_text(fmt_num(share_v)),   1, 0, 'C', True)
        pdf.cell(72, 8, prepare_text(f"ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط© ({int(pct)}%)"), 1, 0, 'R', True)
        pdf.cell(27, 8, prepare_text(fmt_num(partner_v)), 1, 0, 'C', True)
        pdf.cell(72, 8, prepare_text(f"ظ†طµظٹط¨ ط§ظ„ط´ط±ظٹظƒ{p_str} ({partner_pct}%)"), 1, 1, 'R', True)
        pdf.set_text_color(0,0,0)
        raw_notes = b.get("notes", "")
        if raw_notes:
            pdf.ln(2)
            pdf.set_font('Arabic', '', 10)
            pdf.set_text_color(50, 50, 50)
            pdf.cell(0, 6, prepare_text("ظ…ظ„ط§ط­ط¸ط§طھ ط§ظ„ط¯ظپط¹ط© ط§ظ„ط¥ط¶ط§ظپظٹط©:"), ln=True, align='R')
            pdf.set_font('Arabic', '', 9)
            pdf.multi_cell(0, 5, prepare_text(raw_notes), align='R')
        # â”€â”€ ط§ظ„طھظˆط§ظ‚ظٹط¹: ط¨ط¯ظˆظ† ط¬ط¯ظˆظ„طŒ ط®ط· طµط؛ظٹط±طŒ ظ…ط¨ط§ط´ط±ط© ظپظٹ ظ†ظپط³ ط§ظ„طµظپط­ط© â”€â”€
        pdf.ln(3)
        mgr_name = db.get_setting("manager_name", "")
        fin_name = db.get_setting("finance_name", "")
        aud_name = db.get_setting("auditor_name", "")
        pdf.set_font('Arabic', '', 8)
        pdf.set_text_color(60, 60, 60)
        pdf.cell(47.5, 5, prepare_text("ط§ظ„ظ…ط¯ظٹط± ط§ظ„ط¹ط§ظ…"), 0, 0, 'C')
        pdf.cell(47.5, 5, prepare_text("ط§ظ„ظ…ط¯ظٹط± ط§ظ„ظ…ط§ظ„ظٹ"), 0, 0, 'C')
        pdf.cell(47.5, 5, prepare_text("ط§ظ„ظ…ط±ط§ط¬ط¹"), 0, 0, 'C')
        pdf.cell(47.5, 5, prepare_text("ط§ظ„ظ…ط­ط§ط³ط¨"), 0, 1, 'C')
        pdf.set_font('Arabic', '', 7)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(47.5, 4, prepare_text(mgr_name), 0, 0, 'C')
        pdf.cell(47.5, 4, prepare_text(fin_name), 0, 0, 'C')
        pdf.cell(47.5, 4, prepare_text(aud_name), 0, 0, 'C')
        pdf.cell(47.5, 4, prepare_text(""), 0, 1, 'C')
        pdf.set_text_color(0, 0, 0)
        pdf.ln(1)
        # ط®ط· ظپط§طµظ„ ط±ظپظٹط¹ طھط­طھ ط§ظ„ط£ط³ظ…ط§ط،
        pdf.set_draw_color(180, 180, 180)
        x = pdf.get_x(); y = pdf.get_y()
        for i in range(4):
            pdf.line(10 + i*47.5 + 4, y, 10 + i*47.5 + 43.5, y)
        pdf.set_draw_color(0, 0, 0)
        # â”€â”€ طھط°ظٹظٹظ„ ط§ظ„ظ…ط·ظˆظ‘ط± â”€â”€
        pdf.set_y(-10)
        pdf.set_font("Arabic", "", 7)
        pdf.set_text_color(160, 160, 160)
        pdf.cell(0, 5, "Developed & Engineered by: Eng. Saleem Homi  |  Tel: 770199865", 0, 0, 'C')
        pdf.set_text_color(0, 0, 0)
        save_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF","*.pdf")], initialfile=f"طھطµظپظٹط©_{b.get('warehouse_name', '')}_ط¯ظپط¹ط©_{b_num}.pdf", title="ط­ظپط¸ طھظ‚ط±ظٹط± PDF", parent=self)
        if save_path:
            pdf.output(save_path)
            messagebox.showinfo("طھظ…", "طھظ… طھطµط¯ظٹط± طھظ‚ط±ظٹط± ط§ظ„طھطµظپظٹط© ط¨ظ†ط¬ط§ط­!", parent=self)
            try: os.startfile(save_path)
            except: pass


    def _export_sales_pdf(self, _batch_id=None):
        if not HAS_FPDF:
            messagebox.showerror("ط®ط·ط£", "ظ…ظƒطھط¨ط© fpdf ط؛ظٹط± ظ…ط«ط¨طھط©.\nظ†ظپظ‘ط°: pip install fpdf2", parent=self)
            return
        if _batch_id:
            batch_id = _batch_id
        else:
            batch_id = self._selected_id()
            if not batch_id: return
        batch_row = db.fetch_one("SELECT * FROM v_batches WHERE id=?", (batch_id,))
        if not batch_row: return
        b = dict(batch_row)
        font_path = os.path.join(BASE_DIR, "Amiri-Regular.ttf")
        if not os.path.exists(font_path):
            messagebox.showerror("ط®ط·ط£", "ظ…ظ„ظپ ط§ظ„ط®ط· Amiri-Regular.ttf ط؛ظٹط± ظ…ظˆط¬ظˆط¯!", parent=self)
            return
        
        # ط¥ط¹ط¯ط§ط¯ط§طھ ط§ظ„طھط±ظˆظٹط³ط© ظˆط§ظ„ط¹ظ…ظ„ط©
        curr = db.get_setting("currency", "ط±ظٹط§ظ„")
        company_name = db.get_setting("company_name", "ط´ط±ظƒط© ط¢ظپط§ظ‚ ط§ظ„ط±ظٹظپ ظ„ظ„ط¯ظˆط§ط¬ظ†")
        farm_address = db.get_setting("farm_address", "")
        contact_number = db.get_setting("contact_number", "")
        
        pdf = FPDF(orientation="L", unit="mm", format="A4")
        pdf.set_margins(left=10, top=5, right=10)
        pdf.add_page()
        pdf.add_font("Arabic", "", font_path, uni=True)
        
        b_num = b.get("batch_num") or str(b.get("id",""))
        wh    = b.get("warehouse_name","")
        
        # â”€â”€ ط§ظ„طھط±ظˆظٹط³ط© â”€â”€
        pdf.set_font("Arabic","",16)
        pdf.cell(0,10,prepare_text(f"{company_name} - طھظ‚ط±ظٹط± ط§ظ„ظ…ط¨ظٹط¹ط§طھ ط§ظ„طھط­ظ„ظٹظ„ظٹ ط§ظ„ط´ط§ظ…ظ„"),ln=True,align="C")
        pdf.set_font("Arabic","",11)
        if farm_address or contact_number:
            addr_str = f"{farm_address}" + (f" | ظ‡ط§طھظپ: {contact_number}" if contact_number else "")
            pdf.cell(0, 6, prepare_text(addr_str), ln=True, align='C')
        pdf.ln(1)
        pdf.set_font("Arabic","",12)
        pdf.cell(0,7,prepare_text(f"ط§ظ„ط¹ظ†ط¨ط±: {wh}  |  ط§ظ„ط¯ظپط¹ط©: {b_num}  |  ظ…ظ†: {b.get('date_in','')} ط¥ظ„ظ‰: {b.get('date_out','')}"),ln=True,align="C")
        pdf.ln(2)

        # ط¯ظˆط§ظ„ ظ…ط³ط§ط¹ط¯ط© ظ„ظ„ط±ط³ظ…
        def draw_hdr(txt, r, g, bl):
            pdf.set_fill_color(r, g, bl); pdf.set_text_color(255, 255, 255)
            pdf.set_font("Arabic","",12)
            pdf.cell(0, 8, prepare_text(txt), 1, 1, "C", True)
            pdf.set_text_color(0, 0, 0)

        def th(pdf, cols, widths, fill=(220, 230, 245)):
            pdf.set_fill_color(*fill); pdf.set_font("Arabic","",9)
            for w, h in zip(widths, cols):
                pdf.cell(w, 7, prepare_text(h), 1, 0, "C", True)
            pdf.ln()

        def td(pdf, vals, widths, fill=False, fc=(245, 248, 255)):
            pdf.set_font("Arabic","",9)
            if fill: pdf.set_fill_color(*fc)
            for w, v in zip(widths, vals):
                pdf.cell(w, 6, prepare_text(str(v)), 1, 0, "C", fill)
            pdf.ln()

        PW = 277  # ط¹ط±ط¶ ط§ظ„طµظپط­ط© ط§ظ„طµط§ظپظٹ

        # â”€â”€ ط¬ظ„ط¨ ظˆطھطµظ†ظٹظپ ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط± â”€â”€
        all_farm = db.fetch_all("SELECT * FROM farm_sales WHERE batch_id=? ORDER BY sale_date", (batch_id,))
        farm_cash = []; farm_ajl = []
        for s_row in all_farm:
            s_dict = dict(s_row)
            stype = s_dict.get('sale_type') or 'ط¢ط¬ظ„'
            # طھظˆط­ظٹط¯ ط§ظ„ظ…ظ†ط·ظ‚: (ظ†ظ‚ط¯ط§ظ‹) ظپظٹ ط§ط³ظ… ط§ظ„ط¹ظ…ظٹظ„ ظٹط­ظˆظ„ظ‡ط§ ظ„ظƒط§ط´
            if '(ظ†ظ‚ط¯ط§ظ‹)' in str(s_dict.get('customer', '')) and stype == 'ط¢ط¬ظ„':
                stype = 'ظ†ظ‚ط¯ط§ظ‹'
            
            if stype == 'ظ†ظ‚ط¯ط§ظ‹': farm_cash.append(s_dict)
            else: farm_ajl.append(s_dict)

        # â”€â”€ أولاً: مبيعات العنبر (آجل) â”€â”€
        draw_hdr("أولاً: مبيعات العنبر — آجل", 39, 104, 10)
        ww = [25, 22, 60, 30, 30, 25, 30, 55]
        if farm_ajl:
            th(pdf, ["تاريخ", "النوع", "اسم العميل", "رقم الفاتورة", "سند الإخراج", "الكمية", "السعر", "الإجمالي"], ww)
            tot_q = 0; tot_v = 0
            for i, s in enumerate(farm_ajl):
                td(pdf, [s.get("sale_date", ""), "آجل", s["customer"] or "",
                         s.get("inv_num", "") or "", s.get("deliv_num", "") or "",
                         f"{s['qty']:,}", f"{s['price']:,.2f}", f"{s['total_val']:,.0f}"], ww, (i % 2 == 0))
                tot_q += s["qty"]; tot_v += s["total_val"]
            pdf.set_fill_color(226, 239, 218); pdf.set_font("Arabic","",10)
            pdf.cell(PW - 55, 7, prepare_text(f"مجموع الآجل: {tot_q:,} طائر"), 1, 0, "R", True)
            pdf.cell(55, 7, prepare_text(f"{tot_v:,.0f} {curr}"), 1, 1, "C", True)
        else:
            pdf.set_font("Arabic","", 9); pdf.cell(PW, 7, prepare_text("ظ„ط§ طھظˆط¬ط¯ ظ…ط¨ظٹط¹ط§طھ ط¢ط¬ظ„ط©"), 1, 1, "C")
        pdf.ln(3)

        # â”€â”€ ثانياً: مبيعات العنبر (نقداً) â”€â”€
        draw_hdr("ثانياً: مبيعات العنبر — نقداً", 31, 78, 121)
        if farm_cash:
            th(pdf, ["تاريخ", "النوع", "اسم العميل", "رقم الفاتورة", "سند الإخراج", "الكمية", "السعر", "الإجمالي"], ww)
            tot_q = 0; tot_v = 0
            for i, s in enumerate(farm_cash):
                td(pdf, [s.get("sale_date", ""), "نقداً", s["customer"] or "",
                         s.get("inv_num", "") or "", s.get("deliv_num", "") or "",
                         f"{s['qty']:,}", f"{s['price']:,.2f}", f"{s['total_val']:,.0f}"], ww, (i % 2 == 0))
                tot_q += s["qty"]; tot_v += s["total_val"]
            pdf.set_fill_color(226, 239, 218); pdf.set_font("Arabic","",10)
            pdf.cell(PW - 55, 7, prepare_text(f"مجموع النقدي: {tot_q:,} طائر"), 1, 0, "R", True)
            pdf.cell(55, 7, prepare_text(f"{tot_v:,.0f} {curr}"), 1, 1, "C", True)
        else:
            pdf.set_font("Arabic","", 9); pdf.cell(PW, 7, prepare_text("ظ„ط§ طھظˆط¬ط¯ ظ…ط¨ظٹط¹ط§طھ ظ†ظ‚ط¯ظٹط©"), 1, 1, "C")
        pdf.ln(3)

        # â”€â”€ ط«ط§ظ„ط«ط§ظ‹: ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚ (ط§ظ„ظ…ظƒط§طھط¨) â”€â”€
        draw_hdr("ط«ط§ظ„ط«ط§ظ‹: ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚ (ط§ظ„ظ…ظƒط§طھط¨) â€” طھط­ظ„ظٹظ„ظٹ", 191, 144, 0)
        mkt = db.fetch_all("SELECT * FROM market_sales WHERE batch_id=? ORDER BY sale_date", (batch_id,))
        if mkt:
            ww_mkt = [35, 82, 30, 28, 30, 42, 30]
            th(pdf, ["طھط§ط±ظٹط® ط§ظ„ط¨ظٹط¹", "ظ…ظƒطھط¨ ط§ظ„طھط³ظˆظٹظ‚", "ط§ظ„ظ…ط±ط³ظ„", "ط§ظ„ظˆظپظٹط§طھ", "ط§ظ„ظ…ط¨ط§ط¹", "طµط§ظپظٹ ط§ظ„ظپط§طھظˆط±ط©", "ط±ظ‚ظ… ط§ظ„ظپط§طھظˆط±ط©"], ww_mkt)
            tot_sent = 0; tot_dead = 0; tot_sold = 0; tot_val = 0
            for i, s in enumerate(mkt):
                td(pdf, [s.get("sale_date", ""), s["office"] or "",
                         f"{s['qty_sent']:,}", f"{s['deaths']:,}", f"{s['qty_sold']:,}",
                         f"{s['net_val']:,.0f}", s.get("inv_num", "")], ww_mkt, (i % 2 == 0))
                tot_sent += s["qty_sent"]; tot_dead += s["deaths"]; tot_sold += s["qty_sold"]; tot_val += s["net_val"]
            pdf.set_fill_color(255, 242, 204); pdf.set_font("Arabic","",10)
            pdf.cell(35 + 82, 7, prepare_text("ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ"), 1, 0, "R", True)
            pdf.cell(30, 7, prepare_text(f"{tot_sent:,}"), 1, 0, "C", True)
            pdf.cell(28, 7, prepare_text(f"{tot_dead:,}"), 1, 0, "C", True)
            pdf.cell(30, 7, prepare_text(f"{tot_sold:,}"), 1, 0, "C", True)
            pdf.cell(42, 7, prepare_text(f"{tot_val:,.0f}"), 1, 0, "C", True)
            pdf.cell(30, 7, prepare_text(""), 1, 1, "C", True)
        else:
            pdf.set_font("Arabic","", 9); pdf.cell(PW, 7, prepare_text("ظ„ط§ طھظˆط¬ط¯ ظ…ط¨ظٹط¹ط§طھ ط³ظˆظ‚"), 1, 1, "C")
        pdf.ln(3)

        # â”€â”€ ط±ط§ط¨ط¹ط§ظ‹: ط¥ظٹط±ط§ط¯ط§طھ ط£ط®ط±ظ‰ (ط¹ظ„ظپطŒ ط°ط¨ظٹظ„طŒ ظ…ط±طھط¬ط¹ط§طھ) â”€â”€
        draw_hdr("ط±ط§ط¨ط¹ط§ظ‹: ط¥ظٹط±ط§ط¯ط§طھ ظ…طھظ†ظˆط¹ط© (ط¹ظ„ظپطŒ ط°ط¨ظٹظ„طŒ ظˆظ…ط±طھط¬ط¹ط§طھ)", 83, 141, 213)
        other_revs = db.get_batch_revenues(batch_id)
        other_rev_list = []
        for code, r in other_revs.items():
            if r["amount"] > 0 or r["qty"] > 0:
                other_rev_list.append(r)
        
        if other_rev_list:
            ww_oth = [130, 47, 40, 60]
            th(pdf, ["ط¨ظ†ط¯ ط§ظ„ط¥ظٹط±ط§ط¯", "ط§ظ„ظƒظ…ظٹط©", "ط§ظ„ظˆط­ط¯ط©", "ط§ظ„ظ‚ظٹظ…ط© ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹط©"], ww_oth, (230, 240, 255))
            tot_oth_v = 0
            for i, r in enumerate(other_rev_list):
                disp_qty = r["qty"]
                if r["unit"] == "كيس":
                    disp_qty = r["qty"] * 20
                td(pdf, [r["name_ar"], fmt_num(disp_qty, 1), r["unit"] or "â€”", f"{r['amount']:,.0f} {curr}"], ww_oth, (i % 2 == 0))
                tot_oth_v += r["amount"]
            pdf.set_fill_color(226, 239, 218); pdf.set_font("Arabic","",10)
            pdf.cell(PW - 60, 7, prepare_text(f"ظ…ط¬ظ…ظˆط¹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط£ط®ط±ظ‰:"), 1, 0, "R", True)
            pdf.cell(60, 7, prepare_text(f"{tot_oth_v:,.0f} {curr}"), 1, 1, "C", True)
        else:
            pdf.set_font("Arabic","", 9); pdf.cell(PW, 7, prepare_text("ظ„ط§ طھظˆط¬ط¯ ط¥ظٹط±ط§ط¯ط§طھ ط£ط®ط±ظ‰ ظ…ط³ط¬ظ„ط©"), 1, 1, "C")
        pdf.ln(4)

        # â”€â”€ ط§ظ„ظ…ظ„ط®طµ ط§ظ„ظ†ظ‡ط§ط¦ظٹ ظ„ظ„ظ…ط¨ظٹط¹ط§طھ â”€â”€
        all_farm_q = sum(s["qty"] for s in farm_ajl + farm_cash)
        all_farm_v = sum(s["total_val"] for s in farm_ajl + farm_cash)
        mkt_sold_q = sum(s["qty_sold"] for s in (mkt or []))
        mkt_val    = sum(s["net_val"] for s in (mkt or []))
        total_birds = all_farm_q + mkt_sold_q
        grand_total_rev = all_farm_v + mkt_val + sum(r["amount"] for r in other_rev_list)

        pdf.set_fill_color(31, 78, 121); pdf.set_text_color(255, 255, 255)
        pdf.set_font("Arabic","", 11)
        pdf.cell(0, 8, prepare_text("ط§ظ„ظ…ظ„ط®طµ ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ ظ„ظƒط§ظپط© ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط¯ظپط¹ط©"), 1, 1, "C", True)
        pdf.set_text_color(0, 0, 0); pdf.set_font("Arabic","", 10)
        
        summary_rows = [
            ("ط¥ط¬ظ…ط§ظ„ظٹ ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط± (ط¢ط¬ظ„ + ظ†ظ‚ط¯)", f"{all_farm_q:,} ط·ط§ط¦ط±", f"{all_farm_v:,.0f} {curr}"),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚ (ظ…ظƒط§طھط¨)", f"{mkt_sold_q:,} ط·ط§ط¦ط±", f"{mkt_val:,.0f} {curr}"),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط£ط®ط±ظ‰ (ط¹ظ„ظپ/ط°ط¨ظٹظ„/ظ…ط±طھط¬ط¹ط§طھ)", "â€”", f"{sum(r['amount'] for r in other_rev_list):,.0f} {curr}"),
            ("ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¹ط§ظ… ظ„ظ„ط¥ظٹط±ط§ط¯ط§طھ", f"{total_birds:,} ط·ط§ط¦ط±", f"{grand_total_rev:,.0f} {curr}")
        ]
        
        for i, (lbl, qty, val) in enumerate(summary_rows):
            is_last = (i == len(summary_rows)-1)
            pdf.set_font("Arabic", "", 11 if is_last else 10)
            if is_last:
                pdf.set_fill_color(31, 78, 121); pdf.set_text_color(255, 255, 255)
            elif i % 2 == 0:
                pdf.set_fill_color(240, 246, 255); pdf.set_text_color(0, 0, 0)
            else:
                pdf.set_fill_color(226, 239, 218); pdf.set_text_color(0, 0, 0)
                
            # PW=277: label(130) qty(77) val(70)
            pdf.cell(130, 8, prepare_text(lbl), 1, 0, "R", True)
            pdf.cell(77, 8, prepare_text(qty), 1, 0, "C", True)
            pdf.cell(70, 8, prepare_text(val), 1, 1, "C", True)
        
        pdf.set_text_color(0, 0, 0)
        # â”€â”€ طھط°ظٹظٹظ„ ط§ظ„ظ…ط·ظˆظ‘ط± â”€â”€
        pdf.set_y(-10)
        pdf.set_font("Arabic", "", 7)
        pdf.set_text_color(160, 160, 160)
        pdf.cell(0, 5, "Developed & Engineered by: Eng. Saleem Homi  |  Tel: 770199865", 0, 0, 'C')
        pdf.set_text_color(0, 0, 0)

        save_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF","*.pdf")],
            initialfile=f"طھظ‚ط±ظٹط±_ظ…ط¨ظٹط¹ط§طھ_{wh}_ط¯ظپط¹ط©_{b_num.replace('/', '-') if b_num else 'unknown'}.pdf", title="ط­ظپط¸ طھظ‚ط±ظٹط± ط§ظ„ظ…ط¨ظٹط¹ط§طھ", parent=self)
        if save_path:
            pdf.output(save_path)
            messagebox.showinfo("طھظ…", "طھظ… طھطµط¯ظٹط± طھظ‚ط±ظٹط± ط§ظ„ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط´ط§ظ…ظ„ ط¨ظ†ط¬ط§ط­!", parent=self)
            try: os.startfile(save_path)
            except: pass

