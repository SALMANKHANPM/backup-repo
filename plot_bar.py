import json
import altair as alt
from collections import defaultdict

# Load the data
with open("model.json", "r") as f:
    data = json.load(f)

# Showing *all* tokenizers makes grouped bars extremely thin/squeezed.
# Increase this if you want more, or set to None to include all tokenizers.
TOP_K_TOKENIZERS = 6

# Convert to list format for Altair
rows = []
for language, lang_data in data.items():
    seen = set()
    for item in lang_data:
        # Remove duplicates
        key = (item["tokenizer"], item["fertility"], item["pcw"])
        if key not in seen:
            seen.add(key)
            rows.append({
                "language": language,
                "tokenizer": item["tokenizer"],
                "fertility": item["fertility"],
                "pcw": item["pcw"]
            })

# Keep only top-K tokenizers by overall mean fertility (lower is better)
if TOP_K_TOKENIZERS is not None:
    fert_by_tok = defaultdict(list)
    for r in rows:
        fert_by_tok[r["tokenizer"]].append(r["fertility"])

    mean_fert = {t: sum(v) / len(v) for t, v in fert_by_tok.items() if v}
    keep = set(sorted(mean_fert.keys(), key=lambda t: mean_fert[t])[:TOP_K_TOKENIZERS])
    rows = [r for r in rows if r["tokenizer"] in keep]

# Scale width by number of languages so labels/bars have room
languages = sorted({r["language"] for r in rows})
chart_width = max(1000, 180 * len(languages))

# Create a clear bar graph for fertility
bar_chart = alt.Chart(alt.Data(values=rows)).mark_bar(
    opacity=0.9
).encode(
    x=alt.X(
        'language:N',
        title='Language',
        axis=alt.Axis(
            labelAngle=0,
            labelFontSize=12,
            titleFontSize=14,
            labelExpr="join(split(datum.label, ' '), '\\n')"
        )
    ),
    y=alt.Y(
        'fertility:Q',
        title='Fertility (tokens per word)',
        scale=alt.Scale(zero=False),
        axis=alt.Axis(titleFontSize=14, grid=True)
    ),
    color=alt.Color(
        'tokenizer:N',
        legend=alt.Legend(
            title='Tokenizer',
            columns=1,
            labelFontSize=11,
            titleFontSize=12,
            orient='right'
        ),
        scale=alt.Scale(scheme='category20')
    ),
    xOffset=alt.XOffset(
        'tokenizer:N',
        sort=None
    ),
    tooltip=[
        alt.Tooltip('tokenizer:N', title='Tokenizer'),
        alt.Tooltip('fertility:Q', title='Fertility', format='.3f'),
        alt.Tooltip('pcw:Q', title='PCW', format='.3f'),
        alt.Tooltip('language:N', title='Language')
    ]
).properties(
    width=chart_width,
    height=650,
    title=alt.TitleParams(
        text='Tokenizer Fertility by Language - Bar Graph',
        fontSize=18,
        fontWeight='bold',
        anchor='middle'
    )
).configure_view(
    strokeWidth=0
).configure_axis(
    gridColor='lightgray',
    gridOpacity=0.3
).configure_legend(
    titleFontSize=12,
    labelFontSize=10
)

bar_chart.save('fertility_bar_graph.html')
print("Bar graph saved as 'fertility_bar_graph.html'")
print(f"Showing top {TOP_K_TOKENIZERS} tokenizers across {len(languages)} languages")
print("Open 'fertility_bar_graph.html' in your browser to view the interactive bar chart!")
