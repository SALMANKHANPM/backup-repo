import json
import argparse
from bokeh.plotting import figure, save, output_file
from bokeh.models import ColumnDataSource, HoverTool, LabelSet, Legend
from bokeh.palettes import Category20

# Load the data
with open("results_by_language.json", "r") as f:
    data = json.load(f)

# Get available languages
available_languages = sorted(data.keys())

# Set up argument parser
parser = argparse.ArgumentParser(
    description='Generate PCW vs Fertility scatter plot for a specific language (Bokeh version)',
    formatter_class=argparse.RawDescriptionHelpFormatter,
    epilog=f"""
Available languages:
  {', '.join(available_languages)}

Examples:
  python plot_pcw_vs_fertility_bokeh.py English
  python plot_pcw_vs_fertility_bokeh.py Hindi
  python plot_pcw_vs_fertility_bokeh.py --all  (generates plots for all languages)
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
            row["size"] = 12 if (i % 2 == 0) else 16
    
    # Sort by fertility for consistent ordering
    rows.sort(key=lambda r: -r["fertility_jitter"])
    
    # Prepare data for Bokeh
    colors = Category20[20] if len(rows) <= 20 else Category20[20] * 2
    
    # Calculate label positions - evenly spaced on right side
    max_pcw = max(r["pcw_jitter"] for r in rows)
    max_fert = max(r["fertility_jitter"] for r in rows)
    min_fert = min(r["fertility_jitter"] for r in rows)
    label_x = max_pcw + pcw_range * 0.08
    label_spacing = fert_range / (len(rows) + 1)
    
    for idx, row in enumerate(rows):
        row["color"] = colors[idx % len(colors)]
        row["label_x"] = label_x
        row["label_y"] = max_fert - (idx + 1) * label_spacing
    
    # Create ColumnDataSource
    source = ColumnDataSource(data={
        "pcw": [r["pcw_jitter"] for r in rows],
        "fertility": [r["fertility_jitter"] for r in rows],
        "pcw_orig": [r["pcw"] for r in rows],
        "fertility_orig": [r["fertility"] for r in rows],
        "tokenizer": [r["tokenizer"] for r in rows],
        "color": [r["color"] for r in rows],
        "size": [r["size"] for r in rows],
        "label_x": [r["label_x"] for r in rows],
        "label_y": [r["label_y"] for r in rows],
    })
    
    # Create figure
    p = figure(
        title=f"PCW vs Fertility - {language}",
        x_axis_label="Proportion of Continued Words (PCW)",
        y_axis_label="Fertility (tokens per word)",
        width=1100,
        height=700,
        tools="pan,wheel_zoom,box_zoom,reset,save",
        x_range=(min(pcw_values) - pcw_range * 0.1, max_pcw + pcw_range * 0.5),
    )
    
    # Add scatter points
    scatter = p.scatter(
        x="pcw",
        y="fertility",
        size="size",
        color="color",
        source=source,
        line_color="white",
        line_width=1.5,
        alpha=0.85
    )
    
    # Add connector lines from points to labels
    for row in rows:
        p.line(
            x=[row["pcw_jitter"], row["label_x"]],
            y=[row["fertility_jitter"], row["label_y"]],
            line_color="#cccccc",
            line_width=0.5,
            line_alpha=0.6
        )
    
    # Add labels on the right side
    labels = LabelSet(
        x="label_x",
        y="label_y",
        text="tokenizer",
        source=source,
        text_font_size="9pt",
        text_color="#333333",
        text_align="left",
        text_baseline="middle"
    )
    p.add_layout(labels)
    
    # Add hover tool
    hover = HoverTool(
        renderers=[scatter],
        tooltips=[
            ("Tokenizer", "@tokenizer"),
            ("PCW", "@pcw_orig{0.4f}"),
            ("Fertility", "@fertility_orig{0.4f}")
        ]
    )
    p.add_tools(hover)
    
    # Style the plot
    p.title.text_font_size = "18pt"
    p.xaxis.axis_label_text_font_size = "12pt"
    p.yaxis.axis_label_text_font_size = "12pt"
    p.xaxis.major_label_text_font_size = "10pt"
    p.yaxis.major_label_text_font_size = "10pt"
    p.grid.grid_line_color = "lightgray"
    p.grid.grid_line_alpha = 0.5
    p.background_fill_color = "white"
    
    # Save the chart
    filename = f'pcw_vs_fertility_{language.replace(" ", "_")}_bokeh.html'
    output_file(filename, title=f"PCW vs Fertility - {language}")
    save(p)
    print(f"✓ Generated: {filename}")

print(f"\n{len(languages_to_plot)} scatter plot(s) generated successfully!")
print("Open the HTML files in your browser to view the interactive charts.")
