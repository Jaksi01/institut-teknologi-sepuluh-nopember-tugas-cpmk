"""Run inpainting methods with a supplied mask or a generated square mask."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import cv2
import numpy as np


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, type=Path, help="Path to the original image")
    parser.add_argument("--mask", type=Path, help="Optional mask image; white/nonzero pixels are missing")
    parser.add_argument("--mask-percent", nargs="+", type=int, choices=(10, 25, 40), default=[10, 25, 40],
                        help="Generated mask areas when --mask is omitted (default: 10 25 40)")
    parser.add_argument("--method", nargs="+", choices=("telea", "navier_stokes", "lama"), default=["telea"],
                        help="One or more methods, for example: --method telea navier_stokes lama")
    parser.add_argument("--radius", type=float, default=3.0, help="Inpaint radius for Telea or Navier-Stokes")
    parser.add_argument("--lama-max-side", type=int, default=1024, help="Resize LaMa input so its longest side is at most this many pixels")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto", help="LaMa device; auto uses CUDA when available")
    parser.add_argument("--output", type=Path, default=Path("demo_result.png"))
    args = parser.parse_args()

    image = cv2.imread(str(args.image), cv2.IMREAD_COLOR)
    if image is None:
        raise SystemExit(f"Tidak bisa membaca citra: {args.image}")
    masks: list[tuple[int | None, np.ndarray]] = []
    if args.mask is None:
        height, width = image.shape[:2]
        for percent in dict.fromkeys(args.mask_percent):
            side = min(round(math.sqrt((percent / 100) * height * width)), height, width)
            x0, y0 = (width - side) // 2, (height - side) // 2
            generated = np.zeros((height, width), dtype=np.uint8)
            generated[y0:y0 + side, x0:x0 + side] = 255
            masks.append((percent, generated))
            print(f"Mask persegi {percent}% dibuat otomatis di tengah ({side}x{side} px).")
    else:
        mask = cv2.imread(str(args.mask), cv2.IMREAD_GRAYSCALE)
        if mask is None:
            raise SystemExit(f"Tidak bisa membaca mask: {args.mask}")
        if mask.shape != image.shape[:2]:
            raise SystemExit(f"Ukuran mask {mask.shape[1]}x{mask.shape[0]} harus sama dengan citra {image.shape[1]}x{image.shape[0]}")
        if not np.any(mask):
            raise SystemExit("Mask kosong: tandai area yang ingin diisi dengan piksel putih atau nonzero.")
        masks.append((None, mask))
    if args.lama_max_side < 256:
        raise SystemExit("lama-max-side harus minimal 256 piksel.")
    if args.mask is None:
        for percent, generated in masks:
            mask_path = args.output.with_name(f"{args.output.stem}_mask_{percent}.png")
            mask_path.parent.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(mask_path), generated)
            print(f"Mask tersimpan: {mask_path.resolve()}")

    lama = None
    if "lama" in args.method:
        try:
            import torch
            from PIL import Image
            from simple_lama_inpainting import SimpleLama
        except ImportError as exc:
            raise SystemExit("LaMa belum terpasang. Jalankan: python -m pip install simple-lama-inpainting") from exc
        if args.device == "cuda" and not torch.cuda.is_available():
            raise SystemExit("CUDA diminta, tetapi GPU CUDA tidak tersedia. Pilih --device auto atau --device cpu.")
        lama_device = torch.device("cuda" if args.device == "cuda" or (args.device == "auto" and torch.cuda.is_available()) else "cpu")

        original_jit_load = torch.jit.load

        def load_jit_on_cpu(*load_args, **load_kwargs):
            load_kwargs.setdefault("map_location", torch.device("cpu"))
            return original_jit_load(*load_args, **load_kwargs)

        torch.jit.load = load_jit_on_cpu
        try:
            lama = SimpleLama(device=lama_device)
        finally:
            torch.jit.load = original_jit_load

    for percent, mask in masks:
        binary_mask = np.where(mask > 0, 255, 0).astype(np.uint8)
        for method in args.method:
            if method == "telea":
                result = cv2.inpaint(image, binary_mask, args.radius, cv2.INPAINT_TELEA)
            elif method == "navier_stokes":
                result = cv2.inpaint(image, binary_mask, args.radius, cv2.INPAINT_NS)
            else:
                assert lama is not None
                from PIL import Image

                height, width = image.shape[:2]
                scale = min(1.0, args.lama_max_side / max(height, width))
                small_size = (max(1, round(width * scale)), max(1, round(height * scale)))
                rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                if scale < 1.0:
                    rgb = cv2.resize(rgb, small_size, interpolation=cv2.INTER_AREA)
                    small_mask = cv2.resize(binary_mask, small_size, interpolation=cv2.INTER_NEAREST)
                else:
                    small_mask = binary_mask
                pil_image = Image.fromarray(rgb)
                pil_mask = Image.fromarray(small_mask, mode="L")
                lama_result = lama(pil_image, pil_mask)
                result_rgb = np.asarray(lama_result.convert("RGB"))
                if result_rgb.shape[:2] != (height, width):
                    result_rgb = cv2.resize(result_rgb, (width, height), interpolation=cv2.INTER_CUBIC)
                result = cv2.cvtColor(result_rgb, cv2.COLOR_RGB2BGR)

            if args.mask is None:
                output_path = args.output.with_name(f"{args.output.stem}_m{percent}_{method}{args.output.suffix or '.png'}")
            elif len(args.method) == 1:
                output_path = args.output
            else:
                output_path = args.output.with_name(f"{args.output.stem}_{method}{args.output.suffix or '.png'}")
            output_path.parent.mkdir(parents=True, exist_ok=True)
            if not cv2.imwrite(str(output_path), result):
                raise SystemExit(f"Gagal menyimpan hasil ke: {output_path}")
            print(f"Selesai: mask {percent if percent is not None else 'manual'}; {method}; radius {args.radius}px; device {args.device}; hasil: {output_path.resolve()}")


if __name__ == "__main__":
    main()
