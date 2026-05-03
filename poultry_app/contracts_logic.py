def rent_mode_label(mode):
    if mode == "per_batch":
        return "لكل دفعة"
    if mode == "contract_period":
        return "لفترة العقد"
    return "غير محدد"


def evaluate_partner_contract(
    db,
    warehouse_name,
    partner_name,
    ref_date,
    batch_id,
    cost_values,
    feed_qty,
    rent_value,
    fmt_num,
):
    contract = db.get_active_contract_for_partner(warehouse_name, partner_name, ref_date=ref_date)
    if not contract:
        return None, {}, [], 0.0

    items = db.get_contract_items(contract["id"])
    overruns = []
    total_tracked = sum(float(v or 0) for v in cost_values.values())

    for code, item in items.items():
        actual = float(cost_values.get(code, 0) or 0)
        limit_amount = float(item.get("limit_amount", 0) or 0)
        if limit_amount > 0 and actual > limit_amount:
            overruns.append(f"{item.get('name_ar') or code}: {fmt_num(actual)} / {fmt_num(limit_amount)}")

    feed_trans_rate = float(contract.get("feed_trans_ton_rate", 0) or 0)
    feed_trans_actual = float(cost_values.get("feed_trans", 0) or 0)
    if feed_trans_rate > 0 and feed_qty > 0:
        allowed_feed_trans = feed_trans_rate * feed_qty
        if feed_trans_actual > allowed_feed_trans:
            overruns.append(
                f"أجور نقل العلف: {fmt_num(feed_trans_actual)} / {fmt_num(allowed_feed_trans)} على أساس {fmt_num(feed_qty)} طن"
            )

    rent_mode = contract.get("rent_mode") or ""
    rent_amount = float(contract.get("rent_amount", 0) or 0)
    if rent_amount > 0 and rent_mode:
        if rent_mode == "per_batch":
            if rent_value > rent_amount:
                overruns.append(f"إيجار العنبر للدفعة: {fmt_num(rent_value)} / {fmt_num(rent_amount)}")
        elif rent_mode == "contract_period":
            params = [contract["warehouse_id"], contract["partner_name"]]
            query = "SELECT COALESCE(SUM(rent_val),0) AS s FROM batches WHERE warehouse_id=? AND partner_name=?"
            if contract.get("date_from"):
                query += " AND date_in>=?"
                params.append(contract["date_from"])
            if contract.get("date_to"):
                query += " AND date_in<=?"
                params.append(contract["date_to"])
            if batch_id:
                query += " AND id<>?"
                params.append(batch_id)
            row = db.fetch_one(query, tuple(params))
            total_period_rent = float((row["s"] if row else 0) or 0) + rent_value
            if total_period_rent > rent_amount:
                overruns.append(f"إيجار فترة العقد: {fmt_num(total_period_rent)} / {fmt_num(rent_amount)}")

    total_limit = float(contract.get("total_limit", 0) or 0)
    if total_limit > 0 and total_tracked > total_limit:
        overruns.insert(0, f"إجمالي التشغيل: {fmt_num(total_tracked)} / {fmt_num(total_limit)}")

    return contract, items, overruns, total_tracked


def build_contract_info_text(contract, items_count, total_tracked, fmt_num):
    total_limit = float(contract.get("total_limit", 0) or 0)
    feed_rate = contract.get("feed_trans_ton_rate") or 0
    rent_amount = contract.get("rent_amount") or 0
    return (
        f"العقد النشط: {contract.get('contract_name') or contract.get('partner_name')} | "
        f"الشريك: {contract.get('partner_name')} | العنبر: {contract.get('warehouse_name')} | "
        f"الفترة: {contract.get('date_from') or 'غير محدد'} → {contract.get('date_to') or 'غير محدد'} | "
        f"بنود العقد: {items_count} | "
        f"نقل العلف/طن: {fmt_num(feed_rate) if feed_rate else 'غير محدد'} | "
        f"الإيجار: {rent_mode_label(contract.get('rent_mode'))} "
        f"{fmt_num(rent_amount) if rent_amount else ''} | "
        f"الإجمالي المتفق: {fmt_num(total_limit) if total_limit else 'غير محدد'} | "
        f"المستخدم حاليًا: {fmt_num(total_tracked)}"
    )
