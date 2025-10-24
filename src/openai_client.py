import json, requests, time
from .config import OPENAI_API_KEY, OPENAI_BASE_URL, MODEL_NAME

HEADERS = {
    "Authorization": f"Bearer {OPENAI_API_KEY}",
    "Content-Type": "application/json"
}

SYSTEM_PROMPT = (
    "You are a strict financial statement parser. "
    "Given raw statement text, extract card/bank transactions as JSONL with fields: "
    "{date (YYYY-MM-DD), merchant, amount (signed decimal), category, memo, page_start, page_end}. "
    "Only output JSON lines (no prose). If a field is unknown, use null. "
    "Infer category succinctly (e.g., 'restaurant','utilities','subscription','transfer','atm','fee'). "
    "For credits/refunds, amount should be positive if it increases balance, negative if a charge; be consistent across the doc."
)

USER_INSTRUCTION = (
    "Parse the following statement text. "
    "Detect line items (one line per transaction JSON object). "
    "Include page ranges if you can infer. "
    "Do not include balances, headings, or marketing text."
)

def call_openai_for_jsonl(chunks, throttle_s=0.8):
    results = []
    for i, chunk in enumerate(chunks, start=1):
        body = {
            "model": MODEL_NAME,
            "input": [
                {"role":"system","content":SYSTEM_PROMPT},
                {"role":"user","content":USER_INSTRUCTION + "\n\n" + chunk}
            ],
            "temperature": 0
        }
        resp = requests.post(f"{OPENAI_BASE_URL}/responses", headers=HEADERS, data=json.dumps(body), timeout=120)
        if resp.status_code != 200:
            raise RuntimeError(f"OpenAI error {resp.status_code}: {resp.text}")
        data = resp.json()
        # Responses API returns text in data['output_text'] in current spec; fallback to concatenating content
        output_text = data.get("output_text")
        if not output_text:
            # Fallback to messages-like shape
            parts = []
            for item in data.get("output", []):
                if isinstance(item, dict) and item.get("content"):
                    parts.append(item["content"])
            output_text = "\n".join(parts)
        for line in output_text.splitlines():
            if line.strip():
                results.append(line.strip())
        time.sleep(throttle_s)
    return results
