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
    description='Generate PCW vs Fertility scatter plot with draggable labels',
    formatter_class=argparse.RawDescriptionHelpFormatter,
    epilog=f"""
Available languages:
  {', '.join(available_languages)}

Examples:
  python plot_pcw_vs_fertility_clean.py English
  python plot_pcw_vs_fertility_clean.py Hindi
  python plot_pcw_vs_fertility_clean.py --all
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

# Color palette - distinct colors
colors = [
    '#4285F4', '#EA4335', '#FBBC04', '#34A853', '#9467bd',
    '#FF6D01', '#46BDC6', '#7BAAF7', '#F07B72', '#FCD04F',
    '#71C287', '#AF8FE9', '#FDA26E', '#78D9E0', '#A8C7FA',
    '#F4A8A0', '#FDE293'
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
    
    # Handle overlapping points
    pcw_values = [r["pcw"] for r in rows]
    fert_values = [r["fertility"] for r in rows]
    pcw_range = max(pcw_values) - min(pcw_values) if pcw_values else 1.0
    fert_range = max(fert_values) - min(fert_values) if fert_values else 1.0

    dup_map = {}
    for row in rows:
        key = (row["pcw"], row["fertility"])
        dup_map.setdefault(key, []).append(row)

    jitter_base_x = pcw_range * 0.02
    jitter_base_y = fert_range * 0.02
    jitter_pattern = [(-1, 1), (1, -1), (1, 1), (-1, -1)]

    for key, group in dup_map.items():
        for i, row in enumerate(group):
            jitter_dir = jitter_pattern[i % len(jitter_pattern)] if len(group) > 1 else (0, 0)
            row["pcw_jitter"] = row["pcw"] + jitter_dir[0] * jitter_base_x
            row["fertility_jitter"] = row["fertility"] + jitter_dir[1] * jitter_base_y
    
    # Create figure
    fig = go.Figure()
    
    # Add scatter points
    for idx, row in enumerate(rows):
        fig.add_trace(go.Scatter(
            x=[row["pcw_jitter"]],
            y=[row["fertility_jitter"]],
            mode='markers',
            marker=dict(
                size=20,
                color=colors[idx % len(colors)],
                line=dict(width=2, color='white'),
                symbol='circle'
            ),
            name=row["tokenizer"],
            showlegend=False,
            hovertemplate=(
                f"<b>{row['tokenizer']}</b><br>"
                f"PCW: {row['pcw']:.4f}<br>"
                f"Fertility: {row['fertility']:.4f}<extra></extra>"
            )
        ))
    
    # Add draggable annotations (labels) with arrows for each point
    annotations = []
    for idx, row in enumerate(rows):
        # Position label below the point
        label_y = row["fertility_jitter"] - fert_range * 0.08
        
        annotations.append(dict(
            x=row["pcw_jitter"],
            y=label_y,
            ax=row["pcw_jitter"],  # Arrow starts at point
            ay=row["fertility_jitter"],
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            text=f"<b>{row['tokenizer']}</b>",
            showarrow=True,
            arrowhead=0,  # No arrowhead, just a line
            arrowsize=1,
            arrowwidth=1.5,
            arrowcolor='#888888',
            font=dict(size=10, color='#333333'),
            align='center',
            bgcolor='rgba(255, 255, 255, 0.95)',
            bordercolor='#d0d0d0',
            borderwidth=1,
            borderpad=5,
            captureevents=True
        ))
    
    # Update layout
    fig.update_layout(
        title=dict(
            text=f'<b>PCW vs Fertility - {language}</b>',
            font=dict(size=22, color='#333'),
            x=0.5,
            y=0.95
        ),
        xaxis=dict(
            title=dict(
                text='<b>Proportion of Continued Words (PCW)</b>',
                font=dict(size=14, color='#333')
            ),
            tickfont=dict(size=12, color='#666'),
            gridcolor='#f0f0f0',
            gridwidth=1,
            zeroline=False,
            showline=True,
            linewidth=2,
            linecolor='#333'
        ),
        yaxis=dict(
            title=dict(
                text='<b>Fertility (tokens per word)</b>',
                font=dict(size=14, color='#333')
            ),
            tickfont=dict(size=12, color='#666'),
            gridcolor='#f0f0f0',
            gridwidth=1,
            zeroline=False,
            showline=True,
            linewidth=2,
            linecolor='#333'
        ),
        annotations=annotations,
        width=1000,
        height=750,
        plot_bgcolor='white',
        paper_bgcolor='white',
        hovermode='closest',
        margin=dict(l=80, r=50, t=80, b=80)
    )
    
    # Save with editable config (makes annotations draggable)
    filename = f'pcw_vs_fertility_{language.replace(" ", "_")}_clean.html'
    fig.write_html(
        filename,
        config={
            'editable': True,  # Makes annotations draggable!
            'modeBarButtonsToAdd': ['drawopenpath', 'eraseshape'],
            'displayModeBar': True
        }
    )
    print(f"✓ Generated: {filename}")
    print(f"  → Labels are DRAGGABLE! Click and drag any label to reposition it.")

print(f"\n{len(languages_to_plot)} scatter plot(s) generated successfully!")
print("\nTip: In the browser, you can drag any label to reposition it!")
