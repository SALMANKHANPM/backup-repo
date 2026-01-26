import json
import numpy as np
from tiktoken import encoding_for_model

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
    ("Llama3", "meta-llama/Llama-3.2-1B"),
    ("Gemma3", "google/gemma-3-1b-pt"),
    ("Mistral (S)", "mistralai/Mistral-Small-24B-Instruct-2501"),
    ("Qwen3", "Qwen/Qwen3-4B"),
    ("Sarvam 1", "sarvamai/sarvam-1"),
    ("sarvam-m", "sarvamai/sarvam-m"),
    ("SmolLM2", "HuggingFaceTB/SmolLM2-135M-Instruct"),     # SmolLM2
    ("Llama3", "meta-llama/Llama-3.2-3B-Instruct"),        # LLAMA-3
    ("Telugu-Llama2", "Telugu-LLM-Labs/Telugu-Llama2-7B-v0-Instruct"), # LLama 2 Finetuned for Improving Telugu
    ("AYA", "CohereForAI/aya-23-8B"),
    ("GEMMA 3", "google/gemma-3-4b-it"),
    ("SarvamAI", "sarvamai/sarvam-1"),
    ("GPT OSS", "openai/gpt-oss-20b"),
    ("Qwen", "Qwen/Qwen3-4B"),
    ("Sutra", "TWO/sutra-mlt256-v2"),
    ("Custom Tokenizer", "salmankhanpm/gemma3-tokenizer-telugu")
]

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

df = pd.DataFrame(results)

with open("results.json", "w") as f:
    json.dump(results, f, indent=4)