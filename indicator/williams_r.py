"""Williams %R prototype (staging only).

The Bytex indicator track requires a C# implementation in the upstream
engine repository, claimed on its indicator issue first. This dependency-
free Python version pins down the formula and edge cases so the C# port
and its tests can be checked against the same numbers.

Formula for a lookback of N bars:
    %R = -100 * (highest_high - close) / (highest_high - lowest_low)
The result ranges from -100 (close at the lowest low) to 0 (close at the
highest high). Warm-up bars return None. A flat window (highest high ==
lowest low) returns -50.0 by convention, the midpoint of the range.
"""

from __future__ import annotations


def williams_r(highs, lows, closes, period: int = 14):
    """Return Williams %R for each bar, with None during warm-up."""
    if period < 1:
        raise ValueError("period must be at least 1")
    if not (len(highs) == len(lows) == len(closes)):
        raise ValueError("highs, lows and closes must have equal length")

    out = []
    for i in range(len(closes)):
        if i + 1 < period:
            out.append(None)
            continue
        window_high = max(highs[i + 1 - period : i + 1])
        window_low = min(lows[i + 1 - period : i + 1])
        span = window_high - window_low
        if span == 0:
            out.append(-50.0)
        else:
            out.append(-100.0 * (window_high - closes[i]) / span)
    return out
