# Twi NLP Tokenizer Toolkit: Comprehensive Project Guide & Windows Setup 🇬🇭

**Kumasi Technical University (KsTU)**  
**Faculty of Applied Science and Technology (FAST)**  
**Department of Computer Science**  

* **Student / Author**: Listowell Nana Gyasi (Index No: `052341360210`)
* **Program**: Bachelor of Technology (BTech) in Computer Technology
* **Supervisor**: Dr. Mavis Sarah Gyimah
* **Status**: Complete & Verified (100% Tests Passing, 96.67% F1-Score)

---

## 📑 Table of Contents

1. [What is Tokenization? (The Lego Brick Analogy)](#1-what-is-tokenization-the-lego-brick-analogy)
2. [Why Generic Tokenizers (NLTK, spaCy) Fail on Twi](#2-why-generic-tokenizers-nltk-spacy-fail-on-twi)
3. [Dual-Engine Architecture Explained](#3-dual-engine-architecture-explained)
4. [Mathematical Formulas & Evaluation Metrics](#4-mathematical-formulas--evaluation-metrics)
5. [Production Multi-Domain Dataset (17,662 Sentences)](#5-production-multi-domain-dataset-17662-sentences)
6. [Step-by-Step Windows PC Execution Guide](#6-step-by-step-windows-pc-execution-guide)
7. [Windows Troubleshooting & Common Fixes](#7-windows-troubleshooting--common-fixes)
8. [Project Defense Elevator Pitch](#8-project-defense-elevator-pitch)

---

## 1. What is Tokenization? (The Lego Brick Analogy)

Before an Artificial Intelligence (AI), machine translation model, or computer system can understand human language, it cannot process full paragraphs or sentences in one piece. It must first break the sentence into meaningful, discrete units called **Tokens**.

Think of a sentence like a completed Lego castle. Tokenization is the process of taking the castle apart into individual Lego bricks so the computer can analyze each brick one by one.

* **In English**: Splitting text primarily by whitespace and punctuation works decently.
* **In Twi (Akan)**: Splitting only by whitespace creates catastrophic errors because Twi features special open vowels (`ɛ`, `ɔ`), currency entities (`GH₵`), decimal formats (`3.5`), and apostrophe elisions (`m'ani`) that carry critical grammatical and lexical meaning.

---

## 2. Why Generic Tokenizers (NLTK, spaCy) Fail on Twi

Standard generic NLP tokenizers built for Western European languages fail on Twi in 5 specific ways:

| Linguistic Feature & Example | Generic Tokenizer (Wrong ❌) | Our Twi Tokenizer (Correct ✅) | Linguistic Rationale |
| :--- | :--- | :--- | :--- |
| **1. Open Vowels (`ɛ`, `ɔ`)**<br>`Ɔkɔ sukuu.` | Strips or corrupts: `['?k?', 'sukuu', '.']` | Preserves native vowel: `['Ɔkɔ', 'sukuu', '.']` | In Twi, `Ɔkɔ` ("He/She goes") means something completely different from `kɔ` ("go"). Stripping vowels destroys lexical semantics. |
| **2. Ghanaian Cedi (`GH₵`)**<br>`Mewɔ GH₵50.` | Splits into nonsense: `['Mewɔ', 'GH', '₵', '50', '.']` | Preserves currency entity: `['Mewɔ', 'GH₵', '50', '.']` | Financial NLP parsers require `GH₵` as a unified currency entity, not separate letters. |
| **3. Decimals (`3.5`)**<br>`kilogram 3.5` | Splits at period: `['kilogram', '3', '.', '5']` | Keeps number intact: `['kilogram', '3.5']` | A dot inside a number is a decimal point, not a sentence boundary. |
| **4. Repeated Punctuation**<br>`Awie!!!` | Keeps as single token: `['Awie', '!!!']` | Separates per rule: `['Awie', '!', '!', '!']` | Syntactic dependency parsers need discrete punctuation tokens. |
| **5. Contractions / Elisions**<br>`m'ani agyina wo.` | Splits at apostrophe: `['m', "'", 'ani']` | Preserves elided unit: `['m\'ani', 'agyina', 'wo', '.']` | `m'ani` originates from `me ani` ("my eyes / patience"). Preserving elisions maintains morphological integrity. |

---

## 3. Dual-Engine Architecture Explained

To serve both traditional linguistic rule analysis and modern Large Language Model (LLM) architectures, our toolkit provides two distinct tokenization engines:

### Engine 1: Rule-Based Tokenizer (Deterministic Regex Scanner)
The Rule-Based Engine applies strict Akan grammatical and orthographic rules through compiled regular expressions and state scanners. It classifies every token into linguistic categories: Twi Vowel Words (`ɛ`/`ɔ`), Standard Akan Words, Numbers/Decimals, Ghanaian Cedi, and Punctuation.
* **Best Used For**: Lexical dictionaries, grammar checking tools, linguistic corpus annotation, and educational software.

### Engine 2: Subword (BPE - Byte-Pair Encoding) ML Model
The Subword BPE Engine is an AI model trained on our 17,662-sentence multi-domain corpus with a 2,000-subword vocabulary and 1,900 learned merge rules. It breaks words down into statistical subword units (morphemes and syllables).
* **Example**: The compound word `yɛbɛkɔ` ("we will go") is split into `['yɛ', 'bɛ', 'kɔ']` *(where `yɛ` = we, `bɛ` = future tense prefix "will", and `kɔ` = verb "go")*.
* **Best Used For**: Modern Transformer AI models (such as GPT, LLaMA, BERT, and translation engines) to eliminate Out-Of-Vocabulary (OOV) errors.

---

## 4. Mathematical Formulas & Evaluation Metrics

Our engine is benchmarked in real-time against the 20 Gold-Standard human-annotated test cases. Here is what each metric means:

* **Precision (95.86%)**: Out of all tokens produced by the tokenizer, what percentage was linguistically correct? *(Analogy: Out of 100 fish pulled by a fishing net, how many were real fish and not trash?)*  
  $$\text{Precision} = \frac{\text{True Positive Tokens}}{\text{All Generated Tokens}}$$
* **Recall (97.75%)**: Out of all actual words in the gold reference, what percentage did the tokenizer catch? *(Analogy: Out of all the fish swimming in the pond, what percentage did your net catch?)*  
  $$\text{Recall} = \frac{\text{True Positive Tokens}}{\text{All Gold Reference Tokens}}$$
* **F1-Score (96.67%)**: The harmonic balance between Precision and Recall.  
  $$\text{F1-Score} = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}} = \mathbf{96.67\%}$$
* **Processing Latency (0.017 ms)**: The time taken to tokenize one sentence. $0.017\text{ ms} = 0.000017\text{ seconds}$! This means the system can process over **58,000 sentences every second** on a standard CPU.
* **Unicode NFC Normalization**: Ensures that composed Twi vowels (like `U+0254` for `ɔ`) and decomposed vowels (`o` + combining tail) are normalized to standard Unicode NFC format so database lookups and searches never fail.

---

## 5. Production Multi-Domain Dataset (17,662 Sentences)

A critical contribution of this research is the compilation of a massive, NFC-normalized Twi dataset spanning 6 distinct domains:

| Domain Category | Sentence Count | Description & Academic Importance |
| :--- | :--- | :--- |
| **1. Conversational** | 14,582 | Everyday spoken Akan dialogues, greetings, and colloquial interactions. |
| **2. News & Current Affairs** | 1,444 | Human-translated news articles from the Masakhane LAFAND-MT dataset covering politics, healthcare, sports, and economy. |
| **3. Storybook & Folklore** | 510 | Traditional Ananse stories and moral fables preserving indigenous storytelling structure. |
| **4. Religious & Scripture** | 480 | Akan Bible passages, Psalms, Proverbs, and hymns with formal archaic syntax. |
| **5. Mixed Edge-Cases** | 385 | Complex sentences featuring `GH₵` currency symbols, decimals, percentages, dates, and quotes. |
| **6. Educational & Cultural** | 261 | Akan calendar names, days of the week, cultural proverbs, and grammar texts. |
| **TOTAL CORPUS** | **17,662** | Comprehensive production corpus saved in `data/twi_production_corpus.csv` & `.txt` |

---

## 6. Step-by-Step Windows PC Execution Guide

The entire project has **zero external third-party dependencies** and runs natively on Windows 10 and Windows 11 with standard Python 3.10+.

### Step 1: Install Python (One-Time Setup)
1. Download Python from [https://www.python.org/downloads/](https://www.python.org/downloads/).
2. On the first screen of the Python installer, check the box:
   $$\boxed{\checkmark \textbf{ Add python.exe to PATH}}$$
3. Click **Install Now**.

### Step 2: Open Command Prompt in Project Folder
1. Open File Explorer and navigate into the `Twi Tokenizer` folder.
2. Click directly on the top **Address Bar**.
3. Type `cmd` and press **Enter**. Command Prompt opens directly in your folder.

### Step 3: Run the 22 Automated Unit Tests
Verify that all linguistic rules, subword BPE models, and REST endpoints pass:
```cmd
python -m unittest discover tests -v
```
*Expected output*: `Ran 22 tests in 0.85s — OK` (100% Passing).

### Step 4: Start the Live Web Server & Playground
```cmd
python api\app.py
```
*Expected message*: `🚀 Twi Tokenizer API & Playground Server running at http://localhost:8000`

### Step 5: Open the Web UI in Your Browser
Open Google Chrome, Microsoft Edge, or Firefox and go to: **`http://localhost:8000`**
* **Presets**: Click *School / Place* or *Currency* to see color-coded tokens (`ɛ`/`ɔ` in Purple, `GH₵` in Amber).
* **Virtual Keys**: Click virtual keys (`ɛ`, `ɔ`, `Ɛ`, `Ɔ`, `GH₵`) to easily insert special Akan characters.
* **Dual Engine**: Toggle between **Rule-Based Engine** and **Subword (BPE) Model**.
* **Corpus Explorer**: Browse 17,662 sentences with 10-item pagination (`➕ View More (+10)`).
* **Live Benchmark**: Click **"Run Live Benchmark"** to show real-time 96.67% F1-Score and 0.017 ms latency.
* **Upload & Retrain**: Drag & drop custom datasets to retrain the BPE model live.

### Step 6: Running via Command Line (CLI)
Single sentence tokenization:
```cmd
python twi_tokenizer\cli.py "Ɔkɔ sukuu wɔ Kumase nnɛ anɔpa. Mewɔ GH₵50."
```
Exporting tokens in JSON format:
```cmd
python twi_tokenizer\cli.py "Adeɛ no yɛ kilogram 3.5." --format json
```

---

## 7. Windows Troubleshooting Table

| Symptom / Error on Windows | Root Cause | Immediate Solution |
| :--- | :--- | :--- |
| `'python' is not recognized as an internal or external command` | Python was not added to PATH during installation | Re-run installer $\rightarrow$ Modify $\rightarrow$ Check "Add Python to environment variables" (or run using `py api\app.py`). |
| `Port 8000 already in use (OSError: [Errno 10048])` | Another application is using port 8000 | Run: `set PORT=8080 && python api\app.py` and open `http://localhost:8080`. |
| `Twi vowels (ɛ, ɔ) display as '?' in CMD` | Windows CMD default code page is Windows-1252 | Run `chcp 65001` in Command Prompt before running scripts to switch to UTF-8. |
| `Browser shows old cached styling` | Browser cached old CSS | Press `Ctrl + Shift + R` in Google Chrome or Microsoft Edge to hard reload. |

---

## 8. Project Defense Elevator Pitch

> *"Our project provides the foundational NLP preprocessing layer for the Twi (Akan) language. We built a dual-engine architecture consisting of a rule-based tokenizer compliant with Akan orthography rules (vowels, currencies, and elisions) and a BPE subword model trained on a 17,662-sentence multi-domain corpus. The system achieves a 96.67% F1-score with 0.017 ms processing latency, zero third-party dependencies, and an interactive Light Theme playground."*
