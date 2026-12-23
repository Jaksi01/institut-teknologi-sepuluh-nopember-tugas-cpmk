"""Create square masks and compare Telea, Navier-Stokes, and LaMa inpainting."""

from __future__ import annotations

import argparse
import csv
import math
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from skimage.metrics import peak_signal_noise_ratio, structural_similarity


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"}
RATIOS = (0.10, 0.25, 0.40)


def square_mask(height: int, width: int, ratio: float, cx: float, cy: float) -> np.ndarray:
    """Return a binary mask whose square area is approximately ratio of the image."""
    if not (0.0 <= cx <= 1.0 and 0.0 <= cy <= 1.0):
        raise ValueError("center-x and center-y must be in [0, 1]")
    side = min(round(math.sqrt(ratio * height * width)), height, width)
    x0 = min(max(round(cx * width - side / 2), 0), width - side)
    y0 = min(max(round(cy * height - side / 2), 0), height - side)
    mask = np.zeros((height, width), dtype=np.uint8)
    mask[y0 : y0 + side, x0 : x0 + side] = 255
    return mask


def image_metrics(reference: np.ndarray, result: np.ndarray, mask: np.ndarray) -> tuple[float, float, float, float]:
    ref_rgb = cv2.cvtColor(reference, cv2.COLOR_BGR2RGB)
    out_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
    full_psnr = float(peak_signal_noise_ratio(ref_rgb, out_rgb, data_range=255))
    full_ssim = float(structural_similarity(ref_rgb, out_rgb, channel_axis=2, data_range=255))
    region = mask > 0
    ref_hole, out_hole = reference[region], result[region]
    mse = float(np.mean((ref_hole.astype(np.float32) - out_hole.astype(np.float32)) ** 2))
    hole_psnr = float("inf") if mse == 0 else float(10 * np.log10((255.0**2) / mse))
    # SSIM is calculated on the full images, then averaged only over masked pixels.
    ref_gray = cv2.cvtColor(reference, cv2.COLOR_BGR2GRAY)
    out_gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
    _, ssim_map = structural_similarity(ref_gray, out_gray, data_range=255, full=True)
    hole_ssim = float(ssim_map[region].mean())
    return full_psnr, full_ssim, hole_psnr, hole_ssim


def lpips_distance(reference: np.ndarray, result: np.ndarray, mask: np.ndarray, model, torch, device, size: int) -> tuple[float, float]:
    """AlexNet LPIPS on the full image and on the exact mask crop."""
    def tensor_pair(ref_bgr: np.ndarray, out_bgr: np.ndarray):
        ref_rgb = cv2.cvtColor(ref_bgr, cv2.COLOR_BGR2RGB)
        out_rgb = cv2.cvtColor(out_bgr, cv2.COLOR_BGR2RGB)
        ref_rgb = cv2.resize(ref_rgb, (size, size), interpolation=cv2.INTER_AREA)
        out_rgb = cv2.resize(out_rgb, (size, size), interpolation=cv2.INTER_AREA)
        ref_tensor = torch.from_numpy(ref_rgb.copy()).permute(2, 0, 1).unsqueeze(0).float().div(127.5).sub(1).to(device)
        out_tensor = torch.from_numpy(out_rgb.copy()).permute(2, 0, 1).unsqueeze(0).float().div(127.5).sub(1).to(device)
        return ref_tensor, out_tensor

    full_ref, full_out = tensor_pair(reference, result)
    ys, xs = np.where(mask > 0)
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1
    crop_ref, crop_out = tensor_pair(reference[y0:y1, x0:x1], result[y0:y1, x0:x1])
    with torch.inference_mode():
        full_value = float(model(full_ref, full_out).item())
        mask_value = float(model(crop_ref, crop_out).item())
    return full_value, mask_value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=Path("data/raw"), help="Folder containing original photos and *_bukti files")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/inpainting"))
    parser.add_argument("--center-x", type=float, default=0.5, help="Mask center as image-width fraction (0 to 1)")
    parser.add_argument("--center-y", type=float, default=0.5, help="Mask center as image-height fraction (0 to 1)")
    parser.add_argument("--lama-max-side", type=int, default=1024, help="Resize LaMa input so its longest side is at most this many pixels")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto", help="LaMa device; auto uses CUDA when available")
    parser.add_argument("--lpips-size", type=int, default=256, help="Evaluation resize for LPIPS")
    parser.add_argument("--skip-lama", action="store_true", help="Run only OpenCV baselines; LaMa is required for the final comparison")
    parser.add_argument("--main-only", action="store_true", help="Run only the three main methods; skip audit, ablation, visuals, and survey sheets")
    args = parser.parse_args()
    if args.lama_max_side < 256:
        raise SystemExit("lama-max-side harus minimal 256 piksel.")
    if args.lpips_size < 64:
        raise SystemExit("lpips-size harus minimal 64 piksel.")

    if not args.input_dir.is_dir():
        raise SystemExit(f"Folder input tidak ditemukan: {args.input_dir.resolve()}")
    images = sorted(
        p for p in args.input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS and "_bukti" not in p.stem.lower() and not p.stem.lower().startswith("ext_")
    )
    if not images:
        raise SystemExit(f"Tidak ada foto utama yang ditemukan di {args.input_dir.resolve()}")

    lama = None
    lama_device_name = "CPU"
    try:
        import lpips
        import torch
    except ImportError as exc:
        raise SystemExit("LPIPS belum terpasang. Jalankan: python -m pip install lpips") from exc
    if args.device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("CUDA diminta, tetapi GPU CUDA tidak tersedia. Pilih --device auto atau --device cpu.")
    metric_device = torch.device("cuda" if args.device == "cuda" or (args.device == "auto" and torch.cuda.is_available()) else "cpu")
    lpips_model = lpips.LPIPS(net="alex", version="0.1").to(metric_device).eval()
    print(f"LPIPS AlexNet device: {str(metric_device).upper()}; evaluasi pada {args.lpips_size}x{args.lpips_size}")
    if not args.skip_lama:
        try:
            from simple_lama_inpainting import SimpleLama
        except ImportError as exc:
            raise SystemExit("LaMa belum terpasang. Jalankan: pip install simple-lama-inpainting; atau gunakan --skip-lama untuk uji awal.") from exc
        lama_device = metric_device
        lama_device_name = str(lama_device).upper()
        # Some published TorchScript checkpoints contain CUDA-tagged tensors.
        # Loading with map_location keeps the checkpoint usable on CPU-only installs.
        original_jit_load = torch.jit.load

        def load_jit_on_cpu(*load_args, **load_kwargs):
            load_kwargs.setdefault("map_location", torch.device("cpu"))
            return original_jit_load(*load_args, **load_kwargs)

        torch.jit.load = load_jit_on_cpu
        try:
            lama = SimpleLama(device=lama_device)
        finally:
            torch.jit.load = original_jit_load

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    for path in images:
        original = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if original is None:
            print(f"Lewati file yang tidak bisa dibaca: {path.name}")
            continue
        h, w = original.shape[:2]
        for ratio in RATIOS:
            pct = int(round(ratio * 100))
            mask = square_mask(h, w, ratio, args.center_x, args.center_y)
            sample_dir = args.output_dir / path.stem / f"mask_{pct:02d}pct"
            sample_dir.mkdir(parents=True, exist_ok=True)
            damaged = original.copy()
            damaged[mask > 0] = 0
            cv2.imwrite(str(sample_dir / "mask.png"), mask)
            cv2.imwrite(str(sample_dir / "input_masked.png"), damaged)

            methods = [
                ("telea", lambda: cv2.inpaint(original, mask, 3, cv2.INPAINT_TELEA)),
                ("navier_stokes", lambda: cv2.inpaint(original, mask, 3, cv2.INPAINT_NS)),
            ]
            if lama is not None:
                def run_lama() -> np.ndarray:
                    rgb = cv2.cvtColor(original, cv2.COLOR_BGR2RGB)
                    scale = min(1.0, args.lama_max_side / max(h, w))
                    new_size = (max(1, round(w * scale)), max(1, round(h * scale)))
                    if scale < 1.0:
                        rgb_small = cv2.resize(rgb, new_size, interpolation=cv2.INTER_AREA)
                        mask_small = cv2.resize(mask, new_size, interpolation=cv2.INTER_NEAREST)
                    else:
                        rgb_small, mask_small = rgb, mask
                    out = lama(Image.fromarray(rgb_small), Image.fromarray(mask_small, mode="L"))
                    out_rgb = np.asarray(out.convert("RGB"))
                    if out_rgb.shape[:2] != (h, w):
                        out_rgb = cv2.resize(out_rgb, (w, h), interpolation=cv2.INTER_CUBIC)
                    return cv2.cvtColor(out_rgb, cv2.COLOR_RGB2BGR)
                methods.append(("lama", run_lama))

            for method_name, run_method in methods:
                started = time.perf_counter()
                result = run_method()
                elapsed = time.perf_counter() - started
                cv2.imwrite(str(sample_dir / f"{method_name}.png"), result)
                fp, fs, hp, hs = image_metrics(original, result, mask)
                lpips_full, lpips_mask = lpips_distance(original, result, mask, lpips_model, torch, metric_device, args.lpips_size)
                rows.append({
                    "image": path.name, "mask_area_percent": pct, "method": method_name,
                    "device": lama_device_name if method_name == "lama" else "CPU",
                    "lama_max_side_px": args.lama_max_side if method_name == "lama" else "",
                    "seconds": round(elapsed, 4), "psnr_full_db": round(fp, 4),
                    "ssim_full": round(fs, 6), "lpips_full": round(lpips_full, 6),
                    "psnr_mask_db": round(hp, 4), "ssim_mask": round(hs, 6), "lpips_mask": round(lpips_mask, 6),
                })
        print(f"Selesai: {path.name}")

    csv_path = args.output_dir / "metrics.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Hasil dan metrik tersimpan di: {args.output_dir.resolve()}")

    if not args.main_only:
        project_dir = Path(__file__).resolve().parent
        common = ["--input-dir", str(args.input_dir.resolve())]
        jobs = [
            [sys.executable, str(project_dir / "audit_data.py"), *common, "--output", str(args.output_dir.parent / "data_audit.csv")],
            [sys.executable, str(project_dir / "ablation.py"), *common, "--output-dir", str(args.output_dir.parent / "ablation"),
             "--images", "foto7.jpg", "foto8.jpg", "foto10.jpg"],
            [sys.executable, str(project_dir / "build_visuals.py"), *common, "--results-dir", str(args.output_dir.resolve()), "--output-dir", str(args.output_dir.parent / "visuals")],
            [sys.executable, str(project_dir / "build_survey.py"), *common, "--results-dir", str(args.output_dir.resolve()), "--output-dir", str(args.output_dir.parent / "survey")],
            [sys.executable, str(project_dir / "summarize_results.py"), "--main-csv", str(args.output_dir / "metrics.csv"),
             "--ablation-csv", str(args.output_dir.parent / "ablation" / "ablation_metrics.csv"),
             "--output-dir", str(args.output_dir.parent)],
        ]
        for job in jobs:
            subprocess.run(job, check=True)
        print("Reproduksi lengkap selesai: audit, ablation, grid/zoom, dan lembar survei tersedia.")


if __name__ == "__main__":
    main()
