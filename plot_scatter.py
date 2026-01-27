import json
import altair as alt
import argparse
import math

# Load the data
with open("results_by_language.json", "r") as f:
    data = json.load(f)

# Get available languages
available_languages = sorted(data.keys())

# Set up argument parser
parser = argparse.ArgumentParser(
    description='Generate fertility vs PCW scatter plot for a specific language',
    formatter_class=argparse.RawDescriptionHelpFormatter,
    epilog=f"""
Available languages:
  {', '.join(available_languages)}

Examples:
  python plot_scatter.py English
  python plot_scatter.py Hindi
  python plot_scatter.py --all  (generates plots for all languages)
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
    
    # Handle overlaps: if points share the same (fertility, pcw),
    # make one small and one big and add a tiny jitter.
    fert_values = [r["fertility"] for r in rows]
    pcw_values = [r["pcw"] for r in rows]
    fert_range = max(fert_values) - min(fert_values) if fert_values else 1.0
    pcw_range = max(pcw_values) - min(pcw_values) if pcw_values else 1.0

    dup_map = {}
    for row in rows:
        key = (row["fertility"], row["pcw"])
        dup_map.setdefault(key, []).append(row)

    jitter_base_x = fert_range * 0.01
    jitter_base_y = pcw_range * 0.01
    jitter_pattern = [(-1, 1), (1, -1), (1, 1), (-1, -1)]

    rows_sorted = []
    total_points = len(rows)
    label_radius_x = max(fert_range * 0.03, 0.01)
    label_radius_y = max(pcw_range * 0.03, 0.01)

    for key, group in dup_map.items():
        for i, row in enumerate(group):
            jitter_dir = jitter_pattern[i % len(jitter_pattern)] if len(group) > 1 else (0, 0)
            row["fertility_jitter"] = row["fertility"] + jitter_dir[0] * jitter_base_x
            row["pcw_jitter"] = row["pcw"] + jitter_dir[1] * jitter_base_y
            row["point_size"] = 220 if (i % 2 == 0) else 360
            # Radial label offsets to reduce overlap across close points
            idx = len(rows_sorted)
            angle = (idx / max(total_points, 1)) * 2 * math.pi
            label_offset_x = math.cos(angle) * label_radius_x + (jitter_dir[0] * jitter_base_x * 1.5)
            label_offset_y = math.sin(angle) * label_radius_y + (jitter_dir[1] * jitter_base_y * 1.5)
            row["label_fertility"] = row["fertility_jitter"] + label_offset_x
            row["label_pcw"] = row["pcw_jitter"] + label_offset_y
            rows_sorted.append(row)
    
    # Base chart
    base = alt.Chart(alt.Data(values=rows_sorted)).encode(
        x=alt.X(
            'fertility_jitter:Q',
            title='Fertility (tokens per word)',
            scale=alt.Scale(zero=False, padding=10),
            axis=alt.Axis(titleFontSize=14, labelFontSize=12, grid=True)
        ),
        y=alt.Y(
            'pcw_jitter:Q',
            title='Proportion of Continued Words (PCW)',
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
    
    # Points with varying sizes (helps distinguish overlapping points)
    points = base.mark_circle(
        filled=True,
        stroke='white',
        strokeWidth=1.5
    ).encode(
        size=alt.Size('point_size:Q', legend=None),
        opacity=alt.value(0.85),
        tooltip=[
            alt.Tooltip('tokenizer:N', title='Tokenizer'),
            alt.Tooltip('fertility:Q', title='Fertility', format='.4f'),
            alt.Tooltip('pcw:Q', title='PCW', format='.4f')
        ]
    )
    
    # Always-visible labels with per-point offsets
    labels = alt.Chart(alt.Data(values=rows_sorted)).mark_text(
        align='left',
        baseline='middle',
        fontSize=9,
        fontWeight='normal',
        font='Arial'
    ).encode(
        x=alt.X('label_fertility:Q', title=''),
        y=alt.Y('label_pcw:Q', title=''),
        text='tokenizer:N',
        opacity=alt.value(0.85),
        color=alt.value('black')
    )
    
    # Combine all layers
    chart = (points + labels).properties(
        width=800,
        height=600,
        title=alt.TitleParams(
            text=f'Fertility vs PCW - {language}',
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
    filename = f'fertility_vs_pcw_{language.replace(" ", "_")}.html'
    chart.save(filename)
    print(f"✓ Generated: {filename}")

print(f"\n{len(languages_to_plot)} scatter plot(s) generated successfully!")
print("Open the HTML files in your browser to view the interactive charts.")
