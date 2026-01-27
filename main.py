import json
import csv
import numpy as np
from collections import defaultdict

def compute_tokenizer_metrics(tokenizer, word_tokenizer, text):
    """
    Computes fertility and proportion of continued words.
    
    Returns:
        tuple: (fertility, proportion_continued_words)
            - fertility: average tokens per word (lower is better)
            - proportion_continued_words: percentage of words split into 2+ tokens (lower is better)

    """
    words = word_tokenizer.word_tokenize(text)
    tokens = tokenizer.batch_encode_plus(words, add_special_tokens=False)
    tokens_per_word = np.array(list(map(len, tokens["input_ids"])))
    
    fertility = np.mean(tokens_per_word).item()
    proportion_continued_words = (tokens_per_word >= 2).sum() / len(tokens_per_word)
    
    return fertility, proportion_continued_words


tokenizers_models = [
    ("Llama/3.2-1B - 3.2-1B", "meta-llama/Llama-3.2-1B"),
    ("Gemma/3-1B - 3.1b-pt", "google/gemma-3-1b-pt"),
    ("Mistral/S-24B - 24B-Instruct-2501", "mistralai/Mistral-Small-24B-Instruct-2501"),
    ("Qwen/3-4B", "Qwen/Qwen3-4B"),
    ("SarvamAI/1-2B", "sarvamai/sarvam-1"),
    ("sarvamAI/M-24B", "sarvamai/sarvam-m"),
    ("SmolLM/3-3B", "HuggingFaceTB/SmolLM3-3B"),     # SmolLM2
    ("Telugu-Llama2/7B", "Telugu-LLM-Labs/Telugu-Llama2-7B-v0-Instruct"), # LLama 2 Finetuned for Improving Telugu
    ("Cohere-Aya/23-8B", "CohereForAI/aya-23-8B"),
    ("OpenAI/GPT-OSS-20B", "openai/gpt-oss-20b"),
    ("Sutra/mlt256-v2", "TWO/sutra-mlt256-v2"),
    ("OLMo/2-1B", "allenai/OLMo-2-0425-1B-Instruct"),
    ("DeepSeek-Qwen-Distill/1.5B", "deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B"),
    ("Falcon/H1-1.5B", "tiiuae/Falcon-H1-1.5B-Instruct"),
    ("LiquidAI/2.5-1.2B", "LiquidAI/LFM2.5-1.2B-Instruct"),
    ("Granite/4.0-h-1B", "ibm-granite/granite-4.0-h-1b"),
    ("Custom Tokenizer/gemma3-telugu", "salmankhanpm/gemma3-tokenizer-telugu")
]

# models ={
#     ()
# }

languages = [
    ("English", "eng_Latn", "en"),
    ("Telugu", "tel_Telu", "te"),
    ("Hindi", "hin_Deva", "hi"),
    ("Kannada", "kan_Knda", "kn"),
    ("Malayalam", "mal_Mlym", "ml"),
    ("Marathi", "mar_Deva", "mr"),
    ("Punjabi", "pan_Guru", "pa"),
    ("Tamil", "tam_Taml", "ta"),
    ("Urdu", "urd_Arab", "ur"),
]

from datasets import load_dataset
from tqdm import tqdm

wikis = {}
for lang_name, lang_code, short_lang_code in tqdm(languages, desc="Loading Wikipedia datasets", total=len(languages)):
	wiki_ds = load_dataset("wikimedia/wikipedia", f"20231101.{short_lang_code}", streaming=True, split="train")
	wiki_ds = wiki_ds.shuffle(seed=42, buffer_size=10_000)
	# Sample 100 articles per language
	ds_iter = iter(wiki_ds)
	wikis[lang_code] = "\n".join([next(ds_iter)["text"] for _ in range(200)])


from transformers import AutoTokenizer
from datatrove.utils.word_tokenizers import load_word_tokenizer
import pandas as pd

results = []
	
for tokenizer_name, tokenizer_path in tokenizers_models:
    # if not tokenizer_name.startswith("openai"):
    tokenizer = AutoTokenizer.from_pretrained(tokenizer_path, trust_remote_code=True, fix_mistral_regex=True)
    # else:
    #     tokenizer = encoding_for_model(tokenizer_path)
        
    for lang_name, lang_code, short_lang_code in languages:
        word_tokenizer = load_word_tokenizer(lang_code)
        
        # Compute metrics on Wikipedia
        fertility, pcw = compute_tokenizer_metrics(tokenizer, word_tokenizer, wikis[lang_code])
        
        results.append({
            "tokenizer": tokenizer_name,
            "language": lang_name,
            "fertility": fertility,
            "pcw": pcw
        })

# df = pd.DataFrame(results)

results_by_language = defaultdict(list)

for result in results:
    results_by_language[result["language"]].append(result)

with open("results_by_language.json", "w") as f:
    json.dump(results_by_language, f, indent=4)

# with open("results.csv", "w") as f:
#     writer = csv.writer(f)
#     writer.writerow(["tokenizer", "Telugu", "Hindi", "Kannada", "Malayalam", "Marathi", "Punjabi", "Tamil", "Urdu"])
#     for result in results:
#         writer.writerow([result["tokenizer"], result["language"] == "Telugu", result["fertility"], result["pcw"]])