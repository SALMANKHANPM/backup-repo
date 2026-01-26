from collections import defaultdict
import json
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import pycountry
from tqdm import tqdm
# Load model and tokenizer
model_name = "alexneakameni/language_detection"
device = "cuda" if torch.cuda.is_available() else "cpu"
model = AutoModelForSequenceClassification.from_pretrained(model_name).to(device)
tokenizer = AutoTokenizer.from_pretrained(model_name)


# Get label mapping
id2label = model.config.id2label


def get_iso1_code(code: str):
    lang = code.split("_")[0]  # Extract the first part before '_'
    try:
        return pycountry.languages.get(alpha_3=lang).name  # Get ISO 639-1
    except AttributeError:
        return lang  # Fallback to original if no match


def predict_language(text, top_k=1):
    """Predicts the top-k languages for the given text."""
    inputs = tokenizer(
        text, return_tensors="pt", truncation=True, padding=True, max_length=512
    ).to(device)
    with torch.no_grad():
        logits = model(**inputs).logits

    probs = torch.nn.functional.softmax(logits, dim=-1).squeeze()
    top_probs, top_indices = torch.topk(probs, top_k)

    results = [
        f"{get_iso1_code(id2label[idx.item()])}"
        for prob, idx in zip(top_probs, top_indices)
    ]
    return "".join(results)


with open("detect.txt", "r", encoding="utf-8") as f:
    sentences = f.readlines()   

token_lang_pairs = defaultdict(list)
for sentence in tqdm(sentences):
    res = predict_language(sentence.split("\t")[0])
    token_lang_pairs[res].append(sentence.split("\t")[0])
    
with open("test.json", "w", encoding="utf-8") as f:
    json.dump(token_lang_pairs, f, indent=2, ensure_ascii=False)
