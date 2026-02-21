#!/usr/bin/env python3
"""
Generate a JSONL dataset of diverse training examples for the "Ultra-Pro Telegram AI".
Produces: /workspaces/Ai-bot/data/ultra_pro_dataset.jsonl
Total entries: 520
Categories: qa (120), image (100), file (100), dialogue (200)
"""
import json
from pathlib import Path
import random

data_path = Path(__file__).resolve().parents[1] / 'data' / 'ultra_pro_dataset.jsonl'
data_path.parent.mkdir(parents=True, exist_ok=True)

def make_qa(idx):
    topics = [
        ("quantum mechanics","Give a concise learning roadmap for quantum mechanics for a beginner."),
        ("docker","Explain how Docker differs from a VM and give a basic Dockerfile example."),
        ("sql injection","Describe SQL injection and provide safe mitigation strategies."),
        ("unit testing","Explain how to write unit tests and a short example in Python using pytest."),
        ("climate change","Summarize current consensus on climate change causes and evidence."),
    ]
    topic, prompt_tail = random.choice(topics)
    prompt = f"Q{idx}: {prompt_tail}"
    response = {
        "answer": (
            f"Start with fundamentals: conceptual overview, simple experiments, then textbooks. "
            f"For {topic}, read introductory materials, practice exercises, and build small projects. "
            "Provide a structured 8-12 week plan: Week 1-2 overview, Week 3-5 core concepts, Week 6-8 projects, Week 9+ advanced topics."
        )
    }
    return {"id": f"qa-{idx}", "type": "qa", "prompt": prompt, "response": response}


def make_image(idx):
    styles = ["photorealistic", "cinematic", "watercolor", "digital painting", "anime-style"]
    subjects = ["cyberpunk cityscape at night with neon reflections and flying cars",
                "ancient forest with bioluminescent plants and mist",
                "hyper-realistic portrait of an elderly woman with deep character lines",
                "futuristic racing vehicle on a desert track at sunset",
                "still life of fruits on a reflective marble surface with dramatic lighting"]
    style = random.choice(styles)
    subject = random.choice(subjects)
    prompt = f"Generate a {style} image: {subject}. Focus on lighting, depth, texture, and realistic details."
    response = {
        "render_instructions": (
            "Interpret prompt to set camera angle, lighting (key/rim/fill), materials, and depth of field. "
            "Produce one or more variation suggestions and list parameters (resolution, aspect ratio, seed)."
        ),
        "variations": [
            {"label":"vivid","notes":"increase saturation, stronger rim light"},
            {"label":"muted","notes":"lower contrast, softer shadows"}
        ]
    }
    return {"id": f"image-{idx}", "type": "image", "prompt": prompt, "response": response}


def make_file_scenario(idx):
    kinds = ["CSV sales data","PDF research paper","DOCX project spec","JSON config file","Python codebase"]
    task_examples = [
        "Summarize trends, compute moving averages, detect anomalies.",
        "Extract the abstract and highlight methodology and main results.",
        "Identify missing requirements and suggest clarifications.",
        "Validate schema, find invalid fields, and propose corrections.",
        "Find logic bugs, suggest unit tests, and propose refactors."
    ]
    kind = random.choice(kinds)
    task = random.choice(task_examples)
    file_name = f"{kind.replace(' ','_').lower()}_{idx}.{ 'csv' if 'CSV' in kind else ('pdf' if 'PDF' in kind else ('docx' if 'DOCX' in kind else ('json' if 'JSON' in kind else 'py')))}"
    excerpt = """Example excerpt: ColumnA,ColumnB,ColumnC\n2024-01-01,100,23.5\n2024-01-02,150,25.1\n..."""
    prompt = f"User uploaded {file_name}. Task: {task} Reference the file and provide step-by-step analysis."
    response = {"analysis_steps": ["Load file locally", "Parse content into structured format", "Compute summaries and visuals", "Provide action items"], "example_excerpt": excerpt}
    return {"id": f"file-{idx}", "type": "file", "file_name": file_name, "prompt": prompt, "response": response}


def make_dialogue(idx):
    # Create a short multi-turn conversation (3-6 turns)
    user_starts = [
        "Hi, can you help me build a study plan for machine learning?",
        "I'm seeing a bug in my app when I deploy to production.",
        "Can you make a cyberpunk city image for my game's concept art?",
        "Summarize this PDF I uploaded about renewable energy.",
        "Teach me the basics of Kubernetes in simple terms."
    ]
    user_prompt = random.choice(user_starts)
    turns = []
    turns.append({"role": "user", "text": user_prompt})
    # assistant reply
    assistant_reply = "Sure — I'll help. First, tell me your experience level and timeline."
    turns.append({"role": "assistant", "text": assistant_reply})
    # user follow-up
    user_followups = [
        "I'm a beginner with 3 hours/week.",
        "I need this fixed within 48 hours.",
        "Make it moody with rain and neon.",
        "Focus on policy and market trends.",
        "I know Docker but not Kubernetes."
    ]
    user2 = random.choice(user_followups)
    turns.append({"role": "user", "text": user2})
    # assistant final
    assistant_final = (
        "Plan: 1) quick baseline questions; 2) step-by-step plan with resources; "
        "3) examples and checkpoints; 4) offer file analysis or image variations as next action."
    )
    turns.append({"role": "assistant", "text": assistant_final})
    return {"id": f"dialogue-{idx}", "type": "dialogue", "conversation": turns}


def main():
    entries = []
    counts = {"qa":120, "image":100, "file":100, "dialogue":200}
    counter = 1
    with data_path.open('w', encoding='utf-8') as fh:
        for i in range(1, counts['qa']+1):
            entry = make_qa(i)
            fh.write(json.dumps(entry, ensure_ascii=False) + '\n')
            counter += 1
        for i in range(1, counts['image']+1):
            entry = make_image(i)
            fh.write(json.dumps(entry, ensure_ascii=False) + '\n')
            counter += 1
        for i in range(1, counts['file']+1):
            entry = make_file_scenario(i)
            fh.write(json.dumps(entry, ensure_ascii=False) + '\n')
            counter += 1
        for i in range(1, counts['dialogue']+1):
            entry = make_dialogue(i)
            fh.write(json.dumps(entry, ensure_ascii=False) + '\n')
            counter += 1
    print(f"Wrote dataset with {sum(counts.values())} entries to {data_path}")

if __name__ == '__main__':
    main()
