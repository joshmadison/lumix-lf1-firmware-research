# Normal-mode USB descriptor collection (LF1) — owner workflow

**Review 2026-11-30:** No owner capture is established by this review. Normal-mode enumeration characterizes Windows-visible identity only; no firmware/key read or service-mode action is implied. Share redacted results with the project maintainer.

**Purpose:** record how Windows sees the LF1 over USB in its *normal* mode (Stage 0 of `findings/21`). **Read-only** — the script only reads properties Windows already has; it sends nothing to the camera, enters no service mode, and changes nothing. No admin rights needed.

## Steps
1. Charge the LF1 battery (so it won't power off mid-capture).
2. Plug the LF1 into this Windows PC with its USB cable; power the camera on.
3. If the camera asks for a USB mode, pick **PC / PictBridge(PTP)** *or* the **card-reader/storage** option — either is fine; just remember which.
4. Open **Windows PowerShell** (Start → type "PowerShell"). No admin needed.
5. Run the collector. If Windows blocks the script, allow it for this one run:
   ```powershell
   powershell -ExecutionPolicy Bypass -File "<path>\collect_lf1_usb.ps1"
   ```
   (Replace `<path>` with the folder this file is in, e.g. the `env\` folder of the project.)
6. It writes `lf1_usb_report_<timestamp>.txt` next to the script. **Copy that file into the project** at `findings/data/` and tell Claude.

## Optional (fuller detail, official Microsoft tool)
For complete USB descriptors (config/interface/endpoints, like `lsusb -v`), Microsoft's **USBView** (`usbview.exe`, part of the Windows SDK/WDK "Debugging Tools for Windows") is a signed, read-only tool. Open it, select the LF1 in the tree, and File → Save. This is optional; the PowerShell report already captures the VID:PID, mode and device strings we need first.

## What the report tells us (and what Claude will do with it)
- The LF1's **VID:PID in this mode** (expected vendor `04da`; storage PID often the shared `2372`) and its **Product string** ("DMC-LF1").
- Whether it enumerated as **PTP/imaging** or **mass-storage** (the mode).
- This establishes the normal-mode baseline so that, *if* you later approve entering service mode, any new vendor-specific interface can be recognised by contrast. It does **not** by itself reveal any memory-read capability.

## What this does NOT do
No service mode, no camera commands, no card-content reading, no firmware access. It is purely "what USB device is this".
