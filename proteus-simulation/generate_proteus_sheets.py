"""
Generate all 5 Proteus 8 ISIS Simulation Schematic SVGs and render PNG previews.

Outputs:
  - proteus-simulation/01-master-simulation-schematic.{svg,png}
  - proteus-simulation/02-state-idle-manual-auto.{svg,png}
  - proteus-simulation/03-state-antipinch-limits-faults.{svg,png}
  - proteus-simulation/04-state-calibration-timing.{svg,png}
  - proteus-simulation/05-state-voice-wifi-speaker.{svg,png}
  - docs/ford-territory-proteus-schematic.{svg,png} (synced copy of Sheet 1)
"""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from proteus_svg_lib import SHEET_H, SHEET_W
from sheet_master import build_master_sheet
from sheet_states_basic import build_states_basic_sheet
from sheet_states_cal_timing import build_states_cal_timing_sheet
from sheet_states_safety import build_states_safety_sheet
from sheet_states_voice_audio import build_states_voice_audio_sheet

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent
DOCS_DIR = ROOT_DIR / "docs"

EDGE_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
]


def find_browser() -> Path:
    """Locate Edge or Chrome executable for headless SVG-to-PNG rendering."""
    for candidate in EDGE_CANDIDATES:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Neither Microsoft Edge nor Google Chrome was found for PNG rendering.")


def render_svg_to_png(browser: Path, svg_path: Path, png_path: Path) -> None:
    """Render an SVG file to an exact-dimension PNG via headless browser."""
    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "render.html"
        svg_uri = svg_path.resolve().as_uri()
        html_content = (
            "<!DOCTYPE html><html><head><meta charset='utf-8'>"
            f"<style>html,body{{margin:0;padding:0;overflow:hidden;background:#fafaf2;}}"
            f"img{{display:block;width:{SHEET_W}px;height:{SHEET_H}px;}}</style>"
            f"</head><body><img src='{svg_uri}'></body></html>"
        )
        html_path.write_text(html_content, encoding="utf-8")

        cmd = [
            str(browser),
            "--headless",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--window-size={SHEET_W},{SHEET_H}",
            f"--screenshot={png_path.resolve()}",
            html_path.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0 or not png_path.exists():
            raise RuntimeError(f"Failed rendering {svg_path.name}: {res.stderr}")


def main() -> int:
    """Build all simulation sheets, sync docs/, and render PNGs."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    sheets = [
        ("01-master-simulation-schematic", build_master_sheet()),
        ("02-state-idle-manual-auto", build_states_basic_sheet()),
        ("03-state-antipinch-limits-faults", build_states_safety_sheet()),
        ("04-state-calibration-timing", build_states_cal_timing_sheet()),
        ("05-state-voice-wifi-speaker", build_states_voice_audio_sheet()),
    ]

    browser = find_browser()
    print(f"Using headless renderer: {browser}")

    for stem, svg_content in sheets:
        svg_path = OUT_DIR / f"{stem}.svg"
        png_path = OUT_DIR / f"{stem}.png"
        svg_path.write_text(svg_content, encoding="utf-8")
        render_svg_to_png(browser, svg_path, png_path)
        print(f"Generated {svg_path.name} ({svg_path.stat().st_size} B) & {png_path.name} ({png_path.stat().st_size} B)")

    # Sync Sheet 1 to docs/ford-territory-proteus-schematic.{svg,png}
    master_svg = OUT_DIR / "01-master-simulation-schematic.svg"
    master_png = OUT_DIR / "01-master-simulation-schematic.png"
    docs_svg = DOCS_DIR / "ford-territory-proteus-schematic.svg"
    docs_png = DOCS_DIR / "ford-territory-proteus-schematic.png"
    shutil.copy2(master_svg, docs_svg)
    shutil.copy2(master_png, docs_png)
    print(f"Synced {docs_svg} & {docs_png}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
