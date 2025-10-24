# budget-helper

MVP pipeline:
1) Crawl PDFs in D:\Divorce (recurses subfolders)
2) Extract text (Poppler if available, else pdfminer; Tesseract OCR fallback)
3) Chunk text and call OpenAI (gpt-4o-mini) to produce JSONL transactions
4) Normalize to CSV (date, merchant, amount, category, memo, source_file, page)
5) Detect recurring charges (monthly/weekly/biweekly) with fuzzy-merchant grouping
6) Query CLI, e.g.:  --query 'category=restaurant AND dow=Tue'

See: .env.example -> copy to .env and add your API key.
