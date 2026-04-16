#!/usr/bin/env python3

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError as exc:  # pragma: no cover
    Image = None
    IMPORT_ERROR = exc
else:
    IMPORT_ERROR = None


SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".bmp",
    ".tif",
    ".tiff",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create lower-resolution thumbnail copies for selected images."
    )
    parser.add_argument("input_dir", help="Source folder that contains the images.")
    parser.add_argument("output_dir", help="Destination folder for thumbnails.")
    parser.add_argument(
        "files",
        nargs="*",
        help=(
            "Selected files relative to input_dir. Example: a.jpg sub/01.png. "
            "If omitted, use --all to process every image in the folder."
        ),
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Process all supported image files under input_dir recursively.",
    )
    parser.add_argument(
        "--max-width",
        type=int,
        default=512,
        help="Maximum output width. Default: 512.",
    )
    parser.add_argument(
        "--max-height",
        type=int,
        default=512,
        help="Maximum output height. Default: 512.",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=85,
        help="JPEG/WebP quality from 1 to 95. Default: 85.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing files in output_dir.",
    )
    return parser.parse_args()


def validate_args(args: argparse.Namespace) -> None:
    if Image is None:
        raise RuntimeError(
            "Pillow is not installed. Run: python3 -m pip install Pillow"
        ) from IMPORT_ERROR

    if args.max_width <= 0 or args.max_height <= 0:
        raise ValueError("--max-width and --max-height must be positive integers.")

    if not 1 <= args.quality <= 95:
        raise ValueError("--quality must be between 1 and 95.")

    if args.all and args.files:
        raise ValueError("Use either explicit files or --all, not both.")

    if not args.all and not args.files:
        raise ValueError("Provide selected files, or use --all.")


def is_supported_image(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS


def collect_files(input_dir: Path, args: argparse.Namespace) -> list[Path]:
    if args.all:
        return sorted(
            path
            for path in input_dir.rglob("*")
            if is_supported_image(path) and not any(part.startswith(".") for part in path.parts)
        )

    selected_files: list[Path] = []
    for raw_path in args.files:
        candidate = (input_dir / raw_path).resolve()

        try:
            candidate.relative_to(input_dir)
        except ValueError as exc:
            raise ValueError(f"File is outside input_dir: {raw_path}") from exc

        if not candidate.exists():
            raise FileNotFoundError(f"File does not exist: {raw_path}")
        if not is_supported_image(candidate):
            raise ValueError(f"Unsupported image file: {raw_path}")

        selected_files.append(candidate)

    return selected_files


def build_output_path(input_dir: Path, output_dir: Path, source_path: Path) -> Path:
    relative_path = source_path.relative_to(input_dir)
    return output_dir / relative_path


def save_thumbnail(
    source_path: Path,
    output_path: Path,
    max_width: int,
    max_height: int,
    quality: int,
    overwrite: bool,
) -> None:
    if output_path.exists() and not overwrite:
        raise FileExistsError(f"Output file already exists: {output_path}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(source_path) as image:
        resized = image.copy()
        resized.thumbnail((max_width, max_height))

        save_kwargs: dict[str, int | bool] = {}
        output_suffix = output_path.suffix.lower()
        if output_suffix in {".jpg", ".jpeg", ".webp"}:
            save_kwargs["quality"] = quality
        if output_suffix in {".jpg", ".jpeg"} and resized.mode in {"RGBA", "LA", "P"}:
            resized = resized.convert("RGB")
        if output_suffix == ".png":
            save_kwargs["optimize"] = True

        resized.save(output_path, **save_kwargs)


def main() -> int:
    args = parse_args()

    try:
        validate_args(args)
        input_dir = Path(args.input_dir).expanduser().resolve()
        output_dir = Path(args.output_dir).expanduser().resolve()

        if not input_dir.exists():
            raise FileNotFoundError(f"Input directory does not exist: {input_dir}")
        if not input_dir.is_dir():
            raise NotADirectoryError(f"Input path is not a directory: {input_dir}")

        files = collect_files(input_dir, args)
        if not files:
            raise ValueError("No matching image files found.")

        for source_path in files:
            output_path = build_output_path(input_dir, output_dir, source_path)
            save_thumbnail(
                source_path=source_path,
                output_path=output_path,
                max_width=args.max_width,
                max_height=args.max_height,
                quality=args.quality,
                overwrite=args.overwrite,
            )
            print(f"{source_path.relative_to(input_dir)} -> {output_path}")
    except Exception as exc:
        print(f"Thumbnail generation failed: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
