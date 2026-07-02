#!/usr/bin/env python3

from pathlib import Path
from PIL import Image, ImageDraw
import subprocess
import tempfile


REPO = Path(__file__).resolve().parent
REF = REPO / "reference" / "page-1.png"
POTRACE = REPO / ".local" / "bin" / "potrace"
MKBITMAP = REPO / ".local" / "bin" / "mkbitmap"

CLEAN_PNG = REPO / "reference" / "pa24-180-250-front-clean.png"
TRACED_SVG = REPO / "svg" / "pa24-180-250-front-potrace.svg"


def build_clean_bitmap() -> None:
    src = Image.open(REF).convert("L")

    # Tight crop around the authoritative Piper front view.
    crop = src.crop((150, 1640, 2085, 2150))

    # Hard threshold to preserve line placement before masking clutter.
    bw = crop.point(lambda p: 0 if p < 210 else 255, mode="1").convert("L")
    draw = ImageDraw.Draw(bw)

    def erase(box: tuple[int, int, int, int]) -> None:
        draw.rectangle(box, fill=255)

    # Remove page borders and the span-dimension extension lines near each wingtip.
    erase((0, 0, 42, bw.height))
    erase((1802, 0, bw.width, bw.height))
    erase((138, 0, 166, 255))
    erase((176, 0, 186, 232))
    erase((1778, 0, 1802, 255))

    # Remove the right-side dihedral label, slanted guide, and nearby page clutter.
    erase((1670, 188, bw.width, 365))
    erase((1750, 95, bw.width, 235))
    erase((1016, 78, 1044, 182))

    # Remove lower width-dimension text/extension lines and the partial side view below.
    erase((0, 416, bw.width, bw.height))
    erase((690, 315, 735, 416))
    erase((1120, 315, 1165, 416))

    bw.save(CLEAN_PNG)
    return bw.convert("1")


def trace_svg(bitmap: Image.Image) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        raw_pbm = tmp / "front-raw.pbm"
        clean_pbm = tmp / "front-clean.pbm"
        bitmap.save(raw_pbm)

        subprocess.run(
            [
                str(MKBITMAP),
                "-x",
                "-n",
                "-s",
                "1",
                "-t",
                "0.5",
                "-o",
                str(clean_pbm),
                str(raw_pbm),
            ],
            check=True,
        )

        subprocess.run(
            [
                str(POTRACE),
                "-s",
                "--tight",
                "-t",
                "0",
                "-a",
                "0",
                "-n",
                "-O",
                "0",
                "-u",
                "1",
                "-o",
                str(TRACED_SVG),
                str(clean_pbm),
            ],
            check=True,
        )


def main() -> int:
    bitmap = build_clean_bitmap()
    trace_svg(bitmap)
    print(f"wrote {CLEAN_PNG.relative_to(REPO)}")
    print(f"wrote {TRACED_SVG.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
