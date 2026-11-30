# LF1 OS design goals

The Panasonic Lumix DMC-LF1 is small enough to carry every day. LF1 OS explores how a clearer interface and more control over in-camera JPEGs could make that same camera more useful for everyday photography.

## Proposed experience

- **Clean shooting interface.** Use legible type, a clear selection state, and a compact layout suited to the LF1 display and physical controls.
- **Quick menu.** Make the active recipe visible and let the photographer switch recipes or reach common shooting settings without leaving the shooting workflow.
- **Native JPEG film simulations.** Render JPEGs in the camera with restrained color and tone inspired by analog film stocks, such as soft color negative, higher-contrast slide film, and classic monochrome.
- **Configurable recipes.** Let photographers save and recall a base look with their own adjustments to tone, saturation, and white balance where the hardware and imaging pipeline permit.
- **Preserve original functions.** Retain the stock shooting modes, RAW capture, video, playback, and connectivity. Prefer a reversible software extension if feasible, with a clear return to stock behavior and no hardware disassembly.

## Implementation status

These are design concepts. The repository includes a desktop color-processing prototype and a reversible file-patching demonstration for a reference model. Native JPEG processing, a quick menu, and reversible installation have yet to be demonstrated on the LF1. The first milestone is verified access to readable LF1 program code. Any installation mechanism requires separate evidence. [Current research baseline](docs/research-notes/00-CONSOLIDATED-BASELINE.md)

## Related projects

These projects inform design and research on their respective camera families. LF1 compatibility is unestablished.

- **Fujimod** demonstrates camera-specific shooting and film simulation workflows on Fujifilm bodies. [Fujimod](https://www.fujimod.com/)
- **GRKit** demonstrates saved recipes and quick switching for Ricoh GR cameras. [GRKit](https://grkit.app/)
- **GRLife** provides examples of in-camera film selection and a film library on Ricoh GR cameras. [GRLife](https://grlife.app/)
- **CHDK** provides a precedent for augmenting stock camera functions on supported Canon models. [CHDK](https://build.chdk.photos/)
- **Lumix Firmware Research** provides comparative documentation and tooling for other Panasonic models. [Lumix Firmware Research](https://github.com/flickering-star/lumix-firmware-research)
