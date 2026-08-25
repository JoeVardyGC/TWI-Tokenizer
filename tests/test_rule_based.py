"""
Unit tests for RuleBasedTwiTokenizer.
"""

import unittest
from twi_tokenizer.rule_based import (
    RuleBasedTwiTokenizer,
    CAT_TWI_WORD,
    CAT_STANDARD_WORD,
    CAT_NUMBER,
    CAT_DECIMAL,
    CAT_PUNCTUATION,
    CAT_CURRENCY,
    CAT_CONTRACTION,
)


class TestOfficialReportCases(unittest.TestCase):
    """Verifies the exact 4 test cases from Section 4.7 of the academic report."""

    def setUp(self):
        self.tokenizer = RuleBasedTwiTokenizer()

    def test_case_1_simple_sentence(self):
        text = "Me din de Ama."
        expected = ["Me", "din", "de", "Ama", "."]
        self.assertEqual(self.tokenizer.tokenize(text), expected)
        self.assertEqual(self.tokenizer.tokenize_scan(text), expected)

    def test_case_2_twi_specific_characters(self):
        text = "Ɔkɔ sukuu."
        expected = ["Ɔkɔ", "sukuu", "."]
        self.assertEqual(self.tokenizer.tokenize(text), expected)
        self.assertEqual(self.tokenizer.tokenize_scan(text), expected)

    def test_case_3_number_stays_whole(self):
        text = "Mewɔ 25 mpaboa."
        expected = ["Mewɔ", "25", "mpaboa", "."]
        self.assertEqual(self.tokenizer.tokenize(text), expected)
        self.assertEqual(self.tokenizer.tokenize_scan(text), expected)

    def test_case_4_repeated_punctuation(self):
        text = "Wow!!!"
        expected = ["Wow", "!", "!", "!"]
        self.assertEqual(self.tokenizer.tokenize(text), expected)
        self.assertEqual(self.tokenizer.tokenize_scan(text), expected)


class TestRuleBasedTokenizerEnhanced(unittest.TestCase):
    """Verifies enhanced orthography rules, decimals, currencies, and edge cases."""

    def setUp(self):
        self.tokenizer = RuleBasedTwiTokenizer()
        self.compound_tokenizer = RuleBasedTwiTokenizer(preserve_compounds=True)

    def test_decimal_numbers(self):
        text = "Adeɛ no yɛ kilogram 3.5."
        expected = ["Adeɛ", "no", "yɛ", "kilogram", "3.5", "."]
        self.assertEqual(self.tokenizer.tokenize(text), expected)
        self.assertEqual(self.tokenizer.tokenize_scan(text), expected)

    def test_twi_vowels_capital_and_lowercase(self):
        text = "Ɛnnɛ, Ɔkyena, yɛbɛkɔ dwaso."
        expected = ["Ɛnnɛ", ",", "Ɔkyena", ",", "yɛbɛkɔ", "dwaso", "."]
        self.assertEqual(self.tokenizer.tokenize(text), expected)
        self.assertEqual(self.tokenizer.tokenize_scan(text), expected)

    def test_ghanaian_cedi_currency(self):
        text = "Sika no yɛ GH₵50 pɛ."
        expected = ["Sika", "no", "yɛ", "GH₵", "50", "pɛ", "."]
        self.assertEqual(self.tokenizer.tokenize(text), expected)

        text_alt = "Mewɔ GH¢ 100.50."
        expected_alt = ["Mewɔ", "GH¢", "100.50", "."]
        self.assertEqual(self.tokenizer.tokenize(text_alt), expected_alt)

    def test_contractions_and_apostrophes(self):
        text = "M'ani agyina wo papaapa."
        expected = ["M'ani", "agyina", "wo", "papaapa", "."]
        self.assertEqual(self.tokenizer.tokenize(text), expected)
        self.assertEqual(self.tokenizer.tokenize_scan(text), expected)

    def test_hyphenated_compounds(self):
        text = "Twi-Akan kasa yɛ fɛ."
        # Default splits at hyphen
        self.assertEqual(self.tokenizer.tokenize(text), ["Twi", "-", "Akan", "kasa", "yɛ", "fɛ", "."])
        # Compound tokenizer preserves compound
        self.assertEqual(self.compound_tokenizer.tokenize(text), ["Twi-Akan", "kasa", "yɛ", "fɛ", "."])
        self.assertEqual(self.compound_tokenizer.tokenize_scan(text), ["Twi-Akan", "kasa", "yɛ", "fɛ", "."])

    def test_em_dash_and_brackets(self):
        text = "Ɔkɔɔ fie — [Ama] nanso wansan amma."
        expected = ["Ɔkɔɔ", "fie", "—", "[", "Ama", "]", "nanso", "wansan", "amma", "."]
        self.assertEqual(self.tokenizer.tokenize(text), expected)
        self.assertEqual(self.tokenizer.tokenize_scan(text), expected)

    def test_token_classification(self):
        res = self.tokenizer.tokenize_with_stats("Ɔkɔ sukuu wɔ GH₵50 na 3.5!")
        categories = [d.category for d in res.token_details]
        self.assertIn(CAT_TWI_WORD, categories)
        self.assertIn(CAT_STANDARD_WORD, categories)
        self.assertIn(CAT_CURRENCY, categories)
        self.assertIn(CAT_DECIMAL, categories)
        self.assertIn(CAT_PUNCTUATION, categories)
        self.assertGreater(res.num_tokens, 0)
        self.assertGreater(res.processing_time_ms, 0.0)


if __name__ == "__main__":
    unittest.main()
