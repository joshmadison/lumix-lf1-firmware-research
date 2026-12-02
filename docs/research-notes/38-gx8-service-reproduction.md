# 38 — GX8 service-USB key recovery (external) and what it implies for the LF1

*Date: 2026-12-02. Evidence from `gavenomix/lumix-gx8-usb-service`, an independent
reproduction of `flickering-star/lumix-firmware-research` on a DMC-GX8. Read-only review of
a public repository; no code was run against any camera.*

## Why this note exists

The GX8 work is the closest external analogue to the LF1 service-USB route recorded in
[note 36](36-lf1-service-usb-interface.md) and [note 37](37-service-usb-ram-strategy.md).
It demonstrates the full "read the resident AES key out of RAM over the vendor USB interface,
then decrypt offline" path end to end on a reduced-round-AES Lumix body, and it reports one
architecture detail that changes the expected LF1 read path.

## What it demonstrates **[EXT, reproduced by its author on a GX8]**

- The GX8 (firmware v2.2) encrypted sections are **AES-128-CBC, 5 rounds, with the directory
  entry's 16-byte slot as IV** — the same reduced-AES scheme attributed to the LF1 generation.
- In vendor service mode the GX8 enumerates as **`04DA:2370`** (WinUSB; bulk OUT `0x01`,
  bulk IN `0x82`) — the same enumeration signature observed on the LF1 (note 36).
- The resident key is a plain 16-byte value in RAM. After a RAM dump and a sliding-window key
  scan, all 18 encrypted sections decrypt and match their stored SHA-256 digests.
- The repository ships the **method and read-only tooling only** — no key value, no decrypted
  firmware. The write opcode (`0x9C`) is never built by its tools.

## The detail that matters for the LF1: read path is CPU-dependent **[EXT]**

The GX8 write-up reports that reading the program base `0x40000000`, and using the
program-relative opcode `0x70`, both **freeze** the GX8 — and that this matches the ARM GX9 but is
**unlike the MN103 GM1/GM5, where those same reads work**. On the GX8 the live image is in RAM
at `0x80000000`, where a read returns an ARM exception vector table.

The LF1 main core is **MN10300 (AM33) family** (a hypothesis in note 00, treated here as the
working assumption), i.e. the same family as the GM1/GM5, not ARM. So for the LF1
the **GM1/GM5 dispatcher path is the more likely analogue [H]** than the GX8/GX9 path: the
`0x40000000`-mapped / opcode-`0x70` reads that freeze the ARM bodies may be the ones that work on
an LF1-era MN103 body. This is an inference from CPU family, not a measurement on the LF1 — it is
untested and must be treated as a hypothesis until a command is actually dispatched (which this
project has not done).

## What does not transfer

- **Keep-alive.** The GX8 defeats the ~4-minute service-mode auto-power-off with a periodic
  **touchscreen tap**. The LF1 has no touchscreen, so a different inactivity reset would be needed
  for any long dump.
- **Addresses.** The RAM band and the key offset are body-specific. The GX8 values
  (`0x80000000` image band; key at `0x807AC7A8`) are GX8-only and give no LF1 address.
- **Flashing.** As with every repository in this family, the GX8 work is read-only. Its author
  states the update signature / policy gate was not bypassed and that no validated recovery exists
  for the GX8 — consistent with the LF1 ECDSA P-256 wall in [note 04](04-authentication-fields.md).

## Bearing on the LF1

The decryption half of the problem is now demonstrated on three independent bodies of this family
(flickering-star GM/GX9, gavenomix GX8, iampaulc's consolidated toolkit). The tooling to scan a
RAM dump for the key and to decrypt and verify is public and read-only. For the LF1 the remaining
unknowns are unchanged: the key is device-resident (not in the `.bin`), the dispatcher opcodes and
addresses for an MN103 LF1-era body are untested, and flashing stays blocked by the signature.
No step here is performed on the camera; command-level work remains gated behind a donor body
(note 37).
