"""
Unit tests for SubwordTwiTokenizer (ML BPE Engine).
"""

import tempfile
import unittest
from pathlib import Path

from twi_tokenizer.ml_subword import SubwordTwiTokenizer


class TestSubwordTwiTokenizer(unittest.TestCase):
    def setUp(self):
        self.sample_texts = [
            "Me din de Ama.",
            "Me din de Kofi.",
            "Ɔkɔ sukuu wɔ Kumase.",
            "Ɛnnɛ yɛ Memeneda.",
            "Mepɛ aduan ne nsuo.",
            "Ɔkyena yɛ Kwasiada.",
            "Adeɛ no yɛ 3.5 kilogram.",
        ]
        self.tokenizer = SubwordTwiTokenizer()
        self.tokenizer.train(self.sample_texts, vocab_size=80)

    def test_train_and_vocab(self):
        self.assertGreater(len(self.tokenizer.model.vocab), 0)
        self.assertGreater(len(self.tokenizer.model.merges), 0)
        # Check special tokens
        self.assertIn("<s>", self.tokenizer.model.vocab)
        self.assertIn("<pad>", self.tokenizer.model.vocab)
        self.assertIn("<unk>", self.tokenizer.model.vocab)

    def test_twi_characters_preserved_in_subwords(self):
        # Open vowels ɛ, ɔ, Ɛ, Ɔ must be present in subword tokenization
        text = "Ɔkɔ sukuu."
        tokens = self.tokenizer.tokenize(text)
        token_str = "".join(tokens)
        self.assertIn("Ɔ", token_str)
        self.assertIn("ɔ", token_str)

    def test_encode_and_decode(self):
        text = "Me din de Kofi."
        ids = self.tokenizer.encode(text)
        self.assertIsInstance(ids, list)
        self.assertTrue(all(isinstance(i, int) for i in ids))
        decoded = self.tokenizer.decode(ids)
        self.assertEqual(decoded, text)

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            model_path = Path(tmpdir) / "test_model.json"
            self.tokenizer.save(model_path)
            self.assertTrue(model_path.exists())

            loaded_tokenizer = SubwordTwiTokenizer.load(model_path)
            self.assertEqual(len(loaded_tokenizer.model.vocab), len(self.tokenizer.model.vocab))
            
            text = "Ɔkɔ sukuu."
            self.assertEqual(loaded_tokenizer.tokenize(text), self.tokenizer.tokenize(text))


if __name__ == "__main__":
    unittest.main()
