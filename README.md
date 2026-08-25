# Twi Tokenizer & NLP Suite 🇬🇭

A specialized, high-performance Natural Language Processing (NLP) tokenization toolkit designed specifically for the **Twi (Akan)** language spoken in Ghana.

Developed from academic research conducted at **Kumasi Technical University (FAST / Computer Science Department)** by **Listowell Nana Gyasi** under the supervision of **Dr. Mavis Sarah Gyimah**.

---

## Key Features

- **Twi Orthography Preservation**: Accurately preserves Twi open vowels (`ɛ`, `ɔ`, `Ɛ`, `Ɔ`) without character corruption or mis-segmentation.
- **Dual Architecture**:
  1. **Linguistic Rule-Based Engine**: Ultra-fast regex and state-machine tokenizer ($\approx 0.02\text{ ms/sentence}$) with 95%+ precision on Twi grammar.
  2. **Subword BPE Model**: Machine-learning Byte-Pair Encoding subword tokenizer ready for Hugging Face Transformers, LLaMA, and BERT.
- **Enhanced Rules**:
  - Number & Decimal integrity (`3.5`, `1200`).
  - Repeated punctuation preservation (`Wow!!!` $\rightarrow$ `['Wow', '!', '!', '!']`).
  - Ghanaian Cedi currency recognition (`GH₵50`, `GH¢ 100`).
  - Twi apostrophe contractions (`m'ani`, `w'ase`).
  - Configurable compound word handling (`Twi-Akan`).
- **Interactive Web Playground & REST API**: Live web UI and FastAPI backend for prototyping and integration.

---

## Installation

```bash
pip install -e .
```

---

## Quick Start (Python)

### 1. Linguistic Rule-Based Tokenizer
```python
from twi_tokenizer import RuleBasedTwiTokenizer

tokenizer = RuleBasedTwiTokenizer()

# Tokenize a standard Twi sentence
tokens = tokenizer.tokenize("Ɔkɔ sukuu wɔ Kumase. Mewɔ GH₵50!")
print(tokens)
# Output: ['Ɔkɔ', 'sukuu', 'wɔ', 'Kumase', '.', 'Mewɔ', 'GH₵', '50', '!']

# Tokenize with detailed linguistic metadata & latency stats
result = tokenizer.tokenize_with_stats("Adeɛ no yɛ kilogram 3.5.")
print(f"Latency: {result.processing_time_ms:.4f} ms")
for item in result.token_details:
    print(f"Token: {item.token:<10} | Category: {item.category}")
```

### 2. Subword (BPE) Tokenizer
```python
from twi_tokenizer import SubwordTwiTokenizer

# Load trained BPE model
tokenizer = SubwordTwiTokenizer.load("models/twi_bpe_model.json")

tokens = tokenizer.tokenize("Ɔkyena yɛbɛkɔ dwaso.")
ids = tokenizer.encode("Ɔkyena yɛbɛkɔ dwaso.")
decoded = tokenizer.decode(ids)

print("Subwords:", tokens)
print("Token IDs:", ids)
print("Decoded:", decoded)
```

---

## CLI Usage

```bash
# Basic tokenization
twi-tok "Me din de Kofi."

# JSON output with category metadata
twi-tok "Ɔkɔ sukuu wɔ Kumase." --format json

# Subword BPE engine
twi-tok "Ɛnnɛ yɛ Memeneda." --engine bpe

# Process text file to CoNLL-U format
twi-tok -f input.txt -o output.conllu --format conllu
```

---

## Evaluation Benchmark Results

Evaluated on 20 hand-checked gold-standard sentences across multiple domains:

| Metric | Measured Score | Target Baseline |
| :--- | :--- | :--- |
| **Exact Sentence Accuracy** | **90.0%** (95.0% w/ compound flag) | $\ge 85.0\%$ |
| **Macro Precision** | **95.86%** | $\ge 90.0\%$ |
| **Macro Recall** | **97.75%** | $\ge 90.0\%$ |
| **Macro F1-Score** | **96.67%** | $\ge 90.0\%$ |
| **Execution Latency** | **0.028 ms** / sentence | $< 1.0\text{ ms}$ |

---

## Training Custom Subword Models

```bash
python train_bpe.py --corpus data/twi_corpus.csv --vocab-size 500 --output models/custom_twi_bpe.json
```

---

## Running the API & Web Playground

```bash
# Run FastAPI server
python -m uvicorn api.app:app --reload --port 8000

# Open Web Playground in browser
http://localhost:8000
```
# TWI-Tokenizer
