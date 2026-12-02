# 39 — External confirmation of the LF1 encMode=3 classification, and a ready decryptor

*Date: 2026-12-02. Evidence from `iampaulc/open-camera-firmware`, a consolidated Lumix UPD
toolkit, and from direct correspondence on the r/Lumix thread. Read-only review of a public
repository.*

> This repository is the consolidated successor to the `lumix-upd-toolkit` evaluated in
> [note 35](35-upd-mode2-toolkit-comparison.md). That note tested its UPD **Mode 2** decoder,
> which does not cover encMode=3; read-only LF1 (encMode=3) support was added later, after this
> project's public thread. So note 35's "no offline route into the LF1" still holds — the added
> support is read-only unpack plus a key-dependent decryptor, not an offline break.

## Summary

An independent analysis of `LF1__V12.bin` reaches the same container classification recorded in
these notes, and the toolkit already contains a decryptor for this generation that only lacks the key. The
decryption problem for the LF1 therefore reduces to a single missing input — the 16-byte
device-resident key — while flashing remains blocked by the container signature.

## What an independent analysis reports

Container facts below carry **[EXT, matches this project's own measurements]** except the
signature identity, which is **[EXT, corroboration of an inference]** (note 04 infers ECDSA P-256;
it is not directly measured here).

The toolkit lists the DMC-LF1 as: 24 regions (8 plain/sparse, 16 encrypted),
**Read-only info / unpack — no CFW**. It independently reports, matching
[note 02](02-container-structure.md), [note 03](03-encryption-analysis.md) and
[note 04](04-authentication-fields.md):

- **encMode=3 / hashMode=3** container (the 2013-generation scheme, distinct from the
  2008–2012 encMode=1 / encMode=2 models).
- All code regions (`flg=3`) carry **unique 16-byte `param` values**, used as the candidate IV
  (the uniqueness is measured; the IV role stays a hypothesis per note 04).
- A **5-round AES-128-CBC** scheme (the reduced-round family).
- The 64-byte field at **0x220 is independently labelled an ECDSA P-256 signature**. This adds
  external corroboration to the inference in note 04. Its signed range and whether the updater
  enforces it remain unconfirmed (note 04), so it is the *presumed* flashing barrier, not a
  measured one.

## The ready decryptor

The toolkit includes a reduced-round AES-128-CBC decrypt routine (`rounds=5`, per-region slot as
candidate IV) **designed to** decrypt `flg=3` regions and check each plaintext SHA-256. It has
**not** been run against the LF1: no one holds the LF1 key, so this is an untested capability for
this body, and it also assumes plaintext-SHA-256 is the per-region digest input — unverified for
the LF1 (note 00). The documented way to obtain the key is the read-only RAM read over the vendor
USB service interface (notes 36–38). So no decryptor needs to be written for the LF1; the
unresolved inputs for decryption are the key itself and confirmation of the digest semantics.

## What is unchanged

- The key is **not in the `.bin`** and is not recoverable from the file alone (notes 03, 20); the ready decryptor still needs it supplied.
- **Flashing stays presumed-blocked** by the 0x220 signature; read-only decryption does not change
  that, and the signature's enforcement remains unconfirmed (note 04).
- No offline break of encMode=3 is claimed by any party.

## Collaboration

The maintainer added read-only LF1 support in response to this project's public thread and
solicits data from an encMode=3 body. The LF1 service-USB enumeration finding (note 36) was
shared with him as a possible live key-recovery path:
`iampaulc/open-camera-firmware` issue #2. Any device work offered there stays within the
read-only, donor-body-gated limits of note 37; no camera command has been sent.
