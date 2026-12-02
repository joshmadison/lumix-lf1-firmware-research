# 36 — A service-USB interface (PID 2370) is present on the LF1

**2026-12-02 · read-only enumeration · no camera commands issued**

Confidence: **[C]** directly observed / reproduced on the LF1 · **[S]** strongly supported · **[H]** hypothesis · **[EXT]** external.

> **Correction.** An earlier version of this note concluded that the modern-body service-USB route
> "does not apply to the LF1" because the LF1 has no AF/AE Lock button and its service manual
> documents USB only as removable media. **Direct observation on the owner's camera supersedes that
> conclusion:** the LF1 does present a vendor/service USB interface in a documented service state.

## Observation (reproducible) **[C]**
On the owner's LF1 connected over USB to Windows:
- **Normal power-on:** enumerates as `USB\VID_04DA&PID_2372`, class USB / service `USBSTOR`, status
  **OK** — i.e. standard USB mass storage.
- **Power-on while holding `UP` + `LVF`** (a documented LF1 service entry — see note 24): enumerates
  as `USB\VID_04DA&PID_2370`, FriendlyName `DMC-LF1`, **no driver class/service, status Error** —
  i.e. a non-storage, **vendor-specific interface** for which Windows has no standard driver.
- Returning to normal power-on restores `PID_2372` (mass storage).

Reproduced via the `UP`+`LVF` combination. The `PID 2370` is the **same product ID used by the
modern-body (G97) service interface**.

## What this establishes — and what it does not
- **Establishes [C]:** the LF1 exposes a distinct **service/diagnostic USB interface** (`04da:2370`),
  reachable through a documented, non-destructive service entry. The earlier assumption that the LF1
  has no service-USB door is wrong. This is a necessary precondition for any camera-side key-recovery
  route, and it is exactly the kind of evidence the broader ecosystem lacks (a real encMode=3 device
  presenting its service interface).
- **Does NOT establish:** that a decrypted-RAM read is possible. Not yet known: the interface's
  descriptor (class, endpoints, alternate settings); whether it accepts the G97-style dispatcher
  operations that read RAM; and the dispatcher protocol itself. The LF1 is MN10300-family, whereas the
  G97 is ARM, so the service PID matching **does not** imply the command protocol matches. **[H]**

## Boundary (safety)
Reaching this interface is read-only enumeration and is safe. **Communicating** with it to read memory
would require loading a USB driver (e.g. WinUSB) and sending **undocumented vendor commands** — out of
scope for this project, with real risk of bricking the camera, and best attempted (if ever) on a
spare/donor body rather than a working camera. No vendor commands were issued. Entering the `UP`+`LVF`
service state and powering off is non-destructive; adjustment flags must not be altered.

## Next safe step (open)
Capture the full USB **descriptor** of the `2370` interface (interface class, endpoints) while it is
enumerated — read-only, no commands. This characterises the interface and is the useful artifact to
share with other researchers. Pending.

## Method
Observed with `Get-PnpDevice` on Windows, from the owner's camera. Cross-reference: note 24 (LF1
service entries), note 35 (generation and protection). No firmware was modified; no camera command was
sent.
