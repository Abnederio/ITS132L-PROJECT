import json

# Load both JSON files (each should be a list of comment dicts)
with open('vitalyzdTV_part1_comments.json', 'r', encoding='utf-8') as f1:
    comments1 = json.load(f1)

with open('vitalyzdTV_part2_comments.json', 'r', encoding='utf-8') as f2:
    comments2 = json.load(f2)

# Merge both lists
merged = comments1 + comments2

# Save to new merged file
with open('vitalyzdTV_full_comments.json', 'w', encoding='utf-8') as out:
    json.dump(merged, out, indent=2, ensure_ascii=False)