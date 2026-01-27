import json
import matplotlib.pyplot as plt
import numpy as np

# Load the data
with open("model.json", "r") as f:
    data = json.load(f)

english_data = data["Telugu"]

# Extract unique tokenizers (remove duplicates)
seen = set()
unique_data = []
for item in english_data:
    key = (item["tokenizer"], item["fertility"], item["pcw"])
    if key not in seen:
        seen.add(key)
        unique_data.append(item)

# Sort by fertility for better visualization
unique_data.sort(key=lambda x: x["fertility"])

tokenizers = [item["tokenizer"] for item in unique_data]
fertility = [item["fertility"] for item in unique_data]
pcw = [item["pcw"] for item in unique_data]

# Create figure with subplots
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Plot 1: Fertility bar chart
ax1 = axes[0]
colors1 = plt.cm.viridis(np.linspace(0, 1, len(tokenizers)))
bars1 = ax1.barh(tokenizers, fertility, color=colors1)
ax1.set_xlabel('Fertility (tokens per word)', fontsize=12, fontweight='bold')
ax1.set_title('Tokenizer Fertility Comparison (English)', fontsize=14, fontweight='bold')
ax1.grid(axis='x', alpha=0.3, linestyle='--')
ax1.axvline(x=1.0, color='red', linestyle='--', alpha=0.5, label='Ideal (1.0)')
ax1.legend()

# Add value labels on bars
for i, (bar, val) in enumerate(zip(bars1, fertility)):
    ax1.text(val + 0.01, i, f'{val:.3f}', va='center', fontsize=9)

# Plot 2: PCW bar chart
ax2 = axes[1]
colors2 = plt.cm.plasma(np.linspace(0, 1, len(tokenizers)))
bars2 = ax2.barh(tokenizers, pcw, color=colors2)
ax2.set_xlabel('Proportion of Continued Words (PCW)', fontsize=12, fontweight='bold')
ax2.set_title('Tokenizer PCW Comparison (English)', fontsize=14, fontweight='bold')
ax2.grid(axis='x', alpha=0.3, linestyle='--')

# Add value labels on bars
for i, (bar, val) in enumerate(zip(bars2, pcw)):
    ax2.text(val + 0.005, i, f'{val:.3f}', va='center', fontsize=9)

plt.tight_layout()
plt.savefig('fertility_English.png', dpi=300, bbox_inches='tight')
print("Plot saved as 'fertility_English.png'")

# Also create a scatter plot showing both metrics together
fig2, ax3 = plt.subplots(figsize=(10, 8))
scatter = ax3.scatter(fertility, pcw, s=100, alpha=0.6, c=range(len(tokenizers)), cmap='tab20')

# Add labels for each point
for i, tokenizer in enumerate(tokenizers):
    ax3.annotate(tokenizer, (fertility[i], pcw[i]), 
                xytext=(5, 5), textcoords='offset points', fontsize=9)

ax3.set_xlabel('Fertility (tokens per word)', fontsize=12, fontweight='bold')
ax3.set_ylabel('Proportion of Continued Words (PCW)', fontsize=12, fontweight='bold')
ax3.set_title('Tokenizer Performance: Fertility vs PCW (English)', fontsize=14, fontweight='bold')
ax3.grid(True, alpha=0.3)
ax3.axvline(x=1.0, color='red', linestyle='--', alpha=0.5, label='Ideal Fertility (1.0)')
ax3.legend()

plt.tight_layout()
plt.savefig('fertility_English_scatter.png', dpi=300, bbox_inches='tight')
print("Scatter plot saved as 'fertility_English_scatter.png'")

plt.show()
