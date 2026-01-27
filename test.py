import json
import matplotlib.pyplot as plt
from collections import defaultdict

# Load data
with open("model.json", "r") as f:
    data = json.load(f)

# Deduplicate tokenizer entries per language (take first occurrence)
cleaned = {}
for lang, entries in data.items():
    seen = {}
    for e in entries:
        if e["tokenizer"] not in seen:
            seen[e["tokenizer"]] = e
    cleaned[lang] = list(seen.values())

# Plot grouped bar charts per language
for lang, entries in cleaned.items():
    models = [e["tokenizer"] for e in entries]
    fertility = [e["fertility"] for e in entries]
    pcw = [e["pcw"] for e in entries]

    x = range(len(models))
    width = 0.4

    plt.figure(figsize=(14, 6))
    plt.bar([i - width/2 for i in x], fertility, width)
    plt.bar([i + width/2 for i in x], pcw, width)
    plt.xticks(x, models, rotation=60, ha="right")
    plt.title(f"{lang}: Fertility vs PCW (Grouped by Model)")
    plt.ylabel("Metric Value")
    plt.legend(["Fertility", "PCW"])
    plt.tight_layout()
    plt.show()
