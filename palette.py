"""
palette.py — Brand colour palette for the Rube Goldberg Automator.

Single source of truth for all colour representations.
Import PALETTE or the individual P.* constants into any module
that needs the brand colours.

Formats provided
----------------
PALETTE_CSV          — comma-separated hex values (no #)
PALETTE_CSV_HASH     — comma-separated hex values (with #)
PALETTE_ARRAY        — list of hex strings (no #)
PALETTE_OBJECT       — dict mapping colour name → hex (no #)
PALETTE_EXTENDED     — list of dicts with full colour-space data
PALETTE_XML          — XML <palette> string
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Named hex constants  (used directly in the UI)
# ---------------------------------------------------------------------------

class P:
    """Namespace for individual brand colour hex strings (with #)."""

    CARBON_BLACK  = "#222222"
    WHITE         = "#ffffff"
    BALTIC_BLUE   = "#1c5d99"
    PACIFIC_BLUE  = "#639fab"
    POWDER_BLUE   = "#bbcde5"


# ---------------------------------------------------------------------------
# CSV  —  222222,ffffff,1c5d99,639fab,bbcde5
# ---------------------------------------------------------------------------

PALETTE_CSV: str = "222222,ffffff,1c5d99,639fab,bbcde5"

# ---------------------------------------------------------------------------
# With #  —  #222222, #ffffff, #1c5d99, #639fab, #bbcde5
# ---------------------------------------------------------------------------

PALETTE_CSV_HASH: str = "#222222, #ffffff, #1c5d99, #639fab, #bbcde5"

# ---------------------------------------------------------------------------
# Array  —  ["222222","ffffff","1c5d99","639fab","bbcde5"]
# ---------------------------------------------------------------------------

PALETTE_ARRAY: list[str] = [
    "222222",
    "ffffff",
    "1c5d99",
    "639fab",
    "bbcde5",
]

# ---------------------------------------------------------------------------
# Object  —  {"Carbon Black":"222222", ...}
# ---------------------------------------------------------------------------

PALETTE_OBJECT: dict[str, str] = {
    "Carbon Black": "222222",
    "White":        "ffffff",
    "Baltic Blue":  "1c5d99",
    "Pacific Blue": "639fab",
    "Powder Blue":  "bbcde5",
}

# ---------------------------------------------------------------------------
# Extended Array  —  full colour-space data per swatch
# ---------------------------------------------------------------------------

PALETTE_EXTENDED: list[dict] = [
    {
        "name": "Carbon Black",
        "hex":  "222222",
        "rgb":  [34,  34,  34],
        "cmyk": [0,   0,   0,   87],
        "hsb":  [0,   0,   13],
        "hsl":  [0,   0,   13],
        "lab":  [13,  0,   0],
    },
    {
        "name": "White",
        "hex":  "ffffff",
        "rgb":  [255, 255, 255],
        "cmyk": [0,   0,   0,   0],
        "hsb":  [0,   0,   100],
        "hsl":  [0,   0,   100],
        "lab":  [100, 0,   0],
    },
    {
        "name": "Baltic Blue",
        "hex":  "1c5d99",
        "rgb":  [28,  93,  153],
        "cmyk": [82,  39,  0,   40],
        "hsb":  [209, 82,  60],
        "hsl":  [209, 69,  35],
        "lab":  [39,  2,   -38],
    },
    {
        "name": "Pacific Blue",
        "hex":  "639fab",
        "rgb":  [99,  159, 171],
        "cmyk": [42,  7,   0,   33],
        "hsb":  [190, 42,  67],
        "hsl":  [190, 30,  53],
        "lab":  [62,  -16, -12],
    },
    {
        "name": "Powder Blue",
        "hex":  "bbcde5",
        "rgb":  [187, 205, 229],
        "cmyk": [18,  10,  0,   10],
        "hsb":  [214, 18,  90],
        "hsl":  [214, 45,  82],
        "lab":  [82,  -1,  -14],
    },
]

# ---------------------------------------------------------------------------
# XML
# ---------------------------------------------------------------------------

PALETTE_XML: str = """\
<palette>
  <color name="Carbon Black" hex="222222" r="34"  g="34"  b="34"  />
  <color name="White"        hex="ffffff" r="255" g="255" b="255" />
  <color name="Baltic Blue"  hex="1c5d99" r="28"  g="93"  b="153" />
  <color name="Pacific Blue" hex="639fab" r="99"  g="159" b="171" />
  <color name="Powder Blue"  hex="bbcde5" r="187" g="205" b="229" />
</palette>"""
