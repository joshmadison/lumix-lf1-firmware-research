# 07 — Publicly Documented Firmware-Extension Mechanisms (comparable cameras)

Research status and confidence labels are summarized in the [evidence baseline](00-CONSOLIDATED-BASELINE.md).

Survey of *how* people have run custom behaviour on cameras in this class, and whether each route plausibly applies to the LF1. None of these has been attempted on the LF1 in this study.

## Model-specific precedents

- Panasonic documents the stock LF1 update workflow. The LF1 64-byte candidate authentication field and enforcement behavior remain unresolved. Related Lumix research reports model-specific update behavior.
- CHDK illustrates co-resident extensions on supported Canon models. The SIGMA fp factory-shell and SD-loading report is specific to that camera. No LF1 SD-loading hook has been established.
- Service features vary by model. The LF1 manual describes diagnostics and setup/calibration export. A supported LF1 native program export has yet to be identified.
- Vendor activation codes and PTool parameter changes illustrate different extension mechanisms for particular cameras. No equivalent LF1 customization mechanism has been demonstrated.

Access to readable LF1 code would allow investigation of loaders, resources, and stock behavior. A reversible extension remains a design goal and requires independent validation.

## Sources
- Panasonic SD-update instructions: https://help.na.panasonic.com/?p=412710
- GM5 service-mode ROM backup (forum): https://www.dpreview.com/forums/post/66493752
- Panasonic service-mode (FZ30 service manual excerpt): https://homenol.blogspot.com/2018/03/panasonic-lumix-digital-camera.html
- SIGMA fp AutoRun.txt / factory shell writeup: https://www.cined.com/?p=446605
- Panasonic extended-function activation (S5M2): https://av.jpn.support.panasonic.com/support/global/cs/dsc/download/ff/enhance/s5m2/index.html
- flickering-star repo (service USB; "SD autorun … under investigation").
