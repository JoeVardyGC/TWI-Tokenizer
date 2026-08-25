"""
twi_tokenizer.cli
=================
Command Line Interface (CLI) for the Twi Tokenizer Toolkit.

Usage Examples:
    twi-tok "Me din de Kofi."
    twi-tok "Ɔkɔ sukuu." --format json
    twi-tok "Adeɛ 3.5 kilogram." --engine bpe
    twi-tok input.txt -o output.json --format json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List

from twi_tokenizer.rule_based import RuleBasedTwiTokenizer
from twi_tokenizer.ml_subword import SubwordTwiTokenizer

DEFAULT_BPE_MODEL = Path(__file__).parent.parent / "models" / "twi_bpe_model.json"


def format_conllu(tokens: List[str]) -> str:
    """Format tokens as a standard CoNLL-U format stream."""
    lines = ["# newdoc", "# newpar"]
    for i, tok in enumerate(tokens, 1):
        lines.append(f"{i}\t{tok}\t_\t_\t_\t_\t_\t_\t_\t_")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="twi-tok",
        description="Twi NLP Tokenizer CLI: High-accuracy tokenization for the Twi (Akan) language of Ghana.",
    )
    parser.add_argument("input", nargs="?", help="Twi text string or path to a text file to tokenize.")
    parser.add_argument("-f", "--file", type=Path, help="Path to input text file.")
    parser.add_argument("-o", "--output", type=Path, help="Path to save output results.")
    parser.add_argument(
        "--engine",
        choices=["rule", "bpe"],
        default="rule",
        help="Tokenizer engine: 'rule' (Linguistic Rule Engine) or 'bpe' (Subword ML Model).",
    )
    parser.add_argument(
        "--bpe-model",
        type=Path,
        default=DEFAULT_BPE_MODEL,
        help="Path to trained BPE JSON model file (used when --engine bpe).",
    )
    parser.add_argument(
        "--format",
        choices=["plain", "json", "csv", "conllu"],
        default="plain",
        help="Output serialization format.",
    )
    parser.add_argument(
        "--preserve-compounds",
        action="store_true",
        help="Keep hyphenated compound words intact (e.g., 'Twi-Akan').",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Include execution latency and token metadata in JSON output.",
    )
    args = parser.parse_args()

    # Determine input text
    raw_text = ""
    if args.file:
        if not args.file.exists():
            print(f"Error: Input file not found: {args.file}", file=sys.stderr)
            sys.exit(1)
        with open(args.file, "r", encoding="utf-8") as f:
            raw_text = f.read()
    elif args.input:
        if Path(args.input).is_file():
            with open(args.input, "r", encoding="utf-8") as f:
                raw_text = f.read()
        else:
            raw_text = args.input
    else:
        # Read from stdin if piped
        if not sys.stdin.isatty():
            raw_text = sys.stdin.read()
        else:
            parser.print_help()
            sys.exit(0)

    # Execute tokenization
    if args.engine == "rule":
        tokenizer = RuleBasedTwiTokenizer(preserve_compounds=args.preserve_compounds)
        if args.stats or args.format == "json":
            res = tokenizer.tokenize_with_stats(raw_text)
            tokens = res.tokens
            token_details = [
                {
                    "token": d.token,
                    "category": d.category,
                    "has_twi_vowel": d.has_twi_vowel,
                    "is_numeric": d.is_numeric,
                }
                for d in res.token_details
            ]
        else:
            tokens = tokenizer.tokenize(raw_text)
            res = None
            token_details = []
    else:
        if not args.bpe_model.exists():
            print(f"Error: BPE model not found at {args.bpe_model}. Run 'python train_bpe.py' first.", file=sys.stderr)
            sys.exit(1)
        bpe_tok = SubwordTwiTokenizer.load(args.bpe_model)
        tokens = bpe_tok.tokenize(raw_text)
        res = None
        token_details = []

    # Format output
    output_str = ""
    if args.format == "json":
        out_dict = {
            "engine": args.engine,
            "num_tokens": len(tokens),
            "tokens": tokens,
        }
        if res:
            out_dict["latency_ms"] = res.processing_time_ms
            out_dict["token_details"] = token_details
        output_str = json.dumps(out_dict, indent=2, ensure_ascii=False)
    elif args.format == "csv":
        output_str = "index,token\n" + "\n".join(f"{i},{tok}" for i, tok in enumerate(tokens, 1))
    elif args.format == "conllu":
        output_str = format_conllu(tokens)
    else:
        output_str = " ".join(f"[{t}]" for t in tokens)

    # Output destination
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output_str + "\n")
        print(f"Tokenized output written to: {args.output}")
    else:
        print(output_str)


if __name__ == "__main__":
    main()
