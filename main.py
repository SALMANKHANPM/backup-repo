import argparse as ap
from collections import defaultdict
import os
import unicodedata
from typing import DefaultDict, List
from emoji import is_emoji
from mediapipe.tasks import python
from mediapipe.tasks.python import text as mediapipe_text
import json
from tqdm import tqdm
from transformers import AutoTokenizer

def is_hf_authenticated() -> bool:
    pass

class LanguageDetector:
    def __init__(self, model_path: str = "./language_detector.tflite"):
        base_options = python.BaseOptions(
            model_asset_path=model_path,
            delegate=python.BaseOptions.Delegate.GPU
        )
        options = mediapipe_text.LanguageDetectorOptions(
            base_options=base_options
        )
        self.detector = mediapipe_text.LanguageDetector.create_from_options(options)
    
    def detect(self, text: str) -> str:
        result = self.detector.detect(text)
        if result.detections:
            return result.detections[0].language_code
        return "und"

def is_pua(ch: str) -> bool:
    """Check if character is in Private Use Area."""
    try:
        return 0xE000 <= ord(ch) <= 0xF8FF
    except (IndexError, TypeError):
        return False

def is_styled_letter(ch: str) -> bool:
    """Check if character is a mathematical alphanumeric symbol."""
    try:
        return 0x1D400 <= ord(ch) <= 0x1D7FF
    except (IndexError, TypeError):
        return False

def is_letter(ch: str) -> bool:
    """Check if character is a letter."""
    try:
        return unicodedata.category(ch).startswith("L")
    except (IndexError, TypeError):
        return False

def has_leading_combining_mark(token: str) -> bool:
    """Check if token starts with a combining mark."""
    try:
        return bool(token) and unicodedata.category(token[0]) == "Mn"
    except (IndexError, TypeError):
        return False


def load_vocab(model_name: str) -> List[str]:
    """Load vocabulary from the JSON created in `vocab/<model_name>/<model_name>_vocab.json`."""
    vocab_path = f"vocab/{model_name}/{model_name}_vocab.json"
    with open(vocab_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    # `create_vocab` stores as {"vocab": [...], "special_tokens": [...]}
    return data.get("vocab", [])

def filter_tokens(tokens: List[str], detector: LanguageDetector) -> DefaultDict[str, List[str]]:
    """Filter tokens and detect languages."""
    token_class = defaultdict(list)

    for token in tqdm(tokens):
        if not token:
            token_class["empty"].append(token)
            continue
        
        
        ch = token[0]
        
        if is_emoji(ch):
            token_class["emoji"].append(token)
            continue
        
        if not is_letter(ch):
            token_class["non_letter"].append(token)
            continue
        
        lang = detector.detect(token)
        token_class[lang].append(token)

    return token_class

def unicode_token_identifier(token: str) -> str:
    """Return the Unicode identifier for a token."""
    

def filter_good_tokens(tokens: List[str]) -> List[str]:
    """Return only 'good' tokens (not empty, not emoji, starts with a letter)."""
    good_tokens = []
    for token in tqdm(tokens):
        if not token:
            continue
        ch = token[0]
        if is_emoji(ch):
            continue
        if not is_letter(ch):
            continue
        good_tokens.append(token)
    return good_tokens

def save_results(token_lang_pairs: DefaultDict[str, List[str]], output_path: str, model_name:str):
    """Save token-language pairs to file."""
    with open(output_path, "w", encoding="utf-8") as f:
        for lang, tokens in token_lang_pairs.items():
            for token in tokens:
                f.write(f"{token}\t{lang}\n")

    with open("test.json", "w", encoding="utf-8") as f:
        json.dump(
            dict(token_lang_pairs),
            f,
            indent=2,
            ensure_ascii=False
        )

def save_vocab(vocab: List[str], special_tokens: List[str], output_path: str, model_name:str):
    output_path = f"{output_path}/{model_name}_vocab.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        for token in tqdm(vocab):
            f.write(f"{token}\n")

    with open(f"{output_path}/{model_name}_vocab.json", "w", encoding="utf-8") as f:
        with open(output_path, "r", encoding="utf-8") as f:
            vocab = [line.strip() for line in f if line.strip()]
        json.dump(
            vocab,
            f,
            indent=2,
            ensure_ascii=False,
            sort_keys=True
        )

def create_vocab(model_path: str) -> List[str]:
    """create vocab from model path"""
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    vocab = tokenizer.get_vocab().values()
    decoded_vocab = [tokenizer.decode(k, skip_special_tokens=True) for k in vocab]
    special_tokens = tokenizer.all_special_tokens
    json_vocab = {
        "vocab": [v.strip() for v in decoded_vocab],
        "special_tokens": special_tokens
    }
    model_name = model_path.split("/")[-1]
    output_path = f"vocab/{model_name}"
    os.makedirs(output_path, exist_ok=True)
    with open(f"{output_path}/{model_name}_vocab.json", "w", encoding="utf-8") as f:
        json.dump(json_vocab, f, indent=2, ensure_ascii=False)


def main():
    """Main function."""
    args = ap.ArgumentParser()
    args.add_argument("--model_path", help="Hugging Face model path")
    args.add_argument("--output_path", default="detect.txt", help="Output file path")
    args = args.parse_args()
    
    model_name = args.model_path.split("/")[-1]

    # Ensure vocab JSON exists for this model, then load it.
    create_vocab(args.model_path)
    detector = LanguageDetector()
    tokens = load_vocab(model_name)
    tokens = filter_good_tokens(tokens)
    
    print(f"Processing {len(tokens)} tokens...")
    token_lang_pairs = filter_tokens(tokens, detector)
    
    save_results(token_lang_pairs, args.output_path, args.model_path.split("/")[-1])
    print(f"Results saved to {args.output_path}") 
    print(f"Processed {len(token_lang_pairs)} valid tokens")

    # from deep_translator import batch_detection, GoogleTranslator
    #     # detected =batch_detection(tokens, api_key="ce1cc50ed165676f30881ab608cb1d22", detailed=True)
    #     # print(detected)
        
    # for token in tqdm(tokens):
    #     detected = GoogleTranslator(source="auto", target="en").translate(token)
    #     print(detected)
    # save_results(detected, args.output_path)
    # print(f"Results saved to {args.output_path}")
    # print(f"Processed {len(detected)} valid tokens")

if __name__ == "__main__":
    main()
    
