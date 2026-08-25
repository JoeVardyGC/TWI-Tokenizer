"""
train_bpe.py
============
Script to train a Subword Byte-Pair Encoding (BPE) tokenizer model on Twi text corpora.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from twi_tokenizer.ml_subword import SubwordTwiTokenizer

DEFAULT_CORPUS = Path(__file__).parent / "data" / "twi_corpus.csv"
DEFAULT_OUTPUT = Path(__file__).parent / "models" / "twi_bpe_model.json"


def load_corpus(path: Path) -> list[str]:
    """Load texts from a CSV or TXT file."""
    if path.suffix.lower() == ".csv":
        texts = []
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if "text" in row:
                    texts.append(row["text"])
        return texts
    else:
        with open(path, "r", encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description="Train Subword BPE Tokenizer for Twi text.")
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS, help="Path to input corpus (CSV or TXT).")
    parser.add_argument("--vocab-size", type=int, default=300, help="Target vocabulary size (e.g. 300, 1000, 8000).")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Path to save model JSON.")
    args = parser.parse_args()

    if not args.corpus.exists():
        print(f"Error: Corpus file not found at {args.corpus}")
        sys.exit(1)

    print(f"Loading corpus from: {args.corpus}")
    texts = load_corpus(args.corpus)
    print(f"Loaded {len(texts)} sentences.")

    print(f"Training BPE Tokenizer with target vocab size: {args.vocab_size}...")
    tokenizer = SubwordTwiTokenizer()
    tokenizer.train(texts, vocab_size=args.vocab_size)

    print(f"Final learned vocabulary size: {len(tokenizer.model.vocab)}")
    print(f"Number of learned merge rules: {len(tokenizer.model.merges)}")

    tokenizer.save(args.output)
    print(f"Saved tokenizer model to: {args.output}")

    # Demo encoding
    demo_sentence = "Ɔkyena yɛbɛkɔ dwaso wɔ Kumase."
    tokens = tokenizer.tokenize(demo_sentence)
    ids = tokenizer.encode(demo_sentence)
    decoded = tokenizer.decode(ids)
    print("\n--- Model Demo ---")
    print(f"Input   : {demo_sentence}")
    print(f"Tokens  : {tokens}")
    print(f"IDs     : {ids}")
    print(f"Decoded : {decoded}")


if __name__ == "__main__":
    main()
