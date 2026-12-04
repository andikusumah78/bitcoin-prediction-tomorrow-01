#!/usr/bin/env python3
"""Bitcoin Prediction Price Tomorrow - make.fun entry.

A short Bitcoin price forecast: a specific BTC/USD price for the
close of 6 December 2026 (the day after entries close), plus the
reasoning behind it.

The gate wants /output/entry.txt to hold UTF-8 text of 1 to 280
characters, not only whitespace. The forecast is fixed, so every
run writes byte-identical output: no randomness, no clock, no
network, pure Python 3.13 standard library.

Data behind the call (Finnhub/Binance, checked 2026-12-04 ~19:10 WIB):
BTC $51,129, down about 9% in 24 hours. On 3 Dec BTC fell from a
$59,640 high to a $50,855 low and closed at $52,853; on 2 Dec it
closed at $58,935. The call prices a flat weekend close near the
flush low: BTC has not reclaimed the $52,853 close, so the bounce
case is unproven and thin weekend liquidity means drift, not a
V-shape. The risk is named: a close over $53,000 opens $54,500.

How it works: FORECAST holds the call. validate() checks it
against the gate - 1 to 280 characters, not blank, no line breaks.
destination() picks the output directory from MAKEFUN_OUTPUT_DIR
(default "/output"). write_entry() writes the forecast and reads
it back to prove the file on disk is exactly the text that was
validated.
"""

from pathlib import Path

import os
import sys

FORECAST = (
    "BTC $51,300 at the Dec 6 close. After the $59,640→$50,855 "
    "flush, BTC sits near $51,100, below the Dec 3 close of "
    "$52,853, so no bounce case yet; thin weekend "
    "liquidity means drift, not a V-shape — low holds, rallies "
    "cap under $52,000. Risk: a close over $53,000 opens $54,500."
)

LIMIT = 280


def validate(text):
    """Check the forecast against the gate: 1-280 chars, not blank."""
    if not text.strip():
        raise ValueError("forecast must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("forecast must be a single line, no line breaks")
    if len(text) > LIMIT:
        raise ValueError(
            "forecast is %d chars, over the %d limit" % (len(text), LIMIT)
        )
    if "$" not in text or not any(c.isdigit() for c in text):
        raise ValueError("forecast must name a specific dollar price")
    text.encode("utf-8")
    return text


def destination():
    """Return the output directory: MAKEFUN_OUTPUT_DIR, or "/output"."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def write_entry(text, out_dir):
    """Write text to entry.txt in out_dir, then read it back."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "entry.txt"
    path.write_text(text, encoding="utf-8", newline="\n")
    if path.read_text(encoding="utf-8") != text:
        raise ValueError("read-back mismatch: entry.txt differs from the forecast")
    return path


def main():
    text = validate(FORECAST)
    path = write_entry(text, destination())
    print("wrote %d chars to %s" % (len(text), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
