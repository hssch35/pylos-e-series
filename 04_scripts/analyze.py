import json
from pathlib import Path
import pandas as pd
from collections import Counter

data_dir = Path(__file__).parent.parent / "02_structured"
if not data_dir.exists():
    raise FileNotFoundError(f"Data directory not found: {data_dir.resolve()}")

tablets = []

for file in data_dir.glob("*.json"):
    with open(file, "r", encoding="utf-8") as f:
        tablet = json.load(f)
        tablets.append(tablet)

print(f"Loaded {len(tablets)} tablets")
for file in data_dir.glob("*.json"):
    with open(file, "r", encoding="utf-8") as f:
        tablet = json.load(f)
        tablets.append(tablet)

rows = []

for t in tablets:
    for i, line in enumerate(t["lines"]):
        rows.append({
            "tablet_id": t["tablet_id"],
            "series": t["series"],
            "line_number": i + 1,
            "line_text": line
        })

df = pd.DataFrame(rows)
print(df.head())

df["tokens"] = df["line_text"].str.split(r"[ ,]+")

all_tokens = [tok for row in df["tokens"] for tok in row]

freq = Counter(all_tokens)
print(freq.most_common(20))

df.to_csv("linear_b_lines.csv", index=False)