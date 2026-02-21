import io
import os
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import pandas as pd
import PyPDF2
import docx


DATA_DIR = Path(__file__).resolve().parents[1] / 'data'


def load_dataset(jsonl_path=None):
    if jsonl_path is None:
        jsonl_path = DATA_DIR / 'ultra_pro_dataset.jsonl'
    entries = []
    if not Path(jsonl_path).exists():
        return entries
    with open(jsonl_path, 'r', encoding='utf-8') as fh:
        for line in fh:
            try:
                entries.append(json.loads(line))
            except Exception:
                continue
    return entries


def find_matches(query, entries, limit=3):
    q = query.lower()
    scored = []
    for e in entries:
        text = ''
        if e.get('type') == 'dialogue':
            conv = e.get('conversation', [])
            text = ' '.join([t.get('text','') for t in conv])
        else:
            text = e.get('prompt','') + ' ' + json.dumps(e.get('response',''))
        score = sum(1 for w in q.split() if w in text.lower())
        if score > 0:
            scored.append((score, e))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [e for _, e in scored[:limit]]


def analyze_csv(path):
    df = pd.read_csv(path)
    summary = {
        'rows': int(df.shape[0]),
        'columns': int(df.shape[1]),
        'columns_list': df.columns.tolist(),
        'head': df.head(5).to_dict(orient='records')
    }
    return summary


def analyze_pdf(path):
    text = ''
    with open(path, 'rb') as fh:
        reader = PyPDF2.PdfReader(fh)
        for p in reader.pages:
            try:
                text += p.extract_text() or ''
            except Exception:
                continue
    return {'text_excerpt': text[:2000]}


def analyze_docx(path):
    doc = docx.Document(path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return {'paragraphs_count': len(paragraphs), 'excerpt': '\n'.join(paragraphs[:5])}


def analyze_file(path):
    p = Path(path)
    if not p.exists():
        return {'error': 'file not found'}
    suf = p.suffix.lower()
    try:
        if suf == '.csv':
            return analyze_csv(p)
        if suf == '.pdf':
            return analyze_pdf(p)
        if suf in ('.docx', '.doc'):
            return analyze_docx(p)
        if suf == '.json':
            with open(p, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
            return {'keys': list(data.keys()) if isinstance(data, dict) else None}
        if suf in ('.py', '.js', '.ts'):
            with open(p, 'r', encoding='utf-8') as fh:
                code = fh.read()
            return {'lines': len(code.splitlines()), 'snippet': '\n'.join(code.splitlines()[:20])}
    except Exception as e:
        return {'error': str(e)}
    return {'message': 'unsupported file type'}


def generate_placeholder_image(prompt_text, size=(1024, 576)):
    img = Image.new('RGB', size, color=(18, 18, 20))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype('DejaVuSans.ttf', 18)
    except Exception:
        font = ImageFont.load_default()
    # title
    draw.text((20, 20), 'Generated placeholder', fill=(230, 230, 230), font=font)
    # prompt block
    margin = 20
    y = 60
    for line in _wrap_text(prompt_text, width=80):
        draw.text((margin, y), line, fill=(200, 200, 210), font=font)
        y += 20
        if y > size[1] - 40:
            break
    # simple decorative shapes
    draw.rectangle([size[0]-220, size[1]-140, size[0]-20, size[1]-20], outline=(80,160,220))
    bio = io.BytesIO()
    img.save(bio, 'PNG')
    bio.seek(0)
    return bio


def _wrap_text(text, width=60):
    words = text.split()
    lines = []
    cur = ''
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur:
        lines.append(cur)
    return lines
