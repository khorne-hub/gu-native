"""Make the Android menu font from Noto Sans CJK (requires fonttools)."""

import argparse
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("font", type=Path)
parser.add_argument("--index", type=int, default=0)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
locale = root / "runtime/settings_zh.h"
output = root / "android/app/src/main/assets/fonts/menu-zh.ttf"

font = TTFont(args.font, fontNumber=args.index)
characters = {ord(c) for c in locale.read_text(encoding="utf-8") if ord(c) > 127}
characters.update(ord(c) for c in "简体中文")
cmap = font.getBestCmap()
characters.update(cp for cp in range(32, 256) if cp in cmap)
missing = characters.difference(cmap)
if missing:
    raise SystemExit("Missing menu glyphs: " + " ".join(f"U+{c:04X}" for c in sorted(missing)))

selected = {code: cmap[code] for code in sorted(characters)}
order = list(dict.fromkeys([".notdef", *selected.values()]))
old_glyphs = font.getGlyphSet()
glyphs = {}
for name in order:
    pen = TTGlyphPen(None)
    old_glyphs[name].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
    glyphs[name] = pen.glyph()

builder = FontBuilder(font["head"].unitsPerEm, isTTF=True)
builder.setupGlyphOrder(order)
builder.setupCharacterMap(selected)
builder.setupGlyf(glyphs)
builder.setupHorizontalMetrics({name: font["hmtx"][name] for name in order})
builder.setupHorizontalHeader(ascent=font["hhea"].ascent, descent=font["hhea"].descent)
builder.setupNameTable({"familyName": "MHGU Menu SC", "styleName": "Regular", "uniqueFontIdentifier": "MHGU Menu SC Regular",
                        "fullName": "MHGU Menu SC Regular", "psName": "MHGUMenuSC-Regular",
                        "copyright": font["name"].getDebugName(0), "licenseDescription": font["name"].getDebugName(13),
                        "licenseInfoURL": "https://openfontlicense.org"})
builder.setupOS2(sTypoAscender=font["OS/2"].sTypoAscender, sTypoDescender=font["OS/2"].sTypoDescender,
                 usWinAscent=font["OS/2"].usWinAscent, usWinDescent=font["OS/2"].usWinDescent)
builder.setupPost()

output.parent.mkdir(parents=True, exist_ok=True)
builder.save(output)
print(f"{output.name}: {len(characters)} glyphs, {output.stat().st_size:,} bytes")
