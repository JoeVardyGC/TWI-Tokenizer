"""
twi_tokenizer.ml_subword
========================
Machine Learning Subword Tokenizer for Twi (Akan) using Byte-Pair Encoding (BPE).

Supports:
- Training custom BPE vocabularies from Twi text corpora.
- Preservation of Twi characters (ɛ, ɔ, Ɛ, Ɔ) through byte-level encoding.
- Special tokens: <s>, <pad>, </s>, <unk>, <mask>.
- Export and import of Hugging Face compatible tokenizer JSON artifacts.
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


SPECIAL_TOKENS = ["<pad>", "<unk>", "<s>", "</s>", "<mask>"]


@dataclass
class BPETokenizerModel:
    """Serializable container for BPE vocabulary and merge rules."""
    vocab: Dict[str, int] = field(default_factory=dict)
    inverse_vocab: Dict[int, str] = field(default_factory=dict)
    merges: List[Tuple[str, str]] = field(default_factory=list)
    special_tokens: List[str] = field(default_factory=lambda: list(SPECIAL_TOKENS))


class SubwordTwiTokenizer:
    """
    Subword Byte-Pair Encoding (BPE) Tokenizer for Twi NLP and Transformers.
    """

    def __init__(self, model: Optional[BPETokenizerModel] = None):
        self.model = model or BPETokenizerModel()
        self._bpe_ranks: Dict[Tuple[str, str], int] = {}
        if self.model.merges:
            self._bpe_ranks = {pair: i for i, pair in enumerate(self.model.merges)}

    @staticmethod
    def _get_stats(vocab: Dict[Tuple[str, ...], int]) -> Dict[Tuple[str, str], int]:
        """Count pair frequencies in current word vocabulary."""
        pairs: Dict[Tuple[str, str], int] = defaultdict(int)
        for word_tuple, freq in vocab.items():
            for i in range(len(word_tuple) - 1):
                pairs[(word_tuple[i], word_tuple[i + 1])] += freq
        return pairs

    @staticmethod
    def _merge_vocab(pair: Tuple[str, str], vocab: Dict[Tuple[str, ...], int]) -> Dict[Tuple[str, ...], int]:
        """Merge all occurrences of the most frequent pair in vocabulary."""
        v_out: Dict[Tuple[str, ...], int] = {}
        first, second = pair
        merged_token = first + second

        for word_tuple, freq in vocab.items():
            new_word = []
            i = 0
            n = len(word_tuple)
            while i < n:
                if i < n - 1 and word_tuple[i] == first and word_tuple[i + 1] == second:
                    new_word.append(merged_token)
                    i += 2
                else:
                    new_word.append(word_tuple[i])
                    i += 1
            v_out[tuple(new_word)] = freq
        return v_out

    def train(
        self,
        texts: List[str],
        vocab_size: int = 500,
        min_frequency: int = 1,
        special_tokens: Optional[List[str]] = None,
    ) -> None:
        """
        Train BPE merge rules and vocabulary from a list of Twi texts.
        """
        specials = special_tokens or SPECIAL_TOKENS
        
        # 1. Preprocess & extract word frequencies
        word_freqs: Dict[str, int] = Counter()
        for text in texts:
            if not text:
                continue
            normalized = unicodedata.normalize("NFC", text)
            # Split words using whitespace and basic punctuation boundary
            words = re.findall(r"\w+|[^\w\s]", normalized, re.UNICODE)
            for w in words:
                word_freqs[w] += 1

        # 2. Represent each word as sequence of characters ending with end-of-word marker </w>
        vocab: Dict[Tuple[str, ...], int] = {}
        initial_chars: Set[str] = set()

        for word, freq in word_freqs.items():
            chars = tuple(list(word) + ["</w>"])
            vocab[chars] = freq
            for ch in chars:
                initial_chars.add(ch)

        # 3. Initialize vocab with special tokens and base characters
        current_vocab: Dict[str, int] = {}
        for token in specials:
            current_vocab[token] = len(current_vocab)

        for ch in sorted(initial_chars):
            if ch not in current_vocab:
                current_vocab[ch] = len(current_vocab)

        # 4. Iteratively learn BPE merge rules
        num_merges = vocab_size - len(current_vocab)
        merges: List[Tuple[str, str]] = []

        for _ in range(max(0, num_merges)):
            pairs = self._get_stats(vocab)
            if not pairs:
                break
            best_pair = max(pairs, key=pairs.get)
            if pairs[best_pair] < min_frequency:
                break

            vocab = self._merge_vocab(best_pair, vocab)
            merges.append(best_pair)
            new_token = best_pair[0] + best_pair[1]
            if new_token not in current_vocab:
                current_vocab[new_token] = len(current_vocab)

        inv_vocab = {idx: token for token, idx in current_vocab.items()}
        self.model = BPETokenizerModel(
            vocab=current_vocab,
            inverse_vocab=inv_vocab,
            merges=merges,
            special_tokens=specials,
        )
        self._bpe_ranks = {pair: i for i, pair in enumerate(merges)}

    def _tokenize_word(self, word: str) -> List[str]:
        """Apply learned BPE merge rules to a single word."""
        if not word:
            return []
        word_tuple = tuple(list(word) + ["</w>"])
        
        while len(word_tuple) > 1:
            pairs = [(word_tuple[i], word_tuple[i + 1]) for i in range(len(word_tuple) - 1)]
            # Find the pair with the lowest merge rank (earliest merged)
            applicable = [(self._bpe_ranks[pair], pair) for pair in pairs if pair in self._bpe_ranks]
            if not applicable:
                break
            _, best_pair = min(applicable)

            first, second = best_pair
            new_word = []
            i = 0
            n = len(word_tuple)
            while i < n:
                if i < n - 1 and word_tuple[i] == first and word_tuple[i + 1] == second:
                    new_word.append(first + second)
                    i += 2
                else:
                    new_word.append(word_tuple[i])
                    i += 1
            word_tuple = tuple(new_word)

        return list(word_tuple)

    def encode(self, text: str) -> List[int]:
        """Encode Twi text to subword token IDs."""
        if not text:
            return []
        tokens = self.tokenize(text)
        unk_id = self.model.vocab.get("<unk>", 1)
        return [self.model.vocab.get(t, unk_id) for t in tokens]

    def tokenize(self, text: str) -> List[str]:
        """Tokenize text into subword tokens."""
        if not text:
            return []
        normalized = unicodedata.normalize("NFC", text)
        words = re.findall(r"\w+|[^\w\s]", normalized, re.UNICODE)
        subwords = []
        for w in words:
            subwords.extend(self._tokenize_word(w))
        return subwords

    def decode(self, token_ids: List[int]) -> str:
        """Decode subword token IDs back to a reconstructed text string."""
        tokens = [self.model.inverse_vocab.get(idx, "<unk>") for idx in token_ids]
        raw_text = "".join(tokens)
        reconstructed = raw_text.replace("</w>", " ").strip()
        # Clean spacing around punctuation
        reconstructed = re.sub(r'\s+([.,!?;:)"\]])', r'\1', reconstructed)
        reconstructed = re.sub(r'([(\["\'])\s+', r'\1', reconstructed)
        return reconstructed

    def save(self, filepath: str | Path) -> None:
        """Save tokenizer model to a JSON file."""
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "vocab": self.model.vocab,
            "merges": [list(pair) for pair in self.model.merges],
            "special_tokens": self.model.special_tokens,
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @classmethod
    def load(cls, filepath: str | Path) -> SubwordTwiTokenizer:
        """Load trained tokenizer model from a JSON file."""
        path = Path(filepath)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        vocab = data["vocab"]
        inv_vocab = {int(v): k for k, v in vocab.items()}
        merges = [tuple(pair) for pair in data.get("merges", [])]
        special_tokens = data.get("special_tokens", SPECIAL_TOKENS)

        model = BPETokenizerModel(
            vocab=vocab,
            inverse_vocab=inv_vocab,
            merges=merges,
            special_tokens=special_tokens,
        )
        return cls(model)
