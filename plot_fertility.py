import csv
import json
from collections import defaultdict
import pandas as pd

langage = defaultdict(list)
model = defaultdict(list)
with open("results.json", "r") as f:
    results = json.load(f)
    for result in results:
        langage[result["language"]].append(result)
        
with open("langage.json", "w") as f:
    json.dump(langage, f, indent=4)
    
    
import altair as alt

for language, results in langage.items():
    print(language, "=>", results)
    print("--------------------------------")
    
    for result in results:
        model[language].append({"fertility": result["fertility"], "pcw": result["pcw"]})
        
with open("model.json", "w") as f:
    json.dump(model, f, indent=4)
