"""Build side-by-side comparison grids and mask-region zooms from run_all outputs."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


LABELS = (
    ("Foto asli", "original"),
    ("Masukan bermask", "input_masked.png"),
    ("Telea", "telea.png"),
    ("Navier–Stokes", "navier_stokes.png"),
    ("LaMa", "lama.png"),
)


def load_font(size: int) -> ImageFont.ImageFont:
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--results-dir", type=Path, default=Path("outputs/inpainting"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/visuals"))
    parser.add_argument("--images", nargs="*", help="Optional photo names or stems; default builds all")
    parser.add_argument("--percentages", type=int, nargs="+", default=[10, 25, 40])
    args = parser.parse_args()
    requested = set(args.images or [])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    made = 0

    originals = sorted(
        p for p in args.input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"}
        and "_bukti" not in p.stem.lower() and not p.stem.lower().startswith("ext_")
        and (not requested or p.name in requested or p.stem in requested)
    )
    for source in originals:
        original = Image.open(source).convert("RGB")
        for pct in args.percentages:
            sample = args.results_dir / source.stem / f"mask_{pct:02d}pct"
            mask_path = sample / "mask.png"
            if not mask_path.exists():
                print(f"Lewati {source.name} mask {pct}%: hasil tidak ditemukan")
                continue
            panels: list[tuple[str, Image.Image]] = [(LABELS[0][0], original)]
            for label, filename in LABELS[1:]:
                path = sample / filename
                if path.exists():
                    panels.append((label, Image.open(path).convert("RGB")))
            if len(panels) < 3:
                print(f"Lewati {source.name} mask {pct}%: hasil metode kurang lengkap")
                continue
            mask = Image.open(mask_path).convert("L")
            scale_w, scale_h = 360, 290
            header_h, gap = 38, 12
            grid = Image.new("RGB", (len(panels) * scale_w + (len(panels) + 1) * gap, scale_h + header_h + 2 * gap), "white")
            draw = ImageDraw.Draw(grid)
            font = load_font(20)
            for index, (label, image) in enumerate(panels):
                tile = image.copy()
                tile.thumbnail((scale_w, scale_h), Image.Resampling.LANCZOS)
                x = gap + index * (scale_w + gap)
                draw.text((x, gap), label, fill="black", font=font)
                grid.paste(tile, (x, gap + header_h))
            grid_path = args.output_dir / f"{source.stem}_mask_{pct:02d}_grid.png"
            grid.save(grid_path)

            bbox = mask.getbbox()
            if bbox:
                x0, y0, x1, y1 = bbox
                margin = max(24, int(max(x1 - x0, y1 - y0) * 0.35))
                crop_box = (max(0, x0 - margin), max(0, y0 - margin), min(original.width, x1 + margin), min(original.height, y1 + margin))
                zoom_w, zoom_h = 520, 420
                zoom = Image.new("RGB", (len(panels) * zoom_w + (len(panels) + 1) * gap, zoom_h + header_h + 2 * gap), "white")
                zoom_draw = ImageDraw.Draw(zoom)
                for index, (label, image) in enumerate(panels):
                    tile = image.crop(crop_box)
                    tile.thumbnail((zoom_w, zoom_h), Image.Resampling.LANCZOS)
                    x = gap + index * (zoom_w + gap)
                    zoom_draw.text((x, gap), label, fill="black", font=font)
                    zoom.paste(tile, (x, gap + header_h))
                zoom.save(args.output_dir / f"{source.stem}_mask_{pct:02d}_zoom.png")
            made += 1
    print(f"Selesai membuat {made} grid; folder: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
