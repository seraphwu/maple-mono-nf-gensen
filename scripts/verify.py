"""
Automated verification & visual preview generator for Maple Mono NF GenSen.

Checks:
1. Strict 2:1 monospace metrics (ASCII = 600, CJK/fullwidth = 1200, zero invalid widths).
2. Traditional Chinese coverage (Taiwan standard chars, punctuation, Bopomofo, Non-BMP Ext-B).
3. Nerd Font glyphs & Maple Mono GSUB ligatures preserved.
4. Metadata (name, post.isFixedPitch, OS/2 Big5 bit & xAvgCharWidth).
5. Pixel-level rendering alignment test via Pillow -> dist/preview.png + dist/preview.html.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent

TW_TEST_CHARS = "臺灣繁體中文測試：為骨次直真令啟溫遙與「引號」『雙引號』，。、；？！ㄅㄆㄇㄈ"
NON_BMP_TEST_CHARS = "𠮷𠂇𡃁"
NERD_TEST_CPS = [
    0xE0B0,  # Powerline right triangle
    0xE0B2,  # Powerline left triangle
    0xF07B,  # Folder icon
    0xF121,  # Code icon
    0xE702,  # Git icon
    0xF489,  # Terminal icon
]


def verify_font_file(path: Path, latin_w: int, cjk_w: int) -> list[str]:
    errors: list[str] = []
    font = TTFont(path)
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    glyf = font["glyf"]

    # 1. ASCII strict 1W
    for cp in range(0x0020, 0x007F):
        gn = cmap.get(cp)
        if not gn:
            errors.append(f"Missing ASCII U+{cp:04X}")
            continue
        adv, _ = hmtx[gn]
        if adv != latin_w:
            errors.append(f"ASCII U+{cp:04X} width={adv}, expected {latin_w}")

    # 2. All cjk_* glyphs strictly in {0, latin_w, cjk_w}
    bad_cjk_widths = []
    for gn in font.getGlyphOrder():
        if gn.startswith("cjk_"):
            adv, _ = hmtx[gn]
            if adv not in (0, latin_w, cjk_w):
                bad_cjk_widths.append((gn, adv))
    if bad_cjk_widths:
        errors.append(f"Invalid CJK glyph widths (first 5): {bad_cjk_widths[:5]}")

    # 3. Taiwan Traditional Chinese chars & punctuation must exist, have outlines, and be strictly 2W
    for ch in TW_TEST_CHARS:
        cp = ord(ch)
        gn = cmap.get(cp)
        if not gn:
            errors.append(f"Missing TW char U+{cp:04X} ({ch})")
            continue
        adv, _ = hmtx[gn]
        if adv != cjk_w:
            errors.append(f"TW char U+{cp:04X} ({ch}) width={adv}, expected {cjk_w}")
        if glyf[gn].numberOfContours == 0:
            errors.append(f"TW char U+{cp:04X} ({ch}) has empty outline")

    # 4. Non-BMP CJK Extension B+ check
    non_bmp_present = [ch for ch in NON_BMP_TEST_CHARS if ord(ch) in cmap]
    if not non_bmp_present:
        errors.append("No Non-BMP test characters found in cmap format 12")
    else:
        for ch in non_bmp_present:
            adv, _ = hmtx[cmap[ord(ch)]]
            if adv != cjk_w:
                errors.append(f"Non-BMP U+{ord(ch):05X} width={adv}, expected {cjk_w}")

    # 5. Nerd Font glyphs preserved
    for cp in NERD_TEST_CPS:
        if cp not in cmap:
            errors.append(f"Missing Nerd Font icon U+{cp:04X}")

    # 6. GSUB ligatures preserved
    if "GSUB" not in font:
        errors.append("Missing GSUB table (ligatures lost)")
    else:
        feats = {fr.FeatureTag for fr in font["GSUB"].table.FeatureList.FeatureRecord}
        if "calt" not in feats:
            errors.append("Missing 'calt' ligature feature in GSUB")

    # 7. Metadata checks
    if font["post"].isFixedPitch != 1:
        errors.append(f"post.isFixedPitch={font['post'].isFixedPitch}, expected 1")
    if font["OS/2"].xAvgCharWidth != latin_w:
        errors.append(f"OS/2.xAvgCharWidth={font['OS/2'].xAvgCharWidth}, expected {latin_w}")
    if not (font["OS/2"].ulCodePageRange1 & (1 << 20)):
        errors.append("OS/2 ulCodePageRange1 missing Big5/Traditional Chinese bit (20)")

    return errors


def render_preview_png(dist_dir: Path, ps_prefix: str, out_png: Path) -> dict[str, int]:
    reg_path = dist_dir / f"{ps_prefix}-Regular.ttf"
    bold_path = dist_dir / f"{ps_prefix}-Bold.ttf"
    ita_path = dist_dir / f"{ps_prefix}-Italic.ttf"
    bi_path = dist_dir / f"{ps_prefix}-BoldItalic.ttf"

    font_size = 28
    f_reg = ImageFont.truetype(str(reg_path), font_size)
    f_bold = ImageFont.truetype(str(bold_path), font_size) if bold_path.exists() else f_reg
    f_ita = ImageFont.truetype(str(ita_path), font_size) if ita_path.exists() else f_reg
    f_bi = ImageFont.truetype(str(bi_path), font_size) if bi_path.exists() else f_reg

    # Measure pixel width of 20 Latin chars vs 10 CJK chars (exact 2:1 pixel test!)
    latin_20 = "12345678901234567890"
    cjk_10 = "一二三四五六七八九十"
    w_latin_20 = int(round(f_reg.getlength(latin_20)))
    w_cjk_10 = int(round(f_reg.getlength(cjk_10)))

    lines: list[tuple[ImageFont.FreeTypeFont, tuple[int, int, int], str]] = [
        (f_bold, (130, 170, 255), "Maple Mono NF GenSen — 2:1 嚴格等寬繁體中文測試"),
        (f_reg, (150, 160, 180), "─" * 58),
        (f_reg, (166, 227, 161), "|12345678901234567890|  <- 20 歐文字元寬度"),
        (f_reg, (249, 226, 175), "|一二三四五六七八九十|  <- 10 繁體中文寬度 (嚴格 2:1)"),
        (f_reg, (205, 214, 244), "|Taiwan繁體中文測試01|  <- 中英數混排邊界對齊"),
        (f_reg, (150, 160, 180), ""),
        (f_bold, (203, 166, 247), "Markdown 表格嚴格對齊測試："),
        (f_reg, (205, 214, 244), "| 欄位名稱   | 英文代碼   | 狀態說明         |"),
        (f_reg, (148, 226, 213), "|------------|------------|------------------|"),
        (f_reg, (205, 214, 244), "| 源泉圓體   | GenSen TW  | 台灣慣用字形 OK  |"),
        (f_reg, (205, 214, 244), "| 程式碼連字 | => !== === | -> >= <= != ::   |"),
        (f_reg, (205, 214, 244), "| 圖示支援   | \uf07b  \uf121  \ue702  \uf489 | Nerd Font 完整   |"),
        (f_reg, (150, 160, 180), ""),
        (f_reg, (245, 194, 231), "台灣字形與居中標點：為、骨、次、直、真、令、啟、溫「引號」『書名』，。？！"),
        (f_reg, (137, 220, 235), "注音與罕用字 Ext-B：ㄅㄆㄇㄈ ㄉㄊㄋㄌ 臺灣 𠮷 𠂇"),
        (f_reg, (150, 160, 180), ""),
        (f_reg, (205, 214, 244), "Regular    : const msg = '繁體中文 2:1 等寬測試' => true;"),
        (f_bold, (250, 179, 135), "Bold       : const msg = '繁體中文 2:1 等寬測試' => true;"),
        (f_ita, (166, 227, 161), "Italic     : // 斜體註解：中英文同為 10° 傾斜！"),
        (f_bi, (243, 139, 168), "BoldItalic : // 粗斜體：Maple Mono NF + GenSenRounded2TW"),
    ]

    width, height = 1360, 920
    img = Image.new("RGB", (width, height), (24, 24, 37))
    draw = ImageDraw.Draw(img)

    y = 32
    line_h = 42
    for font_obj, color, text in lines:
        draw.text((36, y), text, font=font_obj, fill=color)
        y += line_h

    # Draw subtle vertical alignment guide lines at |...| boundaries for lines 2..4
    x_pipe0 = 36 + f_reg.getlength("|")
    x_pipe1 = 36 + f_reg.getlength("|" + latin_20)
    for gx in (x_pipe0, x_pipe1):
        draw.line([(gx, 32 + 2 * line_h - 4), (gx, 32 + 5 * line_h + 4)], fill=(243, 139, 168), width=1)

    img.save(out_png)
    return {"latin_20_px": w_latin_20, "cjk_10_px": w_cjk_10}


def render_weights_preview_png(dist_dir: Path, ps_prefix: str, out_png: Path) -> None:
    """Render an 8-weight showcase (Thin -> ExtraBold + Italics) when additional weights exist."""
    weights = [
        ("Thin", 100),
        ("ExtraLight", 200),
        ("Light", 300),
        ("Regular", 400),
        ("Medium", 500),
        ("SemiBold", 600),
        ("Bold", 700),
        ("ExtraBold", 800),
    ]
    rows: list[tuple[str, Path, Path]] = []
    for name, wnum in weights:
        reg_p = dist_dir / f"{ps_prefix}-{name}.ttf"
        ita_name = "Italic" if name == "Regular" else f"{name}Italic"
        ita_p = dist_dir / f"{ps_prefix}-{ita_name}.ttf"
        if reg_p.exists():
            rows.append((f"{name:10s} ({wnum})", reg_p, ita_p if ita_p.exists() else reg_p))

    if len(rows) < 2:
        return

    font_size = 24
    line_h = 38
    width = 1360
    height = 100 + len(rows) * 2 * line_h
    img = Image.new("RGB", (width, height), (24, 24, 37))
    draw = ImageDraw.Draw(img)

    title_font = ImageFont.truetype(str(dist_dir / f"{ps_prefix}-Bold.ttf"), 28)
    draw.text(
        (36, 28),
        "Maple Mono NF GenSen — 全字重正體／斜體階梯預覽 (100 ~ 800)",
        font=title_font,
        fill=(130, 170, 255),
    )

    y = 84
    for label, reg_p, ita_p in rows:
        f_r = ImageFont.truetype(str(reg_p), font_size)
        f_i = ImageFont.truetype(str(ita_p), font_size)
        draw.text(
            (36, y),
            f"{label} : 繁體中文源泉圓體 2:1 等寬 => !== === 0123456789 \uf07b \ue702",
            font=f_r,
            fill=(205, 214, 244),
        )
        y += line_h
        draw.text(
            (36, y),
            f"{label}I: // 斜體註解：中英文同為 10° 傾斜 — Taiwan GenSenRounded2TW",
            font=f_i,
            fill=(166, 227, 161),
        )
        y += line_h

    img.save(out_png)


def generate_preview_html(dist_dir: Path, ps_prefix: str, family_name: str, out_html: Path) -> None:
    weight_defs = [
        ("Thin", 100, "normal"),
        ("ThinItalic", 100, "italic"),
        ("ExtraLight", 200, "normal"),
        ("ExtraLightItalic", 200, "italic"),
        ("Light", 300, "normal"),
        ("LightItalic", 300, "italic"),
        ("Regular", 400, "normal"),
        ("Italic", 400, "italic"),
        ("Medium", 500, "normal"),
        ("MediumItalic", 500, "italic"),
        ("SemiBold", 600, "normal"),
        ("SemiBoldItalic", 600, "italic"),
        ("Bold", 700, "normal"),
        ("BoldItalic", 700, "italic"),
        ("ExtraBold", 800, "normal"),
        ("ExtraBoldItalic", 800, "italic"),
    ]
    font_faces = []
    weight_rows = []
    for style_key, wnum, fstyle in weight_defs:
        ttf = dist_dir / f"{ps_prefix}-{style_key}.ttf"
        if ttf.exists():
            font_faces.append(
                f"""@font-face {{
  font-family: "{family_name}";
  src: url("{ttf.name}") format("truetype");
  font-weight: {wnum};
  font-style: {fstyle};
}}"""
            )
            tag = "斜體" if fstyle == "italic" else "正體"
            color = "#a6e3a1" if fstyle == "italic" else "#cdd6f4"
            weight_rows.append(
                f'<div style="font-weight:{wnum};font-style:{fstyle};color:{color}">'
                f"{style_key:16s} ({wnum} {tag}) : 繁體中文源泉圓體 2:1 等寬 => !== === 0123456789 &#xf07b; &#xe702;</div>"
            )

    html = f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8" />
<title>{family_name} 預覽與 2:1 等寬測試</title>
<style>
{chr(10).join(font_faces)}
body {{
  background: #181825;
  color: #cdd6f4;
  font-family: "{family_name}", monospace;
  font-feature-settings: "calt" 1;
  padding: 32px;
  line-height: 1.6;
  font-size: 18px;
}}
pre, .weights {{
  background: #1e1e2e;
  border: 1px solid #313244;
  border-radius: 10px;
  padding: 20px;
  overflow-x: auto;
  font-family: inherit;
  margin-bottom: 20px;
}}
</style>
</head>
<body>
<h2>{family_name} — 2:1 嚴格等寬 + 連字 + Nerd Font 瀏覽器實測</h2>
<pre>
|12345678901234567890|  &lt;- 20 歐文字元
|一二三四五六七八九十|  &lt;- 10 繁體中文
|Taiwan繁體中文測試01|  &lt;- 中英數混排

| 欄位名稱   | 英文代碼   | 狀態說明         |
|------------|------------|------------------|
| 源泉圓體   | GenSen TW  | 台灣慣用字形 OK  |
| 程式碼連字 | => !== === | -> >= <= != ::   |
| 圖示支援   | &#xf07b;  &#xf121;  &#xe702;  &#xf489; | Nerd Font 完整   |

台灣字形與居中標點：為、骨、次、直、真、令、啟、溫「引號」『書名』，。？！ㄅㄆㄇㄈ 𠮷
</pre>
<div class="weights">
{chr(10).join(weight_rows)}
</div>
</body>
</html>
"""
    out_html.write_text(html, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify built Maple Mono NF GenSen fonts.")
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument("--dist-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    latin_w = int(cfg["geometry"]["latin_width"])
    cjk_w = int(cfg["geometry"]["cjk_width"])
    ps_prefix = cfg["ps_prefix"]

    ttfs = sorted(args.dist_dir.glob(f"{ps_prefix}-*.ttf"))
    if not ttfs:
        raise SystemExit(f"No built TTF files found in {args.dist_dir}")

    all_ok = True
    for ttf in ttfs:
        errs = verify_font_file(ttf, latin_w=latin_w, cjk_w=cjk_w)
        if errs:
            all_ok = False
            print(f"[FAIL] {ttf.name}:")
            for e in errs:
                print(f"   - {e}")
        else:
            font = TTFont(ttf)
            print(
                f"[PASS] {ttf.name:36s} | glyphs={len(font.getGlyphOrder()):5d} | "
                f"2:1=OK | TW+ExtB=OK | NF=OK | GSUB=OK"
            )

    preview_png = args.dist_dir / "preview.png"
    weights_png = args.dist_dir / "preview-weights.png"
    preview_html = args.dist_dir / "preview.html"
    px_info = render_preview_png(args.dist_dir, ps_prefix, preview_png)
    render_weights_preview_png(args.dist_dir, ps_prefix, weights_png)
    generate_preview_html(args.dist_dir, ps_prefix, cfg["family_name"], preview_html)

    print(
        f"\nPixel-level 2:1 check (28px): 20 Latin = {px_info['latin_20_px']}px, "
        f"10 CJK = {px_info['cjk_10_px']}px "
        f"({'EXACT MATCH' if px_info['latin_20_px'] == px_info['cjk_10_px'] else 'MISMATCH!'})"
    )
    print(f"Preview image   : {preview_png}")
    if weights_png.exists():
        print(f"Weights preview : {weights_png}")
    print(f"Preview HTML    : {preview_html}")

    if not all_ok or px_info["latin_20_px"] != px_info["cjk_10_px"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
