<#  collect_lf1_usb.ps1  —  READ-ONLY normal-mode USB descriptor collector for the LF1
    Phase 5B / Stage 0.  Enumerates how Windows sees the LF1 when connected in its
    NORMAL USB mode (PC / PTP or Card-storage).  It only READS device properties that
    Windows already has — it sends NO commands to the camera, enters NO service mode,
    and changes NOTHING on the camera.  Safe to run.

    Usage:
      1. Charge the LF1 battery.
      2. Connect the LF1 to this PC with its USB cable and power it on.
      3. On the camera, choose the USB connection mode when prompted (PC / PictBridge(PTP)
         or the card-reader/storage option) — either is fine; note which you picked.
      4. In Windows PowerShell (no admin needed), run this script. It writes a report
         next to itself.
#>
param([switch]$Lf1PnpOnly)

if ($Lf1PnpOnly) {
    # Use PnP Manager directly when the CIM-backed cmdlets are unavailable.
    # Retain only model-relevant IDs and class metadata, never instance suffixes.
    $deviceId = 'USB\VID_04DA&PID_2372'
    $queryOptions = @('/deviceids', '/relations', '/services', '/interfaces', '/properties')
    $fields = 'VID_04DA&PID_2372|Class_08|USBSTOR|DiskDrive|DMC-LF1|usbstor\.inf|disk\.inf|Schnittstellenklassen-GUID|Interface Class GUID|Klassenname|Class Name|Klassen-GUID|Class GUID'
    function Write-Lf1Fields($lines) {
        $lines | Where-Object { $_ -match $fields } | ForEach-Object {
            $_ -replace '((?:USB|USBSTOR)\\[^\\\s]+)\\[^\s]+', '$1\[redacted]' `
               -replace '((?:USB|USBSTOR)#[^#\s]+)#[^#\s]+', '$1#[redacted]'
        }
    }

    $usb = & pnputil /enum-devices /connected /deviceid $deviceId @queryOptions
    if ($LASTEXITCODE -ne 0) { throw "PnPUtil failed with exit code $LASTEXITCODE" }
    "USB parent: $deviceId"
    Write-Lf1Fields $usb
    $children = $usb | ForEach-Object {
        if ($_ -match '(USBSTOR\\Disk&Ven_MATSHITA&Prod_DMC-LF1&Rev_[0-9a-f]+\\\S+)') {
            $Matches[1]
        }
    } | Sort-Object -Unique
    foreach ($child in $children) {
        "LF1 storage child:"
        $storage = & pnputil /enum-devices /connected /instanceid $child @queryOptions
        if ($LASTEXITCODE -ne 0) { throw "PnPUtil failed with exit code $LASTEXITCODE" }
        Write-Lf1Fields $storage
    }
    return
}
$ErrorActionPreference = 'SilentlyContinue'
$stamp   = Get-Date -Format 'yyyyMMdd-HHmmss'
$outDir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$outFile = Join-Path $outDir "lf1_usb_report_$stamp.txt"

function Out-Line { param($t) ; $t | Tee-Object -FilePath $outFile -Append | Out-Null }

Out-Line "LF1 normal-mode USB report  (read-only)  $stamp"
Out-Line ("Host: {0}  Windows {1}" -f $env:COMPUTERNAME, [System.Environment]::OSVersion.Version)
Out-Line ("PowerShell: {0}" -f $PSVersionTable.PSVersion)
Out-Line ("=" * 70)

# 1) All Panasonic (VID 04DA) USB devices, plus anything that looks like a Lumix/camera.
Out-Line "`n[1] Panasonic (VID_04DA) and camera-like USB devices"
$devs = Get-PnpDevice -PresentOnly |
    Where-Object { $_.InstanceId -match 'VID_04DA' -or $_.FriendlyName -match 'Lumix|DMC-|camera|LF1|PTP|Still Image|Mass Storage' }
if (-not $devs) { Out-Line "  (none found — is the camera connected, powered on, and in a USB mode?)" }
foreach ($d in $devs) {
    Out-Line ("`n  FriendlyName : {0}" -f $d.FriendlyName)
    Out-Line ("  Class        : {0}" -f $d.Class)
    Out-Line ("  Status       : {0}" -f $d.Status)
    Out-Line ("  InstanceId   : {0}" -f $d.InstanceId)   # contains VID_xxxx&PID_xxxx and serial
    foreach ($p in 'DEVPKEY_Device_BusReportedDeviceDesc','DEVPKEY_Device_Manufacturer','DEVPKEY_Device_Service','DEVPKEY_Device_HardwareIds','DEVPKEY_Device_CompatibleIds','DEVPKEY_Device_LocationInfo') {
        $v = (Get-PnpDeviceProperty -InstanceId $d.InstanceId -KeyName $p).Data
        if ($v) { Out-Line ("    {0,-34}: {1}" -f $p, ($v -join '; ')) }
    }
}

# 2) USB VID/PID summary parsed from instance ids (the key facts we need).
Out-Line "`n[2] VID:PID summary"
foreach ($d in $devs) {
    if ($d.InstanceId -match 'VID_([0-9A-Fa-f]{4}).*PID_([0-9A-Fa-f]{4})') {
        Out-Line ("  {0,-30}  VID:PID = {1}:{2}" -f $d.FriendlyName, $matches[1].ToLower(), $matches[2].ToLower())
    }
}

# 3) If it mounted as storage, record the mode (do NOT read card contents).
Out-Line "`n[3] Mass-storage presence (mode hint only; card contents NOT read)"
$disks = Get-Disk | Where-Object { $_.FriendlyName -match 'Panasonic|Lumix|DMC|MATSHITA|Mass Storage' }
if ($disks) { foreach ($k in $disks) { Out-Line ("  Disk: {0}  Bus={1}  Size={2}" -f $k.FriendlyName,$k.BusType,$k.Size) } }
else        { Out-Line "  (no camera mass-storage disk — likely PTP/MTP mode, which is expected and fine)" }

# 4) WPD / imaging device (PTP shows here).
Out-Line "`n[4] Imaging / portable (WPD) devices"
$wpd = Get-PnpDevice -PresentOnly -Class 'WPD','Image' | Where-Object { $_.FriendlyName -match 'Lumix|DMC|LF1|Panasonic|camera' }
if ($wpd) { foreach ($w in $wpd) { Out-Line ("  {0}  [{1}]  {2}" -f $w.FriendlyName,$w.Class,$w.InstanceId) } }
else      { Out-Line "  (none)" }

Out-Line ("`n" + ("=" * 70))
Out-Line "Done. Report saved to: $outFile"
Write-Host "`nReport written to: $outFile" -ForegroundColor Green
Write-Host "Put this file in the LumixLF1Hack project (findings/data/) and tell Claude." -ForegroundColor Green


