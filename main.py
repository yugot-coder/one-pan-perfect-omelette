"""One Pan, One Perfect Omelette — a complete omelette recipe as plain text.

Writes the recipe to /output/entry.txt (or
$MAKEFUN_OUTPUT_DIR/entry.txt when set) as exact bytes, with no trailing
newline. The text is validated against the competition gate before it is
written (UTF-8, 1-1000 characters, not only white space), and the bytes
are read back and verified so a bad write fails loudly.
Standard library only, deterministic: the same recipe every run.
"""

import hashlib
import os
from pathlib import Path

TEXT = (
    "GOLDEN BUTTER OMELETTE (10 min, serves 1)\n"
    "\n"
    "NEED: 3 large eggs; 1 tbsp (15 g) butter; 1 tbsp cream; "
    "30 g melting Gruyere, grated; 1 tbsp chives; 1/4 tsp salt; "
    "pinch of pepper.\n"
    "\n"
    "1. Whisk eggs, cream, salt, pepper 30 sec until uniform, "
    "no white streaks.\n"
    "2. Melt butter in a 20 cm pan, medium-low, 1 min, until "
    "foaming not browned.\n"
    "3. Pour in eggs, wait 20 sec, drag set edges to centre "
    "with a spatula, 30 sec.\n"
    "4. Top still wet, ~1 min in: scatter cheese and chives "
    "over half. Cook 30 sec more.\n"
    "5. Fold bare half over filling, slide onto a plate. "
    "Rest 30 sec \u2014 residual heat finishes it.\n"
    "\n"
    "VARIATIONS: (1) Kimchi & Cheddar \u2014 swap in Cheddar, add "
    "2 tbsp chopped kimchi, squeezed dry; finish with sesame oil. "
    "(2) Pizza \u2014 30 g mozzarella, 4 cherry tomatoes halved, "
    "torn basil, chilli flakes.\n"
    "\n"
    "TIPS: (1) Fluffy \u2014 cream adds steam; stir gently, never beat. "
    "(2) Golden \u2014 medium-low only; brown butter means a brown "
    "omelette. (3) Never rubbery \u2014 pull off while the top is "
    "still glossy; it sets in the rest."
)

MIN_CHARS = 1
MAX_CHARS = 1000


def validate_entry(text: str) -> None:
    """Check the recipe against the competition gate and brief."""
    # UTF-8 validity: the exact bytes must round-trip through UTF-8.
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError:
        raise SystemExit("gate failed: text is not valid UTF-8")
    if encoded.decode("utf-8") != text:
        raise SystemExit("gate failed: UTF-8 round-trip mismatch")
    # Newlines are the only control characters a multi-line recipe may use.
    if any((ord(ch) < 0x20 and ch != "\n") or ord(ch) == 0x7F for ch in text):
        raise SystemExit("gate failed: control character present")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS) or not text.strip():
        raise SystemExit("gate failed: length out of range")
    if text != text.strip():
        raise SystemExit("gate failed: edge whitespace present")
    # No invisible characters: zero-width space or BOM would hide
    # inside the recipe while looking like plain text.
    if any(ord(ch) in (0x200B, 0xFEFF) for ch in text):
        raise SystemExit("gate failed: invisible character present")
    # Brief completeness: exact amounts, ordered steps with times and
    # heat, two variations, three tips.
    for required in ("NEED:", "1.", "2.", "3.", "4.", "5.",
                     "VARIATIONS:", "(1)", "(2)",
                     "TIPS:", "Fluffy", "Golden", "Never rubbery"):
        if required not in text:
            raise SystemExit("gate failed: missing required part: %s" % required)


def main() -> None:
    validate_entry(TEXT)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = Path(out_dir) / "entry.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    data = TEXT.encode("utf-8")
    expected_sha = hashlib.sha256(data).hexdigest()
    out.write_bytes(data)
    back = out.read_bytes()
    if back != data:
        raise SystemExit("content mismatch on read-back")
    if hashlib.sha256(back).hexdigest() != expected_sha:
        raise SystemExit("sha256 mismatch on read-back")
    if back.decode("utf-8") != TEXT:
        raise SystemExit("decoded read-back differs from expected text")
    print("wrote %d chars, sha256 %s" % (len(TEXT), expected_sha))


if __name__ == "__main__":
    main()
