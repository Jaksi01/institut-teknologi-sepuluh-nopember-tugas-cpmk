"""Audit personal-photo pairs and EXIF presence without modifying originals."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from PIL import Image


EXTS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--output", type=Path, default=Path("outputs/data_audit.csv"))
    args = parser.parse_args()
    photos = sorted(
        p for p in args.input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in EXTS and "_bukti" not in p.stem.lower()
    )
    rows = []
    for path in photos:
        proof = path.with_name(f"{path.stem}_bukti{path.suffix}")
        with Image.open(path) as image:
            exif = image.getexif()
            def clean(value: object) -> str:
                return str(value).replace("\x00", "").strip()
            rows.append({
                "photo": path.name,
                "proof_file": proof.name,
                "proof_exists": proof.exists(),
                "width": image.width,
                "height": image.height,
                "exif_tag_count": len(exif),
                "datetime_original": clean(exif.get(36867, exif.get(306, ""))),
                "camera_make": clean(exif.get(271, "")),
                "camera_model": clean(exif.get(272, "")),
                "gps_metadata_present": 34853 in exif,
            })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]) if rows else ["photo"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Foto utama: {len(photos)}; bukti pasangan ditemukan: {sum(r['proof_exists'] for r in rows)}")
    print(f"File utama dengan EXIF tag: {sum(int(r['exif_tag_count']) > 0 for r in rows)} dari {len(rows)}")
    print(f"Laporan audit: {args.output.resolve()}")


if __name__ == "__main__":
    main()
