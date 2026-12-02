# 37 — Strategy: a service-USB decrypted-RAM route for the LF1

**2026-12-02 · analysis only · no camera commands issued**

Confidence: **[C]** verified · **[S]** strongly supported · **[H]** hypothesis · **[EXT]** external (other model).

This note assesses, precisely, whether the newly observed LF1 service-USB interface (note 36) opens a
route to the firmware, what transfers from the modern-body work, what is LF1-specific and unknown, and
what a responsible plan looks like. It proposes **no camera commands**; the command-level steps are
gated behind a spare/donor body.

## 1. Where the LF1 now sits
- **[C]** The LF1 exposes a vendor/service USB interface at `04DA:2370`, class **FF/A0/B0**, reached by
  power-on with `UP`+`LVF` (note 36). This is the **same interface signature** the modern Lumix bodies
  (GX9/G97) use for a decrypted-RAM read.
- This moves the LF1 from "no known camera-side route" to "the same transport the furthest-advanced
  modern efforts use is present and reachable." That is genuine progress and a contribution the
  ecosystem lacked (a confirmed encMode=3 device presenting its service interface).

## 2. The modern-body method that this interface supports [EXT — `flickering-star` GX9, `HNGSeries` G97]
On GX9/G97, over this exact interface:
- Bind a WinUSB driver (Zadig), then speak a native **dispatcher protocol**: 16-byte class-8 frames,
  a vendor control setup (`ctrl_transfer(0x40,0,0,0/1)`) before each bulk phase, bulk OUT `0x01` / bulk
  IN `0x82`. Ops: **`0x9b`** 2-byte read, **`0x5c`** 1 KiB block read, **`0x9c`** 2-byte write.
- This **reads the camera's decrypted RAM at any address** — the program runs decrypted in RAM, so the
  AES program key and plaintext code are present there. One clean key read → the public `.bin`
  decrypts offline forever.
- There is even an **update-policy flag in RAM** (GX9 `0x83f1801a`, `0`=enforce signature / `1`=bypass
  ECDSA). If present and writable, "Lock 2" (the ECDSA signature) could be bypassed by a **RAM write**
  rather than a cryptographic break.

## 3. The blockers — present even where the read fully works [EXT]
The modern effort has the read working and is **still blocked**:
1. **Session read limit:** the dispatcher dies after ~40–60 reads on G97 (≈1900 on GX9 — body/firmware
   dependent); only a power-cycle resets it. A full program dump (~9.4 MB) is impractical this way.
2. **Key offset unknown and version-shifted:** the GX9 key address is *code* on G97; it moves between
   firmware versions. You must *find* the 16-byte key, not read a known address.
3. **Cipher may be a non-standard 5-round AES-128-CBC**, needing a custom decryptor even with the key.

## 4. What transfers to the LF1 — and what does not
| Element | Transfers to LF1? |
| :-- | :-- |
| USB transport + interface class (`2370`, FF/A0/B0) | **[C] Yes** — observed on the LF1. |
| WinUSB binding (Zadig) | **[S] Likely** — same interface class. |
| Dispatcher frame format + ops (`0x9b/0x5c/0x9c`) | **[H] Unknown.** The USB wrapper matches; the dispatcher is implemented in camera firmware. The LF1 is **MN10300**, the modern bodies are **ARM** — op encoding may differ. Must be probed read-only. |
| Memory map / RAM addresses (`0x80208000`, `0x83e80000`, key offsets, policy-flag address) | **[C] Do not transfer.** Those are ARM/GX9/G97 addresses. The LF1's MN10300 map (peripherals at `0x9c00_xxxx`; RAM base unknown) is different and must be re-derived from scratch. |
| Session read limit; key-search difficulty; 5-round cipher | **[S] Likely apply too** (same architecture family of problems). |

**Net:** the *door* and probably the *driver binding* transfer; the *protocol* is plausible but
unproven on MN10300; the *addresses* (RAM, key, policy flag) are entirely LF1-unknown.

## 5. The two goals, separated
- **Goal A — decrypt the firmware (read):** read decrypted RAM → locate and read the 16-byte AES
  program key → decrypt the public `.bin` offline. Requires the dispatcher to work on MN10300 + finding
  the key within the session limit. Read-only on the camera (ops `0x9b/0x5c`), but still undocumented
  commands.
- **Goal B — run custom firmware (write/flash):** either defeat ECDSA P-256 (infeasible) **or** find +
  set an LF1 equivalent of the GX9 update-policy RAM flag (op `0x9c` write) to bypass the signature
  check. Requires **RAM writes** — materially higher brick risk.

## 6. Proposed plan (safe-first; command steps gated behind a donor body)
1. **Now (done, read-only):** interface confirmed and documented (note 36). This is shareable and
   genuinely useful to the wider effort. **No camera contact beyond USB enumeration.**
2. **Prep (no camera):** keep the full G97 protocol and a read-only probe plan ready (what minimal
   `0x9b`/`0x5c` probes would establish whether the LF1 dispatcher answers, and at what addresses to
   *not* poke — e.g. avoid op `0x70` and `0x40000000`, which froze the modern bodies).
3. **Donor body (the gate):** acquire a cheap dead/used LF1 (or an FT5/TZ40 same-gen twin). **Only on
   the donor:** bind WinUSB and run read-only dispatcher probes. If it answers, map MN10300 RAM, find
   the program region, then the key. Treat every write (`0x9c`) as last-resort.
4. **Never** run the command/probe steps on the only working camera. Collaboration with the people who
   already hold the protocol (iampaulc_ / the GX9/G97 researchers) is the efficient path.

## 7. Honest probability assessment
- That the LF1 dispatcher answers like the modern bodies: **plausible but unproven** (same interface
  class; different CPU/firmware). **[H]**
- That a full decrypt is achievable: **uncertain** — even the furthest-advanced modern body (G97) is
  blocked short of extracting its key, and the LF1 adds MN10300-specific unknowns on top.
- That custom firmware can be flashed: depends additionally on an LF1 policy-flag bypass existing and
  being found — **speculative**. **[H]**
- Brick risk of the command steps: **real and irreversible**; hence the donor-body gate.

## 8. Bottom line
The service-USB finding is a real step forward: the LF1 is now known to present the same service
interface as the bodies where decrypted-RAM reads work, which is more than the public scene had for
this generation. It does **not** yet constitute a decryption. The route is long, unproven on MN10300,
blocked even on ARM, and the command-level work carries real brick risk — so it belongs on a donor
body and ideally in collaboration with the existing protocol holders. No camera commands have been or
should be sent to the working camera.
