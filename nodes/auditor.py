def auditor_node(state):
    """
    The Conflict Resolver: Cross-references parsed billing items 
    against extracted policy constraints.
    """
    # 1. Load Data from State
    items = state.get("extracted_line_items", []) 
    rules = state.get("policy_constraints", {}) 
    
    # Track what we DON'T know for the UI
    missing_fields = [field for field in ["room_rent_limit", "copay_percent"] if field not in rules]
    
    # Basic Rule Extractions
    # Using float() cast to ensure math works if the LLM sent strings
    room_limit = float(rules.get("room_rent_limit", 0))
    copay_percent = float(rules.get("copay_percent", 0))
    copay_decimal = copay_percent / 100 if copay_percent > 1 else copay_percent
    exclusions = [str(e).lower() for e in rules.get("exclusions", [])]

    total_bill = 0.0
    non_payables_total = 0.0
    audit_logs = []

    # 2. Logic: Item-by-Item Audit
    for item in items:
        name = item.get('name', 'Unknown').lower()
        # Use subtotal if available, else calculate price * count
        price = float(item.get('price', 0))
        count = int(item.get('count', 1))
        item_total = item.get('subtotal', price * count)
        
        total_bill += item_total

        # --- A. Check Exclusions ---
        is_excluded = False
        for ex in exclusions:
            if ex.strip() and ex in name:
                non_payables_total += item_total
                audit_logs.append(f"🚫 EXCLUSION: '{item.get('name')}' matches policy exclusion '{ex}' (₹{item_total})")
                is_excluded = True
                break
        
        if is_excluded:
            continue

        # --- B. Check Room Rent Limit ---
        if ("room" in name or "suite" in name):
            if room_limit > 0:
                if price > room_limit:
                    daily_overage = price - room_limit
                    total_overage = daily_overage * count
                    non_payables_total += total_overage
                    audit_logs.append(f"🚩 LIMIT BREACH: {item.get('name')} is ₹{price}/day. Policy allows ₹{room_limit}/day. Leakage: ₹{total_overage}")
            else:
                audit_logs.append(f"⚠️ WARNING: Room rent found (₹{price}) but policy limit is unknown. Manual check required.")

    # 3. Final Financial Calculations
    covered_amount = total_bill - non_payables_total
    patient_copay_share = covered_amount * copay_decimal
    total_patient_liability = non_payables_total + patient_copay_share
    expected_insurance_payout = total_bill - total_patient_liability

    # 4. Final Return Structure
    return {
        "analysis": {
            "total_bill": round(total_bill, 2),
            "non_payables": round(non_payables_total, 2),
            "insurance_payout": round(expected_insurance_payout, 2),
            "patient_liability": round(total_patient_liability, 2),
            "analysis_status": "INCOMPLETE" if missing_fields else "COMPLETE",
            "manual_review_required": len(missing_fields) > 0 or not room_limit,
            "audit_flags": audit_logs
        },
        # Adding these keys at the top level so they are easy to find
        "total_leakage": round(non_payables_total, 2),
        "audit_findings": audit_logs
    }