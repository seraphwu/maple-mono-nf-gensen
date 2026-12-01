"""
Build Maple Mono NF + ButTaiwan CJK (default: GenSenRounded2TW) with strict 2:1 monospace width.

Pipeline per style:
1. Open MapleMono-NF-{Style}.ttf (keeps all Latin glyphs, ligatures GSUB, Nerd Font icons, line metrics).
2. Open mapped ButTaiwan OTF (CFF outlines).
3. Find all Unicode codepoints present in ButTaiwan OTF that are missing from MapleMono-NF.
4. For each unique source glyph:
   - Determine target advance width:
     * orig_adv == 0        -> 0   (combining / zero-width)
     * orig_adv <= 650      -> 600 (1-cell halfwidth, e.g. halfwidth Katakana)
     * orig_adv > 650       -> 1200 (2-cell fullwidth CJK / punctuation / Bopomofo / Kana / Hangul)
   - Transform CFF outline around original cell center (orig_adv / 2, 380):
     * Scale by cjk_scale (default 1.08) for fullwidth, or matched scale for halfwidth
     * Optional italic shear (tan(10°)) around vertical center for Italic styles
     * Translate horizontally to target_adv / 2, vertically by cjk_y_offset
   - Convert cubic Bezier (CFF) -> quadratic Bezier (TrueType) via Cu2QuPen -> TTGlyphPen
5. Inject converted glyphs into MapleMono-NF glyf/hmtx/cmap (both format 4 and format 12).
6. Update name, OS/2 (CJK Unicode/CodePage ranges, xAvgCharWidth=600, panose monospace), post (isFixedPitch=1), hhea.
7. Save final TTF to dist/.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from fontTools.misc.transform import Identity
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

ROOT = Path(__file__).resolve().parent.parent

STYLE_META: dict[str, tuple[str, bool, str]] = {
    # style_key: (weight_name, is_italic, typographic_subfamily)
    "Thin": ("Thin", False, "Thin"),
    "ThinItalic": ("Thin", True, "Thin Italic"),
    "ExtraLight": ("ExtraLight", False, "ExtraLight"),
    "ExtraLightItalic": ("ExtraLight", True, "ExtraLight Italic"),
    "Light": ("Light", False, "Light"),
    "LightItalic": ("Light", True, "Light Italic"),
    "Regular": ("Regular", False, "Regular"),
    "Italic": ("Regular", True, "Italic"),
    "Medium": ("Medium", False, "Medium"),
    "MediumItalic": ("Medium", True, "Medium Italic"),
    "SemiBold": ("SemiBold", False, "SemiBold"),
    "SemiBoldItalic": ("SemiBold", True, "SemiBold Italic"),
    "Bold": ("Bold", False, "Bold"),
    "BoldItalic": ("Bold", True, "Bold Italic"),
    "ExtraBold": ("ExtraBold", False, "ExtraBold"),
    "ExtraBoldItalic": ("ExtraBold", True, "ExtraBold Italic"),
}

RIBBI_STYLES = {"Regular", "Italic", "Bold", "BoldItalic"}


def round_glyph_coords(glyph: Any) -> None:
    """Round TrueType glyph coordinates to integers."""
    if glyph.numberOfContours > 0 and hasattr(glyph, "coordinates"):
        coords = glyph.coordinates
        for i, (x, y) in enumerate(coords):
            coords[i] = (int(round(x)), int(round(y)))


def update_name_table(
    font: TTFont,
    family_name: str,
    ps_prefix: str,
    style_key: str,
    version: str,
    cjk_name: str,
) -> None:
    """Rewrite name table cleanly for both Windows GDI (4-style) and DirectWrite (Typographic)."""
    weight_name, is_italic, typo_subfamily = STYLE_META[style_key]

    if style_key in RIBBI_STYLES:
        win_family = family_name
        win_subfamily = typo_subfamily
    else:
        win_family = f"{family_name} {weight_name}"
        win_subfamily = "Italic" if is_italic else "Regular"

    if style_key == "Regular":
        full_name = f"{family_name} Regular"
    else:
        full_name = f"{family_name} {typo_subfamily}"

    ps_name = f"{ps_prefix}-{style_key}"
    unique_id = f"{version};{ps_name}"
    version_str = f"Version {version}"
    description = (
        f"Custom 2:1 CJK monospace Nerd Font combining Maple Mono NF with "
        f"ButTaiwan {cjk_name}."
    )

    name_table = font["name"]
    # Keep license/copyright records (0, 13, 14) if present, replace identity records
    replace_ids = {1, 2, 3, 4, 5, 6, 10, 16, 17}
    name_table.names = [r for r in name_table.names if r.nameID not in replace_ids]

    records: dict[int, str] = {
        1: win_family,
        2: win_subfamily,
        3: unique_id,
        4: full_name,
        5: version_str,
        6: ps_name,
        10: description,
    }
    # Add ID 16/17 for all styles (modern apps group all 8 weights cleanly under one family)
    records[16] = family_name
    records[17] = typo_subfamily

    for nid, text in records.items():
        # Windows Unicode BMP (platformID=3, platEncID=1, langID=0x409 en-US)
        name_table.setName(text, nid, 3, 1, 0x0409)
        # macOS Roman (platformID=1, platEncID=0, langID=0)
        name_table.setName(text, nid, 1, 0, 0)


def update_os2_and_post(font: TTFont, latin_width: int) -> None:
    """Update OS/2 Unicode/CodePage flags for Traditional Chinese & preserve monospace flags."""
    os2 = font["OS/2"]
    os2.xAvgCharWidth = latin_width
    os2.panose.bProportion = 9  # Monospaced

    # Set CJK Unicode range bits
    # ulUnicodeRange2 (bits 32..63):
    #   bit 48 (1<<16): CJK Symbols and Punctuation
    #   bit 49 (1<<17): Hiragana
    #   bit 50 (1<<18): Katakana
    #   bit 51 (1<<19): Bopomofo
    #   bit 55 (1<<23): CJK Compatibility
    #   bit 56 (1<<24): Hangul
    #   bit 59 (1<<27): CJK Unified Ideographs
    #   bit 61 (1<<29): CJK Compatibility Ideographs
    os2.ulUnicodeRange2 |= (
        (1 << 16)
        | (1 << 17)
        | (1 << 18)
        | (1 << 19)
        | (1 << 23)
        | (1 << 24)
        | (1 << 27)
        | (1 << 29)
    )
    # ulUnicodeRange3 (bits 64..95):
    #   bit 68 (1<<4): Halfwidth and Fullwidth Forms
    os2.ulUnicodeRange3 |= 1 << 4

    # ulCodePageRange1:
    #   bit 17: JIS/Japan
    #   bit 18: Chinese: Simplified
    #   bit 19: Korean Wansung
    #   bit 20: Chinese: Traditional (Big5)
    os2.ulCodePageRange1 |= (1 << 17) | (1 << 18) | (1 << 19) | (1 << 20)

    # Mark font as fixed pitch so terminals recognize it as monospace
    font["post"].isFixedPitch = 1


def rebuild_cmap(font: TTFont, full_cmap: dict[int, str]) -> None:
    """Rebuild clean BMP (format 4) and full Unicode (format 12) cmap subtables."""
    bmp_cmap = {cp: gn for cp, gn in full_cmap.items() if cp <= 0xFFFF}
    new_tables = []

    # Format 4 for Unicode (0, 3) and Windows BMP (3, 1)
    for platform_id, plat_enc_id in ((0, 3), (3, 1)):
        st = CmapSubtable.newSubtable(4)
        st.platformID = platform_id
        st.platEncID = plat_enc_id
        st.language = 0
        st.cmap = dict(bmp_cmap)
        new_tables.append(st)

    # Format 12 for Unicode full repertoire (0, 4) and Windows UCS-4 (3, 10)
    for platform_id, plat_enc_id in ((0, 4), (3, 10)):
        st = CmapSubtable.newSubtable(12)
        st.platformID = platform_id
        st.platEncID = plat_enc_id
        st.language = 0
        st.cmap = dict(full_cmap)
        new_tables.append(st)

    font["cmap"].tables = new_tables


def build_single_style(style_key: str, cfg: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    """Build one merged TTF font file."""
    t0 = time.perf_counter()

    weight_name, is_italic, _ = STYLE_META[style_key]
    upstream = cfg["upstream"]
    geom = cfg["geometry"]

    maple_path = ROOT / upstream["maple_nf_dir"] / f"MapleMono-NF-{style_key}.ttf"
    cjk_weight = cfg["weight_mapping"][weight_name]
    cjk_filename = upstream["cjk_file_pattern"].format(weight=cjk_weight)
    cjk_path = ROOT / upstream["cjk_dir"] / cjk_filename

    if not maple_path.exists():
        raise FileNotFoundError(f"Maple base font not found: {maple_path}")
    if not cjk_path.exists():
        raise FileNotFoundError(f"CJK font not found: {cjk_path}")

    maple = TTFont(maple_path)
    cjk = TTFont(cjk_path)

    maple_upm = maple["head"].unitsPerEm
    cjk_upm = cjk["head"].unitsPerEm
    upm_ratio = maple_upm / cjk_upm

    latin_w = int(geom["latin_width"])
    cjk_w = int(geom["cjk_width"])
    cjk_scale = float(geom["cjk_scale"])
    y_offset = float(geom["cjk_y_offset"])
    half_thresh = int(geom["halfwidth_threshold"])
    italic_angle = float(geom["italic_angle"])
    cu2qu_err = float(geom["cu2qu_max_err"])

    # Geometric vertical center of Source Han / ButTaiwan ideographs in original UPM
    # (ascent 880, descent -120 -> center 380)
    cjk_ascent = cjk["hhea"].ascent
    cjk_descent = cjk["hhea"].descent
    orig_cy = (cjk_ascent + cjk_descent) / 2.0
    target_cy = orig_cy * upm_ratio + y_offset

    skew_x = math.tan(math.radians(italic_angle)) if is_italic else 0.0

    maple_cmap = dict(maple.getBestCmap())
    cjk_cmap = cjk.getBestCmap()

    # Optional codepoints forced to use CJK glyphs instead of Maple glyphs (e.g., ["U+2026", "U+2014"])
    override_cps: set[int] = set()
    for item in cfg.get("override_codepoints", []):
        if isinstance(item, int):
            override_cps.add(item)
        elif isinstance(item, str):
            s = item.strip().upper()
            if s.startswith("U+"):
                override_cps.add(int(s[2:], 16))
            elif s.startswith("0X"):
                override_cps.add(int(s[2:], 16))
            elif len(s) == 1:
                override_cps.add(ord(s))

    # Codepoints to import from CJK font (everything missing in MapleMono-NF, plus explicit overrides)
    missing_cps = sorted(
        cp for cp in cjk_cmap.keys() if (cp not in maple_cmap) or (cp in override_cps)
    )

    # Deduplicate by source glyph name
    src_glyph_set = cjk.getGlyphSet()
    cjk_hmtx = cjk["hmtx"]
    maple_glyf = maple["glyf"]
    maple_hmtx = maple["hmtx"]
    maple_order = list(maple.getGlyphOrder())
    existing_names = set(maple_order)

    src_to_new_name: dict[str, str] = {}
    converted_count = 0
    fullwidth_count = 0
    halfwidth_count = 0
    zerowidth_count = 0

    for cp in missing_cps:
        src_gname = cjk_cmap[cp]
        if src_gname in src_to_new_name:
            maple_cmap[cp] = src_to_new_name[src_gname]
            continue

        new_gname = f"cjk_{src_gname}"
        if new_gname in existing_names:
            new_gname = f"cjk_u{cp:04X}_{src_gname}"

        orig_adv, _ = cjk_hmtx[src_gname]

        if orig_adv == 0:
            target_adv = 0
            scale = upm_ratio * cjk_scale
            orig_cx = 0.0
            target_cx = 0.0
            zerowidth_count += 1
        elif orig_adv <= half_thresh:
            target_adv = latin_w
            # Keep halfwidth glyphs comfortably inside 1 cell (600)
            scale = upm_ratio * min(cjk_scale, (latin_w * 0.94) / max(orig_adv * upm_ratio, 1.0))
            orig_cx = orig_adv / 2.0
            target_cx = target_adv / 2.0
            halfwidth_count += 1
        else:
            target_adv = cjk_w
            scale = upm_ratio * cjk_scale
            orig_cx = orig_adv / 2.0
            target_cx = target_adv / 2.0
            fullwidth_count += 1

        # Build affine transform:
        # 1. Translate (-orig_cx, -orig_cy) to origin
        # 2. Scale (scale, scale)
        # 3. Optional italic shear: x' = x + skew_x * y
        # 4. Translate (+target_cx, +target_cy)
        t = Identity.translate(target_cx, target_cy)
        if is_italic:
            t = t.transform((1.0, 0.0, skew_x, 1.0, 0.0, 0.0))
        t = t.scale(scale, scale).translate(-orig_cx, -orig_cy)

        tt_pen = TTGlyphPen(None)
        cu2qu_pen = Cu2QuPen(tt_pen, max_err=cu2qu_err, reverse_direction=True)
        transform_pen = TransformPen(cu2qu_pen, t)

        src_glyph_set[src_gname].draw(transform_pen)
        tt_glyph = tt_pen.glyph()
        round_glyph_coords(tt_glyph)
        tt_glyph.recalcBounds(maple_glyf)

        lsb = int(tt_glyph.xMin) if tt_glyph.numberOfContours > 0 else 0

        maple_glyf[new_gname] = tt_glyph
        maple_hmtx[new_gname] = (target_adv, lsb)
        maple_order.append(new_gname)
        existing_names.add(new_gname)

        src_to_new_name[src_gname] = new_gname
        maple_cmap[cp] = new_gname
        converted_count += 1

    maple.setGlyphOrder(maple_order)
    rebuild_cmap(maple, maple_cmap)
    update_name_table(
        maple,
        family_name=cfg["family_name"],
        ps_prefix=cfg["ps_prefix"],
        style_key=style_key,
        version=cfg["version"],
        cjk_name=upstream["cjk_name"],
    )
    update_os2_and_post(maple, latin_width=latin_w)

    # Ensure post table uses format 2.0 (supports >258 glyph names)
    if maple["post"].formatType != 2.0:
        maple["post"].formatType = 2.0

    # Ensure hhea.advanceWidthMax reflects CJK width
    maple["hhea"].advanceWidthMax = max(maple["hhea"].advanceWidthMax, cjk_w)

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{cfg['ps_prefix']}-{style_key}.ttf"
    maple.save(out_path)

    elapsed = time.perf_counter() - t0
    return {
        "style": style_key,
        "cjk_weight": cjk_weight,
        "output": str(out_path),
        "size_mb": round(out_path.stat().st_size / (1024 * 1024), 2),
        "total_glyphs": len(maple_order),
        "added_glyphs": converted_count,
        "added_codepoints": len(missing_cps),
        "fullwidth": fullwidth_count,
        "halfwidth": halfwidth_count,
        "zerowidth": zerowidth_count,
        "elapsed_sec": round(elapsed, 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Maple Mono NF + ButTaiwan CJK 2:1 fonts.")
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument(
        "--styles",
        nargs="+",
        help="Specific styles to build (e.g., Regular Bold Italic BoldItalic).",
    )
    parser.add_argument("--all", action="store_true", help="Build all 16 styles.")
    parser.add_argument("--workers", type=int, default=4, help="Parallel worker count.")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))

    if args.all:
        styles = cfg["all_styles"]
    elif args.styles:
        styles = args.styles
    else:
        styles = cfg["default_styles"]

    for s in styles:
        if s not in STYLE_META:
            raise ValueError(f"Unknown style: {s}. Valid: {list(STYLE_META.keys())}")

    print(f"Building {cfg['family_name']} ({len(styles)} styles) with {args.workers} workers...")
    t_start = time.perf_counter()

    results = []
    if args.workers <= 1 or len(styles) == 1:
        for s in styles:
            res = build_single_style(s, cfg, args.out_dir)
            results.append(res)
            print(
                f"  [OK] {res['style']:16s} (CJK={res['cjk_weight']:2s}) -> "
                f"{res['size_mb']:5.2f} MB | +{res['added_glyphs']} glyphs "
                f"(2W={res['fullwidth']}, 1W={res['halfwidth']}, 0W={res['zerowidth']}) "
                f"in {res['elapsed_sec']}s"
            )
    else:
        with ProcessPoolExecutor(max_workers=min(args.workers, len(styles))) as ex:
            futs = {ex.submit(build_single_style, s, cfg, args.out_dir): s for s in styles}
            for fut in as_completed(futs):
                res = fut.result()
                results.append(res)
                print(
                    f"  [OK] {res['style']:16s} (CJK={res['cjk_weight']:2s}) -> "
                    f"{res['size_mb']:5.2f} MB | +{res['added_glyphs']} glyphs "
                    f"(2W={res['fullwidth']}, 1W={res['halfwidth']}, 0W={res['zerowidth']}) "
                    f"in {res['elapsed_sec']}s"
                )

    total_sec = round(time.perf_counter() - t_start, 2)
    print(f"\nDone! Built {len(results)} font(s) in {total_sec}s -> {args.out_dir}")


if __name__ == "__main__":
    main()
