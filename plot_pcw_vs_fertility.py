import json
import argparse
import math
import altair as alt

# Load the data
with open("results_by_language.json", "r") as f:
    data = json.load(f)

# Get available languages
available_languages = sorted(data.keys())

# Set up argument parser
parser = argparse.ArgumentParser(
    description='Generate PCW vs Fertility scatter plot for a specific language',
    formatter_class=argparse.RawDescriptionHelpFormatter,
    epilog=f"""
Available languages:
  {', '.join(available_languages)}

Examples:
  python plot_pcw_vs_fertility.py English
  python plot_pcw_vs_fertility.py Hindi
  python plot_pcw_vs_fertility.py --all  (generates plots for all languages)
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
    
    # Handle overlapping points: jitter and vary sizes for points with same (pcw, fertility)
    pcw_values = [r["pcw"] for r in rows]
    fert_values = [r["fertility"] for r in rows]
    pcw_range = max(pcw_values) - min(pcw_values) if pcw_values else 1.0
    fert_range = max(fert_values) - min(fert_values) if fert_values else 1.0

    # Group by (pcw, fertility) to find overlaps
    dup_map = {}
    for row in rows:
        key = (row["pcw"], row["fertility"])
        dup_map.setdefault(key, []).append(row)

    jitter_base_x = pcw_range * 0.015
    jitter_base_y = fert_range * 0.015
    jitter_pattern = [(-1, 1), (1, -1), (1, 1), (-1, -1)]

    rows_sorted = []
    total_points = len(rows)

    for key, group in dup_map.items():
        for i, row in enumerate(group):
            jitter_dir = jitter_pattern[i % len(jitter_pattern)] if len(group) > 1 else (0, 0)
            row["pcw_jitter"] = row["pcw"] + jitter_dir[0] * jitter_base_x
            row["fertility_jitter"] = row["fertility"] + jitter_dir[1] * jitter_base_y
            row["point_size"] = 220 if (i % 2 == 0) else 360
            row["is_overlap"] = len(group) > 1
            rows_sorted.append(row)
    
    # Sort rows by fertility (top to bottom) for label ordering
    rows_sorted.sort(key=lambda r: -r["fertility_jitter"])
    
    # Place labels in a vertical column on the right side, evenly spaced
    max_pcw = max(pcw_values)
    min_fert = min(fert_values)
    max_fert = max(fert_values)
    
    # Labels go on the right edge, evenly spaced vertically
    label_x = max_pcw + pcw_range * 0.05
    label_spacing = fert_range / (len(rows_sorted) + 1)
    
    for idx, row in enumerate(rows_sorted):
        row["label_pcw"] = label_x
        row["label_fertility"] = max_fert - (idx + 1) * label_spacing
    
    # Base chart encoding
    base = alt.Chart(alt.Data(values=rows_sorted)).encode(
        x=alt.X(
            'pcw_jitter:Q',
            title='Proportion of Continued Words (PCW)',
            scale=alt.Scale(zero=False, padding=10),
            axis=alt.Axis(titleFontSize=14, labelFontSize=12, grid=True)
        ),
        y=alt.Y(
            'fertility_jitter:Q',
            title='Fertility (tokens per word)',
            scale=alt.Scale(zero=False, padding=10),
            axis=alt.Axis(titleFontSize=14, labelFontSize=12, grid=True)
        ),
        color=alt.Color(
            'tokenizer:N',
            legend=alt.Legend(
                title='Tokenizer',
                titleFontSize=12,
                labelFontSize=10,
                orient='bottom',
                columns=4,
                symbolSize=80,
                symbolStrokeWidth=0,
                labelLimit=180
            ),
            scale=alt.Scale(scheme='tableau20')
        )
    )
    
    # Points with varying sizes for overlapping points
    points = base.mark_circle(
        filled=True,
        stroke='white',
        strokeWidth=1.5
    ).encode(
        size=alt.Size('point_size:Q', legend=None),
        opacity=alt.value(0.85),
        tooltip=[
            alt.Tooltip('tokenizer:N', title='Tokenizer'),
            alt.Tooltip('pcw:Q', title='PCW', format='.4f'),
            alt.Tooltip('fertility:Q', title='Fertility', format='.4f')
        ]
    )
    
    # Connector lines from points to labels
    connectors_data = []
    for row in rows_sorted:
        connectors_data.append({
            "x": row["pcw_jitter"],
            "y": row["fertility_jitter"],
            "x2": row["label_pcw"],
            "y2": row["label_fertility"],
            "tokenizer": row["tokenizer"]
        })
    
    connectors = alt.Chart(alt.Data(values=connectors_data)).mark_rule(
        strokeWidth=0.5,
        opacity=0.3
    ).encode(
        x=alt.X('x:Q'),
        y=alt.Y('y:Q'),
        x2='x2:Q',
        y2='y2:Q',
        color=alt.value('#888888')
    )
    
    # Labels for each point
    labels = alt.Chart(alt.Data(values=rows_sorted)).mark_text(
        fontSize=8,
        fontWeight='normal',
        font='Arial',
        align='left',
        baseline='middle'
    ).encode(
        x=alt.X('label_pcw:Q', title=''),
        y=alt.Y('label_fertility:Q', title=''),
        text='tokenizer:N',
        opacity=alt.value(0.9),
        color=alt.value('#333333')
    )

    chart = (connectors + points + labels).properties(
        width=800,
        height=600,
        title=alt.TitleParams(
            text=f'PCW vs Fertility - {language}',
            fontSize=18,
            fontWeight='bold',
            anchor='middle'
        )
    ).configure_view(
        strokeWidth=0
    ).configure_axis(
        gridColor='lightgray',
        gridOpacity=0.3
    )

    # Save the chart
    filename = f'pcw_vs_fertility_{language.replace(" ", "_")}.html'
    chart.save(filename)
    print(f"✓ Generated: {filename}")

print(f"\n{len(languages_to_plot)} scatter plot(s) generated successfully!")
print("Open the HTML files in your browser to view the interactive charts.")
