#!/usr/bin/env python3

from pathlib import Path
import sys

try:
    import cairosvg
except ImportError:
    print("Missing dependency: cairosvg", file=sys.stderr)
    print("Install with: pip install cairosvg", file=sys.stderr)
    raise


REPO = Path(__file__).resolve().parent
SVG_DIR = REPO / "svg"
PNG_DIR = REPO / "png"
PDF_DIR = REPO / "pdf"


def render_svg(svg_path: Path) -> None:
    stem = svg_path.stem
    png_path = PNG_DIR / f"{stem}-preview.png"
    pdf_path = PDF_DIR / f"{stem}-preview.pdf"
    svg_bytes = svg_path.read_bytes()
    cairosvg.svg2png(bytestring=svg_bytes, write_to=str(png_path), output_width=3000)
    cairosvg.svg2pdf(bytestring=svg_bytes, write_to=str(pdf_path))
    print(f"rendered {svg_path.name} -> {png_path.name}, {pdf_path.name}")


def main() -> int:
    PNG_DIR.mkdir(exist_ok=True)
    PDF_DIR.mkdir(exist_ok=True)
    svg_files = sorted(SVG_DIR.glob("*.svg"))
    if not svg_files:
        print("No SVG files found in svg/", file=sys.stderr)
        return 1
    for svg_path in svg_files:
        render_svg(svg_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
