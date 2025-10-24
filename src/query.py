import pandas as pd

# Simple query language:
#   category=restaurant AND dow=Tue
#   merchant~starbucks AND amount<20
# Supported keys: date, merchant, amount, category, memo, dow
# Ops: =, !=, <, <=, >, >=, ~ (substring)

def apply_query(df: pd.DataFrame, q: str) -> pd.DataFrame:
    if not q or df.empty: 
        return df
    parts = [p.strip() for p in q.replace(' and ',' AND ').split('AND')]
    out = df.copy()
    out['dow'] = pd.to_datetime(out['date']).dt.day_name().str[:3]
    for p in parts:
        if not p: continue
        if "~" in p:
            k, v = [x.strip() for x in p.split("~",1)]
            out = out[out[k].fillna("").str.contains(v, case=False, regex=False)]
        elif any(op in p for op in ["<=",">=","<",">","=","!="]):
            for op in ["<=",">=","!=","<",">","="]:
                if op in p:
                    k, v = [x.strip() for x in p.split(op,1)]
                    if k == "amount":
                        v = float(v)
                        if op=="<":  out = out[out["amount"] < v]
                        if op==">":  out = out[out["amount"] > v]
                        if op=="<=": out = out[out["amount"] <= v]
                        if op==">=": out = out[out["amount"] >= v]
                        if op=="=":  out = out[out["amount"] == v]
                        if op=="!=": out = out[out["amount"] != v]
                    else:
                        lhs = out[k].fillna("").astype(str).str.lower()
                        rv  = v.lower()
                        if op=="=":  out = out[lhs == rv]
                        if op=="!=": out = out[lhs != rv]
                    break
    return out
