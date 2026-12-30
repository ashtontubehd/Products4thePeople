#!/usr/bin/env python3
"""Offline fail-closed review gate. No network, storefront access or mutations."""
import argparse, datetime as dt, json, math, sys
from urllib.parse import urlsplit
from pathlib import Path

def num(v): return type(v) in (int,float) and math.isfinite(v) and v >= 0
def positive(v): return num(v) and v > 0
def yes(v): return v is True
def valid_url(v):
    try:
        u=urlsplit(v)
        return u.scheme=="https" and bool(u.hostname) and not(u.username or u.password)
    except (TypeError,ValueError,AttributeError): return False
def nonempty(v): return isinstance(v,str) and bool(v.strip())
def parse_time(v):
    try:
        t=dt.datetime.fromisoformat(v.replace("Z","+00:00"))
        return t if t.tzinfo else None
    except (TypeError,ValueError,AttributeError): return None

GLOBAL = {
 "fees_verified":"Actual processor fees not verified",
 "launch_approval":"Owner launch approval absent",
 "checkout_tested":"End-to-end sandbox checkout not verified",
 "secure_server_checkout_verified":"Secure price and customer privacy not verified",
 "inventory_and_webhooks_tested":"Stock and payment webhook handling not verified",
 "shipping_returns_tax_approved":"Shipping, return and tax policy not approved",
 "fulfillment_and_support_tested":"Fulfillment and customer support process not tested",
}
ROLES={"hero","detail","lifestyle","feature"}

def validate(data):
    p=data.get("policy",{}); now=parse_time(data.get("as_of")); maxage=p.get("evidence_max_age_hours",24)
    global_blocks=[message for k,message in GLOBAL.items() if not yes(p.get(k))]
    if not (now and positive(maxage) and maxage<=72): global_blocks.append("Invalid audit date or evidence freshness window")
    rates=("minimum_contribution_margin","payment_fee_rate","return_allowance_rate")
    if any(not num(p.get(k)) or p[k]>=1 for k in rates) or not num(p.get("payment_fee_fixed")): global_blocks.append("Invalid or missing contribution assumptions")
    if not positive(p.get("minimum_contribution_margin")):global_blocks.append("Set positive contribution target")
    seen=set(); rows=[]
    for x in data.get("products",[]):
        b=list(global_blocks); add=lambda cond,msg: b.append(msg) if not cond else None
        ident=x.get("id"); name=x.get("name"); variant=x.get("selected_variant"); qty=x.get("sku_quantity")
        add(nonempty(ident) and nonempty(name),"Missing product identity")
        add(x.get("status") in {"Draft","Review","Active"},"Missing/unknown catalog status")
        key=(ident,variant);add(key not in seen,"Duplicate exact SKU evidence");seen.add(key)
        add(valid_url(x.get("supplier_url")),"Exact supplier URL missing")
        add(nonempty(variant) and type(qty) is int and qty>0 and yes(x.get("variant_verified")),"Exact variant/quantity not verified")
        available=x.get("available_units")
        add(type(available) is int and available>0 and yes(x.get("repeat_order_quantity_allowed")),"Sellable repeat stock/order limits unverified")
        checked=parse_time(x.get("checked_at"))
        fresh=bool(now and checked and positive(maxage) and 0 <= (now-checked).total_seconds() <= maxage*3600)
        add(fresh and nonempty(x.get("evidence_note")),"Missing, future-dated or stale supplier evidence")
        add(x.get("price_basis") in {"repeat_quote","regular_repeat_listing"} and yes(x.get("ordinary_repeat_price_verified")) and num(x.get("repeat_unit_cost")),"Actual NON-first-time repeat item price not verified")
        add(num(x.get("supplier_shipping")) and yes(x.get("shipping_verified")) and nonempty(x.get("destination")),"Actual supplier shipping/destination unverified")
        add(nonempty(x.get("supplier_delivery_window")) and yes(x.get("delivery_verified")),"Actual delivery estimate unverified")
        add(num(x.get("other_landed_costs")) and yes(x.get("all_landed_costs_verified")),"Other landed costs or duties not verified")
        add(positive(x.get("retail_price")) and num(x.get("customer_shipping_charge")) and yes(x.get("customer_charge_verified")),"Actual shopper delivered pre-tax price unverified")
        add(positive(x.get("competitor_delivered_price")) and valid_url(x.get("competitor_url")) and yes(x.get("competitor_comparable_verified")),"Comparable delivered retail price unverified")
        gallery=x.get("gallery",[])
        media_ok=isinstance(gallery,list) and len(gallery)>=4 and all(isinstance(i,dict) and valid_url(i.get("url")) and yes(i.get("loads")) for i in gallery)
        if media_ok: media_ok=len({i["url"] for i in gallery})==len(gallery) and ROLES.issubset({i.get("role") for i in gallery})
        add(media_ok,"Gallery requires four unique, loading image roles")
        add(yes(x.get("gallery_matches_exact_variant")),"Gallery exact SKU/quantity match not verified")
        add(yes(x.get("gallery_rights_and_labeling_verified")),"Gallery rights/AI disclosure not verified")
        add(yes(x.get("truthful_copy_and_safety_verified")),"Truthful claims, safety or appropriate compliance not verified")
        add(yes(x.get("fulfillment_verified")),"Exact SKU fulfillment process unverified")
        financial=[x.get(k) for k in ("repeat_unit_cost","supplier_shipping","other_landed_costs","retail_price","customer_shipping_charge")]+[p.get(k) for k in ("payment_fee_rate","payment_fee_fixed","return_allowance_rate","minimum_contribution_margin")]
        math_result=None
        if all(num(v) for v in financial):
            item,ship,other,retail,customer_ship,rate,fixed,return_rate,target=financial
            delivered=retail+customer_ship; landed=item+ship+other
            if delivered>0 and rate<1 and return_rate<1:
                contrib=delivered-landed-(delivered*rate+fixed)-delivered*return_rate
                ad=p.get("ad_cost_per_order")
                math_result={"delivered_pre_tax":round(delivered,2),"landed":round(landed,2),"contribution_before_ads":round(contrib,2),"contribution_margin":round(contrib/delivered,4),"break_even_ad_cost":round(max(0,contrib),2),"after_assumed_ads":round(contrib-ad,2) if num(ad) else None,"scenario_only":bool(not yes(x.get("ordinary_repeat_price_verified")) or not yes(x.get("shipping_verified")) or not yes(x.get("all_landed_costs_verified")) or not yes(x.get("customer_charge_verified")) or not yes(p.get("fees_verified")))}
                add(contrib/delivered>=target,"Contribution below target before ads")
                if num(ad):add(contrib>ad,"Contribution does not cover planned ad cost")
            else:b.append("Invalid delivered price or percentage assumptions")
        else:b.append("Margin calculation incomplete")
        rows.append({"id":ident,"name":name,"variant":variant,"status":x.get("status"),"decision":"HOLD" if b else "READY_FOR_OWNER_REVIEW","active_risk":bool(b and x.get("status")=="Active"),"blockers":b,"economics":math_result})
    return {"as_of":data.get("as_of"),"total":len(rows),"ready_for_owner_review":sum(x["decision"]=="READY_FOR_OWNER_REVIEW" for x in rows),"hold":sum(x["decision"]=="HOLD" for x in rows),"active_risk":sum(x["active_risk"] for x in rows),"can_auto_publish":False,"products":rows}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("evidence",type=Path);ap.add_argument("--out",type=Path)
    args=ap.parse_args()
    try:
        data=json.loads(args.evidence.read_text())
        if not isinstance(data,dict) or not isinstance(data.get("products"),list) or not data["products"]: raise ValueError("Nonempty products array required")
        report=validate(data)
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as e: print(f"INVALID EVIDENCE: {e}",file=sys.stderr);return 2
    output=json.dumps(report,indent=2)
    if args.out: args.out.write_text(output+"\n")
    else: print(output)
    return 1 if report["hold"] else 0
if __name__=="__main__": sys.exit(main())
