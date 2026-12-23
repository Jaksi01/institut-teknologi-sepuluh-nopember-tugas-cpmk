"""Build blinded preference sheets for the five-person realism survey."""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--results-dir", type=Path, default=Path("outputs/inpainting"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/survey"))
    parser.add_argument("--images", nargs="+", default=["foto7", "foto8", "foto10"], help="Photo names or stems")
    parser.add_argument("--percentages", type=int, nargs="+", default=[10, 25, 40])
    parser.add_argument("--cases", nargs="+", metavar="PHOTO:PERCENT", help="Explicit cases such as foto2:10 foto8:25")
    parser.add_argument("--seed", type=int, default=234503)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    key_rows = []
    rng = random.Random(args.seed)
    font = ImageFont.load_default()
    if args.cases:
        cases = []
        for value in args.cases:
            try:
                source_name, percentage = value.rsplit(":", 1)
                pct = int(percentage)
            except (ValueError, TypeError) as exc:
                raise SystemExit(f"Kasus tidak valid: {value}. Format yang benar: foto2:10") from exc
            if pct not in (10, 25, 40):
                raise SystemExit(f"Persentase harus 10, 25, atau 40: {value}")
            cases.append((source_name, pct))
    else:
        cases = [(source_name, pct) for source_name in args.images for pct in args.percentages]

    for source_name, pct in cases:
        source = args.input_dir / source_name
        if not source.exists():
            stem = Path(source_name).stem
            matches = sorted(p for p in args.input_dir.iterdir() if p.is_file() and p.stem == stem and p.suffix.lower() in {".jpg", ".jpeg", ".png"})
            if matches:
                source = matches[0]
        if not source.exists():
            print(f"Lewati foto tidak ditemukan: {source}")
            continue
        sample = args.results_dir / source.stem / f"mask_{pct:02d}pct"
        paths = {name: sample / f"{name}.png" for name in ("telea", "navier_stokes", "lama")}
        if not all(path.exists() for path in paths.values()):
            print(f"Lewati hasil yang belum lengkap: {source.name}, mask {pct}%")
            continue
        order = ["telea", "navier_stokes", "lama"]
        rng.shuffle(order)
        labels = ["A", "B", "C"]
        case_id = f"{source.stem}_m{pct:02d}"
        ref = Image.open(source).convert("RGB")
        damaged_path = sample / "input_masked.png"
        damaged = Image.open(damaged_path).convert("RGB")
        panels = [("Acuan asli", ref), ("Foto dengan area tertutup", damaged)]
        for label, method in zip(labels, order):
            panels.append((f"Hasil {label}", Image.open(paths[method]).convert("RGB")))
            key_rows.append({"case_id": case_id, "choice_label": label, "method": method})

        tile_w, tile_h, header_h, gap = 360, 300, 36, 12
        canvas = Image.new("RGB", (len(panels) * tile_w + (len(panels) + 1) * gap, tile_h + header_h + 2 * gap), "white")
        draw = ImageDraw.Draw(canvas)
        for index, (label, image) in enumerate(panels):
            tile = image.copy()
            tile.thumbnail((tile_w, tile_h), Image.Resampling.LANCZOS)
            x = gap + index * (tile_w + gap)
            draw.text((x, gap), label, fill="black", font=font)
            canvas.paste(tile, (x, gap + header_h))
        canvas.save(args.output_dir / f"{case_id}.png")

    key_path = args.output_dir / "survey_key_private.csv"
    with key_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["case_id", "choice_label", "method"])
        writer.writeheader()
        writer.writerows(key_rows)
    with (args.output_dir / "survey_responses.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["respondent_id", "case_id", "most_realistic_choice_A_B_C", "optional_comment"])
        writer.writeheader()
    print(f"Lembar survei: {len(set(row['case_id'] for row in key_rows))}; kunci privat: {key_path.resolve()}")


if __name__ == "__main__":
    main()
