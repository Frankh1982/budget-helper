import argparse, os, json
from pathlib import Path
import pandas as pd
from .extract_text import extract_text
from .chunker import chunk_text
from .openai_client import call_openai_for_jsonl
from .normalize import lines_to_df
from .recurring import detect_recurring
from .query import apply_query

def crawl_pdfs(root: Path):
    for p in root.rglob('*.pdf'):
        yield p

def process_pdf(pdf: Path):
    text = extract_text(pdf)
    chunks = chunk_text(text, max_chars=12000)
    lines = call_openai_for_jsonl(chunks)
    df = lines_to_df(lines, pdf)
    return df

def build(args):
    root = Path(args.data_dir)
    frames = []
    for pdf in crawl_pdfs(root):
        try:
            df = process_pdf(pdf)
            if not df.empty:
                frames.append(df)
        except Exception as e:
            print(f"[WARN] {pdf}: {e}")
    if frames:
        all_df = pd.concat(frames, ignore_index=True)
    else:
        all_df = pd.DataFrame(columns=["date","merchant","amount","category","memo","page_start","page_end","source_file"])
    all_df.to_csv('out/transactions.csv', index=False)
    # recurring
    rec = detect_recurring(all_df)
    rec.to_csv('out/recurring.csv', index=False)
    print("Wrote out/transactions.csv and out/recurring.csv")

def query(args):
    df = pd.read_csv('out/transactions.csv')
    sub = apply_query(df, args.query)
    sub = sub.sort_values(["date","merchant"])
    outp = Path('out') / 'query.csv'
    sub.to_csv(outp, index=False)
    print(f"Wrote {outp}  ({len(sub)} rows)")

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build', help='Parse PDFs -> transactions.csv + recurring.csv')
    b.add_argument('--data-dir', default=r'D:\Divorce')
    b.set_defaults(func=build)
    q = sub.add_parser('query', help='Filter transactions with simple query language')
    q.add_argument('--query', required=True)
    q.set_defaults(func=query)
    args = ap.parse_args()
    args.func(args)
