"""Add missing full-image and mask-crop LPIPS values without rerunning inpainting."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import cv2
import lpips
import torch

from run_all import lpips_distance


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--results-dir", type=Path, default=Path("outputs/inpainting"))
    parser.add_argument("--metrics", type=Path, default=Path("outputs/inpainting/metrics.csv"))
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--size", type=int, default=256)
    args = parser.parse_args()
    if args.size < 64:
        raise SystemExit("LPIPS size harus minimal 64 piksel.")
    if args.device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("CUDA diminta tetapi tidak tersedia.")
    device = torch.device("cuda" if args.device == "cuda" or (args.device == "auto" and torch.cuda.is_available()) else "cpu")
    model = lpips.LPIPS(net="alex", version="0.1").to(device).eval()

    with args.metrics.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
        fields = list(rows[0])
    for name in ("lpips_full", "lpips_mask"):
        if name not in fields:
            fields.append(name)

    image_cache: dict[str, object] = {}
    for index, row in enumerate(rows, start=1):
        source_path = args.input_dir / row["image"]
        source = image_cache.get(row["image"])
        if source is None:
            source = cv2.imread(str(source_path), cv2.IMREAD_COLOR)
            if source is None:
                raise SystemExit(f"Citra sumber tidak bisa dibaca: {source_path}")
            image_cache[row["image"]] = source
        pct = int(row["mask_area_percent"])
        sample = args.results_dir / source_path.stem / f"mask_{pct:02d}pct"
        result_path = sample / f"{row['method']}.png"
        mask_path = sample / "mask.png"
        result = cv2.imread(str(result_path), cv2.IMREAD_COLOR)
        mask = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)
        if result is None or mask is None:
            raise SystemExit(f"Hasil/mask belum ditemukan untuk {row['image']} {pct}% {row['method']}")
        full, hole = lpips_distance(source, result, mask, model, torch, device, args.size)
        row["lpips_full"] = f"{full:.6f}"
        row["lpips_mask"] = f"{hole:.6f}"
        if index % 12 == 0 or index == len(rows):
            print(f"LPIPS selesai: {index}/{len(rows)}")

    with args.metrics.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"LPIPS ({str(device).upper()}, {args.size}x{args.size}) ditambahkan ke {args.metrics.resolve()}")


if __name__ == "__main__":
    main()
