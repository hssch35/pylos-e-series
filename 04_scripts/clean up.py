import re
import json
from pathlib import Path

# --- PATH SETUP ---
base = Path(__file__).resolve().parent
input_file = base.parent / "01_raw_extraction" / "LiBER E-Series CSV.txt"
output_dir = base.parent / "02_structured"
output_dir.mkdir(exist_ok=True)

# --- LOAD FILE (robust encoding) ---
def load_text(path):
    for enc in ["utf-8", "utf-16", "latin-1"]:
        try:
            with open(path, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise ValueError("Could not decode file")

text = load_text(input_file)

# --- CLEAN RAW TEXT ---
text = re.sub(r'"+', '', text)          # remove quotes
text = re.sub(r';+', '\n', text)        # semicolons → newline
text = re.sub(r'\n+', '\n', text)       # collapse newlines

# --- SPLIT TABLETS ---
raw_tablets = re.split(r'\bDocument\b', text)

print(f"Chunks found: {len(raw_tablets)}")

# --- HELPERS ---
metadata_fields = ["Findspot", "Scribe", "Palmprint", "Chronology", "Inv. No."]

def is_metadata_label(line):
    return line in metadata_fields

def looks_like_tablet_id(line):
    return bool(re.match(r'^PY\s+[A-Z]{1,2}', line))

def is_line_content(line):
    # skip metadata labels
    if line in metadata_fields:
        return False

    # skip obvious metadata content
    if any(x in line for x in ["Room", "Athens", "LH III"]):
        return False

    if len(line) < 3:
        return False

    # detect Linear B patterns
    if any(x in line for x in ["-", ",", "GRA", "V ", "T "]):
        return True

    return False

# --- MAIN PARSER ---
tablet_count = 0

for raw in raw_tablets:
    if "PY" not in raw:
        continue

    lines = [l.strip() for l in raw.splitlines() if l.strip()]

    tablet = {
        "tablet_id": None,
        "series": None,
        "metadata": {},
        "lines": []
    }

    current_field = None

    for i, line in enumerate(lines):

        # --- TABLET ID ---
        if looks_like_tablet_id(line):
            tablet["tablet_id"] = line
            parts = line.split()
            if len(parts) > 1:
                tablet["series"] = parts[1]
            continue

        # --- METADATA LABEL ---
        if is_metadata_label(line):
            current_field = line
            continue

        # --- METADATA VALUE (can span multiple lines) ---
        if current_field:
            if current_field in tablet["metadata"]:
                tablet["metadata"][current_field] += " " + line
            else:
                tablet["metadata"][current_field] = line
            current_field = None
            continue

        # --- TEXT LINES ---
        if is_line_content(line):
            tablet["lines"].append(line)

    # --- SAVE ONLY VALID TABLETS ---
    if tablet["tablet_id"]:
        safe_name = re.sub(r'[^A-Za-z0-9]+', '_', tablet["tablet_id"]).strip('_')
        output_path = output_dir / f"{safe_name}.json"

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(tablet, f, indent=2, ensure_ascii=False)

        tablet_count += 1

print(f"Tablets extracted: {tablet_count}")
print("Done.")