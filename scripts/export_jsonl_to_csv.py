"""Export the generated JSONL dataset to a flat CSV for quick inspection."""
import json
import csv
from pathlib import Path

in_path = Path(__file__).resolve().parents[1] / 'data' / 'ultra_pro_dataset.jsonl'
out_path = Path(__file__).resolve().parents[1] / 'data' / 'ultra_pro_dataset.csv'

fields = ['id', 'type', 'prompt', 'file_name', 'response_summary']

with open(in_path, 'r', encoding='utf-8') as inf, open(out_path, 'w', encoding='utf-8', newline='') as outf:
    writer = csv.DictWriter(outf, fieldnames=fields)
    writer.writeheader()
    for line in inf:
        try:
            obj = json.loads(line)
        except Exception:
            continue
        row = {k: '' for k in fields}
        row['id'] = obj.get('id','')
        row['type'] = obj.get('type','')
        row['prompt'] = obj.get('prompt','')
        row['file_name'] = obj.get('file_name','')
        resp = obj.get('response')
        if isinstance(resp, dict):
            # compact summary
            items = list(resp.items())[:3]
            row['response_summary'] = '; '.join([f"{k}:{str(v)[:80]}" for k,v in items])
        else:
            row['response_summary'] = str(resp)[:160]
        writer.writerow(row)

print(f"Wrote CSV to {out_path}")
