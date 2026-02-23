from argparse import ArgumentParser

from collections import defaultdict
import os
import json
from typing import DefaultDict, List
import unicodedata
from tqdm import tqdm
from transformers import AutoTokenizer



class LID:
    def __init__(self, hf_model_name: str):
        self.hf_model_name: str = hf_model_name
        self.tokenizer: AutoTokenizer = AutoTokenizer.from_pretrained(hf_model_name)
        self.model_name: str = hf_model_name.split("/")[-1]
        self.vocab_path: str = f"data/{self.model_name}"
        self.results_path: str = f"data/{self.model_name}"
        self.summary_path: str = f"data/{self.model_name}"
        self.vocab_file: str = f"{self.vocab_path}/{self.model_name}_vocab.json"
        self.results_file: str = f"{self.results_path}/{self.model_name}_results.json"
        self.summary_file: str = f"{self.summary_path}/{self.model_name}_summary.json"
        self.special_tokens: List[str] = []
        self.vocab: List[str] = []
        self.token_classes: DefaultDict[str, List[str]] = defaultdict(list)

        os.makedirs(self.vocab_path, exist_ok=True)
        os.makedirs(self.results_path, exist_ok=True)
        os.makedirs(self.summary_path, exist_ok=True)

    def create_vocab(self):
        # if os.path.exists(self.vocab_file):
        #     rewrite = input(f"Vocab file already exists. Do you want to rewrite it? (y/n): ")
        #     if rewrite.lower() == "y":
        #         os.remove(self.vocab_file)
        #     else:
        #         self.load_vocab()
        #         return

        self.vocab: List[str] = self.tokenizer.get_vocab().values()
        decoded_vocab = [
            self.tokenizer.decode(k, skip_special_tokens=True) for k in self.vocab
        ]
        cleaned_vocab = [v.strip() for v in decoded_vocab]
        special_tokens = self.tokenizer.all_special_tokens

        json_vocab = {"vocab": cleaned_vocab, "special_tokens": special_tokens}

        with open(self.vocab_file, "w", encoding="utf-8") as f:
            json.dump(json_vocab, f, indent=2, ensure_ascii=False)

    def load_vocab(self):
        with open(self.vocab_file, "r", encoding="utf-8") as f:
            json_vocab = json.load(f)
            self.vocab: List[str] = json_vocab["vocab"]
            self.special_tokens: List[str] = json_vocab["special_tokens"]

    def unicode_token_identifier(self, token: str) -> str:
        """
        Final Unicode-based token language identifier.

        Policy:
        - Indic tokens (including dependent Mn marks) are classified directly
        into their language ISO buckets.
        - Arabic-script tokens are mapped to `ur-IN` by policy.
        - `invalid` is reserved only for true corruption (�, empty, control).
        - Emoji detection is Unicode-robust (not library-fragile).
        """

        # ---------------- helpers ----------------

        def is_combining_mark(ch: str) -> bool:
            return unicodedata.category(ch) == "Mn"

        def first_base_char(token: str):
            for ch in token:
                if not is_combining_mark(ch):
                    return ch
            return None

        def is_emoji_like(ch: str) -> bool:
            # Covers pictographs, flags, symbols
            return unicodedata.category(ch) == "So" or 0x1F000 <= ord(ch) <= 0x1FAFF

        # ---------------- normalize ----------------

        token = unicodedata.normalize("NFC", token)

        # ---------------- invalid ----------------

        if not token or not token.strip():
            return "INVALID"

        if "\ufffd" in token:
            return "INVALID"

        # ---------------- special tokens ----------------

        if token in self.special_tokens or (
            token.startswith("<<") and token.endswith(">>")
        ):
            return "SPECIAL"

        # ---------------- emoji ----------------

        if any(is_emoji_like(ch) for ch in token):
            return "EMOJI"

        # ---------------- reference character ----------------
        # Use first base letter if present, else first character (Mn-only case)
        base = first_base_char(token)
        ref_char = base if base is not None else token[0]
        cp = ord(ref_char)
        cat = unicodedata.category(ref_char)

        # ---------------- control chars ----------------

        if cat.startswith("C"):
            return "INVALID"

        # ---------------- English ----------------

        if ref_char.isascii() and ref_char.isalpha():
            return "ENGLISH"

        # ---------------- Indic languages (ISO aligned) ----------------

        if 0x0C00 <= cp <= 0x0C7F:
            return "TELUGU"  # Telugu

        if 0x0B80 <= cp <= 0x0BFF:
            return "TAMIL"  # Tamil

        if 0x0C80 <= cp <= 0x0CFF:
            return "KANNADA"  # Kannada

        if 0x0D00 <= cp <= 0x0D7F:
            return "MALAYALAM"  # Malayalam

        if 0x0A80 <= cp <= 0x0AFF:
            return "GUJARATI"  # Gujarati

        if 0x0B00 <= cp <= 0x0B7F:
            return "ODIA"  # Odia

        if 0x0A00 <= cp <= 0x0A7F:
            return "PUNJABI"  # Punjabi (Gurmukhi)

        if 0x1C50 <= cp <= 0x1C7F:
            return "SANTALI"  # Santali (Ol Chiki)

        if 0xABC0 <= cp <= 0xABFF:
            return "MEITEI"  # Meitei (Meetei Mayek)

        if 0x0900 <= cp <= 0x097F:
            return "HINDI"  # Devanagari → Hindi bucket (policy)

        if 0x0980 <= cp <= 0x09FF:
            return "BENGALI"  # Bengali script bucket (policy)

        if 0x0600 <= cp <= 0x06FF:
            return "URDU"  # Arabic script → Urdu bucket (policy)

        # ---------------- punctuation / symbols ----------------

        if cat.startswith("P"):
            # If token begins with punctuation but doesn't end with punctuation,
            # treat it as an English-ish token like ".iter", ",body", "});"
            first_cat = unicodedata.category(token[0]) if token else ""
            last_cat = unicodedata.category(token[-1]) if token else ""
            if first_cat.startswith("P") and not last_cat.startswith("P"):
                return "ENGLISH"
            return "PUNCTUATION"

        if cat.startswith("S"):
            return "SYMBOL"

        # ---------------- everything else ----------------

        return "NON-LETTER"

    def filter_tokens(self):
        for token in tqdm(self.vocab):
            label = self.unicode_token_identifier(token)
            self.token_classes[label].append(token)

        return self.token_classes

    def save_results(self):
        with open(self.results_file, "w", encoding="utf-8") as f:
            json.dump(dict(self.token_classes), f, indent=2, ensure_ascii=False)

    def summarize_results(self):
        counts: DefaultDict[str, int] = defaultdict(int)
        with open(self.results_file, "r", encoding="utf-8") as f:
            results = json.load(f)

        class_count = 0
        for label, tokens in results.items():
            class_count += len(tokens)
            counts[label] += len(tokens)
            
        
        
        # Use the number of classified tokens as the denominator so totals align.
        total = class_count

        summary = {
            "total": total,
            "classified_token_count": class_count,
            "tokenizer_vocab_size": len(self.tokenizer.get_vocab()),
            "base_vocab_size": self.tokenizer.vocab_size,
            "counts": dict(counts),
            "percentage": {
                label: (round((cnt / total if total else 0.0) * 100, 2)) for label, cnt in counts.items()
            },
        }
         
        with open(self.summary_file, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)

    def print_summary(self):
        # If the summary file hasn't been generated yet, build it from results.
        if not os.path.exists(self.summary_file):
            if os.path.exists(self.results_file):
                self.summarize_results()
            else:
                raise FileNotFoundError(
                    f"Neither summary nor results exist. Missing: {self.summary_file} and {self.results_file}"
                )
        with open(self.summary_file, "r", encoding="utf-8") as f:
            summary = json.load(f)
        print("Summary of results:")
        # Backward-compatible: older summaries were a flat {label: count} dict.
        if isinstance(summary, dict) and "counts" in summary and isinstance(summary["counts"], dict):
            print(f"total: {summary.get('total')}")
            print(f"classified_token_count: {summary.get('classified_token_count')}")
            if "percentage" in summary:
                print(f"percentage: {summary.get('percentage')}")
            for label, cnt in summary["counts"].items():
                print(f"{label}: {cnt}")
        else:
            for label, cnt in summary.items():
                print(f"{label}: {cnt}")


def main():
    args = ArgumentParser()
    args.add_argument("--hf", help="Hugging Face model path")
    args = args.parse_args()

    lid = LID(args.hf)
    lid.create_vocab()
    lid.load_vocab()
    lid.filter_tokens()
    lid.save_results()
    lid.summarize_results()
    lid.print_summary()


if __name__ == "__main__":
    main()
