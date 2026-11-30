# LF1 OS research

![LF1 OS independent firmware research for the Panasonic Lumix DMC-LF1, with a conceptual camera interface](docs/assets/lf1-hero.svg)

LF1 OS is a research project for the Panasonic Lumix DMC-LF1. The LF1 is a pocket-sized 2013 camera with a built-in viewfinder and physical controls. The aim is to keep it useful as an everyday camera with a cleaner interface, quick access to shooting settings, and configurable film-inspired JPEG rendering on the camera. The [design goals](GOALS.md) describe the proposed experience.

## Design vision

![LF1 OS design concepts for the shooting display and film recipe quick menu](docs/assets/lf1-ui-concepts.svg)

The proposed shooting display keeps exposure settings and the active recipe visible. The quick menu would switch looks while keeping the stock color option available. These wireframes illustrate proposed behavior. No LF1 firmware implements these screens.

See the [film preview gallery and recipe concepts](GOALS.md#film-preview-gallery) for eight desktop renderings from the same reference photo.

## Research status

![LF1 V1.2 has 24 regions, including eight with verified stored-byte digests and 16 protected regions with zero verified decodes](docs/assets/lf1-v12-region-counts.svg)

The immediate blocker is access to readable, independently validated LF1 program code. The V1.2 update contains 24 regions. The eight flag-2 regions match their directory digests when hashed as stored. The 16 flag-3 regions have properties consistent with encryption, but their cipher, key location, parameter semantics, and digest input remain unverified. No tested candidate produced a complete decoded LF1 region whose SHA-256 matched the directory digest.

The TZ6 provides a readable reference for menu text, graphics directories, and MN10300-family analysis. The LF1's own CPU architecture and resource layouts remain open. Installation is a separate research question. The LF1 update authentication scheme and its enforcement are unverified, and there is no installable LF1 OS release.

## Key findings

- Ten protected regions retain their declared digest across V1.1 and V1.2 even though their stored bytes and parameters differ. The digest input and protection scheme remain open. [Revision comparison](docs/research-notes/34-firmware-access-and-comparison.md#lf1-update-observations)
- The DYC0 region contains a 320 × 240 grayscale raster. Its layout excludes the earlier interpretation as a tone-curve table. [DYC0 analysis](docs/research-notes/14-dyc0-analysis.md)

[Measured firmware architecture and revision comparison](docs/figures.md) includes the module map with byte offsets, sizes, and entropy.

## Repository guide

| Start here | Contents |
| --- | --- |
| [Design goals](GOALS.md) | Proposed interface, JPEG recipes, and preservation requirements |
| [Evidence baseline](docs/research-notes/00-CONSOLIDATED-BASELINE.md) | Current LF1 measurements and open questions |
| [Research index](docs/README.md) | Container, candidate authentication fields, reference models, and feasibility |
| [Tools](tools/README.md) | Offline analysis and host-side prototypes |
| [Environment](env/README.md) | Reference toolchain and test environment |
| [Contributing](CONTRIBUTING.md) | Reproduction and publication rules |

## Run the tools locally

From the repository root, install the dependencies and run the test discovery command. Optional checks skip when their local inputs are absent. For LF1 V1.2 and TZ30 V1.2 offset checks, put the original files at `firmware/original/LF1__V12.bin` and `reference/TZ30_V12.bin`. Set `TZ6_BIN` to a locally obtained decoded TZ6 reference to enable the optional TZ6 check.

```sh
python -m pip install -r requirements.txt
python -I -m unittest discover -s tests -v
```

Use Panasonic’s support page to obtain the vendor update for local analysis. [DMC-LF1 firmware downloads](https://av.jpn.support.panasonic.com/support/global/cs/dsc/download/LF1/index.html)

To inspect the downloaded file:

```sh
python -I tools/pana_resource_explorer.py info path/to/your_firmware.bin
```

## Contributing

Contributions can help reproduce measurements, document observed formats, or clarify historical results. See [contribution guidelines](CONTRIBUTING.md).

## License

This independent research repository distributes documentation and tools under the [MIT License](LICENSE) for original project work. See the [disclaimer](DISCLAIMER.md) for scope and third-party material.
