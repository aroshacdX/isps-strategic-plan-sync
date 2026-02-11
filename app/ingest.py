# app/ingest.py

import re
from pathlib import Path
import json

# Base directory = parent of this file (..)
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")

def extract_objectives(strategic_text: str):
    """
    Extract objectives from strategic plan text.
    Returns list of dicts: {id, title, full_text}
    """
    # Match lines like "Objective 1.1 – Improve Graduate Employability Outcomes"
    pattern = re.compile(r"[•\-\s]*Objective\s+(\d\.\d)\s+[–-]\s+(.*)", re.IGNORECASE)
    objectives = []

    for match in pattern.finditer(strategic_text):
        obj_id = match.group(1).strip()       # "1.1"
        title = match.group(2).strip()
        objectives.append({
            "id": f"SO{obj_id}",              # "SO1.1"
            "title": title,
            "full_text": title
        })

    return objectives

def extract_actions(action_text: str):
    """
    Extract actions from action plan text.
    Returns list of dicts: {id, title, full_text, declared_objectives}
    """
    # Match lines like "Action AP1.1 – Establish ..."
    action_pattern = re.compile(r"[•\-\s]*Action\s+(AP\d\.\d)\s+[–-]\s+(.*)", re.IGNORECASE)
    # Lines like "Related Strategic Objective(s): SO1.1, SO3.2"
    related_pattern = re.compile(r"Related Strategic Objective\(s\):\s*(.*)", re.IGNORECASE)

    actions = []
    current_action = None

    for line in action_text.splitlines():
        line_stripped = line.strip()

        # New action?
        action_match = action_pattern.search(line_stripped)
        if action_match:
            if current_action:
                actions.append(current_action)

            action_id = action_match.group(1).strip()
            title = action_match.group(2).strip()

            current_action = {
                "id": action_id,
                "title": title,
                "full_text": title,
                "declared_objectives": []
            }
            continue

        # If currently inside an action block, add more info
        if current_action:
            rel_match = related_pattern.search(line_stripped)
            if rel_match:
                raw = rel_match.group(1)
                declared = [o.strip() for o in raw.split(",") if o.strip()]
                current_action["declared_objectives"] = declared

            # Append extra descriptive text
            if line_stripped:
                current_action["full_text"] += " " + line_stripped

    if current_action:
        actions.append(current_action)

    return actions

def main():
    strategic_path = DATA_DIR / "strategic_plan" / "strategic_plan.txt"
    action_path = DATA_DIR / "action_plan" / "action_plan.txt"

    # IMPORTANT: pass Path objects, not strings
    strategic_text = load_text(strategic_path)
    action_text = load_text(action_path)   # <-- remove str() here

    objectives = extract_objectives(strategic_text)
    actions = extract_actions(action_text)

    processed_dir = DATA_DIR / "processed"
    processed_dir.mkdir(exist_ok=True)

    with open(processed_dir / "objectives.json", "w", encoding="utf-8") as f:
        json.dump(objectives, f, indent=2, ensure_ascii=False)

    with open(processed_dir / "actions.json", "w", encoding="utf-8") as f:
        json.dump(actions, f, indent=2, ensure_ascii=False)

    print(f"Extracted {len(objectives)} objectives and {len(actions)} actions.")


if __name__ == "__main__":
    main()