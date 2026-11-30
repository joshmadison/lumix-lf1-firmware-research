# 34 — LF1 firmware access and comparative evidence

Research record through 2026-11-30. Readable LF1-native code and recovery of a protected update region are distinct milestones. A provenance-verified installed image could establish native code and architecture. A recovered update region must separately match its full directory SHA-256 (FC-5.2). Neither milestone has been met.

## LF1 update observations

- The V1.2 ZIP and Windows self-extracting archive yield the same firmware payload. The Windows executable was inspected as an archive. No alternate readable update payload was identified. [Distribution hashes and archive metadata](data/lf1_distribution_audit_2026-11-30.json)
- The eight flag-2 spans match SHA-256 as stored. The 16 flag-3 spans match neither their stored bytes nor the 1,920 boundary variants and 96 simple directory-field framings tested. Equal declared digests in the vendor `eep_ow_a` and `eep_ow_b` entries occur alongside distinct parameters, addresses and stored bytes. A common intermediate or canonical object is compatible with these observations. [Alias comparison](data/lf1_alias_representation_2026-11-30.json)
- Six bounded standard decompression probes at each of the 16 protected region starts were rejected after positive and trailing-data controls. This limits ordinary unwrapped streams under the tested conditions. Proprietary framing, other codecs, and compression inside a protected representation remain open. [Compression results](data/lf1_compression_probe_2026-11-30.json)
- V1.1 and V1.2 have the same 24 names, sizes and flags. All eight clear entries are unchanged. Ten protected entries retain their declared digest even though all 16 have different stored hashes and parameters. None of the protected digests matched a complete clear span from either revision. V1.1 came from a third-party archive lead and was checked against model, revision, CRC and clear digests. An independent manufacturer checksum was unavailable. [Panasonic release history](https://av.jpn.support.panasonic.com/support/global/cs/dsc/download/LF1/index.html) · [V1.1 archive listing](https://www.touslesdrivers.com/index.php?v_code=38351&v_page=23) · [Per-region comparison](data/lf1_v11_v12_comparison.json)

## Comparative results

TZ30, SZ5, FT5/TS5, TZ37/TZ27, SZ7 and TZ40 share the declared LF1 `opedata` digest `92de42832f37b97eb8c7a2a3b59b7ca4e1f24cdd74d77d8a8319a6828c603559` at 163,840 bytes in flag-3 entries. SZ9 declares a different digest. FT5 and TS5 carry identical update payloads. The corpus grew to 13 distinct payloads or package members and 241 indexed modules. No verified complete readable module matched a protected LF1 digest. [Corpus manifest and hashes](data/comparative_corpus_summary.json) · [SZ9, SZ5 and FT5/TS5 measurements](data/lf1_compact_reference_comparison.json)

[Panasonic TZ30 download](https://av.jpn.support.panasonic.com/support/global/cs/dsc/download/TZ30_31_ZS20/index2.html). TZ30 has a clear, digest-verified `map_prog` with a `LOAD` header and evidence supporting AM33 navigation code at `0x79600000`. This result is specific to that module. Two TZ55 members each contain six bounded MIPS ELF32 candidates. The tested headers and file-backed extents yielded no LF1 digest match. Neither reference establishes the LF1 ISA.

## Device observations

In normal PC mode, one LF1 V1.2 enumerated in Windows as USB mass storage `04DA:2372` (class/subclass/protocol `08/06/50`). Raw USB descriptors were unavailable. Windows device metadata established the storage interface and supplied no evidence of a native-code export.

The documented ROM BACKUP workflow yielded structured setup and calibration records. The two exports decoded to 32 KiB and 8 KiB. Neither endian rendering matched any of the 24 V1.2 directory digests or appeared as an exact span in a stored region. These results are scoped to the tested exports. Owner data and device identifiers are excluded.

## Next evidence needed

A provenance-verified readable LF1 program image, a verified complete readable digest match, or a documented LF1-compatible decoder would advance native-code research. Installation requires separate validation.
