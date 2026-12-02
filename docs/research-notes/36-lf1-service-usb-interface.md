# 36 — A service-USB interface (PID 2370, class FF/A0/B0) is present on the LF1

**2026-12-02 · read-only enumeration · no camera commands issued**

Confidence: **[C]** directly observed / reproduced on the LF1 · **[S]** strongly supported · **[H]** hypothesis · **[EXT]** external.

> **Correction.** An earlier version of this note concluded that the modern-body service-USB route
> "does not apply to the LF1," because the LF1 has no AF/AE Lock button and its service manual
> documents USB only as removable media. **Direct observation on the owner's camera supersedes that
> conclusion:** the LF1 does present a vendor/service USB interface, reached through a documented
> service entry, and its interface descriptor matches the modern-body service interface.

## Observation (reproducible) **[C]**
On the owner's LF1 over USB to Windows (`Get-PnpDevice` / `Get-PnpDeviceProperty`):

| Power-on state | USB identity | Class / driver |
| :-- | :-- | :-- |
| Normal | `VID_04DA&PID_2372` ("USB-Massenspeichergerät") | mass storage, `USBSTOR`, status OK |
| **Holding `UP` + `LVF`** (documented LF1 service entry, note 24) | **`VID_04DA&PID_2370`** ("DMC-LF1") | **no driver** (ProblemCode 28), status Error |

The `2370` device's compatible ID is:

```
USB\COMPAT_VID_04DA&Class_FF&SubClass_A0&Prot_B0
```

i.e. a **vendor-specific interface (class 0xFF, subclass 0xA0, protocol 0xB0)**. Reproduced via
`UP`+`LVF`; returning to a normal power-on restores the `2372` mass-storage identity.

## Significance
- **`PID 2370` and the interface triple `FF/A0/B0` are the same signature the modern Lumix bodies
  (G97/GX9) expose for their service interface** — the interface over which a decrypted-RAM read
  recovers the program-embedded key on that generation. **[C for the match]**
- This means the LF1's service interface is, **at the USB transport/interface level, the same class of
  interface** as the modern-body RAM-read interface. It supersedes the earlier assumption that the
  MN10300-era LF1 would not expose such an interface.
- It is the piece of evidence the broader ecosystem lacked: a real encMode=3 device presenting its
  service interface, obtained entirely read-only.

## What remains unestablished **[H]**
- The interface's **endpoint layout** (bulk in/out, max packet) — not yet captured (needs a USB
  descriptor dump, e.g. USBView, or binding a driver).
- Whether the interface accepts the **G97 dispatcher operations** (memory-read ops) — untested.
- Whether the LF1 (MN10300) dispatcher **command encoding and memory map** match the G97 (ARM). The
  USB wrapper matches; the firmware behind it is a different architecture, so command-level
  compatibility is a hypothesis, not a result.

## Boundary (safety)
Reaching and enumerating this interface is read-only and non-destructive. **Communicating** with it to
read memory requires binding a USB driver (e.g. WinUSB) and sending **undocumented vendor commands** —
out of scope here, with real risk of bricking the camera, and to be attempted (if ever) on a
spare/donor body, not a working camera. **No vendor commands were issued.** Entering `UP`+`LVF` and
powering off is non-destructive; adjustment flags must not be altered.

## Method
`Get-PnpDevice -PresentOnly | ? InstanceId -like 'USB\VID_04DA*'` and
`Get-PnpDeviceProperty` on the owner's Windows host. Cross-reference: note 24 (LF1 service entries),
note 35 (generation and protection). No firmware was modified; no camera command was sent.
