"""
benchmarks/compare_tokenizers.py
================================
Compares Twi Tokenizer outputs against NLTK (if available) and generic baseline tokenizers
across the 90-sentence Twi starter corpus.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import List

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from twi_tokenizer.rule_based import RuleBasedTwiTokenizer, TWI_EXTRA_LETTERS

DATA_DIR = Path(__file__).parent.parent / "data"


def simple_whitespace_tokenize(text: str) -> List[str]:
    """Naive baseline tokenizer splitting only on whitespace."""
    return text.strip().split()


def main() -> None:
    corpus_path = DATA_DIR / "twi_corpus.csv"
    if not corpus_path.exists():
        print(f"Corpus file not found: {corpus_path}")
        sys.exit(1)

    with open(corpus_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    # Check if NLTK is installed
    has_nltk = False
    try:
        import nltk
        from nltk.tokenize import word_tokenize
        try:
            # test run
            word_tokenize("test")
            has_nltk = True
        except LookupError:
            try:
                nltk.download("punkt", quiet=True)
                nltk.download("punkt_tab", quiet=True)
                has_nltk = True
            except Exception:
                has_nltk = False
    except ImportError:
        has_nltk = False

    twi_tokenizer = RuleBasedTwiTokenizer()

    print("=" * 90)
    print(f"{'ID':<4} {'CATEGORY':<14} {'TWI TOKENIZER':<35} {'NLTK / BASELINE':<35}")
    print("=" * 90)

    twi_letter_count = 0
    twi_letter_sentences = 0

    for row in rows[:15]:  # display sample 15 rows
        text = row["text"]
        twi_tokens = twi_tokenizer.tokenize(text)
        
        has_twi_vowel = any(c in TWI_EXTRA_LETTERS for c in text)
        if has_twi_vowel:
            twi_letter_sentences += 1
            twi_letter_count += sum(1 for c in text if c in TWI_EXTRA_LETTERS)

        if has_nltk:
            nltk_tokens = word_tokenize(text)
            comp_str = str(nltk_tokens)[:35]
        else:
            ws_tokens = simple_whitespace_tokenize(text)
            comp_str = f"[WS] {str(ws_tokens)[:30]}"

        print(f"{row['id']:<4} {row['category']:<14} {str(twi_tokens)[:35]:<35} {comp_str:<35}")

    print("=" * 90)
    print(f"Total Corpus Sentences : {len(rows)}")
    print(f"Sentences with Twi Vowels (ɛ, ɔ, Ɛ, Ɔ) : {twi_letter_sentences} of first 15 sample")
    print(f"NLTK Available: {has_nltk}")
    print("=" * 90)


if __name__ == "__main__":
    main()
