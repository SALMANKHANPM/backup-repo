import json
import argparse
import plotly.graph_objects as go

# Load the data
with open("results_by_language.json", "r") as f:
    data = json.load(f)

# Get available languages
available_languages = sorted(data.keys())

# Set up argument parser
parser = argparse.ArgumentParser(
    description='Generate PCW vs Fertility scatter plot for a specific language (Plotly version)',
    formatter_class=argparse.RawDescriptionHelpFormatter,
    epilog=f"""
Available languages:
  {', '.join(available_languages)}

Examples:
  python plot_pcw_vs_fertility_plotly.py English
  python plot_pcw_vs_fertility_plotly.py Hindi
  python plot_pcw_vs_fertility_plotly.py --all  (generates plots for all languages)
"""
)
parser.add_argument('language', nargs='?', help='Language to plot (case-sensitive)')
parser.add_argument('--all', action='store_true', help='Generate plots for all languages')
parser.add_argument('--list', action='store_true', help='List available languages')

args = parser.parse_args()

# Handle --list option
if args.list:
    print("Available languages:")
    for lang in available_languages:
        print(f"  - {lang}")
    exit(0)

# Handle --all option
if args.all:
    languages_to_plot = available_languages
elif args.language:
    if args.language not in available_languages:
        print(f"Error: Language '{args.language}' not found.")
        print(f"\nAvailable languages: {', '.join(available_languages)}")
        print("\nUse --list to see all available languages")
        exit(1)
    languages_to_plot = [args.language]
else:
    print("Error: Please specify a language or use --all")
    print(f"\nAvailable languages: {', '.join(available_languages)}")
    print("\nUse --help for more information")
    exit(1)

# Color palette
colors = [
    '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
    '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf',
    '#aec7e8', '#ffbb78', '#98df8a', '#ff9896', '#c5b0d5',
    '#c49c94', '#f7b6d2'
]

# Generate plots for selected language(s)
for language in languages_to_plot:
    lang_data = data[language]
    
    # Remove duplicates
    seen = set()
    rows = []
    for item in lang_data:
        key = (item["tokenizer"], item["fertility"], item["pcw"])
        if key not in seen:
            seen.add(key)
            rows.append({
                "tokenizer": item["tokenizer"],
                "fertility": item["fertility"],
                "pcw": item["pcw"]
            })
    
    # Handle overlapping points: jitter points with same (pcw, fertility)
    pcw_values = [r["pcw"] for r in rows]
    fert_values = [r["fertility"] for r in rows]
    pcw_range = max(pcw_values) - min(pcw_values) if pcw_values else 1.0
    fert_range = max(fert_values) - min(fert_values) if fert_values else 1.0

    dup_map = {}
    for row in rows:
        key = (row["pcw"], row["fertility"])
        dup_map.setdefault(key, []).append(row)

    jitter_base_x = pcw_range * 0.015
    jitter_base_y = fert_range * 0.015
    jitter_pattern = [(-1, 1), (1, -1), (1, 1), (-1, -1)]

    for key, group in dup_map.items():
        for i, row in enumerate(group):
            jitter_dir = jitter_pattern[i % len(jitter_pattern)] if len(group) > 1 else (0, 0)
            row["pcw_jitter"] = row["pcw"] + jitter_dir[0] * jitter_base_x
            row["fertility_jitter"] = row["fertility"] + jitter_dir[1] * jitter_base_y
            row["size"] = 16 if (i % 2 == 0) else 20
    
    # Sort by fertility for legend ordering (highest first)
    rows.sort(key=lambda r: -r["fertility_jitter"])
    
    # Create figure
    fig = go.Figure()
    
    # Add scatter points - NO text labels, use legend + hover
    for idx, row in enumerate(rows):
        fig.add_trace(go.Scatter(
            x=[row["pcw_jitter"]],
            y=[row["fertility_jitter"]],
            mode='markers',
            marker=dict(
                size=row["size"],
                color=colors[idx % len(colors)],
                line=dict(width=2, color='white')
            ),
            name=row["tokenizer"],
            hovertemplate=(
                f"<b>{row['tokenizer']}</b><br>"
                f"PCW: {row['pcw']:.4f}<br>"
                f"Fertility: {row['fertility']:.4f}<extra></extra>"
            ),
            legendgroup=row["tokenizer"],
            showlegend=True
        ))
    
    # Update layout - clean design, legend on right
    fig.update_layout(
        title=dict(
            text=f'PCW vs Fertility - {language}',
            font=dict(size=20),
            x=0.5
        ),
        xaxis=dict(
            title=dict(text='Proportion of Continued Words (PCW)', font=dict(size=14)),
            tickfont=dict(size=12),
            gridcolor='lightgray',
            gridwidth=0.5
        ),
        yaxis=dict(
            title=dict(text='Fertility (tokens per word)', font=dict(size=14)),
            tickfont=dict(size=12),
            gridcolor='lightgray',
            gridwidth=0.5
        ),
        legend=dict(
            orientation='v',
            yanchor='top',
            y=1,
            xanchor='left',
            x=1.02,
            font=dict(size=10),
            bgcolor='rgba(255,255,255,0.8)',
            bordercolor='lightgray',
            borderwidth=1
        ),
        width=1100,
        height=700,
        plot_bgcolor='white',
        hovermode='closest',
        margin=dict(r=250)  # Extra margin for legend
    )
    
    # Save the chart
    filename = f'pcw_vs_fertility_{language.replace(" ", "_")}_plotly.html'
    fig.write_html(filename)
    print(f"✓ Generated: {filename}")

print(f"\n{len(languages_to_plot)} scatter plot(s) generated successfully!")
print("Open the HTML files in your browser to view the interactive charts.")
