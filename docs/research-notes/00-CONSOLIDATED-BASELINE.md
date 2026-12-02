# 00 - Consolidated research baseline

Reviewed: 2026-11-30. This is the current interpretation of the recorded evidence; historical findings retain experiment details. [C] = directly verified for the named model/tool, [S] = strongly supported, [H] = hypothesis, [EXT] = external result.

| Topic | Current conclusion | Evidence |
|---|---|---|
| LF1 original | V1.2, 30,118,912 bytes; SHA-256 f0adea71f51a4784d5eb40a75229b37120b1a215ac3273bec1fcb0c8ae9e21ff; rechecked 2026-11-30 [C] | [Vendor release history](https://av.jpn.support.panasonic.com/support/global/cs/dsc/download/LF1/index.html), [measured hashes](data/lf1_v11_v12_comparison.json) |
| Container | 24 entries, 92-byte table entries; 16 flags=3 and 8 flags=2 [C] | [Container](02-container-structure.md) |
| Payload protection | Encryption strongly supported; cipher unknown [S/H]. Nonzero 16-byte `param` is not a confirmed IV/key | [Protection](03-encryption-analysis.md), [fields](04-authentication-fields.md) |
| Digests | All eight LF1 clear-region stored-byte digests match [C]; plaintext digest semantics for encrypted regions remain to be validated | [Digest tests](04-authentication-fields.md), [comparisons](34-firmware-access-and-comparison.md) |
| DYC0 | Width 320, height 240, 8-bit grayscale bitmap [C]; no color curves | [Raster analysis](14-dyc0-analysis.md) |
| Device | IC6001 Venus Engine, NAND IC6005 1 Gbit, SDRAM 2 Gbit physical; 72 MHz reference oscillator, core clock unknown [C facts] | DMC-LF1 Service Manual DSC1306020CE, pp. 59–60 |
| Architecture | LF1 main core MN10300-family hypothesis; `armcode` module name supports an ARM-subsystem hypothesis, not full topology/ISA proof | [Architecture](29-advanced-re-environment.md), [reference disassembly](31-mn10300-toolchain-disassembly.md) |
| Native color | Five Color Mode presets; adjustable G/GH Photo Style and custom LUT support not established | [Documented controls](26-feasibility-without-decryption.md) |
| Decryption | FC-5.2 unmet. Tested key/mode/round/parameter combinations failed; neither key absence from the image nor device residency is proven | [Candidate results](20-decryption-investigation.md) |
| Signature | 64-byte block at 0x220 may be a signature; LF1 algorithm, signed range and enforcement unknown | [Candidate field](04-authentication-fields.md) |
| Device evidence | Service manual documents setup/calibration ROM BACKUP, no program/key read procedure. Missing documentation does not prove absence of an interface | [Service manual review](24-lf1-service-modes.md), [device measurements](34-firmware-access-and-comparison.md#device-observations) |
| TZ40 probes | Container twin validated; ECB and raw sequential MT19937 negatives apply to the tested TZ40 sample/assumptions, not automatically to LF1 | [Probe scope](03-encryption-analysis.md) |
| TZ6 resources | Readable after reference decryption; distributed image was stream-encrypted. UTF-16LE strings and OSD directory are TZ6 formats, LF1 layouts unknown | [TZ6 formats](32-resource-explorer.md) |
| Tooling | First reference implementations for all seven analysis-and-prototype priorities present; no LF1-native execution, color-table mapping or deployable patch established | [Prototype results](33-filmsim-and-patch-architecture.md) |
| Digest mismatch classifier | An earlier shifted extraction produced spurious mismatch classifications. The corrected tool uses `unexplained-mismatch` | [Correction](32-resource-explorer.md) |

Historical research-workspace verification: 62 discovered tests, 61 pass, one sandbox hardlink skip, zero errors or failures on bundled Python 3.12.14 with the TZ6 reference enabled.

Subsequent same-model comparisons, cross-model results, and device observations are summarized in [firmware access and comparative evidence](34-firmware-access-and-comparison.md). Verified access to readable LF1 program code remains the immediate milestone.

Original inputs remain immutable. No flashing, update-authentication bypass, edited ROM BACKUP restore or hardware modification. External-source coverage and tool-support statements are dated research records, not a fresh web survey.

## Update 2026-12-02 — service-USB interface observed
The LF1 presents a vendor/service USB interface (`04DA:2370`, class FF/A0/B0) when powered on with `UP`+`LVF`, matching the modern-body service-interface signature (note 36). This is a reproduced, read-only observation. It establishes that a service interface exists; it does **not** establish that a decrypted-RAM read is possible — that would require undocumented vendor commands and is untested. [C for the interface; H for any memory-read capability]
