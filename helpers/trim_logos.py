# /// script
# requires-python = ">=3.14"
# dependencies = ["pillow>=12"]
# ///
"""Crop transparent PNG borders. Run with: uv run helpers/trim_logos.py --help."""

import argparse
from pathlib import Path

from PIL import Image


BASE_DIR = Path(__file__).resolve().parent.parent


def trim_logo(source, destination):
    with Image.open(source) as image:
        if image.format != "PNG":
            raise ValueError(f"Not a PNG image: {source}")
        if getattr(image, "is_animated", False):
            raise ValueError(f"Animated PNGs are not supported: {source}")
        bounds = image.convert("RGBA").getchannel("A").getbbox()
        original_size = image.size
        if bounds is None:
            return original_size, original_size, "fully transparent; skipped"
        cropped = image.crop(bounds)
        if source.resolve() != destination.resolve() or cropped.size != image.size:
            destination.parent.mkdir(parents=True, exist_ok=True)
            cropped.save(destination, format="PNG")
        return original_size, cropped.size, "trimmed" if cropped.size != image.size else "unchanged"


def main():
    parser = argparse.ArgumentParser(description="Crop fully transparent borders without resizing visible pixels.")
    parser.add_argument("files", nargs="*", type=Path, help="PNG paths; defaults to all PNGs in logos/.")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--output-dir", type=Path, default=BASE_DIR / "trimmed_logos", help="Copy destination (default: trimmed_logos/).")
    output.add_argument("--in-place", action="store_true", help="Overwrite originals instead of saving copies.")
    args = parser.parse_args()
    sources = args.files or sorted(path for path in (BASE_DIR / "logos").iterdir() if path.is_file() and path.suffix.lower() == ".png")
    destinations = [source if args.in_place else args.output_dir / source.name for source in sources]
    if len({path.resolve() for path in destinations}) != len(destinations):
        parser.error("Multiple inputs have the same destination; process them separately.")
    for source, destination in zip(sources, destinations):
        if not args.in_place and (destination.exists() or source.resolve() == destination.resolve()):
            parser.error(f"Refusing to overwrite {destination}; choose another output directory or use --in-place.")
    failed = False
    for source, destination in zip(sources, destinations):
        try:
            before, after, status = trim_logo(source, destination)
            print(f"{source.name}: {before[0]}x{before[1]} -> {after[0]}x{after[1]} ({status})")
        except (OSError, ValueError) as error:
            print(f"Error: {source}: {error}")
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())