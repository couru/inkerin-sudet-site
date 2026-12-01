"""Recolor the approved no-background vector without changing its geometry."""
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PRODUCTION = ROOT / "public/assets/production"
SOURCE = PRODUCTION / "gray-cap-55mm-no-background/inkerin-sudet-gray-cap-55mm-no-background.svg"
OUT = PRODUCTION / "gray-cap-55mm-black-thread"
NAME = "inkerin-sudet-gray-cap-55mm-black-thread"
INKSCAPE = Path(r"C:\Program Files\Inkscape\bin\inkscape.com")
PALETTE = {
    "nose-graphite": "#101012",
    "dark-graphite": "#29292C",
    "mid-graphite": "#3B3B3E",
    "silver-graphite": "#101012",
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tree = ET.parse(SOURCE)
    root = tree.getroot()
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    root.find("{*}title").text = "INKERIN SUDET — black thread, gray cap, 55 mm"
    root.find("{*}desc").text = (
        "Black main thread with secondary graphite details. "
        "Background is unstitched gray fabric. Geometry unchanged from approved vector."
    )
    for path in root.findall("{*}path"):
        path.set("fill", PALETTE[path.get("id")])
    paths = {ext: OUT / f"{NAME}.{ext}" for ext in ("svg", "eps", "png")}
    tree.write(paths["svg"], encoding="utf-8", xml_declaration=True)
    for extension, options in (
        ("eps", ["--export-area-page"]),
        ("png", ["--export-dpi=600", "--export-background-opacity=0"]),
    ):
        subprocess.run(
            [str(INKSCAPE), str(paths["svg"]), f"--export-filename={paths[extension]}", *options],
            check=True,
        )
    eps = paths["eps"]
    eps.write_bytes(b"\n".join(line.rstrip() for line in eps.read_bytes().split(b"\n")))
    with zipfile.ZipFile(PRODUCTION / f"{NAME}.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for path in (*paths.values(), OUT / "production-notes.txt", OUT / "gray-cap-black-visor-preview.png"):
            archive.write(path, path.name)


if __name__ == "__main__":
    main()
