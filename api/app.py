"""
api/app.py
==========
REST API Server for the Twi Tokenizer Toolkit.

Endpoints:
- POST /api/v1/tokenize       : Tokenize a single sentence with linguistic annotations
- POST /api/v1/batch          : Batch tokenization of multiple sentences
- POST /api/v1/evaluate       : On-the-fly accuracy and F1 evaluation against gold tokens
- GET  /api/v1/corpus         : Retrieve/filter the 90-sentence Twi starter corpus
- GET  /api/v1/stats          : Toolkit metrics and capabilities
- GET  /api/v1/health         : Health check endpoint
- GET  /                      : Interactive Web Playground UI (Static files)
"""

from __future__ import annotations

import csv
import json
import os
import sys
import time
from collections import Counter
from http.server import SimpleHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from twi_tokenizer.rule_based import RuleBasedTwiTokenizer
from twi_tokenizer.ml_subword import SubwordTwiTokenizer

DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
FRONTEND_DIR = PROJECT_ROOT / "frontend"

rule_tokenizer = RuleBasedTwiTokenizer()
compound_tokenizer = RuleBasedTwiTokenizer(preserve_compounds=True)

# Try loading BPE model if exists
bpe_tokenizer: Optional[SubwordTwiTokenizer] = None
bpe_model_path = MODELS_DIR / "twi_bpe_model.json"
if bpe_model_path.exists():
    try:
        bpe_tokenizer = SubwordTwiTokenizer.load(bpe_model_path)
    except Exception:
        bpe_tokenizer = None


def get_corpus_rows(query: str = "", category: str = "", limit: int = 0) -> List[Dict[str, str]]:
    for candidate in [
        DATA_DIR / "twi_production_corpus.csv",
        DATA_DIR / "twi_expanded_corpus.csv",
        DATA_DIR / "twi_corpus.csv",
    ]:
        if candidate.exists():
            corpus_file = candidate
            break
    else:
        return []

    rows = []
    with open(corpus_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            text = r.get("text", "")
            cat = r.get("category", "")
            if query and query.lower() not in text.lower():
                continue
            if category and cat.lower() != category.lower():
                continue
            rows.append(r)
            if limit > 0 and len(rows) >= limit:
                break
    return rows


def handle_tokenize(data: Dict[str, Any]) -> Dict[str, Any]:
    text = data.get("text", "")
    engine = data.get("engine", "rule")
    preserve_compounds = data.get("preserve_compounds", False)

    start = time.perf_counter()
    if engine == "bpe" and bpe_tokenizer:
        tokens = bpe_tokenizer.tokenize(text)
        token_ids = bpe_tokenizer.encode(text)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return {
            "engine": "bpe",
            "text": text,
            "tokens": tokens,
            "token_ids": token_ids,
            "num_tokens": len(tokens),
            "latency_ms": round(elapsed_ms, 4),
        }
    else:
        tok = compound_tokenizer if preserve_compounds else rule_tokenizer
        res = tok.tokenize_with_stats(text)
        return {
            "engine": "rule",
            "text": text,
            "tokens": res.tokens,
            "token_details": [
                {
                    "token": d.token,
                    "category": d.category,
                    "has_twi_vowel": d.has_twi_vowel,
                    "is_numeric": d.is_numeric,
                }
                for d in res.token_details
            ],
            "num_tokens": res.num_tokens,
            "latency_ms": round(res.processing_time_ms, 4),
        }


def handle_batch_tokenize(data: Dict[str, Any]) -> Dict[str, Any]:
    texts = data.get("texts", [])
    engine = data.get("engine", "rule")
    preserve_compounds = data.get("preserve_compounds", False)

    start = time.perf_counter()
    results = []
    for t in texts:
        results.append(handle_tokenize({"text": t, "engine": engine, "preserve_compounds": preserve_compounds}))
    total_elapsed_ms = (time.perf_counter() - start) * 1000.0

    return {
        "num_sentences": len(texts),
        "total_latency_ms": round(total_elapsed_ms, 4),
        "avg_latency_ms": round(total_elapsed_ms / len(texts), 4) if texts else 0.0,
        "results": results,
    }


def handle_evaluate(data: Dict[str, Any]) -> Dict[str, Any]:
    items = data.get("items", [])
    if not items:
        # Load default gold set
        gold_file = DATA_DIR / "edge_cases_gold.json"
        if gold_file.exists():
            with open(gold_file, "r", encoding="utf-8") as f:
                items = json.load(f)

    from benchmarks.evaluate import evaluate_dataset
    preserve_compounds = data.get("preserve_compounds", False)
    return evaluate_dataset(items, preserve_compounds=preserve_compounds)


def handle_upload_train(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Accepts uploaded dataset content (CSV or TXT format), parses sentences,
    trains a new BPE Subword model, and updates the active runtime tokenizer.
    """
    global bpe_tokenizer
    file_content = data.get("content", "")
    filename = str(data.get("filename", "")).lower()
    try:
        vocab_size = int(data.get("vocab_size", 500))
    except (ValueError, TypeError):
        vocab_size = 500

    if not file_content or not file_content.strip():
        return {"error": "Empty dataset content provided. Please upload a file or enter text."}

    sentences: List[str] = []
    lines = [l.strip() for l in file_content.splitlines() if l.strip()]

    # Check if content is CSV format
    is_csv = filename.endswith(".csv")
    if not is_csv and len(lines) > 0:
        first_line = lines[0].lower()
        if ("text" in first_line and "," in first_line) or first_line.startswith("id,"):
            is_csv = True

    if is_csv:
        try:
            reader = csv.DictReader(lines)
            if reader.fieldnames and any(k.lower() == "text" for k in reader.fieldnames):
                text_key = next(k for k in reader.fieldnames if k.lower() == "text")
                for r in reader:
                    val = r.get(text_key, "").strip()
                    if val:
                        sentences.append(val)
            else:
                # Try simple CSV parsing without header or last column
                csv_reader = csv.reader(lines)
                for row in csv_reader:
                    if row:
                        val = row[-1].strip()
                        if val and val.lower() not in ("text", "sentence", "twi"):
                            sentences.append(val)
        except Exception:
            # Fallback to plain line extraction
            for line in lines:
                if line:
                    sentences.append(line)
    else:
        # Plain text: line by line or period-delimited sentences
        for line in lines:
            if line:
                sentences.append(line)

    if not sentences:
        return {"error": "No valid Twi sentences could be extracted from the uploaded content."}

    start = time.perf_counter()
    new_tokenizer = SubwordTwiTokenizer()
    new_tokenizer.train(sentences, vocab_size=vocab_size)
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    # Save to default model location
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    model_output_path = MODELS_DIR / "twi_bpe_model.json"
    new_tokenizer.save(model_output_path)

    # Update active in-memory tokenizer
    bpe_tokenizer = new_tokenizer

    # Generate sample test
    sample_text = sentences[0] if sentences else "Ɔkɔ sukuu wɔ Kumase."
    sample_tokens = new_tokenizer.tokenize(sample_text)

    return {
        "status": "success",
        "num_sentences": len(sentences),
        "vocab_size": len(new_tokenizer.model.vocab),
        "num_merges": len(new_tokenizer.model.merges),
        "training_time_ms": round(elapsed_ms, 2),
        "model_file": str(model_output_path.name),
        "sample_input": sample_text,
        "sample_tokens": sample_tokens,
    }


class TwiTokenizerHTTPHandler(SimpleHTTPRequestHandler):
    """Zero-dependency HTTP Request Handler serving REST endpoints and UI."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def _send_json(self, status: int, data: Any):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        if path == "/api/v1/health":
            self._send_json(200, {
                "status": "healthy",
                "version": "1.0.0",
                "service": "Twi NLP Tokenizer",
                "bpe_available": bpe_tokenizer is not None,
            })
        elif path == "/api/v1/corpus":
            query = params.get("q", [""])[0]
            cat = params.get("category", [""])[0]
            rows = get_corpus_rows(query=query, category=cat)
            self._send_json(200, {"total": len(rows), "corpus": rows})
        elif path == "/api/v1/stats":
            self._send_json(200, {
                "corpus_sentences": len(get_corpus_rows()),
                "bpe_vocab_size": len(bpe_tokenizer.model.vocab) if bpe_tokenizer else 0,
                "supported_vowels": ["ɛ", "ɔ", "Ɛ", "Ɔ"],
                "supported_currencies": ["GH₵", "GH¢", "$", "€", "£"],
            })
        else:
            # Fall back to serving static frontend files
            super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Invalid JSON payload"})
            return

        if path == "/api/v1/tokenize":
            res = handle_tokenize(data)
            self._send_json(200, res)
        elif path == "/api/v1/batch":
            res = handle_batch_tokenize(data)
            self._send_json(200, res)
        elif path == "/api/v1/evaluate":
            res = handle_evaluate(data)
            self._send_json(200, res)
        elif path == "/api/v1/upload-train":
            res = handle_upload_train(data)
            status_code = 200 if res.get("status") == "success" else 400
            self._send_json(status_code, res)
        else:
            self._send_json(404, {"error": f"Endpoint {path} not found"})


class ThreadedHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

def create_server(host: str = "", port: int = 8000) -> ThreadedHTTPServer:
    """Create the multithreaded HTTP server instance."""
    server_address = (host, port)
    return ThreadedHTTPServer(server_address, TwiTokenizerHTTPHandler)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    server = create_server(port=port)
    print(f"🚀 Twi Tokenizer API & Playground Server running at http://localhost:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()
