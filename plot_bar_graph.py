import json
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict

# Load the data
with open("model.json", "r") as f:
    data = json.load(f)

# Get all languages
languages = list(data.keys())

# Get all unique tokenizers across all languages
all_tokenizers = set()
for lang_data in data.values():
    for item in lang_data:
        all_tokenizers.add(item["tokenizer"])

all_tokenizers = sorted(list(all_tokenizers))

# Organize data: for each language, get fertility for each tokenizer
fertility_by_lang = defaultdict(dict)

for language in languages:
    lang_data = data[language]
    # Remove duplicates by keeping first occurrence
    seen = set()
    for item in lang_data:
        tokenizer = item["tokenizer"]
        if tokenizer not in seen:
            seen.add(tokenizer)
            fertility_by_lang[language][tokenizer] = item["fertility"]

# Create figure
fig, ax = plt.subplots(figsize=(16, 8))

# Prepare data for plotting
x = np.arange(len(languages))
width = 0.8 / len(all_tokenizers)  # Width of bars

# Colors for different tokenizers
colors = plt.cm.tab20(np.linspace(0, 1, len(all_tokenizers)))

# Plot bars for each tokenizer
for i, tokenizer in enumerate(all_tokenizers):
    fertility_values = []
    for language in languages:
        fertility_values.append(fertility_by_lang[language].get(tokenizer, np.nan))
    
    offset = (i - len(all_tokenizers)/2) * width + width/2
    bars = ax.bar(x + offset, fertility_values, width, label=tokenizer, 
                   color=colors[i], alpha=0.8, edgecolor='white', linewidth=0.5)

# Customize the plot
ax.set_xlabel('Language', fontsize=14, fontweight='bold')
ax.set_ylabel('Fertility (tokens per word)', fontsize=14, fontweight='bold')
ax.set_title('Tokenizer Fertility by Language', fontsize=16, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(languages, rotation=45, ha='right', fontsize=11)
ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=9, ncol=2)
ax.grid(axis='y', alpha=0.3, linestyle='--', linewidth=0.5)
ax.axhline(y=1.0, color='red', linestyle='--', alpha=0.5, linewidth=1.5, label='Ideal (1.0)')
ax.set_ylim(bottom=0)

plt.tight_layout()
plt.savefig('fertility_bar_graph.png', dpi=300, bbox_inches='tight')
print("Bar graph saved as 'fertility_bar_graph.png'")

# Also create a simpler version with top tokenizers only
tokenizer_counts = defaultdict(int)
for lang_data in data.values():
    seen = set()
    for item in lang_data:
        if item["tokenizer"] not in seen:
            seen.add(item["tokenizer"])
            tokenizer_counts[item["tokenizer"]] += 1

# Get top 8 tokenizers
top_tokenizers = sorted(tokenizer_counts.items(), key=lambda x: x[1], reverse=True)[:8]
top_tokenizer_names = [t[0] for t in top_tokenizers]

fig2, ax2 = plt.subplots(figsize=(14, 8))

x_pos = np.arange(len(languages))
width_simple = 0.8 / len(top_tokenizer_names)
colors_simple = plt.cm.Set3(np.linspace(0, 1, len(top_tokenizer_names)))

for i, tokenizer in enumerate(top_tokenizer_names):
    fertility_values = []
    for language in languages:
        fertility_values.append(fertility_by_lang[language].get(tokenizer, np.nan))
    
    offset = (i - len(top_tokenizer_names)/2) * width_simple + width_simple/2
    bars = ax2.bar(x_pos + offset, fertility_values, width_simple, 
                   label=tokenizer, color=colors_simple[i], alpha=0.8, 
                   edgecolor='white', linewidth=0.5)

ax2.set_xlabel('Language', fontsize=14, fontweight='bold')
ax2.set_ylabel('Fertility (tokens per word)', fontsize=14, fontweight='bold')
ax2.set_title('Fertility by Language - Top Tokenizers', fontsize=16, fontweight='bold', pad=20)
ax2.set_xticks(x_pos)
ax2.set_xticklabels(languages, rotation=45, ha='right', fontsize=11)
ax2.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=10)
ax2.grid(axis='y', alpha=0.3, linestyle='--', linewidth=0.5)
ax2.axhline(y=1.0, color='red', linestyle='--', alpha=0.5, linewidth=1.5, label='Ideal (1.0)')
ax2.set_ylim(bottom=0)

plt.tight_layout()
plt.savefig('fertility_bar_graph_top.png', dpi=300, bbox_inches='tight')
print("Simplified bar graph saved as 'fertility_bar_graph_top.png'")

plt.show()
