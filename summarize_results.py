"""Create objective mean-metric tables from the completed experiment CSV files."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


MAIN_METRICS = (
    "psnr_full_db", "ssim_full", "lpips_full",
    "psnr_mask_db", "ssim_mask", "lpips_mask", "seconds",
)


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise SystemExit(f"CSV tidak ditemukan: {path}")
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else float("nan")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main-csv", type=Path, default=Path("outputs/inpainting/metrics.csv"))
    parser.add_argument("--ablation-csv", type=Path, default=Path("outputs/ablation/ablation_metrics.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    main_rows = read_csv(args.main_csv)
    ablation_rows = read_csv(args.ablation_csv)

    main_groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in main_rows:
        main_groups[(row["mask_area_percent"], row["method"])].append(row)
    main_fields = ["mask_area_percent", "method", "n_images"] + list(MAIN_METRICS)
    main_summary = []
    for (pct, method), rows in sorted(main_groups.items(), key=lambda item: (int(item[0][0]), item[0][1])):
        summary: dict[str, object] = {"mask_area_percent": pct, "method": method, "n_images": len(rows)}
        for metric in MAIN_METRICS:
            summary[metric] = round(mean([float(row[metric]) for row in rows]), 6)
        main_summary.append(summary)

    ablation_groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in ablation_rows:
        ablation_groups[(row["method"], row["radius_px"])].append(row)
    ablation_fields = ["method", "radius_px", "n_cases", "mean_psnr_mask_db", "mean_ssim_mask"]
    ablation_summary = []
    for (method, radius), rows in sorted(ablation_groups.items(), key=lambda item: (item[0][0], float(item[0][1]))):
        ablation_summary.append({
            "method": method, "radius_px": radius, "n_cases": len(rows),
            "mean_psnr_mask_db": round(mean([float(row["psnr_mask_db"]) for row in rows]), 6),
            "mean_ssim_mask": round(mean([float(row["ssim_mask"]) for row in rows]), 6),
        })

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for filename, fields, rows in (
        ("summary_main.csv", main_fields, main_summary),
        ("summary_ablation.csv", ablation_fields, ablation_summary),
    ):
        with (args.output_dir / filename).open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    with (args.output_dir / "RESULTS_SUMMARY.md").open("w", encoding="utf-8") as file:
        file.write("# Rekap metrik eksperimen\n\n")
        file.write("Angka berikut adalah rerata lintas foto pada setiap kondisi. PSNR/SSIM lebih tinggi menunjukkan kemiripan lebih besar; LPIPS lebih rendah menunjukkan jarak perseptual lebih kecil. Interpretasi visual dan kesimpulan akhir ditulis mahasiswa.\n\n")
        file.write("## Perbandingan utama\n\n")
        file.write("| Mask (%) | Metode | n foto | PSNR penuh | SSIM penuh | LPIPS penuh | PSNR mask | SSIM mask | LPIPS mask | Waktu (s) |\n|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|\n")
        for row in main_summary:
            file.write("| {mask_area_percent} | {method} | {n_images} | {psnr_full_db} | {ssim_full} | {lpips_full} | {psnr_mask_db} | {ssim_mask} | {lpips_mask} | {seconds} |\n".format(**row))
        file.write("\n## Ablation radius\n\n")
        file.write("| Metode | Radius (px) | n kasus | Rerata PSNR mask | Rerata SSIM mask |\n|---|---:|---:|---:|---:|\n")
        for row in ablation_summary:
            file.write("| {method} | {radius_px} | {n_cases} | {mean_psnr_mask_db} | {mean_ssim_mask} |\n".format(**row))
    print(f"Rekap ditulis ke {args.output_dir.resolve()}: summary_main.csv, summary_ablation.csv, RESULTS_SUMMARY.md")


if __name__ == "__main__":
    main()
