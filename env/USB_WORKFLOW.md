# LF1 USB enumeration on Windows

The LF1 normal PC-mode measurement identified USB mass storage (04DA:2372). The measurements are Windows Plug and Play metadata. Raw USB descriptors were unavailable in that run. See the [recorded device observations](../docs/research-notes/34-firmware-access-and-comparison.md#device-observations).

## Collect model-level metadata

Connect the LF1 by USB and select its normal **PC** picture-transfer mode. From the repository root, run the scoped collector in PowerShell:

```powershell
.\env\collect_lf1_usb.ps1 -Lf1PnpOnly
```

The collector queries Windows for the LF1 USB parent and related storage node. It filters the visible fields and masks common instance identifier suffixes. Review any output before sharing it. WPD nodes associated with USB storage do not establish PTP support.

The collector's default mode produces a broader local report that can include the computer name, full device instance IDs, unrelated devices, and local paths. Keep the full report private. Share only model-level fields needed to support a finding, such as the vendor and product IDs, interface class, and storage driver. Neither mode accesses card contents or reads camera firmware.
