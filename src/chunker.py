from textwrap import wrap

def chunk_text(text: str, max_chars=12000):
    # crude char-based chunking to stay under token limits
    # keep chunk boundaries on newlines where possible
    lines = text.splitlines()
    chunks = []
    buf = []
    size = 0
    for ln in lines:
        L = len(ln) + 1
        if size + L > max_chars and buf:
            chunks.append("\n".join(buf))
            buf, size = [], 0
        buf.append(ln)
        size += L
    if buf:
        chunks.append("\n".join(buf))
    return chunks
