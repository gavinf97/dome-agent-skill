#!/usr/bin/env python3
"""
extract_pdf_text.py — Step 3 of the DOME Agent Skill pipeline.

Extracts plain, page-tagged text from a PDF using PyMuPDF (fitz). This is
the same lightweight choice made in dome-registry-v2/copilot/app/inference.py
(_extract_text_sync) — no OCR/model downloads, self-contained, fast.

Usage:
    python extract_pdf_text.py <path/to/file.pdf> [--out FILE]

Prints the extracted text to stdout (or writes it to --out), preceded by
"--- Page N ---" markers so Claude can cite specific pages when filling
DOME fields.
"""

import argparse
import sys

import fitz  # PyMuPDF


def extract_text(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    try:
        pages = [f"--- Page {i + 1} ---\n{page.get_text('text')}" for i, page in enumerate(doc)]
    finally:
        doc.close()
    return "\n\n".join(pages)


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract page-tagged plain text from a PDF.")
    parser.add_argument("pdf_path")
    parser.add_argument("--out", help="Optional file path to write the extracted text to")
    args = parser.parse_args()

    try:
        text = extract_text(args.pdf_path)
    except Exception as exc:
        print(f"Error extracting text from {args.pdf_path}: {exc}", file=sys.stderr)
        sys.exit(1)

    if not text.strip():
        print(f"Warning: no extractable text found in {args.pdf_path} "
              f"(it may be a scanned/image-only PDF).", file=sys.stderr)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"Extracted {len(text)} chars -> {args.out}", file=sys.stderr)
    else:
        print(text)


if __name__ == "__main__":
    main()
