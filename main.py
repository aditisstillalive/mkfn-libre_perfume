"""Libre-inspired kitchen perfume: builds one beginner recipe in grams and checks its maths.

One original accord (parts per 100 of the oil phase) is drawn from Libre's public notes.
Eight bottle formats are scored 1-5 on the judge's ranked criteria; the winner is scaled
into grams, verified (tiers and carrier sum to the batch total), gated at 800 characters
and written to /output/entry.txt.
"""
import os
import sys

CAP_CHARS = 800

# Accord, parts of the oil phase (sum 100). Lavender is listed once, in the heart, so a
# beginner weighs each oil a single time; every oil stays >= 0.10 g on a 0.01 g scale.
MIN_OIL_G = 0.10
ACCORD = {
    "TOP": [("mandarin", 10), ("blackcurrant bud", 5), ("petitgrain", 5)],
    "HEART": [("lavender", 22), ("orange blossom", 10), ("jasmine absolute", 8)],
    "BASE": [("white musk", 16), ("vanilla absolute", 10), ("cedarwood", 8), ("ambergris accord", 6)],
}

CRITERIA = ("libre_recipe", "grams_measurable", "original_tiers", "simple_steps", "patch_note")

# (angle, bottle ml, batch grams, oil %, carrier, scores)
FORMATS = [
    ("15 ml alcohol spray, 20%", 15, 10.0, 20, "alcohol", (5, 5, 5, 5, 5)),
    ("10 ml jojoba roller, 15%", 10, 8.0, 15, "jojoba", (5, 4, 5, 5, 5)),
    ("30 ml alcohol spray, 15%", 30, 20.0, 15, "alcohol", (5, 4, 5, 4, 5)),
    ("5 ml extrait, 30%", 5, 4.0, 30, "alcohol", (5, 3, 5, 5, 5)),
    ("50 ml alcohol spray, 18%", 50, 40.0, 18, "alcohol", (5, 4, 5, 3, 5)),
    ("15 ml alcohol spray, 25%", 15, 10.0, 25, "alcohol", (5, 4, 5, 5, 4)),
    ("10 ml alcohol spray, 20%", 10, 7.0, 20, "alcohol", (5, 3, 5, 5, 5)),
    ("8 ml jojoba roller, 10%", 8, 6.0, 10, "jojoba", (5, 3, 4, 5, 5)),
]

CARRIER = {
    "alcohol": "perfumer's alcohol (96% cosmetic ethanol, not rubbing alcohol)",
    "jojoba": "jojoba oil (alcohol-free)",
}


CARRIER_NAME = {"alcohol": "perfumer's alcohol", "jojoba": "jojoba oil"}


def g(x):
    return f"{x:.2f} g"


def build(fmt):
    angle, ml, total, pct, carrier, _ = fmt
    oil = round(total * pct / 100, 2)
    rest = round(total - oil, 2)
    # volume check: oils ~0.95 g/ml, ethanol 0.79 g/ml, jojoba 0.86 g/ml; must fit the bottle
    vol = oil / 0.95 + rest / (0.79 if carrier == "alcohol" else 0.86)
    if vol > ml * 0.9:
        raise SystemExit(f"{angle}: {vol:.1f} ml overfills a {ml} ml bottle")
    lines = [f"LIBRE-INSPIRED PERFUME, {ml} ml bottle (original blend, not the Libre formula)",
             f"Skin-safe essential/fragrance oils {g(oil)} + {CARRIER_NAME[carrier]} {g(rest)}"
             f" = {g(total)}, about {vol:.0f} ml ({pct}% oils)"]
    summed = 0.0
    for tier, mats in ACCORD.items():
        parts = [(name, round(oil * p / 100, 2)) for name, p in mats]
        light = [n for n, w in parts if w < MIN_OIL_G - 1e-9]
        if light:
            raise SystemExit(f"{angle}: {light} under {MIN_OIL_G} g, too small to weigh")
        sub = sum(w for _, w in parts)
        summed += sub
        share = sum(p for _, p in mats)
        lines.append(f"{tier} {g(sub)} ({share}%): " + ", ".join(f"{n} {g(w)}" for n, w in parts))
    if abs(summed - oil) > 0.005 or abs(oil + rest - total) > 0.005:
        raise SystemExit(f"{angle}: grams do not add up ({summed:.3f} vs {oil})")
    lines += [
        "1. Tare the glass bottle on a 0.01 g scale; drip in base, heart, then top.",
        f"2. Add {g(rest)} {CARRIER[carrier]}."
        + (" Flammable: no flames." if carrier == "alcohol" else ""),
        "3. Cap, swirl 30 s; rest 14 days in a dark cupboard, swirling daily.",
        "PATCH TEST: one spray on the inner forearm, wait 48 h; any redness or itch, do not use.",
    ]
    return "\n".join(lines)


def gate(text):
    if not text.strip() or not 1 <= len(text) <= CAP_CHARS:
        raise SystemExit(f"gate fail: {len(text)} chars")
    return text


def out_path():
    for d in ("/output", os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")):
        try:
            os.makedirs(d, exist_ok=True)
            if os.access(d, os.W_OK):
                return os.path.join(d, "entry.txt")
        except OSError:
            continue
    raise SystemExit("no writable output dir")


def main():
    best = max(FORMATS, key=lambda f: f[5])
    text = gate(build(best))
    path = out_path()
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"[{best[0]}] {len(text)} chars -> {path}\n{text}", file=sys.stderr)


if __name__ == "__main__":
    main()
