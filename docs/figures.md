# Research figures and visual assets

## Firmware architecture

The LF1 V1.2 update contains a primary header, a tagged block containing a 64-byte field of unknown function, a secondary header, and a 24-entry directory. Directory payload offsets are relative to `0x200`. The addresses below are file offsets.

```mermaid
flowchart LR
    H["0x000 · Primary UPD header"] --> A["0x200 · Tagged block<br/>64-byte field at 0x220"]
    A --> D["0x2A0 · Secondary header<br/>Directory count at 0x2E8"]
    D --> E["0x2EC · 24 directory entries<br/>92 bytes each"]
    E --> F["Module ranges<br/>Absolute offset = stored offset + 0x200"]
```

| Offset | Observed structure |
| --- | --- |
| `0x000` | Primary UPD header |
| `0x200` | Panasonic-tagged block |
| `0x220` | Start of the 64-byte candidate authentication field within the tagged block |
| `0x2A0` | Secondary header |
| `0x2E8` | Directory entry count |
| `0x2EC` | First 92-byte directory entry |

Each record includes a name, offset, size, reported load address, flags, a 32-byte digest, a 16-byte parameter, and 16 reserved bytes. LF1-specific evidence has yet to identify the protection algorithm, parameter semantics, or authentication enforcement. [Container structure](research-notes/02-container-structure.md) · [Candidate fields](research-notes/04-authentication-fields.md)

![Measured LF1 V1.2 module map with absolute offsets, sizes, and entropy](assets/lf1-v12-module-map.svg)

The module extents use a linear byte scale. Entropy is measured independently for each nonempty module. Values near eight bits per byte support the protection analysis alongside alignment and directory metadata. They do not identify a cipher. [Region measurements](research-notes/data/lf1_v12_region_entropy.csv) · [Protection analysis](research-notes/03-encryption-analysis.md)

## Revision comparison

![LF1 V1.1 and V1.2 protected modules grouped by whether the declared digest changed](assets/lf1-revision-comparison.svg)

The revision comparison is based on complete stored-region SHA-256 values and directory metadata. A stable declared digest with different stored bytes does not establish what was hashed. [Comparison data](research-notes/data/lf1_v11_v12_comparison.json) · [Comparative findings](research-notes/34-firmware-access-and-comparison.md)

A provenance-verified readable native image would advance LF1 code analysis. A recovered update region separately requires a complete directory digest match. Native execution and installation require additional evidence. [Research baseline](research-notes/00-CONSOLIDATED-BASELINE.md)

## Film gallery

The gallery renders eight original experimental recipes through the host-side engine on the same reference input. The input is “Old city” by Dawid Sobolewski, released under CC0. The repository copy was cropped, resized, and stripped of source metadata. The illustration and wireframes are original LF1 OS project artwork. [Photo source and dedication](https://commons.wikimedia.org/wiki/File:Old_city_%28Unsplash%29.jpg) · [CC0](https://creativecommons.org/publicdomain/zero/1.0/)

Run these commands from the repository root with Python 3.12 and the declared dependencies. NumPy and Pillow are needed for gallery generation. The firmware data files contain measurements, so figure generation requires no firmware binary.

```sh
python -m pip install -r requirements.txt
python -I docs/assets/generate_figures.py
```

[Recipe definitions](assets/film-recipes.json) · [Host-side engine](../tools/filmsim/engine.py)
