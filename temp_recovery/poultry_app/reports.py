from .core import *

class DashboardWindow(ToplevelBase):
    def __init__(self, master):
        super().__init__(master)
        self.title("ظ„ظˆط­ط© ط§ظ„ظ‚ظٹط§ط³ ظˆط§ظ„ط±ط³ظˆظ… ط§ظ„ط¨ظٹط§ظ†ظٹط© (Dashboard)")
        self.geometry("1100x650")
        center_window(self)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.grab_set(); self._build()

    def _build(self):
        hdr = UIFrame(self, bg=CLR["header"], pady=10); hdr.pack(fill="x")
        UILabel(hdr, text="ًں“ˆ ظ„ظˆط­ط© ط§ظ„ظ‚ظٹط§ط³ ط§ظ„طھظپط§ط¹ظ„ظٹط© (Dashboard)", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)

        if not HAS_MATPLOTLIB: return UILabel(self, text="ظ…ظƒطھط¨ط© ط§ظ„ط±ط³ظˆظ… ط§ظ„ط¨ظٹط§ظ†ظٹط© (matplotlib) ط؛ظٹط± ظ…ط«ط¨طھط©", font=FT_HEADER, fg="red").pack(pady=50)

        batches = db.fetch_all("SELECT * FROM v_batches ORDER BY date_in ASC")
        if not batches: return UILabel(self, text="ظ„ط§ طھظˆط¬ط¯ ط¨ظٹط§ظ†ط§طھ ظƒط§ظپظٹط© ظ„ط¹ط±ط¶ ط§ظ„ط±ط³ظˆظ… ط§ظ„ط¨ظٹط§ظ†ظٹط©.", font=FT_HEADER).pack(pady=50)

        labels = [f"ط¯ظپط¹ط© {b['batch_num'] or b['id']}" for b in batches]; nets = [b['net_result'] or 0 for b in batches]; morts = [b['mort_rate'] or 0 for b in batches]
        colors = [CLR["profit"] if n >= 0 else CLR["loss"] for n in nets]

        fig = Figure(figsize=(12, 5), dpi=100); fig.patch.set_facecolor(CLR["bg"])
        ax1 = fig.add_subplot(121)
        ax1.bar(labels, nets, color=colors); ax1.set_title(prepare_text("طµط§ظپظٹ ط§ظ„ط£ط±ط¨ط§ط­ ظˆط§ظ„ط®ط³ط§ط¦ط± ظ„ظƒظ„ ط¯ظپط¹ط©"), fontsize=14, pad=10); ax1.axhline(0, color='black', linewidth=1.2); ax1.tick_params(axis='x', rotation=45)

        ax2 = fig.add_subplot(122)
        ax2.plot(labels, morts, marker='o', color=CLR["nav"], linestyle='-', linewidth=2.5, markersize=8)
        ax2.set_title(prepare_text("ظ…ط¹ط¯ظ„ ط§ظ„ظ†ط§ظپظ‚ ط§ظ„ظƒظ„ظٹ (%)"), fontsize=14, pad=10); ax2.set_ylim(bottom=0); ax2.grid(True, linestyle='--', alpha=0.6); ax2.tick_params(axis='x', rotation=45)

        fig.tight_layout(pad=3.0)
        canvas = FigureCanvasTkAgg(fig, master=self); canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=15)

class WarehousesReportWindow(ToplevelBase):
    def __init__(self, master):
        super().__init__(master)
        self.title("طھظ‚ط±ظٹط± ط§ظ„ط¹ظ†ط§ط¨ط± ط§ظ„ط´ط§ظ…ظ„")
        self.geometry("1200x700")
        center_window(self)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self._build(); self._load()

    def _build(self):
        hdr = UIFrame(self, bg=CLR["header"], pady=10); hdr.pack(fill="x")
        UILabel(hdr, text="ًں“ٹ طھظ‚ط±ظٹط± ط§ظ„ط¹ظ†ط§ط¨ط± ط§ظ„ط´ط§ظ…ظ„", font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)
        btn_frm = UIFrame(self, bg=CLR["nav"], pady=6); btn_frm.pack(fill="x")
        UIButton(btn_frm, text="ًں“¥ طھطµط¯ظٹط± Excel (طھط­ظ„ظٹظ„ظٹ ط´ط§ظ…ظ„)", font=FT_BODY, bg=CLR["white"], fg=CLR["profit"], padx=10, pady=4, cursor="hand2", relief="flat", command=self._export_excel).pack(side="right", padx=6)

        nb = ttk.Notebook(self); nb.pack(fill="both", expand=True, padx=8, pady=8)
        self.tab_by_wh = UIFrame(nb, bg=CLR["bg"]); self.tab_overall = UIFrame(nb, bg=CLR["bg"])
        nb.add(self.tab_by_wh, text="ًں“¦ ظ…ظ„ط®طµ ط­ط³ط¨ ط§ظ„ط¹ظ†ط¨ط±"); nb.add(self.tab_overall, text="ًںڈ­ ط§ظ„ظ…ظ„ط®طµ ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ")

        cols_wh = ("ط§ظ„ط¹ظ†ط¨ط±","ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظƒطھط§ظƒظٹطھ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ","طµط§ظپظٹ ط§ظ„ط±ط¨ط­/ط§ظ„ط®ط³ط§ط±ط©","ظ…طھظˆط³ط· ط§ظ„ظ†ط§ظپظ‚%","ظ…طھظˆط³ط· ط³ط¹ط± ط§ظ„ط¨ظٹط¹")
        self.tree_wh = ttk.Treeview(self.tab_by_wh, columns=cols_wh, show="headings", selectmode="browse")
        for c, w in zip(cols_wh, [160, 100, 120, 140, 140, 150, 120, 130]): self.tree_wh.heading(c, text=c, anchor="center"); self.tree_wh.column(c, width=w, anchor="center")
        self.tree_wh.tag_configure("profit", background="#f0f9ea"); self.tree_wh.tag_configure("loss", background="#fff0f0"); self.tree_wh.pack(fill="both", expand=True)

        cols_all = ("ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©","ط§ظ„ط¹ظ†ط¨ط±","طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„","طھط§ط±ظٹط® ط§ظ„ط®ط±ظˆط¬","ط§ظ„ط£ظٹط§ظ…","ط§ظ„ظƒطھط§ظƒظٹطھ","ط§ظ„طھظƒط§ظ„ظٹظپ","ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ","ط§ظ„ط±ط¨ط­/ط§ظ„ط®ط³ط§ط±ط©","ط§ظ„ظ†ط§ظپظ‚%","ظ…طھظˆط³ط· ط§ظ„ط¨ظٹط¹","ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©")
        self.tree_all = ttk.Treeview(self.tab_overall, columns=cols_all, show="headings", selectmode="browse")
        for c, w in zip(cols_all, [80, 130, 95, 95, 55, 85, 110, 110, 120, 70, 100, 110]): self.tree_all.heading(c, text=c, anchor="center"); self.tree_all.column(c, width=w, anchor="center")
        self.tree_all.tag_configure("profit", background="#f0f9ea"); self.tree_all.tag_configure("loss", background="#fff0f0"); self.tree_all.pack(fill="both", expand=True)

        self.sum_frame = UIFrame(self, bg=CLR["info_bg"], pady=8, padx=12); self.sum_frame.pack(fill="x")

    def _load(self):
        batches = db.fetch_all("SELECT * FROM v_batches ORDER BY warehouse_name, date_in")
        wh_data = {}
        for b in batches:
            wh = b["warehouse_name"]
            if wh not in wh_data: wh_data[wh] = {"count":0,"chicks":0,"cost":0,"rev":0,"net":0,"mort_sum":0,"sold_sum":0,"cust_mkt_val_sum":0}
            d = wh_data[wh]; d["count"] += 1; d["chicks"] += b["chicks"] or 0; d["cost"] += b["total_cost"] or 0; d["rev"] += b["total_rev"] or 0; d["net"] += b["net_result"] or 0; d["mort_sum"] += b["mort_rate"] or 0; d["sold_sum"] += (b["total_sold"] or 0); d["cust_mkt_val_sum"] += (b["total_rev"] or 0)

        self.tree_wh.delete(*self.tree_wh.get_children())
        for wh, d in wh_data.items():
            self.tree_wh.insert("", "end", tags=("profit" if d["net"] >= 0 else "loss",), values=(wh, d["count"], fmt_num(d["chicks"]), fmt_num(d["cost"]), fmt_num(d["rev"]), f"{'+'if d['net']>=0 else ''}{fmt_num(d['net'])}", f"{(d['mort_sum']/d['count'] if d['count']>0 else 0):.1f}%", fmt_num(d["cust_mkt_val_sum"]/d["sold_sum"] if d["sold_sum"]>0 else 0)))

        self.tree_all.delete(*self.tree_all.get_children())
        T = {"chicks":0,"cost":0,"rev":0,"net":0,"share":0}
        for b in batches:
            b_num = b["batch_num"] if b["batch_num"] else str(b["id"])
            self.tree_all.insert("", "end", iid=str(b["id"]), tags=("profit" if (b["net_result"] or 0) >= 0 else "loss",), values=(b_num, b["warehouse_name"], b["date_in"], b["date_out"], b["days"] or "", fmt_num(b["chicks"]), fmt_num(b["total_cost"]), fmt_num(b["total_rev"]), f"{'+'if (b['net_result'] or 0)>=0 else ''}{fmt_num(b['net_result'])}", f"{b['mort_rate'] or 0:.1f}%", fmt_num(b["avg_price"]), fmt_num(b["share_val"])))
            T["chicks"] += b["chicks"] or 0; T["cost"] += b["total_cost"] or 0; T["rev"] += b["total_rev"] or 0; T["net"] += b["net_result"] or 0; T["share"] += b["share_val"] or 0

        for w in self.sum_frame.winfo_children(): w.destroy()
        for lbl, val in [("ط§ظ„ط¯ظپط¹ط§طھ", str(len(batches))), ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظƒطھط§ظƒظٹطھ", fmt_num(T["chicks"])), ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ", fmt_num(T["cost"])), ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ", fmt_num(T["rev"])), ("طµط§ظپظٹ ط§ظ„ظ†طھظٹط¬ط©", f"{'+'if T['net']>=0 else ''}{fmt_num(T['net'])}"), ("ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©", fmt_num(T["share"]))]:
            f = UIFrame(self.sum_frame, bg=CLR["white"], padx=12, pady=4, relief="solid", bd=1); f.pack(side="right", padx=4)
            UILabel(f, text=lbl, font=FT_TINY, bg=CLR["white"], fg=CLR["text2"]).pack()
            UILabel(f, text=val, font=("Arial",11,"bold"), bg=CLR["white"], fg=CLR["profit"] if "ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ" in lbl or ("طµط§ظپظٹ" in lbl and "+" in val) else CLR["loss"] if "ط§ظ„طھظƒط§ظ„ظٹظپ" in lbl else CLR["header"]).pack()

    def _export_excel(self):
        if not HAS_OPENPYXL:
            return messagebox.showerror("ط®ط·ط£", "ظٹط±ط¬ظ‰ طھط«ط¨ظٹطھ ظ…ظƒطھط¨ط© openpyxl:\npip install openpyxl", parent=self)
        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx", filetypes=[("Excel","*.xlsx")],
            initialfile=f"طھظ‚ط±ظٹط±_ط§ظ„ط¯ظپط¹ط§طھ_ط§ظ„ط´ط§ظ…ظ„_{datetime.now().strftime('%Y%m%d')}.xlsx", parent=self)
        if not path: return

        try:
            wb = openpyxl.Workbook()
            ws = wb.active; ws.title = "ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ط´ط§ظ…ظ„"; ws.sheet_view.rightToLeft = True
            
            hdr_fill  = PatternFill("solid", fgColor="1F4E79")
            cost_fill = PatternFill("solid", fgColor="FCE4D6")
            rev_fill  = PatternFill("solid", fgColor="E2EFDA")
            p_fill    = PatternFill("solid", fgColor="E2EFDA")
            l_fill    = PatternFill("solid", fgColor="FCE4D6")
            header_font = Font(bold=True, color="FFFFFF", size=10)
            center = Alignment(horizontal="center", vertical="center", wrap_text=True)
            brd = Border(left=Side(style="thin",color="BBBBBB"), right=Side(style="thin",color="BBBBBB"),
                         top=Side(style="thin",color="BBBBBB"), bottom=Side(style="thin",color="BBBBBB"))

            cost_types = db.get_cost_types(active_only=True)
            rev_types  = db.get_revenue_types(active_only=True)
            batches    = db.fetch_all("SELECT * FROM v_batches ORDER BY warehouse_name, date_in")

            # â”€â”€ ط¨ظ†ط§ط، ط§ظ„ط±ط¤ظˆط³ â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
            headers = ["ط§ط³ظ… ط§ظ„ط¹ظ†ط¨ط±", "ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©", "طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„", "طھط§ط±ظٹط® ط§ظ„ط®ط±ظˆط¬", "ط§ظ„ط£ظٹط§ظ…"]
            # طھظƒط§ظ„ظٹظپ طھط­ظ„ظٹظ„ظٹط©
            for ct in cost_types:
                if ct.get("has_qty"):
                    headers.append(f"{ct['name_ar']} (ظƒظ…ظٹط©)")
                headers.append(f"{ct['name_ar']} (ظ‚ظٹظ…ط©)")
            headers.append("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ")
            # ط¥ظٹط±ط§ط¯ط§طھ طھط­ظ„ظٹظ„ظٹط©
            for rt in rev_types:
                if rt.get("has_qty"):
                    headers.append(f"{rt['name_ar']} (ظƒظ…ظٹط©)")
                headers.append(f"{rt['name_ar']} (ظ‚ظٹظ…ط©)")
            headers.append("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط£ط®ط±ظ‰")
            # ظ…ط¨ظٹط¹ط§طھ ط±ط¦ظٹط³ظٹط© (طھظ… ط¥ط¶ط§ظپطھظ‡ط§ ظ‡ظ†ط§)
            headers += ["ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط± (ظƒظ…ظٹط©)", "ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط± (ظ‚ظٹظ…ط©)", "ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚ (ظƒظ…ظٹط©)", "ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚ (ظ‚ظٹظ…ط©)"]
            headers.append("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط¹ط§ظ…")
            # ط§ظ„ظ†طھط§ط¦ط¬ ظˆط§ظ„ط·ظٹظˆط±
            headers += ["ظ†طھظٹط¬ط© ط§ظ„ط¯ظپط¹ط©", "ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©", "ط§ظ„ظ…ط¨ط§ط¹ ظپظٹ ط§ظ„ط¹ظ†ط¨ط±", "ط§ظ„ظ…ط¨ط§ط¹ ظپظٹ ط§ظ„ط³ظˆظ‚", "ط§ظ„ظˆظپظٹط§طھ", "ط§ظ„ط§ط³طھظ‡ظ„ط§ظƒ (ط¶ظٹط§ظپط©)"]

            for ci, h in enumerate(headers, 1):
                cell = ws.cell(1, ci, h)
                cell.font = header_font; cell.fill = hdr_fill; cell.alignment = center
                ws.column_dimensions[get_column_letter(ci)].width = 15

            # â”€â”€ طھط¹ط¨ط¦ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
            for ri, b in enumerate(batches, 2):
                bid = b["id"]
                b_costs = db.get_batch_costs(bid)
                b_revs  = db.get_batch_revenues(bid)
                
                row = [b["warehouse_name"], b["batch_num"] or str(bid), b["date_in"], b["date_out"], b["days"]]
                
                # ط¥ط¶ط§ظپط© ط§ظ„طھظƒط§ظ„ظٹظپ
                for ct in cost_types:
                    c_data = b_costs.get(ct["code"], {})
                    amt = c_data.get("amount", 0)
                    qty = c_data.get("qty", 0)
                    if not amt and not qty:
                        amt = b[ct["code"]] if ct["code"] in b.keys() else 0
                        qty = b[ct["code"].replace("_val", "_qty")] if ct["code"].replace("_val", "_qty") in b.keys() else 0
                    
                    if ct.get("has_qty"):
                        row.append(qty or 0)
                    row.append(amt or 0)
                
                row.append(b["total_cost"] or 0)
                
                # ط¥ط¶ط§ظپط© ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ
                for rt in rev_types:
                    r_data = b_revs.get(rt["code"], {})
                    amt = r_data.get("amount", 0)
                    qty = r_data.get("qty", 0)
                    if not amt and not qty:
                        amt = b[rt["code"]] if rt["code"] in b.keys() else 0
                        qty = b[rt["code"].replace("_val", "_qty")] if rt["code"].replace("_val", "_qty") in b.keys() else 0
                    
                    if rt.get("has_qty"):
                        row.append(qty or 0)
                    row.append(amt or 0)

                # ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ ط§ظ„ط£ط®ط±ظ‰
                row.append(sum(br_data.get("amount",0) for br_data in b_revs.values()))
                
                # ط¬ظ„ط¨ ط¨ظٹط§ظ†ط§طھ ط§ظ„ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط­ظ‚ظٹظ‚ظٹط© ظ…ظ† ط§ظ„ط¬ط¯ط§ظˆظ„ ط§ظ„ظپط±ط¹ظٹط©
                fs=db.fetch_one("SELECT COALESCE(SUM(qty),0) AS q, COALESCE(SUM(total_val),0) AS v FROM farm_sales WHERE batch_id=?",(bid,))
                ms=db.fetch_one("SELECT COALESCE(SUM(qty_sold),0) AS q, COALESCE(SUM(net_val),0) AS v, COALESCE(SUM(deaths),0) AS d FROM market_sales WHERE batch_id=?",(bid,))
                fq=fs["q"] if fs else 0; f_val = fs["v"] if fs else 0
                mq=ms["q"] if ms else 0; m_val = ms["v"] if ms else 0
                td=(b["total_dead"] or 0)+(ms["d"] if ms else 0); co=b["consumed_birds"] or 0
                
                row += [fq, f_val, mq, m_val]
                row.append(b["total_rev"] or 0) # ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¹ط§ظ…
                
                net = b["net_result"] or 0
                row += [net, b["share_val"] or 0, fq, mq, td, co]
                
                for ci, v in enumerate(row, 1):
                    cell = ws.cell(ri, ci, v); cell.alignment = center; cell.border = brd
                    if ci > 5: # طھظ†ط³ظٹظ‚ ط£ط±ظ‚ط§ظ… (طھط®ط·ظٹ ط£ظˆظ„ 5 ط£ط¹ظ…ط¯ط© ظˆطµظپظٹط©)
                        if isinstance(v, (int, float)):
                            cell.number_format = "#,##0.##" if ci > (len(headers)-4) else "#,##0"
                
                # طھظ„ظˆظٹظ† ط§ظ„ط®ظ„ظپظٹط© ظ„ظ„ط£ط¹ظ…ط¯ط© (ط¯ظٹظ†ط§ظ…ظٹظƒظٹ)
                curr_col = 6
                # طھظ„ظˆظٹظ† ط§ظ„طھظƒط§ظ„ظٹظپ
                for ct in cost_types:
                    if ct.get("has_qty"):
                        ws.cell(ri, curr_col).fill = cost_fill
                        curr_col += 1
                    ws.cell(ri, curr_col).fill = cost_fill
                    curr_col += 1
                ws.cell(ri, curr_col).fill = cost_fill # ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ
                curr_col += 1
                
                # طھظ„ظˆظٹظ† ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ
                for rt in rev_types:
                    if rt.get("has_qty"):
                        ws.cell(ri, curr_col).fill = rev_fill
                        curr_col += 1
                    ws.cell(ri, curr_col).fill = rev_fill
                    curr_col += 1
                ws.cell(ri, curr_col).fill = rev_fill # ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظ…ط¨ظٹط¹ط§طھ
                curr_col += 1
                
                # طھظ„ظˆظٹظ† ط§ظ„ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط±ط¦ظٹط³ظٹط© (4 ط£ط¹ظ…ط¯ط©) ظˆ ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¹ط§ظ…
                for _ in range(5):
                    ws.cell(ri, curr_col).fill = PatternFill("solid", fgColor="FFF2CC")
                    curr_col += 1
                
                # ط§ظ„ظ†طھظٹط¬ط© ظˆظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©
                color = p_fill if net >= 0 else l_fill
                ws.cell(ri, curr_col).fill = color
                ws.cell(ri, curr_col + 1).fill = color

            wb.save(path)
            messagebox.showinfo("طھظ… âœ…", f"طھظ… طھطµط¯ظٹط± ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ط´ط§ظ…ظ„ ط¨ظ†ط¬ط§ط­!\n\nظƒظ„ ط¯ظپط¹ط© ظپظٹ ط³ط·ط± ظˆط§ط­ط¯ ظ…ط¹ ظƒط§ظ…ظ„ ط§ظ„طھظپط§طµظٹظ„.\n{path}", parent=self)
            try: os.startfile(path)
            except: pass

        except PermissionError:
            messagebox.showerror("ط®ط·ط£ â‌Œ", f"ط§ظ„ظ…ظ„ظپ ظ…ظپطھظˆط­ ط­ط§ظ„ظٹط§ظ‹ ظپظٹ Excel!\nظٹط±ط¬ظ‰ ط¥ط؛ظ„ط§ظ‚ظ‡ ط£ظˆظ„ط§ظ‹.\n{path}", parent=self)
        except Exception as _ex:
            messagebox.showerror("ط®ط·ط£", f"ط­ط¯ط« ط®ط·ط£ ط£ط«ظ†ط§ط، ط§ظ„طھطµط¯ظٹط±:\n{_ex}", parent=self)
            messagebox.showerror("ط®ط·ط£ ظپظٹ ط§ظ„طھطµط¯ظٹط±", f"{type(_ex).__name__}: {_ex}", parent=self)

# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
class AdvancedAnalyticsWindow(ToplevelBase):
    """
    ظ†ط§ظپط°ط© ط§ظ„طھط­ظ„ظٹظ„ط§طھ ط§ظ„ظ…طھظ‚ط¯ظ…ط© v4.6
    طھط´ظ…ظ„:
      - طھط¨ظˆظٹط¨ 1: ظ…ظ‚ط§ط±ظ†ط© ط§ظ„ط¹ظ†ط§ط¨ط± (FCR / ظ†ط§ظپظ‚% / ط±ط¨ط­ظٹط© / ظƒظپط§ط،ط©)
      - طھط¨ظˆظٹط¨ 2: ط§ظ„طھط­ظ„ظٹظ„ ط§ظ„ط³ظ†ظˆظٹ ظˆط§ظ„ظ…ظˆط³ظ…ظٹ (ط±ط¨ط­ ط³ظ†ظˆظٹ + ظ…ظˆط³ظ…ظٹط©)
      - طھط¨ظˆظٹط¨ 3: ط±ط³ظˆظ… ط¨ظٹط§ظ†ظٹط© (Matplotlib ظ…ط¯ظ…ط¬)
    """

    MONTHS_AR = {1:"ظٹظ†ط§ظٹط±",2:"ظپط¨ط±ط§ظٹط±",3:"ظ…ط§ط±ط³",4:"ط£ط¨ط±ظٹظ„",
                 5:"ظ…ط§ظٹظˆ",6:"ظٹظˆظ†ظٹظˆ",7:"ظٹظˆظ„ظٹظˆ",8:"ط£ط؛ط³ط·ط³",
                 9:"ط³ط¨طھظ…ط¨ط±",10:"ط£ظƒطھظˆط¨ط±",11:"ظ†ظˆظپظ…ط¨ط±",12:"ط¯ظٹط³ظ…ط¨ط±"}
    SEASONS   = {(12,1,2):"ط´طھط§ط، â‌„ï¸ڈ",(3,4,5):"ط±ط¨ظٹط¹ ًںŒ¸",
                 (6,7,8):"طµظٹظپ âک€ï¸ڈ",(9,10,11):"ط®ط±ظٹظپ ًںچ‚"}

    def __init__(self, master):
        super().__init__(master)
        self.title("ًں“ٹ ط§ظ„طھط­ظ„ظٹظ„ط§طھ ط§ظ„ظ…طھظ‚ط¯ظ…ط© â€” ظ…ظ‚ط§ط±ظ†ط© ط§ظ„ط¹ظ†ط§ط¨ط± ظˆط§ظ„طھط­ظ„ظٹظ„ ط§ظ„ط³ظ†ظˆظٹ")
        self.geometry("1300x750")
        center_window(self)
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.resizable(True, True)
        self.grab_set()
        self._build()

    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    def _get_season(self, month):
        for months, name in self.SEASONS.items():
            if month in months:
                return name
        return "ط؛ظٹط± ظ…ط­ط¯ط¯"

    def _build(self):
        hdr = UIFrame(self, bg=CLR["header"], pady=10)
        hdr.pack(fill="x")
        UILabel(hdr, text="ًں“ٹ ط§ظ„طھط­ظ„ظٹظ„ط§طھ ط§ظ„ظ…طھظ‚ط¯ظ…ط© â€” ظ…ظ‚ط§ط±ظ†ط© ط§ظ„ط¹ظ†ط§ط¨ط± ظˆط§ظ„طھط­ظ„ظٹظ„ ط§ظ„ط³ظ†ظˆظٹ",
                font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)
        UIButton(hdr, text="ًں“¥ طھطµط¯ظٹط± Excel", font=FT_SMALL,
                 bg="#2c6fad", fg="white", relief="flat", cursor="hand2",
                 command=self._export_excel).pack(side="left", padx=10)

        style = ttk.Style()
        if not HAS_TTKB: style.theme_use("default")
        style.configure("TNotebook.Tab", font=FT_HEADER, padding=[14, 6])

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=8, pady=8)

        self.tab_compare = UIFrame(nb, bg=CLR["bg"])
        self.tab_annual  = UIFrame(nb, bg=CLR["bg"])
        self.tab_charts  = UIFrame(nb, bg=CLR["bg"])

        nb.add(self.tab_compare, text="ًںڈ† ظ…ظ‚ط§ط±ظ†ط© ط§ظ„ط¹ظ†ط§ط¨ط±")
        nb.add(self.tab_annual,  text="ًں“… ط§ظ„طھط­ظ„ظٹظ„ ط§ظ„ط³ظ†ظˆظٹ ظˆط§ظ„ظ…ظˆط³ظ…ظٹ")
        nb.add(self.tab_charts,  text="ًں“ˆ ط§ظ„ط±ط³ظˆظ… ط§ظ„ط¨ظٹط§ظ†ظٹط©")

        self._build_compare_tab()
        self._build_annual_tab()
        self._build_charts_tab()

    # â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    # طھط¨ظˆظٹط¨ 1: ظ…ظ‚ط§ط±ظ†ط© ط§ظ„ط¹ظ†ط§ط¨ط±
    # â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _build_compare_tab(self):
        F = self.tab_compare

        # â”€â”€ ط´ط±ظٹط· ط§ظ„ظپظ„طھط±ط© â”€â”€
        fbar = UIFrame(F, bg=CLR["info_bg"], pady=6, padx=10)
        fbar.pack(fill="x")
        UILabel(fbar, text="ط¹ط±ط¶:", font=FT_SMALL, bg=CLR["info_bg"]).pack(side="right", padx=4)
        self.v_compare_mode = tk.StringVar(value="all")
        for val, lbl in [("all","ظƒظ„ ط§ظ„ط¯ظپط¹ط§طھ"),("by_wh","ط­ط³ط¨ ط§ظ„ط¹ظ†ط¨ط±"),("by_year","ط­ط³ط¨ ط§ظ„ط³ظ†ط©")]:
            tk.Radiobutton(fbar, text=lbl, variable=self.v_compare_mode,
                          value=val, bg=CLR["info_bg"], font=FT_SMALL,
                          command=self._load_compare).pack(side="right", padx=6)
        UILabel(fbar, text="ًں’، ط§ط¶ط؛ط· ط¹ظ„ظ‰ ط±ط£ط³ ط§ظ„ط¹ظ…ظˆط¯ ظ„ظ„طھط±طھظٹط¨",
                font=FT_TINY, bg=CLR["info_bg"], fg=CLR["text2"]).pack(side="left", padx=8)

        # â”€â”€ ط§ظ„ط¬ط¯ظˆظ„ â”€â”€
        cols = (
            "ط§ظ„ط¹ظ†ط¨ط±","ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©","طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„","ط§ظ„ط£ظٹط§ظ…","ط§ظ„ظƒطھط§ظƒظٹطھ",
            "FCR","ظ†ط§ظپظ‚%","ظ…طھظˆط³ط· ظˆط²ظ†(ظƒط¬ظ…)",
            "ط³ط¹ط± ط¨ظٹط¹ ظ…طھظˆط³ط·","طھظƒظ„ظپط©/ط·ط§ط¦ط±","ط¥ظٹط±ط§ط¯/ط·ط§ط¦ط±","ط±ط¨ط­/ط·ط§ط¦ط±",
            "ط¥ط¬ظ…ط§ظ„ظٹ ط±ط¨ط­","ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©",
            "طھطµظ†ظٹظپ ط§ظ„ط£ط¯ط§ط،"
        )
        frm = UIFrame(F, bg=CLR["bg"])
        frm.pack(fill="both", expand=True, padx=8, pady=6)

        self.tree_cmp = ttk.Treeview(frm, columns=cols, show="headings", selectmode="browse")
        widths = [120,80,95,55,80, 65,65,90, 90,90,90,90, 100,100, 100]
        for c, w in zip(cols, widths):
            self.tree_cmp.heading(c, text=c, anchor="center",
                                  command=lambda _c=c: self._sort_compare(_c))
            self.tree_cmp.column(c, width=w, anchor="center")

        self.tree_cmp.tag_configure("excellent", background="#e2efda", foreground="#27680a")
        self.tree_cmp.tag_configure("good",      background="#f0f9ea", foreground="#3B6D11")
        self.tree_cmp.tag_configure("average",   background="#fff2cc", foreground="#bf9000")
        self.tree_cmp.tag_configure("poor",      background="#fce4d6", foreground="#c00000")

        sbx = ttk.Scrollbar(frm, orient="horizontal", command=self.tree_cmp.xview)
        sby = ttk.Scrollbar(frm, orient="vertical",   command=self.tree_cmp.yview)
        self.tree_cmp.configure(xscrollcommand=sbx.set, yscrollcommand=sby.set)
        sbx.pack(side="bottom", fill="x")
        sby.pack(side="left",   fill="y")
        self.tree_cmp.pack(fill="both", expand=True)

        # â”€â”€ ظ…ظ„ط®طµ ط¥ط­طµط§ط¦ظٹ â”€â”€
        self.sum_frm_cmp = UIFrame(F, bg=CLR["info_bg"], pady=6, padx=12)
        self.sum_frm_cmp.pack(fill="x")

        self._sort_col = None
        self._sort_rev = False
        self._load_compare()

    def _load_compare(self):
        self.tree_cmp.delete(*self.tree_cmp.get_children())
        for w in self.sum_frm_cmp.winfo_children():
            w.destroy()

        batches = db.fetch_all(
            "SELECT * FROM v_batches ORDER BY warehouse_name, date_in")
        if not batches:
            UILabel(self.sum_frm_cmp, text="ظ„ط§ طھظˆط¬ط¯ ط¨ظٹط§ظ†ط§طھ",
                    font=FT_BODY, bg=CLR["info_bg"]).pack()
            return

        rows = []
        for b in batches:
            bid     = b["id"]
            chicks  = b["chicks"] or 1
            days    = b["days"]   or 1
            sold    = b["total_sold"] or 0
            dead    = b["total_dead"] or 0
            cost    = b["total_cost"] or 0
            rev     = b["total_rev"]  or 0
            net     = b["net_result"] or 0
            share   = b["share_val"]  or 0
            fcr     = b["fcr"]        or 0
            mort    = b["mort_rate"]  or 0
            avg_w   = b["avg_weight"] or 0
            avg_p   = b["avg_price"]  or 0

            cost_per = round(cost / max(sold,1), 2)
            rev_per  = round(rev  / max(sold,1), 2)
            net_per  = round(net  / max(sold,1), 2)

            # طھطµظ†ظٹظپ ط§ظ„ط£ط¯ط§ط، ط¨ظ†ط§ط،ظ‹ ط¹ظ„ظ‰ 3 ظ…ط¹ط§ظٹظٹط±
            score = 0
            if fcr   > 0 and fcr   <= 1.7: score += 2
            elif fcr > 0 and fcr   <= 2.0: score += 1
            if mort  <= 3:   score += 2
            elif mort <= 5:  score += 1
            if net_per >= 5: score += 2
            elif net_per >= 2: score += 1

            if score >= 5:   perf = "ظ…ظ…طھط§ط² â­گâ­گâ­گ"
            elif score >= 3: perf = "ط¬ظٹط¯ â­گâ­گ"
            elif score >= 1: perf = "ظ…طھظˆط³ط· â­گ"
            else:            perf = "ط¶ط¹ظٹظپ"

            tag = {"ظ…ظ…طھط§ط² â­گâ­گâ­گ":"excellent","ط¬ظٹط¯ â­گâ­گ":"good",
                   "ظ…طھظˆط³ط· â­گ":"average","ط¶ط¹ظٹظپ":"poor"}[perf]

            rows.append({
                "wh":       b["warehouse_name"],
                "bnum":     b["batch_num"] or str(bid),
                "date_in":  b["date_in"],
                "days":     b["days"] or 0,
                "chicks":   chicks,
                "fcr":      fcr,
                "mort":     mort,
                "avg_w":    avg_w,
                "avg_p":    avg_p,
                "cost_per": cost_per,
                "rev_per":  rev_per,
                "net_per":  net_per,
                "net":      net,
                "share":    share,
                "perf":     perf,
                "tag":      tag,
                "net_raw":  net,
            })

        # ظپظ„طھط±ط© ط­ط³ط¨ ط§ظ„ظˆط¶ط¹
        mode = self.v_compare_mode.get()
        if mode == "by_wh":
            # طھط¬ظ…ظٹط¹ ط­ط³ط¨ ط§ظ„ط¹ظ†ط¨ط±
            wh_data = {}
            for r in rows:
                wh = r["wh"]
                if wh not in wh_data:
                    wh_data[wh] = {"count":0,"fcr_sum":0,"mort_sum":0,
                                    "net":0,"share":0,"chicks":0,"sold":0}
                d = wh_data[wh]
                d["count"]    += 1
                d["fcr_sum"]  += r["fcr"]
                d["mort_sum"] += r["mort"]
                d["net"]      += r["net"]
                d["share"]    += r["share"]
                d["chicks"]   += r["chicks"]

            rows = []
            for wh, d in wh_data.items():
                cnt = d["count"] or 1
                avg_fcr  = round(d["fcr_sum"]  / cnt, 3)
                avg_mort = round(d["mort_sum"] / cnt, 2)
                avg_net_per = round(d["net"] / max(d["chicks"],1), 2)
                score = 0
                if avg_fcr  <= 1.7: score += 2
                elif avg_fcr <= 2.0: score += 1
                if avg_mort <= 3: score += 2
                elif avg_mort <= 5: score += 1
                if avg_net_per >= 5: score += 2
                elif avg_net_per >= 2: score += 1
                perf = ("ظ…ظ…طھط§ط² â­گâ­گâ­گ" if score>=5 else "ط¬ظٹط¯ â­گâ­گ" if score>=3
                        else "ظ…طھظˆط³ط· â­گ" if score>=1 else "ط¶ط¹ظٹظپ")
                tag  = {"ظ…ظ…طھط§ط² â­گâ­گâ­گ":"excellent","ط¬ظٹط¯ â­گâ­گ":"good",
                        "ظ…طھظˆط³ط· â­گ":"average","ط¶ط¹ظٹظپ":"poor"}[perf]
                rows.append({"wh":wh,"bnum":f"{cnt} ط¯ظپط¹ط©","date_in":"â€”","days":"â€”",
                              "chicks":d["chicks"],"fcr":avg_fcr,"mort":avg_mort,
                              "avg_w":0,"avg_p":0,"cost_per":0,"rev_per":0,
                              "net_per":avg_net_per,"net":d["net"],"share":d["share"],
                              "perf":perf,"tag":tag,"net_raw":d["net"]})

        # ط¹ط±ط¶ ط§ظ„طµظپظˆظپ
        for r in rows:
            self.tree_cmp.insert("", "end", tags=(r["tag"],), values=(
                r["wh"], r["bnum"], r["date_in"], r["days"],
                f"{r['chicks']:,}",
                f"{r['fcr']:.3f}" if r["fcr"] else "â€”",
                f"{r['mort']:.2f}%",
                f"{r['avg_w']:.2f}" if r["avg_w"] else "â€”",
                f"{r['avg_p']:,.2f}" if r["avg_p"] else "â€”",
                f"{r['cost_per']:,.2f}",
                f"{r['rev_per']:,.2f}",
                f"{r['net_per']:,.2f}",
                f"{r['net']:,.0f}",
                f"{r['share']:,.0f}",
                r["perf"],
            ))

        # ط¥ط­طµط§ط¦ظٹط§طھ ظ…ظ„ط®طµط©
        total_net  = sum(r["net_raw"] for r in rows)
        best  = max(rows, key=lambda x: x["net_raw"], default=None)
        worst = min(rows, key=lambda x: x["net_raw"], default=None)
        best_fcr  = min((r for r in rows if r["fcr"] > 0),
                        key=lambda x: x["fcr"], default=None)
        best_mort = min(rows, key=lambda x: x["mort"], default=None)

        kpis = [
            ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط±ط¨ط­/ط®ط³ط§ط±ط©", f"{total_net:+,.0f}", "#dce6f1"),
            ("ط£ظپط¶ظ„ ط¯ظپط¹ط© ط±ط¨ط­ط§ظ‹", f"{best['wh']} ({best['bnum']})" if best else "â€”", "#e2efda"),
            ("ط£ط¹ظ„ظ‰ ط®ط³ط§ط±ط©",       f"{worst['wh']} ({worst['bnum']})" if worst else "â€”", "#fce4d6"),
            ("ط£ظپط¶ظ„ FCR",         f"{best_fcr['fcr']:.3f} ({best_fcr['wh']})" if best_fcr else "â€”", "#fff2cc"),
            ("ط£ظ‚ظ„ ظ†ظپظˆظ‚%",        f"{best_mort['mort']:.2f}% ({best_mort['wh']})" if best_mort else "â€”", "#e2efda"),
        ]
        for lbl, val, bg in kpis:
            f = UIFrame(self.sum_frm_cmp, bg=bg, padx=10, pady=4, relief="solid", bd=1)
            f.pack(side="right", padx=4)
            UILabel(f, text=lbl, font=FT_TINY,  bg=bg, fg=CLR["text2"]).pack()
            UILabel(f, text=val, font=("Arial",10,"bold"), bg=bg, fg=CLR["text"]).pack()

    def _sort_compare(self, col):
        """طھط±طھظٹط¨ ط§ظ„ط¬ط¯ظˆظ„ ط¹ظ†ط¯ ط§ظ„ط¶ط؛ط· ط¹ظ„ظ‰ ط±ط£ط³ ط§ظ„ط¹ظ…ظˆط¯"""
        items = [(self.tree_cmp.set(k, col), k)
                 for k in self.tree_cmp.get_children("")]
        rev = (self._sort_col == col and not self._sort_rev)
        try:
            items.sort(key=lambda x: float(x[0].replace(",","").replace("%","").replace("+","")) , reverse=rev)
        except ValueError:
            items.sort(reverse=rev)
        for i, (_, k) in enumerate(items):
            self.tree_cmp.move(k, "", i)
        self._sort_col = col; self._sort_rev = rev

    # â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    # طھط¨ظˆظٹط¨ 2: ط§ظ„طھط­ظ„ظٹظ„ ط§ظ„ط³ظ†ظˆظٹ ظˆط§ظ„ظ…ظˆط³ظ…ظٹ
    # â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _build_annual_tab(self):
        F = self.tab_annual

        # â”€â”€ ظپظ„طھط± ط§ظ„ط³ظ†ط© â”€â”€
        fbar = UIFrame(F, bg=CLR["info_bg"], pady=6, padx=10)
        fbar.pack(fill="x")
        UILabel(fbar, text="ط§ظ„ط³ظ†ط©:", font=FT_SMALL, bg=CLR["info_bg"]).pack(side="right", padx=4)
        years = [str(r["yr"]) for r in db.fetch_all(
            "SELECT DISTINCT strftime('%Y', date_in) AS yr FROM batches ORDER BY yr DESC") if r["yr"]]
        self.v_year = tk.StringVar(value=years[0] if years else "")
        self.cbo_year = ttk.Combobox(fbar, textvariable=self.v_year,
                                      values=["ط§ظ„ظƒظ„"] + years, width=8,
                                      state="readonly", font=FT_BODY)
        self.cbo_year.pack(side="right", padx=4)
        if years: self.cbo_year.set(years[0])
        UIButton(fbar, text="ًں”„ طھط­ط¯ظٹط«", font=FT_SMALL, relief="flat",
                 cursor="hand2", command=self._load_annual).pack(side="right", padx=6)

        # â”€â”€ طھط¨ظˆظٹط¨ ظپط±ط¹ظٹ: ط´ظ‡ط±ظٹ / ظ…ظˆط³ظ…ظٹ â”€â”€
        sub_nb = ttk.Notebook(F)
        sub_nb.pack(fill="both", expand=True, padx=6, pady=6)

        self.sub_monthly  = UIFrame(sub_nb, bg=CLR["bg"])
        self.sub_seasonal = UIFrame(sub_nb, bg=CLR["bg"])
        self.sub_wh_year  = UIFrame(sub_nb, bg=CLR["bg"])
        sub_nb.add(self.sub_monthly,  text="ًں“… ط´ظ‡ط±ظٹ")
        sub_nb.add(self.sub_seasonal, text="ًںچ‚ ظ…ظˆط³ظ…ظٹ")
        sub_nb.add(self.sub_wh_year,  text="ًںڈ­ ط­ط³ط¨ ط§ظ„ط¹ظ†ط¨ط± أ— ط§ظ„ط³ظ†ط©")

        # ط¬ط¯ظˆظ„ ط´ظ‡ط±ظٹ
        m_cols = ("ط§ظ„ط´ظ‡ط±","ط§ظ„ط³ظ†ط©","ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظƒطھط§ظƒظٹطھ",
                  "ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ",
                  "طµط§ظپظٹ ط§ظ„ط±ط¨ط­/ط®ط³ط§ط±ط©","ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©",
                  "ظ…طھظˆط³ط· FCR","ظ…طھظˆط³ط· ط§ظ„ظ†ط§ظپظ‚%")
        self.tree_monthly = ttk.Treeview(self.sub_monthly,
                                          columns=m_cols, show="headings")
        mw = [90,60,90,110,120,120,120,110,90,100]
        for c, w in zip(m_cols, mw):
            self.tree_monthly.heading(c, text=c, anchor="center")
            self.tree_monthly.column(c, width=w, anchor="center")
        self.tree_monthly.tag_configure("profit", background="#f0f9ea")
        self.tree_monthly.tag_configure("loss",   background="#fff0f0")
        sb = ttk.Scrollbar(self.sub_monthly, command=self.tree_monthly.yview)
        self.tree_monthly.configure(yscrollcommand=sb.set)
        sb.pack(side="left", fill="y")
        self.tree_monthly.pack(fill="both", expand=True)

        # ط¬ط¯ظˆظ„ ظ…ظˆط³ظ…ظٹ
        s_cols = ("ط§ظ„ظ…ظˆط³ظ…","ط§ظ„ط³ظ†ط©","ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ",
                  "ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ",
                  "طµط§ظپظٹ ط§ظ„ط±ط¨ط­/ط®ط³ط§ط±ط©","ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©",
                  "ظ…طھظˆط³ط· FCR","ظ…طھظˆط³ط· ط§ظ„ظ†ط§ظپظ‚%","ط£ظپط¶ظ„ ط¹ظ†ط¨ط±")
        self.tree_seasonal = ttk.Treeview(self.sub_seasonal,
                                           columns=s_cols, show="headings")
        sw = [100,60,90,120,120,120,110,90,100,120]
        for c, w in zip(s_cols, sw):
            self.tree_seasonal.heading(c, text=c, anchor="center")
            self.tree_seasonal.column(c, width=w, anchor="center")
        self.tree_seasonal.tag_configure("profit", background="#f0f9ea")
        self.tree_seasonal.tag_configure("loss",   background="#fff0f0")
        sb2 = ttk.Scrollbar(self.sub_seasonal, command=self.tree_seasonal.yview)
        self.tree_seasonal.configure(yscrollcommand=sb2.set)
        sb2.pack(side="left", fill="y")
        self.tree_seasonal.pack(fill="both", expand=True)

        # ط¬ط¯ظˆظ„ ط¹ظ†ط¨ط± أ— ط³ظ†ط©
        wy_cols = ("ط§ظ„ط¹ظ†ط¨ط±","ط§ظ„ط³ظ†ط©","ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظƒطھط§ظƒظٹطھ",
                   "ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ",
                   "طµط§ظپظٹ ط§ظ„ط±ط¨ط­/ط®ط³ط§ط±ط©","ظ…طھظˆط³ط· FCR","ظ…طھظˆط³ط· ط§ظ„ظ†ط§ظپظ‚%")
        self.tree_wh_year = ttk.Treeview(self.sub_wh_year,
                                          columns=wy_cols, show="headings")
        yw = [130,60,90,110,120,120,120,90,100]
        for c, w in zip(wy_cols, yw):
            self.tree_wh_year.heading(c, text=c, anchor="center")
            self.tree_wh_year.column(c, width=w, anchor="center")
        self.tree_wh_year.tag_configure("profit", background="#f0f9ea")
        self.tree_wh_year.tag_configure("loss",   background="#fff0f0")
        sb3 = ttk.Scrollbar(self.sub_wh_year, command=self.tree_wh_year.yview)
        self.tree_wh_year.configure(yscrollcommand=sb3.set)
        sb3.pack(side="left", fill="y")
        self.tree_wh_year.pack(fill="both", expand=True)

        # â”€â”€ ط¥ط¬ظ…ط§ظ„ظٹط§طھ ظپظٹ ط§ظ„ط£ط³ظپظ„ â”€â”€
        self.sum_frm_ann = UIFrame(F, bg=CLR["info_bg"], pady=6, padx=12)
        self.sum_frm_ann.pack(fill="x")

        self._load_annual()

    def _load_annual(self):
        yr_filter = self.v_year.get()
        if yr_filter == "ط§ظ„ظƒظ„" or not yr_filter:
            batches = db.fetch_all("SELECT * FROM v_batches ORDER BY date_in")
        else:
            batches = db.fetch_all(
                "SELECT * FROM v_batches WHERE strftime('%Y', date_in)=? ORDER BY date_in",
                (yr_filter,))

        # â”€â”€ طھط¬ظ…ظٹط¹ ط´ظ‡ط±ظٹ â”€â”€
        monthly = {}
        for b in batches:
            try:
                dt  = datetime.strptime(b["date_in"], "%Y-%m-%d")
                key = (dt.year, dt.month)
            except: continue
            if key not in monthly:
                monthly[key] = {"count":0,"chicks":0,"cost":0,"rev":0,
                                "net":0,"share":0,"fcr_sum":0,"mort_sum":0,"fcr_cnt":0}
            d = monthly[key]
            d["count"]   += 1
            d["chicks"]  += b["chicks"] or 0
            d["cost"]    += b["total_cost"] or 0
            d["rev"]     += b["total_rev"]  or 0
            d["net"]     += b["net_result"] or 0
            d["share"]   += b["share_val"]  or 0
            if b["fcr"] and b["fcr"] > 0:
                d["fcr_sum"] += b["fcr"]; d["fcr_cnt"] += 1
            d["mort_sum"] += b["mort_rate"] or 0

        self.tree_monthly.delete(*self.tree_monthly.get_children())
        for (yr, mo) in sorted(monthly.keys()):
            d = monthly[(yr, mo)]
            cnt = d["count"] or 1
            avg_fcr  = round(d["fcr_sum"] / d["fcr_cnt"], 3) if d["fcr_cnt"] else 0
            avg_mort = round(d["mort_sum"] / cnt, 2)
            net = d["net"]
            tag = "profit" if net >= 0 else "loss"
            self.tree_monthly.insert("", "end", tags=(tag,), values=(
                self.MONTHS_AR.get(mo, str(mo)), yr, d["count"],
                f"{d['chicks']:,}", f"{d['cost']:,.0f}",
                f"{d['rev']:,.0f}",
                f"{'+' if net>=0 else ''}{net:,.0f}",
                f"{d['share']:,.0f}",
                f"{avg_fcr:.3f}" if avg_fcr else "â€”",
                f"{avg_mort:.2f}%",
            ))

        # â”€â”€ طھط¬ظ…ظٹط¹ ظ…ظˆط³ظ…ظٹ â”€â”€
        seasonal = {}
        for b in batches:
            try:
                dt  = datetime.strptime(b["date_in"], "%Y-%m-%d")
                mo  = dt.month; yr = dt.year
                season = self._get_season(mo)
                key = (yr, season)
            except: continue
            if key not in seasonal:
                seasonal[key] = {"count":0,"cost":0,"rev":0,"net":0,"share":0,
                                  "fcr_sum":0,"mort_sum":0,"fcr_cnt":0,
                                  "wh_net":{}}
            d = seasonal[key]
            d["count"]   += 1
            d["cost"]    += b["total_cost"] or 0
            d["rev"]     += b["total_rev"]  or 0
            net_b         = b["net_result"] or 0
            d["net"]     += net_b
            d["share"]   += b["share_val"]  or 0
            if b["fcr"] and b["fcr"] > 0:
                d["fcr_sum"] += b["fcr"]; d["fcr_cnt"] += 1
            d["mort_sum"] += b["mort_rate"] or 0
            wh = b["warehouse_name"]
            d["wh_net"][wh] = d["wh_net"].get(wh, 0) + net_b

        self.tree_seasonal.delete(*self.tree_seasonal.get_children())
        for (yr, season) in sorted(seasonal.keys()):
            d = seasonal[(yr, season)]
            cnt = d["count"] or 1
            avg_fcr  = round(d["fcr_sum"]/d["fcr_cnt"],3) if d["fcr_cnt"] else 0
            avg_mort = round(d["mort_sum"]/cnt, 2)
            net = d["net"]
            best_wh = max(d["wh_net"], key=d["wh_net"].get) if d["wh_net"] else "â€”"
            tag = "profit" if net >= 0 else "loss"
            self.tree_seasonal.insert("", "end", tags=(tag,), values=(
                season, yr, d["count"],
                f"{d['cost']:,.0f}", f"{d['rev']:,.0f}",
                f"{'+' if net>=0 else ''}{net:,.0f}",
                f"{d['share']:,.0f}",
                f"{avg_fcr:.3f}" if avg_fcr else "â€”",
                f"{avg_mort:.2f}%", best_wh,
            ))

        # â”€â”€ طھط¬ظ…ظٹط¹ ط¹ظ†ط¨ط± أ— ط³ظ†ط© â”€â”€
        wh_year = {}
        for b in batches:
            try:
                yr  = datetime.strptime(b["date_in"], "%Y-%m-%d").year
                wh  = b["warehouse_name"]
                key = (wh, yr)
            except: continue
            if key not in wh_year:
                wh_year[key] = {"count":0,"chicks":0,"cost":0,"rev":0,"net":0,
                                 "fcr_sum":0,"mort_sum":0,"fcr_cnt":0}
            d = wh_year[key]
            d["count"]  += 1
            d["chicks"] += b["chicks"] or 0
            d["cost"]   += b["total_cost"] or 0
            d["rev"]    += b["total_rev"]  or 0
            d["net"]    += b["net_result"] or 0
            if b["fcr"] and b["fcr"] > 0:
                d["fcr_sum"] += b["fcr"]; d["fcr_cnt"] += 1
            d["mort_sum"] += b["mort_rate"] or 0

        self.tree_wh_year.delete(*self.tree_wh_year.get_children())
        for (wh, yr) in sorted(wh_year.keys()):
            d = wh_year[(wh, yr)]
            cnt = d["count"] or 1
            avg_fcr  = round(d["fcr_sum"]/d["fcr_cnt"],3) if d["fcr_cnt"] else 0
            avg_mort = round(d["mort_sum"]/cnt, 2)
            net = d["net"]
            tag = "profit" if net >= 0 else "loss"
            self.tree_wh_year.insert("", "end", tags=(tag,), values=(
                wh, yr, d["count"], f"{d['chicks']:,}",
                f"{d['cost']:,.0f}", f"{d['rev']:,.0f}",
                f"{'+' if net>=0 else ''}{net:,.0f}",
                f"{avg_fcr:.3f}" if avg_fcr else "â€”",
                f"{avg_mort:.2f}%",
            ))

        # â”€â”€ ظ…ظ„ط®طµ ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹط§طھ â”€â”€
        for w in self.sum_frm_ann.winfo_children(): w.destroy()
        total_cost = sum(b["total_cost"] or 0 for b in batches)
        total_rev  = sum(b["total_rev"]  or 0 for b in batches)
        total_net  = sum(b["net_result"] or 0 for b in batches)
        total_share= sum(b["share_val"]  or 0 for b in batches)
        total_chk  = sum(b["chicks"]     or 0 for b in batches)
        yr_lbl = yr_filter if yr_filter and yr_filter != "ط§ظ„ظƒظ„" else "ظƒظ„ ط§ظ„ط³ظ†ظˆط§طھ"
        kpis = [
            (f"ط§ظ„ظپطھط±ط©: {yr_lbl}",           f"{len(batches)} ط¯ظپط¹ط©", "#dce6f1"),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظƒطھط§ظƒظٹطھ",              f"{total_chk:,}",        "#dce6f1"),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ",              f"{total_cost:,.0f}",     "#fce4d6"),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ",             f"{total_rev:,.0f}",      "#e2efda"),
            ("طµط§ظپظٹ ط§ظ„ط±ط¨ط­/ط®ط³ط§ط±ط©",             f"{'+' if total_net>=0 else ''}{total_net:,.0f}",
             "#e2efda" if total_net >= 0 else "#fce4d6"),
            ("ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©",                  f"{total_share:,.0f}",    "#fff2cc"),
        ]
        for lbl, val, bg in kpis:
            f = UIFrame(self.sum_frm_ann, bg=bg, padx=10, pady=4, relief="solid", bd=1)
            f.pack(side="right", padx=3)
            UILabel(f, text=lbl, font=FT_TINY,  bg=bg, fg=CLR["text2"]).pack()
            UILabel(f, text=val, font=("Arial",11,"bold"), bg=bg, fg=CLR["text"]).pack()

    # â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    # طھط¨ظˆظٹط¨ 3: ط§ظ„ط±ط³ظˆظ… ط§ظ„ط¨ظٹط§ظ†ظٹط©
    # â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _build_charts_tab(self):
        F = self.tab_charts

        if not HAS_MATPLOTLIB:
            UILabel(F, text="ظ…ظƒطھط¨ط© matplotlib ط؛ظٹط± ظ…ط«ط¨طھط©\npip install matplotlib",
                    font=FT_HEADER, bg=CLR["bg"], fg=CLR["loss"]).pack(pady=80)
            return

        fbar = UIFrame(F, bg=CLR["info_bg"], pady=6, padx=10)
        fbar.pack(fill="x")
        UILabel(fbar, text="ظ†ظˆط¹ ط§ظ„ط±ط³ظ…:", font=FT_SMALL, bg=CLR["info_bg"]).pack(side="right", padx=4)
        self.v_chart_type = tk.StringVar(value="net")
        charts = [
            ("net",   "طµط§ظپظٹ ط§ظ„ط±ط¨ط­ ظ„ظƒظ„ ط¯ظپط¹ط©"),
            ("fcr",   "ظ…ظ‚ط§ط±ظ†ط© FCR"),
            ("mort",  "ظ…ط¹ط¯ظ„ ط§ظ„ظ†ط§ظپظ‚%"),
            ("annual","ط§ظ„ط±ط¨ط­ ط§ظ„ط³ظ†ظˆظٹ ط§ظ„طھط±ط§ظƒظ…ظٹ"),
            ("season","ط§ظ„ط±ط¨ط­ظٹط© ط§ظ„ظ…ظˆط³ظ…ظٹط©"),
        ]
        for val, lbl in charts:
            tk.Radiobutton(fbar, text=lbl, variable=self.v_chart_type,
                          value=val, bg=CLR["info_bg"], font=FT_TINY,
                          command=self._draw_chart).pack(side="right", padx=5)

        self.chart_frm = UIFrame(F, bg=CLR["bg"])
        self.chart_frm.pack(fill="both", expand=True)
        self._draw_chart()

    def _draw_chart(self):
        if not HAS_MATPLOTLIB: return
        for w in self.chart_frm.winfo_children(): w.destroy()

        chart_type = self.v_chart_type.get()
        batches = db.fetch_all("SELECT * FROM v_batches ORDER BY date_in")
        if not batches:
            UILabel(self.chart_frm, text="ظ„ط§ طھظˆط¬ط¯ ط¨ظٹط§ظ†ط§طھ",
                    font=FT_BODY, bg=CLR["bg"]).pack(pady=50)
            return

        fig = Figure(figsize=(13, 5.5), dpi=95)
        fig.patch.set_facecolor(CLR["bg"])
        ax = fig.add_subplot(111)
        ax.set_facecolor("#f8fafc")

        if chart_type == "net":
            labels = [f"{b['warehouse_name']}\n{b['batch_num'] or b['id']}" for b in batches]
            vals   = [b["net_result"] or 0 for b in batches]
            colors = [CLR["profit"] if v >= 0 else CLR["loss"] for v in vals]
            bars = ax.bar(range(len(labels)), vals, color=colors, width=0.6, edgecolor="white", linewidth=0.5)
            ax.set_xticks(range(len(labels)))
            ax.set_xticklabels(labels, fontsize=8, rotation=30, ha="right")
            ax.axhline(0, color="gray", linewidth=0.8, linestyle="--")
            ax.set_title(prepare_text("طµط§ظپظٹ ط§ظ„ط±ط¨ط­ / ط§ظ„ط®ط³ط§ط±ط© ظ„ظƒظ„ ط¯ظپط¹ط©"), fontsize=13)
            ax.set_ylabel(prepare_text("ط§ظ„ط±ط¨ط­ (ط±ظٹط§ظ„)"))
            for bar, val in zip(bars, vals):
                ax.text(bar.get_x()+bar.get_width()/2, bar.get_height() + max(abs(v) for v in vals)*0.01,
                        f"{val:,.0f}", ha="center", va="bottom", fontsize=7)

        elif chart_type == "fcr":
            data = [(b["warehouse_name"], b["fcr"] or 0) for b in batches if b["fcr"] and b["fcr"] > 0]
            if not data:
                ax.text(0.5, 0.5, prepare_text("ظ„ط§ طھظˆط¬ط¯ ط¨ظٹط§ظ†ط§طھ FCR"), transform=ax.transAxes, ha="center")
            else:
                labels, vals = zip(*data)
                labels_short = [f"{l}\n{i+1}" for i,l in enumerate(labels)]
                colors = [CLR["profit"] if v <= 1.8 else CLR["warn"] if v <= 2.2 else CLR["loss"] for v in vals]
                ax.bar(range(len(labels_short)), vals, color=colors, width=0.6)
                ax.axhline(1.8, color=CLR["profit"], linewidth=1.2, linestyle="--", label="ظ‡ط¯ظپ 1.8")
                ax.axhline(2.2, color=CLR["loss"],   linewidth=1.2, linestyle="--", label="ط­ط¯ ط£ط¹ظ„ظ‰ 2.2")
                ax.set_xticks(range(len(labels_short)))
                ax.set_xticklabels(labels_short, fontsize=8, rotation=30)
                ax.set_title(prepare_text("ظ…ظ‚ط§ط±ظ†ط© ظ…ط¹ط¯ظ„ ط§ظ„طھط­ظˆظٹظ„ FCR"), fontsize=13)
                ax.legend(fontsize=9)

        elif chart_type == "mort":
            labels = [f"{b['warehouse_name']}\n{b['batch_num'] or b['id']}" for b in batches]
            vals   = [b["mort_rate"] or 0 for b in batches]
            colors = [CLR["profit"] if v <= 3 else CLR["warn"] if v <= 6 else CLR["loss"] for v in vals]
            ax.bar(range(len(labels)), vals, color=colors, width=0.6)
            ax.axhline(3, color=CLR["profit"], linewidth=1.2, linestyle="--", label="ط·ط¨ظٹط¹ظٹ â‰¤3%")
            ax.axhline(6, color=CLR["loss"],   linewidth=1.2, linestyle="--", label="طھط­ط°ظٹط± >6%")
            ax.set_xticks(range(len(labels)))
            ax.set_xticklabels(labels, fontsize=8, rotation=30, ha="right")
            ax.set_title(prepare_text("ظ…ط¹ط¯ظ„ ط§ظ„ظ†ط§ظپظ‚% ظ„ظƒظ„ ط¯ظپط¹ط©"), fontsize=13)
            ax.set_ylabel(prepare_text("ط§ظ„ظ†ط§ظپظ‚%"))
            ax.legend(fontsize=9)

        elif chart_type == "annual":
            yr_net = {}
            for b in batches:
                try:
                    yr = datetime.strptime(b["date_in"], "%Y-%m-%d").year
                except: continue
                yr_net[yr] = yr_net.get(yr, 0) + (b["net_result"] or 0)
            if yr_net:
                years = sorted(yr_net.keys())
                vals  = [yr_net[y] for y in years]
                colors = [CLR["profit"] if v >= 0 else CLR["loss"] for v in vals]
                ax.bar(years, vals, color=colors, width=0.5)
                ax.plot(years, vals, "o-", color=CLR["nav"], linewidth=2, markersize=6)
                ax.axhline(0, color="gray", linewidth=0.8, linestyle="--")
                ax.set_xticks(years)
                ax.set_title(prepare_text("ط§ظ„ط±ط¨ط­ ط§ظ„ط³ظ†ظˆظٹ ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ"), fontsize=13)
                ax.set_ylabel(prepare_text("ط§ظ„ط±ط¨ط­ (ط±ظٹط§ظ„)"))
                for yr, val in zip(years, vals):
                    ax.text(yr, val + max(abs(v) for v in vals)*0.02,
                            f"{val:,.0f}", ha="center", va="bottom", fontsize=9)

        elif chart_type == "season":
            season_net = {}
            for b in batches:
                try:
                    mo = datetime.strptime(b["date_in"], "%Y-%m-%d").month
                    s  = self._get_season(mo)
                except: continue
                season_net[s] = season_net.get(s, 0) + (b["net_result"] or 0)
            if season_net:
                labels = list(season_net.keys())
                vals   = [season_net[s] for s in labels]
                colors_s = ["#3B8BD4","#1D9E75","#EF9F27","#D85A30"][:len(labels)]
                wedges, texts, autotexts = ax.pie(
                    [abs(v) for v in vals], labels=labels,
                    colors=colors_s, autopct="%1.1f%%",
                    startangle=90, pctdistance=0.8)
                ax.set_title(prepare_text("طھظˆط²ظٹط¹ ط§ظ„ط±ط¨ط­ظٹط© ط­ط³ط¨ ط§ظ„ظ…ظˆط³ظ…"), fontsize=13)

        fig.tight_layout(pad=2.0)
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frm)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    # طھطµط¯ظٹط± Excel ط´ط§ظ…ظ„ ظ„ظ„طھط­ظ„ظٹظ„ط§طھ
    # â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
    def _export_excel(self):
        if not HAS_OPENPYXL:
            return messagebox.showerror("ط®ط·ط£", "ظٹط±ط¬ظ‰ طھط«ط¨ظٹطھ openpyxl", parent=self)
        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx", filetypes=[("Excel","*.xlsx")],
            initialfile=f"ط§ظ„طھط­ظ„ظٹظ„ط§طھ_ط§ظ„ظ…طھظ‚ط¯ظ…ط©_{datetime.now().strftime('%Y%m%d')}.xlsx",
            parent=self)
        if not path: return

        wb  = openpyxl.Workbook()
        hdr_fill   = PatternFill("solid", fgColor="1F4E79")
        profit_fill= PatternFill("solid", fgColor="E2EFDA")
        loss_fill  = PatternFill("solid", fgColor="FCE4D6")
        warn_fill  = PatternFill("solid", fgColor="FFF2CC")
        center     = Alignment(horizontal="center", vertical="center", wrap_text=True)
        brd = Border(
            left=Side(style="thin", color="AAAAAA"),
            right=Side(style="thin", color="AAAAAA"),
            top=Side(style="thin", color="AAAAAA"),
            bottom=Side(style="thin", color="AAAAAA"))

        batches = db.fetch_all("SELECT * FROM v_batches ORDER BY warehouse_name, date_in")

        # â”€â”€ ظˆط±ظ‚ط© 1: ظ…ظ‚ط§ط±ظ†ط© ط§ظ„ط¯ظپط¹ط§طھ â”€â”€
        ws1 = wb.active; ws1.title = "ظ…ظ‚ط§ط±ظ†ط© ط§ظ„ط¯ظپط¹ط§طھ"; ws1.sheet_view.rightToLeft = True
        cmp_hdrs = ["ط§ظ„ط¹ظ†ط¨ط±","ط±ظ‚ظ… ط§ظ„ط¯ظپط¹ط©","طھط§ط±ظٹط® ط§ظ„ط¯ط®ظˆظ„","ط§ظ„ط£ظٹط§ظ…","ط§ظ„ظƒطھط§ظƒظٹطھ",
                    "FCR","ظ†ط§ظپظ‚%","ظ…طھظˆط³ط· ظˆط²ظ†",
                    "ط³ط¹ط±/ط·ط§ط¦ط±","طھظƒظ„ظپط©/ط·ط§ط¦ط±","ط¥ظٹط±ط§ط¯/ط·ط§ط¦ط±","ط±ط¨ط­/ط·ط§ط¦ط±",
                    "ط¥ط¬ظ…ط§ظ„ظٹ ط±ط¨ط­","ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©","طھطµظ†ظٹظپ ط§ظ„ط£ط¯ط§ط،"]
        for ci, h in enumerate(cmp_hdrs, 1):
            cell = ws1.cell(1, ci, h)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = hdr_fill; cell.alignment = center
            ws1.column_dimensions[get_column_letter(ci)].width = 14

        for ri, b in enumerate(batches, 2):
            sold = max(b["total_sold"] or 1, 1)
            cost = b["total_cost"] or 0; rev = b["total_rev"] or 0; net = b["net_result"] or 0
            fcr = b["fcr"] or 0; mort = b["mort_rate"] or 0; avg_w = b["avg_weight"] or 0
            mort_pct = mort
            score = sum([
                2 if fcr <= 1.7 else (1 if fcr <= 2.0 else 0),
                2 if mort <= 3  else (1 if mort <= 5   else 0),
                2 if (net/sold) >= 5 else (1 if (net/sold) >= 2 else 0),
            ])
            perf = ("ظ…ظ…طھط§ط²" if score>=5 else "ط¬ظٹط¯" if score>=3
                    else "ظ…طھظˆط³ط·" if score>=1 else "ط¶ط¹ظٹظپ")
            row_vals = [
                b["warehouse_name"], b["batch_num"] or str(b["id"]),
                b["date_in"], b["days"] or 0, b["chicks"] or 0,
                round(fcr,3), round(mort_pct,2), round(avg_w,2),
                round(b["avg_price"] or 0, 2),
                round(cost/sold, 2), round(rev/sold, 2), round(net/sold, 2),
                round(net, 0), round(b["share_val"] or 0, 0), perf,
            ]
            for ci, v in enumerate(row_vals, 1):
                cell = ws1.cell(ri, ci, v); cell.alignment = center; cell.border = brd
            fill = profit_fill if net >= 0 else loss_fill
            for ci in range(1, len(row_vals)+1):
                ws1.cell(ri, ci).fill = fill

        # â”€â”€ ظˆط±ظ‚ط© 2: ط§ظ„طھط­ظ„ظٹظ„ ط§ظ„ط´ظ‡ط±ظٹ â”€â”€
        ws2 = wb.create_sheet("ط§ظ„طھط­ظ„ظٹظ„ ط§ظ„ط´ظ‡ط±ظٹ"); ws2.sheet_view.rightToLeft = True
        m_hdrs = ["ط§ظ„ط´ظ‡ط±","ط§ظ„ط³ظ†ط©","ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ظƒطھط§ظƒظٹطھ",
                  "ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ",
                  "طµط§ظپظٹ ط§ظ„ط±ط¨ط­/ط®ط³ط§ط±ط©","ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©",
                  "ظ…طھظˆط³ط· FCR","ظ…طھظˆط³ط· ط§ظ„ظ†ط§ظپظ‚%"]
        for ci, h in enumerate(m_hdrs, 1):
            cell = ws2.cell(1, ci, h)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = hdr_fill; cell.alignment = center
            ws2.column_dimensions[get_column_letter(ci)].width = 15

        monthly = {}
        for b in batches:
            try:
                dt  = datetime.strptime(b["date_in"], "%Y-%m-%d")
                key = (dt.year, dt.month)
            except: continue
            if key not in monthly:
                monthly[key] = {"count":0,"chicks":0,"cost":0,"rev":0,
                                "net":0,"share":0,"fcr_sum":0,"mort_sum":0,"fcr_cnt":0}
            d = monthly[key]
            d["count"]   += 1; d["chicks"] += b["chicks"] or 0
            d["cost"]    += b["total_cost"] or 0; d["rev"] += b["total_rev"] or 0
            d["net"]     += b["net_result"] or 0; d["share"] += b["share_val"] or 0
            if b["fcr"] and b["fcr"] > 0:
                d["fcr_sum"] += b["fcr"]; d["fcr_cnt"] += 1
            d["mort_sum"] += b["mort_rate"] or 0

        for ri, (yr, mo) in enumerate(sorted(monthly.keys()), 2):
            d = monthly[(yr, mo)]
            cnt = d["count"] or 1
            avg_fcr  = round(d["fcr_sum"]/d["fcr_cnt"],3) if d["fcr_cnt"] else 0
            avg_mort = round(d["mort_sum"]/cnt, 2)
            net = d["net"]
            row = [self.MONTHS_AR.get(mo,str(mo)), yr, d["count"],
                   d["chicks"], round(d["cost"],0), round(d["rev"],0),
                   round(net,0), round(d["share"],0),
                   avg_fcr if avg_fcr else "â€”", avg_mort]
            for ci, v in enumerate(row, 1):
                cell = ws2.cell(ri, ci, v); cell.alignment = center; cell.border = brd
                if ci in [5,6,7,8]: cell.number_format = "#,##0"
            fill = profit_fill if net >= 0 else loss_fill
            for ci in range(1, len(row)+1):
                ws2.cell(ri, ci).fill = fill

        # â”€â”€ ظˆط±ظ‚ط© 3: ط§ظ„طھط­ظ„ظٹظ„ ط§ظ„ظ…ظˆط³ظ…ظٹ â”€â”€
        ws3 = wb.create_sheet("ط§ظ„طھط­ظ„ظٹظ„ ط§ظ„ظ…ظˆط³ظ…ظٹ"); ws3.sheet_view.rightToLeft = True
        s_hdrs = ["ط§ظ„ظ…ظˆط³ظ…","ط§ظ„ط³ظ†ط©","ط¹ط¯ط¯ ط§ظ„ط¯ظپط¹ط§طھ","ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„طھظƒط§ظ„ظٹظپ",
                  "ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¥ظٹط±ط§ط¯ط§طھ","طµط§ظپظٹ ط§ظ„ط±ط¨ط­/ط®ط³ط§ط±ط©",
                  "ظ†طµظٹط¨ ط§ظ„ط´ط±ظƒط©","ظ…طھظˆط³ط· FCR","ظ…طھظˆط³ط· ط§ظ„ظ†ط§ظپظ‚%"]
        for ci, h in enumerate(s_hdrs, 1):
            cell = ws3.cell(1, ci, h)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = hdr_fill; cell.alignment = center
            ws3.column_dimensions[get_column_letter(ci)].width = 15

        seasonal = {}
        for b in batches:
            try:
                dt = datetime.strptime(b["date_in"], "%Y-%m-%d")
                s  = self._get_season(dt.month)
                key = (dt.year, s)
            except: continue
            if key not in seasonal:
                seasonal[key] = {"count":0,"cost":0,"rev":0,"net":0,"share":0,
                                  "fcr_sum":0,"mort_sum":0,"fcr_cnt":0}
            d = seasonal[key]
            d["count"] += 1; d["cost"] += b["total_cost"] or 0
            d["rev"]   += b["total_rev"] or 0; d["net"] += b["net_result"] or 0
            d["share"] += b["share_val"] or 0
            if b["fcr"] and b["fcr"] > 0:
                d["fcr_sum"] += b["fcr"]; d["fcr_cnt"] += 1
            d["mort_sum"] += b["mort_rate"] or 0

        for ri, (yr, s) in enumerate(sorted(seasonal.keys()), 2):
            d = seasonal[(yr, s)]
            cnt = d["count"] or 1
            avg_fcr  = round(d["fcr_sum"]/d["fcr_cnt"],3) if d["fcr_cnt"] else 0
            avg_mort = round(d["mort_sum"]/cnt, 2)
            net = d["net"]
            row = [s, yr, d["count"], round(d["cost"],0), round(d["rev"],0),
                   round(net,0), round(d["share"],0),
                   avg_fcr if avg_fcr else "â€”", avg_mort]
            for ci, v in enumerate(row, 1):
                cell = ws3.cell(ri, ci, v); cell.alignment = center; cell.border = brd
                if ci in [4,5,6,7]: cell.number_format = "#,##0"
            fill = profit_fill if net >= 0 else loss_fill
            for ci in range(1, len(row)+1):
                ws3.cell(ri, ci).fill = fill

        try:
            wb.save(path)
            messagebox.showinfo("طھظ…", f"طھظ… طھطµط¯ظٹط± ط§ظ„طھط­ظ„ظٹظ„ط§طھ ط¨ظ†ط¬ط§ط­!\n{path}", parent=self)
            try: os.startfile(path)
            except: pass
        except PermissionError:
            messagebox.showerror("ط®ط·ط£", f"ط§ظ„ظ…ظ„ظپ ظ…ظپطھظˆط­ ظپظٹ Excel! ط£ط؛ظ„ظ‚ظ‡ ط£ظˆظ„ط§ظ‹.\n{path}", parent=self)
        except Exception as _ex:
            messagebox.showerror("ط®ط·ط£", f"ظپط´ظ„ ط§ظ„ط­ظپط¸:\n{_ex}", parent=self)



# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
# ظ…ط±ظƒط² ط§ظ„ط¥ط¯ط®ط§ظ„ط§طھ â€” ظƒظ„ ط¹ظ…ظ„ظٹط§طھ ط§ظ„ط¥ط¯ط®ط§ظ„ ظپظٹ ظ†ط§ظپط°ط© ظˆط§ط­ط¯ط©
# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
class BatchSalesReportWindow(ToplevelBase):
    """ظ†ط§ظپط°ط© طھظ‚ط±ظٹط± ظ…ط¨ظٹط¹ط§طھ ط¯ظپط¹ط© â€” ط¢ط¬ظ„ + ظ†ظ‚ط¯ط§ظ‹ + ط³ظˆظ‚"""
    def __init__(self, master, batch_id=None):
        super().__init__(master)
        self.title("ًں“‹ طھظ‚ط±ظٹط± ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¯ظپط¹ط©")
        self.geometry("1050x650")
        if not HAS_TTKB: self.configure(bg=CLR["bg"])
        self.resizable(True, True)
        self.grab_set()
        self._bid = batch_id
        self._build()
        if batch_id: self._load(batch_id)

    def _build(self):
        hdr = UIFrame(self, bg=CLR["header"], pady=10); hdr.pack(fill="x")
        UILabel(hdr, text="ًں“‹ طھظ‚ط±ظٹط± ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¯ظپط¹ط© â€” ط¢ط¬ظ„ + ظ†ظ‚ط¯ط§ظ‹ + ط³ظˆظ‚",
                font=FT_TITLE, bg=CLR["header"], fg="white").pack(side="right", padx=16)
        UIButton(hdr, text="ًں–¨ PDF", font=FT_BODY, bg="#ffd966", fg="#333",
                 relief="flat", cursor="hand2", padx=12,
                 command=self._export_pdf).pack(side="left", padx=10)

        # ظپظ„طھط± ط§ظ„ط¯ظپط¹ط©
        fbar = UIFrame(self, bg=CLR["info_bg"], pady=6, padx=12); fbar.pack(fill="x")
        UILabel(fbar, text="ط§ظ„ط¯ظپط¹ط©:", font=FT_SMALL, bg=CLR["info_bg"]).pack(side="right", padx=4)
        batches = db.fetch_all("SELECT id, batch_num, warehouse_name, date_in FROM v_batches ORDER BY date_in DESC")
        items = [f"{b['warehouse_name']} â€” {b['batch_num'] or b['id']} ({b['date_in']})" for b in batches]
        self._bmap = {items[i]: batches[i]["id"] for i in range(len(items))}
        self.v_batch = tk.StringVar()
        cbo = ttk.Combobox(fbar, textvariable=self.v_batch, values=items, width=55, font=FT_BODY, state="readonly")
        cbo.pack(side="right", padx=4)
        if self._bid:
            for item, bid in self._bmap.items():
                if bid == self._bid: self.v_batch.set(item); break
        cbo.bind("<<ComboboxSelected>>", lambda e: self._load(self._bmap.get(self.v_batch.get())))
        UIButton(fbar, text="ًں”„", font=FT_SMALL, bg=CLR["info_bg"], relief="flat",
                 command=lambda: self._load(self._bmap.get(self.v_batch.get()))).pack(side="right", padx=2)

        nb = ttk.Notebook(self); nb.pack(fill="both", expand=True, padx=8, pady=6)
        self.tab_ajl  = UIFrame(nb, bg=CLR["bg"]); nb.add(self.tab_ajl,  text="ًں“„ ط¢ط¬ظ„")
        self.tab_cash = UIFrame(nb, bg=CLR["bg"]); nb.add(self.tab_cash, text="ًں’µ ظ†ظ‚ط¯ط§ظ‹")
        self.tab_mkt  = UIFrame(nb, bg=CLR["bg"]); nb.add(self.tab_mkt,  text="ًںڈھ ط§ظ„ط³ظˆظ‚")
        self.tab_sum  = UIFrame(nb, bg=CLR["bg"]); nb.add(self.tab_sum,  text="ًں“ٹ ط§ظ„ظ…ظ„ط®طµ")

        def make_tree(parent, cols, widths):
            frm = UIFrame(parent, bg=CLR["bg"]); frm.pack(fill="both", expand=True)
            t = ttk.Treeview(frm, columns=cols, show="headings")
            for c, w in zip(cols, widths):
                t.heading(c, text=c, anchor="center"); t.column(c, width=w, anchor="center")
            sb = ttk.Scrollbar(frm, command=t.yview); t.configure(yscrollcommand=sb.set)
            sb.pack(side="left", fill="y"); t.pack(fill="both", expand=True)
            return t

        cols_f = ("#","طھط§ط±ظٹط®","ط§ظ„ط¹ظ…ظٹظ„","ط§ظ„ظƒظ…ظٹط©","ط§ظ„ط³ط¹ط±","ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ")
        self.tree_ajl  = make_tree(self.tab_ajl,  cols_f, [35,100,220,80,90,110])
        self.lbl_ajl   = UILabel(self.tab_ajl,  text="", font=FT_BODY, bg=CLR["profit_bg"], fg=CLR["profit"])
        self.lbl_ajl.pack(fill="x", padx=8, pady=4)
        self.tree_cash = make_tree(self.tab_cash, cols_f, [35,100,220,80,90,110])
        self.lbl_cash  = UILabel(self.tab_cash, text="", font=FT_BODY, bg=CLR["profit_bg"], fg=CLR["profit"])
        self.lbl_cash.pack(fill="x", padx=8, pady=4)
        cols_m = ("#","طھط§ط±ظٹط®","ط§ظ„ظ…ظƒطھط¨","ط§ظ„ظ…ط±ط³ظ„","ط§ظ„ظˆظپظٹط§طھ","ط§ظ„ظ…ط¨ط§ط¹","طµط§ظپظٹ ط§ظ„ظپط§طھظˆط±ط©","ط§ظ„ظپط§طھظˆط±ط©")
        self.tree_mkt  = make_tree(self.tab_mkt,  cols_m, [35,100,160,90,80,80,110,100])
        self.lbl_mkt   = UILabel(self.tab_mkt,  text="", font=FT_BODY, bg=CLR["profit_bg"], fg=CLR["profit"])
        self.lbl_mkt.pack(fill="x", padx=8, pady=4)
        self.sum_frm   = UIFrame(self.tab_sum, bg=CLR["bg"]); self.sum_frm.pack(fill="both", expand=True, padx=20, pady=20)

    def _load(self, batch_id):
        if not batch_id: return
        self._bid = batch_id
        curr = db.get_setting("currency", "ط±ظٹط§ظ„")
        all_farm = db.fetch_all("SELECT * FROM farm_sales WHERE batch_id=? ORDER BY sale_date", (batch_id,))
        ajl=[]; cash=[]
        for r in all_farm:
            r=dict(r)
            stype=r.get("sale_type") or "ط¢ط¬ظ„"
            if "(ظ†ظ‚ط¯ط§ظ‹)" in str(r.get("customer","")) and stype=="ط¢ط¬ظ„": stype="ظ†ظ‚ط¯ط§ظ‹"
            (cash if stype=="ظ†ظ‚ط¯ط§ظ‹" else ajl).append(r)

        def fill_farm(tree, lbl, rows):
            tree.delete(*tree.get_children())
            tq=tv=0
            for i,r in enumerate(rows,1):
                tree.insert("","end",values=(i,r.get("sale_date",""),r["customer"] or "",
                    f"{r['qty']:,}",f"{r['price']:,.2f}",f"{r['total_val']:,.0f}"))
                tq+=r["qty"]; tv+=r["total_val"]
            lbl.config(text=f"  ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ: {tq:,} ط·ط§ط¦ط± | {tv:,.0f} {curr} | {len(rows)} ظپط§طھظˆط±ط©")
            return tq, tv

        aq,av=fill_farm(self.tree_ajl, self.lbl_ajl, ajl)
        cq,cv=fill_farm(self.tree_cash,self.lbl_cash,cash)

        self.tree_mkt.delete(*self.tree_mkt.get_children())
        mkt=db.fetch_all("SELECT * FROM market_sales WHERE batch_id=? ORDER BY sale_date",(batch_id,))
        ts=td=tq2=tv2=0
        for i,r in enumerate(mkt,1):
            r=dict(r)
            self.tree_mkt.insert("","end",values=(i,r.get("sale_date",""),r["office"] or "",
                f"{r['qty_sent']:,}",f"{r['deaths']:,}",f"{r['qty_sold']:,}",
                f"{r['net_val']:,.0f}",r.get("inv_num","") or ""))
            ts+=r["qty_sent"]; td+=r["deaths"]; tq2+=r["qty_sold"]; tv2+=r["net_val"]
        self.lbl_mkt.config(text=f"  ظ…ط±ط³ظ„: {ts:,} | ظˆظپظٹط§طھ: {td:,} | ظ…ط¨ط§ط¹: {tq2:,} | طµط§ظپظٹ: {tv2:,.0f} {curr}")

        for w in self.sum_frm.winfo_children(): w.destroy()
        rows_s=[
            ("ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط± â€” ط¢ط¬ظ„",  aq,    av,    "#e8f5e9"),
            ("ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط± â€” ظ†ظ‚ط¯ط§ظ‹", cq,    cv,    "#e3f2fd"),
            ("ط¥ط¬ظ…ط§ظ„ظٹ ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط¹ظ†ط¨ط±",  aq+cq, av+cv, "#c8e6c9"),
            ("ظ…ط¨ظٹط¹ط§طھ ط§ظ„ط³ظˆظ‚",          tq2,   tv2,   "#fff9c4"),
            ("ط§ظ„ط¥ط¬ظ…ط§ظ„ظٹ ط§ظ„ط¹ط§ظ…",         aq+cq+tq2, av+cv+tv2, "#1F4E79"),
        ]
        tk.Label(self.sum_frm,text="ظ…ظ„ط®طµ ط§ظ„ظ…ط¨ظٹط¹ط§طھ",font=FT_TITLE).grid(row=0,column=0,columnspan=3,pady=(0,10))
        for ci,lbl in enumerate(["ط§ظ„ط¨ظ†ط¯",f"ط§ظ„ظƒظ…ظٹط©",f"ط§ظ„ظ‚ظٹظ…ط© ({curr})"]):
            tk.Label(self.sum_frm,text=lbl,font=FT_HEADER,bg=CLR["header"],fg="white",
                     padx=10,pady=5).grid(row=1,column=ci,sticky="nsew",padx=1,pady=1)
        for ri,(lbl,qty,val,bg) in enumerate(rows_s,2):
            fg="white" if bg=="#1F4E79" else CLR["text"]
            tk.Label(self.sum_frm,text=lbl,font=FT_BODY,bg=bg,fg=fg,padx=10,pady=6).grid(row=ri,column=0,sticky="nsew",padx=1,pady=1)
            tk.Label(self.sum_frm,text=f"{qty:,}",font=("Arial",11,"bold"),bg=bg,fg=fg,padx=10).grid(row=ri,column=1,sticky="nsew",padx=1,pady=1)
            tk.Label(self.sum_frm,text=f"{val:,.0f}",font=("Arial",11,"bold"),bg=bg,fg=fg,padx=10).grid(row=ri,column=2,sticky="nsew",padx=1,pady=1)
        self.sum_frm.columnconfigure(0,weight=3); self.sum_frm.columnconfigure(1,weight=1); self.sum_frm.columnconfigure(2,weight=2)

    def _export_pdf(self):
        if not self._bid: return messagebox.showwarning("طھظ†ط¨ظٹظ‡","ط§ط®طھط± ط¯ظپط¹ط© ط£ظˆظ„ط§ظ‹",parent=self)
        root=self.master
        while root and not hasattr(root, "_export_sales_pdf"):
            root = root.master
        if not root:
            return messagebox.showerror("خطأ", "تعذر الوصول إلى نافذة التطبيق الرئيسية", parent=self)
        root._export_sales_pdf(_batch_id=self._bid)


