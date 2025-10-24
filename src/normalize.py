import json, re
import pandas as pd
import dateparser
from pathlib import Path
from rapidfuzz import fuzz, process

CANON_CATEGORIES = [
    "restaurant","groceries","utilities","rent/mortgage","subscription","fuel","transport","shopping",
    "transfer","atm","fee","income","medical","insurance","travel","entertainment","uncategorized"
]

def _parse_date(s):
    if not s: return None
    dt = dateparser.parse(str(s), settings={"DATE_ORDER":"MDY"})
    return dt.date().isoformat() if dt else None

def lines_to_df(lines, source_file):
    rows = []
    for i, ln in enumerate(lines, start=1):
        try:
            obj = json.loads(ln)
            row = {
                "date": _parse_date(obj.get("date")),
                "merchant": (obj.get("merchant") or "").strip() or None,
                "amount": float(obj.get("amount")) if obj.get("amount") is not None else None,
                "category": (obj.get("category") or "").lower().strip() or None,
                "memo": obj.get("memo"),
                "page_start": obj.get("page_start"),
                "page_end": obj.get("page_end"),
                "source_file": str(source_file)
            }
            rows.append(row)
        except Exception:
            # ignore malformed line
            pass
    df = pd.DataFrame(rows)
    # normalize category via fuzzy match
    def canon(cat):
        if not cat: return "uncategorized"
        best = process.extractOne(cat, CANON_CATEGORIES, scorer=fuzz.token_sort_ratio)
        return best[0] if best and best[1] >= 70 else "uncategorized"
    if not df.empty:
        df["category"] = df["category"].apply(canon)
    return df
