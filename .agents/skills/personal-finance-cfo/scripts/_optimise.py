"""Shared exact-Decimal JSON CLI helpers for CFO optimisation scripts."""
from __future__ import annotations
import argparse, json, sys
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

CENT = Decimal("0.01")

def dec(value, label):
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError(f"{label} must be a decimal string or integer, never float/bool")
    try: result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc: raise ValueError(f"{label} must be numeric") from exc
    if not result.is_finite(): raise ValueError(f"{label} must be finite")
    return result

def money(value, label="amount"):
    result = dec(value, label)
    if result.as_tuple().exponent < -2: raise ValueError(f"{label} has more than 2 decimal places")
    return result

def load(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"), parse_float=lambda _: (_ for _ in ()).throw(ValueError("JSON decimals must be quoted strings")))
    except OSError as exc: raise ValueError(f"cannot read input: {exc}") from exc
    except json.JSONDecodeError as exc: raise ValueError(f"invalid JSON: {exc}") from exc
    if not isinstance(data, dict): raise ValueError("input JSON root must be an object")
    return data

def output(data):
    print(json.dumps(data, indent=2, sort_keys=True))

def run(kind, argv=None):
    p=argparse.ArgumentParser(description=f"Exact-Decimal CFO {kind.replace('_',' ')} analysis")
    p.add_argument("input", help="UTF-8 JSON input file; money values must be quoted decimal strings")
    args=p.parse_args(argv)
    try:
        data=load(args.input)
        result=ANALYSERS[kind](data)
        output({"status":"ok","classification":"calculated","result":result})
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr); return 2

def transactions(data):
    rows=data.get("transactions")
    if not isinstance(rows,list): raise ValueError("transactions must be a list")
    parsed=[]
    for i,row in enumerate(rows):
        if not isinstance(row,dict): raise ValueError(f"transactions[{i}] must be an object")
        amount=money(row.get("amount"),f"transactions[{i}].amount")
        when=date.fromisoformat(row.get("date",""))
        parsed.append({**row,"amount_d":amount,"date_d":when})
    return parsed

def leaks(data):
    rows=transactions(data); groups={}
    for r in rows:
        if r.get("direction","debit")!="debit" or r.get("type") in ("internal_transfer","credit_card_settlement"): continue
        key=str(r.get("merchant") or r.get("description") or "").strip().casefold()
        if not key: continue
        groups.setdefault(key,[]).append(r)
    found=[]
    for key,items in groups.items():
        items.sort(key=lambda x:x["date_d"])
        if len(items)<2: continue
        amounts=[x["amount_d"] for x in items]
        gap=(items[-1]["date_d"]-items[0]["date_d"]).days
        if gap < 20: continue
        monthly=amounts[-1]
        previous=amounts[-2]
        status="possible"
        found.append({"merchant":items[-1].get("merchant") or items[-1].get("description"),"occurrences":len(items),"latest_amount":str(monthly),"previous_amount":str(previous),"price_increase":str(monthly-previous) if monthly>previous else "0","annualised_latest_estimate":str(monthly*12),"classification":status,"evidence_dates":[x["date"] for x in items]})
    found.sort(key=lambda x: Decimal(x["annualised_latest_estimate"]),reverse=True)
    return {"recurring_candidates":found,"note":"Recurring pattern is a candidate, not proof of subscription or avoidability; annualised values are estimates."}

def fees(data):
    rows=transactions(data); kinds=("bank_charge","late_fee","card_interest","forex_markup","atm_fee")
    totals={k:Decimal("0") for k in kinds}
    evidence=[]
    for r in rows:
        category=str(r.get("fee_type") or r.get("type") or "")
        if category in totals and r.get("direction","debit")=="debit":
            totals[category]+=r["amount_d"]; evidence.append({"date":r["date"],"type":category,"amount":str(r["amount_d"])})
    return {"period_totals":{k:str(v) for k,v in totals.items()},"total":str(sum(totals.values(),Decimal("0"))),"evidence":evidence,"classification":"actual from supplied transactions"}

def trends(data):
    rows=transactions(data); monthly={}
    for r in rows:
        if r.get("direction","debit")!="debit" or r.get("type") in ("internal_transfer","credit_card_settlement"): continue
        cat=str(r.get("category") or "uncategorised")
        key=(r["date_d"].year,r["date_d"].month,cat)
        monthly[key]=monthly.get(key,Decimal("0"))+r["amount_d"]
    periods=sorted({(y,m) for y,m,c in monthly})
    if len(periods)<2: raise ValueError("at least two distinct months are required for trend comparison")
    current=periods[-1]; history=periods[:-1][-int(data.get("average_months",3)):]
    cats=sorted({c for y,m,c in monthly})
    result={}
    for cat in cats:
        cur=monthly.get((*current,cat),Decimal("0"))
        avg=sum((monthly.get((y,m,cat),Decimal("0")) for y,m in history),Decimal("0"))/Decimal(len(history))
        result[cat]={"current_month":str(cur),"recent_average":str(avg),"change":str(cur-avg),"change_percent":None if avg==0 else str((cur-avg)/avg*100)}
    return {"current_period":f"{current[0]:04d}-{current[1]:02d}","comparison_months":[f"{y:04d}-{m:02d}" for y,m in history],"categories":result}

def amortise(balance, annual_rate, payment):
    if balance<=0 or payment<=0: raise ValueError("balance and payment must be positive")
    monthly=annual_rate/Decimal("1200"); interest_total=Decimal("0"); months=0
    while balance>0 and months<1200:
        interest=balance*monthly
        principal=payment-interest
        if principal<=0: raise ValueError("payment does not exceed monthly interest")
        interest_total+=interest; balance-=principal; months+=1
    if balance>0: raise ValueError("repayment term exceeds 1200 months")
    return months,interest_total

def debt(data):
    debts=data.get("debts")
    if not isinstance(debts,list) or not debts: raise ValueError("debts must be a non-empty list")
    parsed=[]; scenarios=[]
    for i,d in enumerate(debts):
        bal=money(d.get("balance"),f"debts[{i}].balance")
        rate=dec(d.get("annual_rate_percent"),f"debts[{i}].annual_rate_percent")
        pay=money(d.get("monthly_payment"),f"debts[{i}].monthly_payment")
        extra=money(d.get("extra_monthly_payment","0"),f"debts[{i}].extra_monthly_payment")
        if bal<=0 or rate<0 or pay<=0 or extra<0: raise ValueError("balance/payment must be positive; rates and extra payment non-negative")
        months,interest=amortise(bal,rate,pay)
        item={"name":str(d.get("name",f"debt-{i+1}")),"balance":bal,"rate":rate,"payment":pay,"months":months,"interest":interest}
        parsed.append(item)
        if extra>0:
            faster_months,faster_interest=amortise(bal,rate,pay+extra)
            scenarios.append({"name":item["name"],"extra_monthly_payment":str(extra),"baseline_term_months":months,"accelerated_term_months":faster_months,"term_shortened_months":months-faster_months,"baseline_interest_estimate":str(interest),"accelerated_interest_estimate":str(faster_interest),"interest_saved_estimate":str(interest-faster_interest),"classification":"estimated","assumption":"constant monthly payment and APR; no fees, rate resets, taxes or lender prepayment restrictions"})
    return {"highest_rate_first":[x["name"] for x in sorted(parsed,key=lambda x:x["rate"],reverse=True)],"smallest_balance_first":[x["name"] for x in sorted(parsed,key=lambda x:x["balance"])],"debts":[{"name":x["name"],"baseline_months":x["months"],"baseline_interest_estimate":str(x["interest"])} for x in parsed],"prepayment_scenarios":scenarios,"decision":"No strategy is selected. Compare liquidity, contractual restrictions and the user's priorities before deciding."}
def goal(data):
    target=money(data.get("target_amount"),"target_amount"); current=money(data.get("current_amount","0"),"current_amount")
    months=int(data.get("months",0))
    if target<0 or current<0 or months<=0: raise ValueError("target/current must be non-negative and months positive")
    gap=max(Decimal("0"),target-current)
    rate=dec(data.get("assumed_annual_return_percent","0"),"assumed_annual_return_percent")
    if rate<0: raise ValueError("assumed return must be non-negative")
    if rate==0: monthly=gap/Decimal(months)
    else:
        r=rate/Decimal("1200"); factor=(Decimal("1")+r)**months
        monthly=gap*r/(factor-1)
    return {"gap":str(gap),"monthly_contribution":str(monthly.quantize(CENT,rounding=ROUND_HALF_UP)),"assumed_annual_return_percent":str(rate),"return_assumption":"0% default" if rate==0 else "user-supplied estimate; not guaranteed","classification":"estimated"}

def forecast(data):
    start=date.fromisoformat(data.get("start_date",""))
    days=int(data.get("days",90))
    if days not in (30,60,90): raise ValueError("days must be 30, 60, or 90")
    balance=money(data.get("opening_balance"),"opening_balance"); threshold=money(data.get("low_balance_threshold","0"),"low_balance_threshold")
    items=data.get("recurring_items")
    if not isinstance(items,list): raise ValueError("recurring_items must be a list")
    events={}
    for i,item in enumerate(items):
        amount=money(item.get("amount"),f"recurring_items[{i}].amount")
        day=int(item.get("day_of_month",1))
        if not 1<=day<=28: raise ValueError("day_of_month must be 1..28 for unambiguous monthly scheduling")
        direction=item.get("direction")
        if direction not in ("debit","credit"): raise ValueError("recurring item direction must be debit or credit")
        d=date(start.year,start.month,day)
        while d<start: d=date(d.year+(d.month==12),d.month%12+1,day)
        while d<=start+timedelta(days=days):
            events.setdefault(d,[]).append((amount if direction=="credit" else -amount,str(item.get("label","scheduled item"))))
            d=date(d.year+(d.month==12),d.month%12+1,day)
    timeline=[]; low=[]
    for day in sorted(events):
        for amount,label in events[day]:
            balance+=amount
            timeline.append({"date":day.isoformat(),"item":label,"movement":str(amount),"balance":str(balance),"classification":"forecast"})
            if balance<threshold: low.append({"date":day.isoformat(),"projected_balance":str(balance),"threshold":str(threshold)})
    return {"horizon_days":days,"opening_balance":str(money(data.get("opening_balance"),"opening_balance")),"closing_forecast":str(balance),"events":timeline,"low_balance_dates":low,"classification":"forecast","caveat":"Only supplied recurring items are included; variable spending and unlisted events are excluded."}

ANALYSERS={"leak_finder":leaks,"fee_leakage":fees,"category_trends":trends,"debt_whatifs":debt,"goal_funding":goal,"cash_forecast":forecast}
