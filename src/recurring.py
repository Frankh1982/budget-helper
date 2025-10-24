import pandas as pd
from rapidfuzz import process, fuzz

def detect_recurring(df: pd.DataFrame, min_occurrences=3):
    if df.empty: 
        return pd.DataFrame()
    # Normalize merchant by fuzzy grouping
    merchants = df["merchant"].fillna("UNKNOWN").tolist()
    # Create groups by nearest neighbor clustering (simple heuristic)
    unique = list({m for m in merchants})
    groups = {}
    for m in unique:
        key = process.extractOne(m, groups.keys(), scorer=fuzz.token_sort_ratio)
        if not key or key[1] < 90:
            groups[m] = [m]
        else:
            groups[key[0]].append(m)

    df2 = df.copy()
    # map merchants to a canonical
    canon_map = {}
    for k, vs in groups.items():
        for v in vs:
            canon_map[v] = k
    df2["merchant_canon"] = df2["merchant"].map(lambda x: canon_map.get(x, x))

    # Recurrence by monthly cadence (within 26-35 day spacing), or weekly (6-8 days), biweekly (12-16)
    df2 = df2.dropna(subset=["date","amount"])
    df2["date"] = pd.to_datetime(df2["date"])
    out = []
    for canon, sub in df2.groupby("merchant_canon"):
        sub = sub.sort_values("date")
        if len(sub) < min_occurrences: 
            continue
        diffs = sub["date"].diff().dt.days.dropna()
        if diffs.empty: 
            continue
        cadence = None
        avg = diffs.mean()
        if 26 <= avg <= 35: cadence = "monthly"
        elif 12 <= avg <= 16: cadence = "biweekly"
        elif 6 <= avg <= 8: cadence = "weekly"
        if cadence:
            out.append({
                "merchant": canon,
                "count": len(sub),
                "avg_amount": round(sub["amount"].abs().mean(),2),
                "cadence": cadence
            })
    return pd.DataFrame(out).sort_values(["cadence","merchant"])
