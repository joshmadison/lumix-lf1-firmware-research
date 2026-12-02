# 36 — The G97-style service-USB route does not apply to the LF1

**2026-12-02 · read-only · no camera commands issued**

Confidence: **[C]** directly verified / documented for the LF1 · **[S]** strongly supported · **[H]** hypothesis · **[EXT]** external.

Modern Lumix bodies (G97/GX9 era, ARM) expose a **service-USB interface** that allows a
decrypted-RAM read of a running camera — the route that recovers the program-embedded key on that
generation. Its documented entry is **DISP + AF/AE LOCK** on power-up, presenting a vendor interface
at PID `04da:2370`. This note records why that route does not transfer to the LF1.

## Finding
- **The LF1 has no AF/AE LOCK button.** On the LF1, "AF/AE Lock" is only a *function that must be
  assigned to the [Fn] button* (LF1 Advanced Manual, p86 / p133). The LF1's physical controls are:
  `[Fn]`, `[DISP.]`, `[Q.MENU/Delete]`, `[MENU/SET]`, four cursor keys, the control dial, the control
  ring, plus mode dial / shutter / playback / motion-picture / LVF. **[C]**
  - A function assigned to `[Fn]` would not help regardless: power-on service combinations are read
    from raw button states before any `[Fn]` assignment is active.
- **The LF1 exposes no PC/USB service interface at all.** Its service manual (DSC1306020CE) documents
  USB only as removable media (`04da:2372`, mass storage); its service modes are card/standalone; its
  service tools are optical/mechanical. See note 24. **[C]**
- The LF1's documented service entries are different combinations, none of which is a USB mode:
  `UP + LVF` (temporary cancellation of initial settings); `LEFT + MENU/SET + LVF` (error-code /
  operation-history display); `MENU/SET` held with a card inserted (electrical-adjustment SERVICE
  MODE). **[C]**

## Interpretation
The service-USB decrypted-RAM route is an ARM-era (2015+) mechanism. The LF1 (2013, MN10300-family)
predates it and does not present the interface. An **undocumented** entry combination cannot be
formally excluded — a sibling of a later generation (GX8) was found to have one — but no such
combination is known for the LF1, none of its documented combinations yields a USB service interface,
and its documented surface exposes none. **[C for the documented surface; H for any undocumented one]**

## Consequence
On the LF1, a decrypted-RAM read would require a **hardware** debug path (JTAG/UART/SWD on the board,
or a NOR/NAND dump that would still be ciphertext if firmware is encrypted at rest), not a USB service
mode. The software door that works on modern bodies is absent here. This is consistent with, and
sharpens, the feasibility assessment: no non-invasive, camera-side route to the key exists on the LF1.

## Method / safety
Verified from the LF1 service manual and Advanced Manual (owner's copies, read-only). No camera
commands were issued and no service mode was entered in producing this note. Any future attempt to
enumerate USB in a documented service mode must remain read-only (enumerate descriptors only; issue no
vendor commands; do not alter adjustment flags).
