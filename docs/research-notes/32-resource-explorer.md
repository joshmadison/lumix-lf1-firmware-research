# 32 - Resource explorer: verified formats and offset correction

Updated: 2026-11-30. tools/pana_resource_explorer.py supports generation-aware inspection/extraction. Original inputs remain immutable; exports are separate files.

## Critical correction

The original 2013-generation branch treated directory offsets as absolute file positions. The correct rule is **absolute file offset = 0x200 + stored field**. The same mistake existed in ref_fw_analyze.py and fwpatch/engine.py. Synthetic fixtures copied that wrong convention, so their old tests did not detect it.

All three tools and synthetic fixtures are corrected. Real LF1/TZ30 regression tests independently compare all module ranges and stored digests. All eight clear modules in each image now verify as stored bytes. Earlier TZ40 digest classifications from the shifted extractor are withdrawn: they cannot establish provisioned/device-specific content or key location. A real TZ40 recheck remains necessary before replacing those historical observations with new measurements.

The fallback label is now unexplained-mismatch, not provisioned/device-specific. A mismatch alone cannot establish secret material or canonical device provisioning.

## TZ6 reference formats, reproduced this session

Downloaded published TZ6__130_DECRYPTED.bin has SHA-256 a9f2e39b0e41808371c29289dd5042d96423c960fca9e2ab0e2294141c243265. Payload MD5 d1ba6dcd0c7ba8e7c15fad33e6566919 equals the stored field. This verifies the published plaintext reference; it is not a new decryption from ciphertext.

- osddata: the current ASCII-compatible UTF-16LE extractor reports 655 occurrences, 410 unique strings. This is not a complete multilingual text decoder.
- osdover: magic 0x12345678 and hierarchical pointer-directory layout reproduced; pixel formats are still unresolved.
- LF1 osddata/osdover remain protected; matching TZ6 layouts are hypotheses until verified on LF1 plaintext.

Data: [resource_validation_2026-11-30.json](data/resource_validation_2026-11-30.json). See [35](35-tz30-comparison-and-parser-correction.md) for clear TZ30 PACK/LOAD references. Neither resource extraction nor reference patching establishes deployable LF1 firmware.
