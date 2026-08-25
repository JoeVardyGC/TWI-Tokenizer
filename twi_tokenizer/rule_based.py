"""
twi_tokenizer.rule_based
========================
A high-performance, rule-based tokenizer for the Twi language (Akan family, Ghana).

Key Linguistic & Technical Features:
- Preserves Twi open vowels: ɛ (U+025B), ɔ (U+0254), Ɛ (U+0190), Ɔ (U+0186).
- Preserves numbers and decimals (e.g., 25, 3.5, 1200).
- Separates punctuation into individual tokens, including repeated marks (e.g., "Wow!!!" -> ["Wow", "!", "!", "!"]).
- Handles Ghanaian Cedi currency notation (GH₵, GH¢) and international currencies ($, €, £).
- Supports Twi apostrophe contractions (e.g., m'ani, w'ase).
- Configurable handling of hyphenated compounds (e.g., Twi-Akan).
- Provides dual implementations:
    1. Regex-based engine (high performance)
    2. Character-by-character state machine scanner (transparency and academic grading)
"""

from __future__ import annotations

import re
import time
import unicodedata
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

# ---------------------------------------------------------------------------
# Character sets & Linguistic Constants
# ---------------------------------------------------------------------------
# Twi-specific open vowels
TWI_EXTRA_LETTERS = "ɛɔƐƆ"

# Full Twi alphabetic characters (standard Latin + Twi open vowels)
TWI_ALPHABET = rf"A-Za-z{TWI_EXTRA_LETTERS}"

# Punctuation set
PUNCTUATION_SET: Set[str] = set('.,?!:;"\'`()[]{}-–—…/\\<>@#$%^&*+=~|')

# Currency symbols
CURRENCY_SYMBOLS: Set[str] = {"GH₵", "GH¢", "₵", "¢", "$", "€", "£", "¥"}

# Token Category Constants
CAT_TWI_WORD = "twi_word"
CAT_STANDARD_WORD = "standard_word"
CAT_NUMBER = "number"
CAT_DECIMAL = "decimal"
CAT_PUNCTUATION = "punctuation"
CAT_CURRENCY = "currency"
CAT_CONTRACTION = "contraction"
CAT_OTHER = "other"


@dataclass
class TokenInfo:
    """Detailed token structure with classification metadata."""
    token: str
    category: str
    has_twi_vowel: bool = False
    is_numeric: bool = False
    start_pos: int = -1
    end_pos: int = -1


@dataclass
class TokenizationResult:
    """Container returned by `tokenize_with_stats`."""
    tokens: List[str] = field(default_factory=list)
    token_details: List[TokenInfo] = field(default_factory=list)
    num_tokens: int = 0
    processing_time_sec: float = 0.0
    processing_time_ms: float = 0.0


class RuleBasedTwiTokenizer:
    """
    Production-grade rule-based tokenizer for Twi (Akan) text.
    """

    def __init__(
        self,
        preserve_case: bool = True,
        preserve_compounds: bool = False,
        separate_currency: bool = True,
    ):
        """
        Initialize the Twi Tokenizer.

        :param preserve_case: If True, preserves original casing.
        :param preserve_compounds: If True, keeps hyphenated words like 'Twi-Akan' intact.
        :param separate_currency: If True, splits 'GH₵50' into ['GH₵', '50'].
        """
        self.preserve_case = preserve_case
        self.preserve_compounds = preserve_compounds
        self.separate_currency = separate_currency
        self._compile_patterns()

    def _compile_patterns(self) -> None:
        """Compile regex patterns based on tokenizer settings."""
        # Currency prefix pattern
        curr_pattern = r"(?:GH[₵¢]|[$€£¥₵¢])"

        # Word pattern: letters, with optional internal apostrophe for contractions
        if self.preserve_compounds:
            # Allows internal hyphens between words: e.g. Twi-Akan
            word_pattern = (
                rf"[{TWI_ALPHABET}]+(?:(?:['’]|-(?=[{TWI_ALPHABET}]))[{TWI_ALPHABET}]+)*"
            )
        else:
            word_pattern = rf"[{TWI_ALPHABET}]+(?:['’][{TWI_ALPHABET}]+)*"

        # Numbers: integers and decimals
        number_pattern = r"[0-9]+(?:\.[0-9]+)?"

        # Main tokenizer regex
        # Priority order:
        # 1. Currency with number if separate_currency is False
        # 2. Currency symbol
        # 3. Number (decimal or integer)
        # 4. Word (with Twi characters and contractions)
        # 5. Any single non-whitespace punctuation/symbol
        if not self.separate_currency:
            self._token_re = re.compile(
                rf"{curr_pattern}\s*[0-9]+(?:\.[0-9]+)?"
                rf"|{number_pattern}"
                rf"|{word_pattern}"
                rf"|{curr_pattern}"
                rf"|[^\s{TWI_ALPHABET}0-9]"
            )
        else:
            self._token_re = re.compile(
                rf"{curr_pattern}"
                rf"|{number_pattern}"
                rf"|{word_pattern}"
                rf"|[^\s{TWI_ALPHABET}0-9]"
            )

    def clean_text(self, text: Optional[str]) -> str:
        """
        Normalise unicode (NFC), collapse whitespace, strip control characters.
        Preserves ɛ, ɔ, Ɛ, Ɔ without decomposition.
        """
        if not text:
            return ""
        # Normalise to NFC so composite characters stay unified
        text = unicodedata.normalize("NFC", text)
        # Replace non-breaking spaces, tabs, and line breaks with a single space
        text = re.sub(r"[\s\u00A0\u200B]+", " ", text)
        return text.strip()

    def tokenize(self, text: str) -> List[str]:
        """
        Fast regex-based tokenization.
        """
        cleaned = self.clean_text(text)
        if not cleaned:
            return []
        
        if not self.preserve_case:
            cleaned = cleaned.lower()

        return self._token_re.findall(cleaned)

    def tokenize_scan(self, text: str) -> List[str]:
        """
        Character-by-character state machine scanner implementation.
        Mirrors the academic pseudocode in Chapter 3 of the report for transparency.
        """
        cleaned = self.clean_text(text)
        if not cleaned:
            return []

        if not self.preserve_case:
            cleaned = cleaned.lower()

        tokens: List[str] = []
        current: List[str] = []
        n = len(cleaned)
        i = 0

        def flush():
            if current:
                tokens.append("".join(current))
                current.clear()

        while i < n:
            ch = cleaned[i]

            # 1. Whitespace -> flush
            if ch == " ":
                flush()
                i += 1
                continue

            # 2. Check for GH₵ or GH¢ currency prefix
            if i + 2 <= n and cleaned[i:i+3] in ("GH₵", "GH¢"):
                flush()
                tokens.append(cleaned[i:i+3])
                i += 3
                continue

            # 3. Check for standalone single-char currency
            if ch in ("₵", "¢", "$", "€", "£", "¥"):
                flush()
                tokens.append(ch)
                i += 1
                continue

            # 4. Decimal number check (e.g. 3.5)
            if (
                ch == "."
                and current
                and current[-1].isdigit()
                and i + 1 < n
                and cleaned[i + 1].isdigit()
            ):
                current.append(ch)
                i += 1
                continue

            # 5. Hyphenated compound check (if enabled)
            if (
                ch == "-"
                and self.preserve_compounds
                and current
                and any(c in TWI_EXTRA_LETTERS or c.isalpha() for c in current)
                and i + 1 < n
                and (cleaned[i + 1] in TWI_EXTRA_LETTERS or cleaned[i + 1].isalpha())
            ):
                current.append(ch)
                i += 1
                continue

            # 6. Apostrophe in contractions (e.g. m'ani)
            if (
                ch in ("'", "’")
                and current
                and any(c in TWI_EXTRA_LETTERS or c.isalpha() for c in current)
                and i + 1 < n
                and (cleaned[i + 1] in TWI_EXTRA_LETTERS or cleaned[i + 1].isalpha())
            ):
                current.append(ch)
                i += 1
                continue

            # 7. Punctuation handling
            if ch in PUNCTUATION_SET or unicodedata.category(ch).startswith("P"):
                flush()
                tokens.append(ch)
                i += 1
                continue

            # 8. Regular character / number
            current.append(ch)
            i += 1

        flush()
        return tokens

    def classify_token(self, token: str) -> TokenInfo:
        """Classify a single token into its linguistic category."""
        has_twi = any(c in TWI_EXTRA_LETTERS for c in token)
        if token in CURRENCY_SYMBOLS or token.startswith("GH"):
            return TokenInfo(token=token, category=CAT_CURRENCY, has_twi_vowel=False)
        elif "." in token and token.replace(".", "", 1).isdigit():
            return TokenInfo(token=token, category=CAT_DECIMAL, is_numeric=True)
        elif token.isdigit():
            return TokenInfo(token=token, category=CAT_NUMBER, is_numeric=True)
        elif all(c in PUNCTUATION_SET or unicodedata.category(c).startswith("P") for c in token):
            return TokenInfo(token=token, category=CAT_PUNCTUATION)
        elif "'" in token or "’" in token:
            return TokenInfo(token=token, category=CAT_CONTRACTION, has_twi_vowel=has_twi)
        elif has_twi:
            return TokenInfo(token=token, category=CAT_TWI_WORD, has_twi_vowel=True)
        else:
            return TokenInfo(token=token, category=CAT_STANDARD_WORD, has_twi_vowel=False)

    def tokenize_with_stats(self, text: str) -> TokenizationResult:
        """Tokenize text and return detailed latency and classification stats."""
        start = time.perf_counter()
        tokens = self.tokenize(text)
        elapsed = time.perf_counter() - start

        details = [self.classify_token(t) for t in tokens]

        return TokenizationResult(
            tokens=tokens,
            token_details=details,
            num_tokens=len(tokens),
            processing_time_sec=elapsed,
            processing_time_ms=elapsed * 1000.0,
        )
