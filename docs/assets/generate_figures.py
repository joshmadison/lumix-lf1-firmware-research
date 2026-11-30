"""Regenerate the film gallery and measured firmware figures from repository inputs."""
import csv
import json
import sys
from html import escape
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ASSETS = Path(__file__).resolve().parent
ROOT = ASSETS.parents[1]
sys.path.insert(0, str(ROOT))
from tools.filmsim.engine import apply_to_uint8

BG, FG, MUTED, CLEAR, PROTECTED = "#171c20", "#f4f0e6", "#adbbb7", "#8fb8a5", "#d5b97a"


def label(x, y, value, size=15, color=FG):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(str(value))}</text>'


def rect(x, y, width, height, color, radius=0):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{color}"/>'


def svg(filename, width, height, title, description, parts):
    body = "\n".join(parts)
    (ASSETS / filename).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>\n'
        f'{rect(0, 0, width, height, BG, 20)}\n<g font-family="system-ui, sans-serif">\n{body}\n</g></svg>\n',
        encoding="utf-8",
    )


def region_figures():
    data_path = ROOT / "docs/research-notes/data"
    data = json.loads((data_path / "lf1_v11_v12_comparison.json").read_bytes())
    entries = data["v12"]["entries"]
    with (data_path / "lf1_v12_region_entropy.csv").open(newline="", encoding="utf-8") as handle:
        entropies = {row["region"]: row for row in csv.DictReader(handle)}
    image_bytes = data["v12"]["bytes"]
    base, extent = 178, 490
    parts = [label(28, 48, "LF1 V1.2 module map", 25),
             label(28, 81, "Region"), label(base, 81, "Absolute file offset (MiB)"),
             label(696, 81, "Size (KiB)"), label(805, 81, "Entropy (bits/byte)")]
    for tick in range(0, 26, 5):
        x = base + extent * tick * 1048576 / image_bytes
        parts.extend((rect(x, 94, 1, 585, "#45524f"), label(x, 703, tick, 13, MUTED)))
    for index, (name, entry) in enumerate(sorted(entries.items(), key=lambda pair: pair[1]["offset"])):
        y = 108 + index * 24
        offset, size = entry["offset"], entry["size"]
        record = entropies[name]
        assert (offset, size, entry["flags"]) == tuple(int(record[k]) for k in ("offset_bytes", "size_bytes", "flags"))
        color = CLEAR if entry["flags"] == 2 else PROTECTED
        binary_entropy = record["entropy_bits_per_byte"]
        parts.extend((label(28, y + 11, name, 14, color),
                      rect(base + extent * offset / image_bytes, y, extent * size / image_bytes, 12, color),
                      label(696, y + 11, f"{size / 1024:,.0f}", 14),
                      label(805, y + 11, binary_entropy or "Empty", 14)))
    parts.extend((label(28, 744, "Flag 2 · stored bytes verified", 15, CLEAR),
                  label(319, 744, "Flag 3 · protected", 15, PROTECTED),
                  label(28, 774, "Module extents use a linear byte scale. Very small modules may be subpixel.", 14, MUTED)))
    svg("lf1-v12-module-map.svg", 960, 802, "Measured LF1 V1.2 module map",
        "All 24 modules, with offsets, byte sizes and measured entropy. Green denotes flag 2; warm gold denotes flag 3.", parts)

    other_entries = data["v11"]["entries"]
    protected = [name for name, entry in entries.items() if entry["flags"] == 3]
    same = [name for name in protected if entries[name]["digest"] == other_entries[name]["digest"]]
    changed = [name for name in protected if name not in same]
    assert len(protected) == 16
    assert all(entries[name]["stored_sha256"] != other_entries[name]["stored_sha256"]
               and entries[name]["parameter"] != other_entries[name]["parameter"] for name in protected)
    parts = [label(28, 50, "LF1 V1.1 → V1.2", 25),
             label(28, 84, "All 16 protected entries changed their stored SHA-256 and parameter.", 16, MUTED)]
    for x, names, title, color in ((28, same, "Declared digest unchanged", CLEAR),
                                  (510, changed, "Declared digest changed", PROTECTED)):
        parts.append(label(x, 129, f"{len(names)} · {title}", 19, color))
        for index, name in enumerate(names):
            parts.append(label(x + 215 * (index // 5), 163 + 26 * (index % 5), name))
    parts.append(label(28, 306, "The eight clear entries are unchanged. Protected digest input remains unverified.", 14, MUTED))
    svg("lf1-revision-comparison.svg", 960, 335, "Measured LF1 revision comparison",
        "Ten protected entries retained the declared digest; six changed it. All sixteen changed their stored hash and parameter.", parts)


def film_gallery():
    config = json.loads((ASSETS / "film-recipes.json").read_bytes())
    with Image.open(ASSETS / "film-source.jpg") as photo:
        source = np.asarray(ImageOps.fit(photo.convert("RGB"), (432, 288)))
    gallery = Image.new("RGB", (928, 4 * 334 + 16), BG)
    draw = ImageDraw.Draw(gallery)
    font = ImageFont.load_default(size=23)
    for index, recipe in enumerate(config):
        x = 22 + index % 2 * 452
        y = 12 + index // 2 * 334
        preview = Image.fromarray(apply_to_uint8(source, recipe))
        gallery.paste(preview, (x, y))
        draw.text((x, y + 296), recipe["name"], fill=FG, font=font)
    gallery.save(ASSETS / "film-gallery.jpg", quality=88, optimize=True)


if __name__ == "__main__":
    region_figures()
    film_gallery()
