from pathlib import Path
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
MAPLE_REG = ROOT / "upstream" / "maple-nf" / "MapleMono-NF-Regular.ttf"
MAPLE_ITA = ROOT / "upstream" / "maple-nf" / "MapleMono-NF-Italic.ttf"
GENSEN_R = ROOT / "upstream" / "gensen-tw" / "GenSenRounded2TW-R.otf"


def inspect_font(path: Path, sample_chars: list[str]) -> None:
    print("=" * 72)
    print(f"Font: {path.name}")
    font = TTFont(path)
    print("Tables:", sorted(font.keys()))
    print("Glyph count:", len(font.getGlyphOrder()))

    head = font["head"]
    hhea = font["hhea"]
    os2 = font["OS/2"]
    post = font["post"]
    print(f"UPM: {head.unitsPerEm}")
    print(f"hhea: ascent={hhea.ascent}, descent={hhea.descent}, lineGap={hhea.lineGap}")
    print(
        f"OS/2: version={os2.version}, typoAsc={os2.sTypoAscender}, typoDesc={os2.sTypoDescender}, "
        f"typoLineGap={os2.sTypoLineGap}, winAsc={os2.usWinAscent}, winDesc={os2.usWinDescent}, "
        f"xAvgCharWidth={os2.xAvgCharWidth}, weight={os2.usWeightClass}"
    )
    print(f"post: italicAngle={post.italicAngle}, isFixedPitch={post.isFixedPitch}")
    if hasattr(os2, "sCapHeight"):
        print(f"OS/2: sxHeight={os2.sxHeight}, sCapHeight={os2.sCapHeight}")

    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    print(f"cmap entries: {len(cmap)}")
    for ch in sample_chars:
        cp = ord(ch)
        gname = cmap.get(cp)
        if gname:
            adv, lsb = hmtx[gname]
            extra = ""
            if "glyf" in font:
                g = font["glyf"][gname]
                if hasattr(g, "xMin"):
                    extra = f" bbox=({g.xMin}, {g.yMin}, {g.xMax}, {g.yMax})"
            print(f"  U+{cp:04X} {ch!r} -> {gname}: adv={adv}, lsb={lsb}{extra}")
        else:
            print(f"  U+{cp:04X} {ch!r} -> MISSING")

    # Show name records for IDs 1,2,4,6,16,17
    print("Name table (platform 3, platEnc 1):")
    for rec in font["name"].names:
        if rec.platformID == 3 and rec.platEncID == 1 and rec.nameID in (1, 2, 4, 6, 16, 17):
            print(f"  nameID {rec.nameID:2d}: {rec.toUnicode()}")


if __name__ == "__main__":
    inspect_font(MAPLE_REG, [" ", "A", "M", "0", "─", "—", "…", "「", "中", "\ue0b0", "\uf07b", "\uf121"])
    inspect_font(MAPLE_ITA, ["A", "g", "0"])
    inspect_font(GENSEN_R, ["A", "0", "永", "繁", "體", "中", "文", "臺", "灣", "，", "。", "「", "」", "—", "…", "ㄅ"])

    print("=" * 72)
    print("Overlap & Width Analysis")
    from collections import Counter
    m = TTFont(MAPLE_REG)
    g = TTFont(GENSEN_R)
    mc, gc = m.getBestCmap(), g.getBestCmap()
    overlap = set(mc) & set(gc)
    only_g = set(gc) - set(mc)
    non_bmp = [cp for cp in only_g if cp > 0xFFFF]
    print(f"Maple cmap: {len(mc)}, GenSen cmap: {len(gc)}")
    print(f"Overlap: {len(overlap)}, To add from GenSen: {len(only_g)}, Non-BMP to add: {len(non_bmp)}")
    wdist = Counter(g["hmtx"][gc[cp]][0] for cp in only_g)
    print("Top 15 widths in GenSen (to add):", wdist.most_common(15))
    for ch in "，。、；：？！「」『』（）【】《》〈〉—…·～‘’“”":
        cp = ord(ch)
        mw = m["hmtx"][mc[cp]][0] if cp in mc else "-"
        gw = g["hmtx"][gc[cp]][0] if cp in gc else "-"
        print(f"  U+{cp:04X} {ch}: in_maple={cp in mc} ({mw}), in_gensen={cp in gc} ({gw})")

