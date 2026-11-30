# 00 - Consolidated research baseline

Reviewed: 2026-11-30, Phase 6A increment 3. This is the current interpretation of the recorded evidence; historical findings retain experiment details. [C] = directly verified for the named model/tool, [S] = strongly supported, [H] = hypothesis, [EXT] = external result.

| Topic | Current conclusion | Evidence |
|---|---|---|
| LF1 original | V1.2, 30,118,912 bytes; SHA-256 f0adea71f51a4784d5eb40a75229b37120b1a215ac3273bec1fcb0c8ae9e21ff; rechecked 2026-11-30 [C] | 01, current tests |
| Container | 24 entries, 92-byte table entries; 16 flags=3 and 8 flags=2 [C] | 02, parser, data/lf1_container.json |
| Payload protection | Encryption strongly supported; cipher unknown [S/H]. Nonzero 16-byte `param` is not a confirmed IV/key | 03, 04, 20, 27 |
| Digests | All eight LF1 clear-region stored-byte digests match [C]; plaintext digest semantics for encrypted regions remain to be validated | 04, test_lf1 |
| DYC0 | Width 320, height 240, 8-bit grayscale bitmap [C]; no color curves | 14 |
| Device | IC6001 Venus Engine, NAND IC6005 1 Gbit, SDRAM 2 Gbit physical; 72 MHz reference oscillator, core clock unknown [C facts] | 23 |
| Architecture | LF1 main core MN10300-family hypothesis; `armcode` module name supports an ARM-subsystem hypothesis, not full topology/ISA proof | 02, 18, 29-31 |
| Native color | Five Color Mode presets; adjustable G/GH Photo Style and custom LUT support not established | 15, 26 |
| Decryption | FC-5.2 unmet. Tested key/mode/round/parameter combinations failed; neither key absence from the image nor device residency is proven | 20, data/fc5_2_results.json |
| Signature | 64-byte block at 0x220 may be a signature; LF1 algorithm, signed range and enforcement unknown | 04, 27 |
| Device evidence | Service manual documents setup/calibration ROM BACKUP, no program/key read procedure. Missing documentation does not prove absence of an interface | 24, 25 |
| TZ40 probes | Container twin validated; ECB and raw sequential MT19937 negatives apply to the tested TZ40 sample/assumptions, not automatically to LF1 | 27, data/tz40_twin_validation.json |
| TZ6 resources | Readable after reference decryption; distributed image was stream-encrypted. UTF-16LE strings and OSD directory are TZ6 formats, LF1 layouts unknown | 30, 32 |
| Tooling | First reference implementations for all seven Phase-6A priorities present; no LF1-native execution, color-table mapping or deployable patch established | 31-33, tools/ |
| Digest mismatch classifier | `provisioned/device-specific` is a tool hypothesis label, not proof of provisioning, a secret, or key location | 32, resource explorer |

Current Windows verification: 62 discovered tests, 61 pass, one sandbox hardlink skip, zero errors or failures on bundled Python 3.12.14 with the TZ6 reference enabled. See [STATUS](../STATUS.md).

Next: repair validation setup; pin TZ6 entry/runtime map for CFG; decode reference OSD leaf pixels. Owner USB/ROM-BACKUP data is optional characterization, not an established key path. Goals 1-3 remain blocked and undemonstrated, not proven impossible.

Original inputs remain immutable. No flashing, update-authentication bypass, edited ROM BACKUP restore or hardware modification. External-source coverage and tool-support statements are dated research records, not a fresh web survey.
