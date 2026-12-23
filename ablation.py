"""Ablate the OpenCV inpainting radius at four or more values."""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

from run_all import IMAGE_EXTS, RATIOS, image_metrics, square_mask


def save_chart(rows: list[dict[str, object]], metric: str, ylabel: str, path: Path, radii: list[float]) -> None:
    width, height = 900, 560
    left, right, top, bottom = 105, 45, 65, 85
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    plot_w, plot_h = width - left - right, height - top - bottom
    series = []
    for method, color in (("telea", "#1f77b4"), ("navier_stokes", "#d62728")):
        values = []
        for radius in radii:
            scores = [float(row[metric]) for row in rows if row["method"] == method and float(row["radius_px"]) == float(radius)]
            values.append(sum(scores) / len(scores) if scores else 0.0)
        series.append((method.replace("_", " ").title(), color, values))
    all_values = [value for _, _, values in series for value in values]
    ymin, ymax = min(all_values), max(all_values)
    if ymax == ymin:
        ymax = ymin + 1.0
    pad = (ymax - ymin) * 0.12
    ymin, ymax = ymin - pad, ymax + pad
    draw.text((left, 22), f"Ablation radius — rerata {ylabel.lower()}", fill="black", font=font)
    for tick in range(5):
        yvalue = ymin + (ymax - ymin) * tick / 4
        y = top + plot_h - round(plot_h * tick / 4)
        draw.line((left, y, width - right, y), fill="#dddddd", width=1)
        draw.text((8, y - 6), f"{yvalue:.3f}", fill="#333333", font=font)
    draw.line((left, top, left, top + plot_h), fill="black", width=2)
    draw.line((left, top + plot_h, width - right, top + plot_h), fill="black", width=2)
    xs = [left + round(plot_w * i / max(1, len(radii) - 1)) for i in range(len(radii))]
    for x, radius in zip(xs, radii):
        draw.text((x - 12, top + plot_h + 15), f"{radius:g}", fill="black", font=font)
    for index, (name, color, values) in enumerate(series):
        points = []
        for x, value in zip(xs, values):
            y = top + plot_h - round((value - ymin) / (ymax - ymin) * plot_h)
            points.append((x, y))
        if len(points) > 1:
            draw.line(points, fill=color, width=4)
        for point in points:
            x, y = point
            draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill=color)
        legend_x = width - right - 175
        legend_y = top + 8 + index * 25
        draw.line((legend_x, legend_y + 6, legend_x + 24, legend_y + 6), fill=color, width=4)
        draw.text((legend_x + 32, legend_y), name, fill="black", font=font)
    draw.text((left + plot_w // 2 - 85, height - 30), "Inpaint radius (piksel)", fill="black", font=font)
    image.save(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/ablation"))
    parser.add_argument("--radii", type=float, nargs="+", default=[1, 3, 5, 7], help="At least four radius values in pixels")
    parser.add_argument("--images", nargs="*", help="Optional photo names; default runs all original photos")
    parser.add_argument("--center-x", type=float, default=0.5)
    parser.add_argument("--center-y", type=float, default=0.5)
    args = parser.parse_args()
    if len(set(args.radii)) < 4:
        raise SystemExit("Ablation memerlukan minimal empat nilai radius yang berbeda.")
    if not args.input_dir.is_dir():
        raise SystemExit(f"Folder input tidak ditemukan: {args.input_dir.resolve()}")

    requested = set(args.images or [])
    images = sorted(
        p for p in args.input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS
        and "_bukti" not in p.stem.lower() and not p.stem.lower().startswith("ext_")
        and (not requested or p.name in requested or p.stem in requested)
    )
    if not images:
        raise SystemExit("Tidak ada foto utama yang cocok dengan pilihan input.")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    for path in images:
        original = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if original is None:
            print(f"Lewati file yang tidak bisa dibaca: {path.name}")
            continue
        height, width = original.shape[:2]
        for ratio in RATIOS:
            pct = int(round(ratio * 100))
            mask = square_mask(height, width, ratio, args.center_x, args.center_y)
            for method_name, flag in (("telea", cv2.INPAINT_TELEA), ("navier_stokes", cv2.INPAINT_NS)):
                for radius in args.radii:
                    out_dir = args.output_dir / path.stem / f"mask_{pct:02d}pct" / method_name
                    out_dir.mkdir(parents=True, exist_ok=True)
                    started = time.perf_counter()
                    result = cv2.inpaint(original, mask, float(radius), flag)
                    elapsed = time.perf_counter() - started
                    out_name = f"radius_{radius:g}.png"
                    cv2.imwrite(str(out_dir / out_name), result)
                    fp, fs, hp, hs = image_metrics(original, result, mask)
                    rows.append({
                        "image": path.name, "mask_area_percent": pct, "method": method_name,
                        "radius_px": radius, "device": "CPU", "seconds": round(elapsed, 4),
                        "psnr_full_db": round(fp, 4), "ssim_full": round(fs, 6),
                        "psnr_mask_db": round(hp, 4), "ssim_mask": round(hs, 6),
                    })
        print(f"Ablation selesai: {path.name}")

    csv_path = args.output_dir / "ablation_metrics.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for metric, label, filename in (
        ("psnr_mask_db", "PSNR pada area mask (dB)", "ablation_psnr_mask.png"),
        ("ssim_mask", "SSIM pada area mask", "ablation_ssim_mask.png"),
    ):
        save_chart(rows, metric, label, args.output_dir / filename, args.radii)
    print(f"Metrik ablation tersimpan di: {csv_path.resolve()}")


if __name__ == "__main__":
    main()
