"""Download and extract upstream Maple Mono NF and ButTaiwan CJK archives defined in config.json."""

from __future__ import annotations

import argparse
import json
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def download_and_extract(url: str, zip_path: Path, extract_dir: Path, force: bool = False) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    if force or not zip_path.exists():
        print(f"Downloading {url} -> {zip_path.name} ...")
        urllib.request.urlretrieve(url, zip_path)
    else:
        print(f"[skip] Already downloaded: {zip_path}")

    if force or not extract_dir.exists() or not any(extract_dir.iterdir()):
        print(f"Extracting {zip_path.name} -> {extract_dir} ...")
        extract_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_dir)
    else:
        print(f"[skip] Already extracted: {extract_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Download upstream fonts from config.json")
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument("--force", action="store_true", help="Re-download and re-extract")
    args = parser.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    up = cfg["upstream"]

    maple_zip = ROOT / "upstream" / Path(up["maple_nf_url"]).name
    cjk_zip = ROOT / "upstream" / Path(up["cjk_url"]).name

    download_and_extract(up["maple_nf_url"], maple_zip, ROOT / up["maple_nf_dir"], force=args.force)
    download_and_extract(up["cjk_url"], cjk_zip, ROOT / up["cjk_dir"], force=args.force)
    print("Upstream fonts ready.")


if __name__ == "__main__":
    main()
