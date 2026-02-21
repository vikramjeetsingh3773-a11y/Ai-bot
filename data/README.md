Ultra-Pro AI Training Dataset

This folder contains a generated JSONL dataset for the "Ultra-Pro Telegram AI Assistant" training examples.

Files:
- ultra_pro_dataset.jsonl — JSONL file with 520 training examples across QA, image, file, and dialogue types.
- ultra_pro_dataset.csv — CSV export (generated via script) for quick browsing.

How to regenerate and export CSV:

```bash
python3 scripts/generate_ultra_pro_dataset.py
python3 scripts/export_jsonl_to_csv.py
```

Format: Each line is a JSON object with keys: `id`, `type`, `prompt` (or `conversation`), and `response` (structure depends on type).
