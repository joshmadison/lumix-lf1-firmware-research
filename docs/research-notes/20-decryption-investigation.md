# 20 - LF1 decryption investigation (FC-5.2)

Updated: 2026-11-30. Current evidence supersedes the earlier key-residency and offline-impossibility narrative. See the [comparative evidence](34-firmware-access-and-comparison.md) for subsequent tests.

**FC-5.2 is unmet.** A success requires the SHA-256 of a complete decoded LF1 region to equal its stored directory digest. That digest interpretation is supported by all eight clear LF1 regions and reference-model evidence; it has not yet received an encrypted LF1 positive control.

## Historical measured results

The public checkout includes the verifier and a smaller default candidate set. The historical candidate inventory and the wider experiment logs are retained in the research workspace. Running the default public tools does not reproduce the historical counts below.

- All 16 encrypted LF1 regions were tested against 71 public/image-derived AES-128 candidates, five/ten rounds, CBC(parameter/zero) and ECB: 6,816 full-region evaluations, no match.
- Additional per-entry derivations, standard AES-128/192/256 modes, reduced-round wider AES and public-key byte-order views produced 15,548 evaluations. After removing 36 overlaps, the combined record has 22,328 distinct region/key/method cases (22,364 evaluations), no match.
- A separate forward AES implementation, NIST/GM1 known answers, OpenSSL comparisons and complete-region reproductions validate the codec and measurement paths. Scope and controls are in the source research records.

## What the negatives do not prove

They do not locate the key, prove absence of a key from the image, identify the LF1 cipher, prove a particular IV interpretation, rule out all offline methods or establish camera USB capabilities. Arbitrary hash/concatenation permutations without new evidence now have low information value.

The public GM1 key 350481b566d22d5b89dc46775e644622 is explicitly published in upstream gm1-program-analysis.md and included in the tests. Older statements that no GM-generation key is public were incorrect. A GM1 key or device acquisition path does not automatically apply to LF1.

## Historical experiments, preserved with limits

The prior GH2 positive-control receipt records matching full-body SHA-256 7501269737da3fcba4b9483d9171b291b9c96bf08780eaa83b24128cffd512ea. That historical whole-image decryption was not rerun in this session; current controls independently verify standard and five-round AES transformations.

An earlier internal experiment summary reports 68 combinations, but its formula describes 70 nominal cases. Reserved/zero IV aliases reduce unique cases further. Without a raw historical trial log, 68 cannot be reconciled. Keep that file as a historical summary, not an exhaustive modern result or proof of key residency.

## Current useful direction

Study digest-verified neighboring-generation code and published decoder evidence. Official TZ30 was acquired and analyzed; its main program remains protected, while map_prog is a clear native-analysis reference. A legitimate documented decoder, compatible key or plaintext acquisition would be a stronger discriminator than more arbitrary key guesses. No camera action, flashing or authentication bypass is authorized by this report.
