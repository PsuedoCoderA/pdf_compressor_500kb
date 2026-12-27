"""Rasterize and compress a PDF to a requested maximum size."""

from __future__ import annotations

import argparse
import io
import os
import sys
import tempfile
from pathlib import Path

import pymupdf
from PIL import Image

# Each attempt lowers both rendered resolution and JPEG quality. If the last
# attempt is still over the limit, no oversized output is published.
SETTINGS = (
    (1.0, 50),
    (0.8, 40),
    (0.7, 30),
    (0.5, 25),
    (0.4, 20),
    (0.3, 15),
    (0.2, 10),
    (0.1, 8),
    (0.05, 5),
)


def build_output_path(
    input_path: str | Path,
    target_kb: float,
    output_directory: str | Path | None = None,
) -> Path:
    """Build the standard output path in Downloads or a chosen folder."""
    source = Path(input_path)
    directory = (
        Path(output_directory).expanduser()
        if output_directory is not None
        else Path.home() / "Downloads"
    )
    target_label = f"{target_kb:g}"
    return directory / f"{source.stem}_compressed_{target_label}kb.pdf"


def compress_pdf(
    input_path: str | Path,
    output_path: str | Path,
    target_kb: float = 500,
) -> bool:
    """Save a flattened PDF only if it is at or below ``target_kb``."""
    source = Path(input_path).expanduser().resolve()
    destination = Path(output_path).expanduser().resolve()

    if not source.is_file():
        raise FileNotFoundError(f"Input PDF not found: {source}")
    if source == destination:
        raise ValueError("Input and output paths must be different")
    if target_kb <= 0:
        raise ValueError("target_kb must be greater than zero")

    destination.parent.mkdir(parents=True, exist_ok=True)
    target_bytes = target_kb * 1024
    fd, candidate_name = tempfile.mkstemp(
        prefix=f".{destination.stem}_",
        suffix=".pdf",
        dir=destination.parent,
    )
    os.close(fd)
    candidate = Path(candidate_name)
    candidate.unlink()

    try:
        with pymupdf.open(source) as doc:
            for zoom, quality in SETTINGS:
                with pymupdf.open() as compressed_doc:
                    matrix = pymupdf.Matrix(zoom, zoom)
                    for page in doc:
                        pixmap = page.get_pixmap(
                            matrix=matrix,
                            colorspace=pymupdf.csRGB,
                        )
                        image = Image.frombytes(
                            "RGB",
                            (pixmap.width, pixmap.height),
                            pixmap.samples,
                        )
                        buffer = io.BytesIO()
                        image.save(
                            buffer,
                            format="JPEG",
                            quality=quality,
                            optimize=True,
                        )

                        output_page = compressed_doc.new_page(
                            width=page.rect.width,
                            height=page.rect.height,
                        )
                        output_page.insert_image(
                            output_page.rect,
                            stream=buffer.getvalue(),
                        )

                    metadata = {
                        key: value
                        for key, value in doc.metadata.items()
                        if isinstance(value, str)
                    }
                    if metadata:
                        compressed_doc.set_metadata(metadata)
                    compressed_doc.save(candidate, garbage=4, deflate=True)

                size_bytes = candidate.stat().st_size
                size_kb = size_bytes / 1024
                print(
                    f"Zoom {zoom:g}, JPEG quality {quality} -> "
                    f"{size_kb:.2f} KB"
                )

                if size_bytes <= target_bytes:
                    os.replace(candidate, destination)
                    final_size_kb = destination.stat().st_size / 1024
                    if final_size_kb > target_kb:
                        destination.unlink(missing_ok=True)
                        raise RuntimeError(
                            "Output exceeded the requested size after saving; "
                            "the oversized file was removed."
                        )
                    print(
                        f"Success: {destination} "
                        f"({final_size_kb:.2f} KB <= {target_kb:g} KB)"
                    )
                    print(
                        "Note: Pages are flattened images; text is not "
                        "selectable/searchable and interactive PDF content "
                        "is not preserved."
                    )
                    return True

                candidate.unlink()

        print(
            f"Could not meet the {target_kb:g} KB limit. "
            "No output PDF was created; the original was left unchanged."
        )
        return False
    finally:
        candidate.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_pdf", type=Path, help="PDF file to compress")
    parser.add_argument(
        "--target-kb",
        type=float,
        default=500,
        help="Maximum output size in KB (default: 500)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output base path; the compression target is appended to its name",
    )
    args = parser.parse_args()

    target_label = f"{args.target_kb:g}"
    if args.output:
        output_suffix = args.output.suffix or ".pdf"
        output_path = args.output.with_name(
            f"{args.output.stem}_compressed_{target_label}kb{output_suffix}"
        )
    else:
        output_path = build_output_path(args.input_pdf, args.target_kb)

    try:
        success = compress_pdf(args.input_pdf, output_path, args.target_kb)
    except (FileNotFoundError, ValueError, OSError, RuntimeError, pymupdf.FileDataError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0 if success else 2


if __name__ == "__main__":
    raise SystemExit(main())
