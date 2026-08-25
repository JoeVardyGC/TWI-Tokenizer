"""
benchmarks/evaluate.py
======================
Quantitative evaluation benchmark for the Twi Tokenizer against gold-standard annotated sets.
Computes:
- Sentence-level Exact Match Accuracy (%)
- Token-level Multiset Precision, Recall, and F1-Score (%)
- Mean & Median processing latency (ms/sentence)
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from twi_tokenizer.rule_based import RuleBasedTwiTokenizer

DEFAULT_DATASET = Path(__file__).parent.parent / "data" / "edge_cases_gold.json"


def multiset_prf(predicted: List[str], gold: List[str]) -> Tuple[float, float, float]:
    """
    Computes token-level precision, recall, and F1 using multiset token overlap.
    """
    pred_counts = Counter(predicted)
    gold_counts = Counter(gold)
    overlap = sum((pred_counts & gold_counts).values())
    precision = overlap / len(predicted) if predicted else 1.0
    recall = overlap / len(gold) if gold else 1.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return precision, recall, f1


def evaluate_dataset(
    records: List[Dict[str, Any]],
    text_key: str = "text",
    gold_key: str = "gold_tokens",
    preserve_compounds: bool = False,
) -> Dict[str, Any]:
    """
    Evaluates the tokenizer on a list of gold-annotated text records.
    """
    tokenizer = RuleBasedTwiTokenizer(preserve_compounds=preserve_compounds)
    exact_matches = 0
    precisions: List[float] = []
    recalls: List[float] = []
    f1s: List[float] = []
    durations_ms: List[float] = []
    results: List[Dict[str, Any]] = []

    for item in records:
        text = item[text_key]
        gold = item[gold_key]

        start = time.perf_counter()
        pred = tokenizer.tokenize(text)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        durations_ms.append(elapsed_ms)

        is_exact = pred == gold
        if is_exact:
            exact_matches += 1

        p, r, f1 = multiset_prf(pred, gold)
        precisions.append(p)
        recalls.append(r)
        f1s.append(f1)

        results.append({
            "id": item.get("id", ""),
            "text": text,
            "gold": gold,
            "pred": pred,
            "exact": is_exact,
            "precision": round(p * 100, 2),
            "recall": round(r * 100, 2),
            "f1": round(f1 * 100, 2),
            "latency_ms": round(elapsed_ms, 4),
            "note": item.get("note", ""),
        })

    n = len(records)
    avg_acc = (exact_matches / n * 100.0) if n else 0.0
    avg_p = (sum(precisions) / n * 100.0) if n else 0.0
    avg_r = (sum(recalls) / n * 100.0) if n else 0.0
    avg_f1 = (sum(f1s) / n * 100.0) if n else 0.0
    avg_time = (sum(durations_ms) / n) if n else 0.0

    return {
        "num_sentences": n,
        "exact_sentence_matches": exact_matches,
        "accuracy_pct": round(avg_acc, 2),
        "precision_pct": round(avg_p, 2),
        "recall_pct": round(avg_r, 2),
        "f1_pct": round(avg_f1, 2),
        "avg_latency_ms": round(avg_time, 4),
        "items": results,
    }


def print_evaluation_report(metrics: Dict[str, Any]) -> None:
    """Prints a clean, formatted evaluation summary."""
    print("=" * 70)
    print("           TWI TOKENIZER EVALUATION BENCHMARK REPORT          ")
    print("=" * 70)
    print(f" Total Sentences Evaluated : {metrics['num_sentences']}")
    print(f" Exact Sentence Accuracy   : {metrics['accuracy_pct']}% ({metrics['exact_sentence_matches']}/{metrics['num_sentences']})")
    print(f" Macro Precision           : {metrics['precision_pct']}%")
    print(f" Macro Recall              : {metrics['recall_pct']}%")
    print(f" Macro F1-Score            : {metrics['f1_pct']}%")
    print(f" Mean Latency per Sentence : {metrics['avg_latency_ms']:.4f} ms")
    print("=" * 70)
    print(f"{'ID':<6} {'STATUS':<8} {'F1':<8} {'LATENCY (ms)':<14} {'TEXT'}")
    print("-" * 70)
    for it in metrics["items"]:
        status = "PASS" if it["exact"] else "FAIL"
        print(f"{it['id']:<6} {status:<8} {it['f1']:<7.1f}% {it['latency_ms']:<14.4f} {it['text'][:35]}")
    print("=" * 70)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Twi Tokenizer on annotated test sets.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET, help="Path to gold dataset JSON.")
    parser.add_argument("--preserve-compounds", action="store_true", help="Enable compound word preservation.")
    parser.add_argument("--json", action="store_true", help="Output metrics as JSON.")
    args = parser.parse_args()

    if not args.dataset.exists():
        raise FileNotFoundError(f"Evaluation dataset not found at: {args.dataset}")

    with open(args.dataset, "r", encoding="utf-8") as f:
        records = json.load(f)

    metrics = evaluate_dataset(records, preserve_compounds=args.preserve_compounds)

    if args.json:
        print(json.dumps(metrics, indent=2, ensure_ascii=False))
    else:
        print_evaluation_report(metrics)


if __name__ == "__main__":
    main()
