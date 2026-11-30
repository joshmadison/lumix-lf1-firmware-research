# Lumix DMC-LF1 — Firmware Research

> Open research notes and read-only tooling for reverse-engineering the firmware of the
> **Panasonic Lumix DMC-LF1** compact camera — with the honest goal of one day running
> custom film simulations, nicer JPEG color, and a modernized UI **natively on the camera**.

**Status: 🧪 research / exploratory — currently _blocked_ at firmware decryption.**
No decryption key, no exploit, and **no copyrighted firmware** are included in this repo.
See **[Why it's blocked](#why-its-blocked)** before opening an issue titled "just brute-force it" 🙂.

---

## Why it's blocked

Running custom firmware on the LF1 means getting past **two independent locks**:

```mermaid
flowchart LR
    A["Official firmware<br/>LF1__V12.bin"] --> B{"🔒 Lock 1<br/>Encryption (AES)"}
    B -- "key lives on the camera,<br/>not in the file" --> C["Can't read or modify<br/>the real code"]
    C --> D{"🔒 Lock 2<br/>Signature check"}
    D -- "camera only boots firmware<br/>signed by Panasonic" --> E["Can't flash<br/>custom firmware"]
    E --> F(["🎯 Goal: native custom UI,<br/>film sims, color"])
    style F stroke-dasharray: 5 5
```

- **Lock 1 — Encryption.** The main firmware modules are encrypted (a CBC-mode block cipher of the **AES family** — though AES is not strictly proven for the LF1). The key is **not** in the
  distributed `.bin`; it lives on the device. It can't be brute-forced (AES-128 ≈ 3.4×10³⁸ keys) and
  can't be derived from the file. Realistically it can only be **read out of a running camera** over an
  (undocumented) service interface — the LF1's documented service surface exposes no such path
  ([finding 24](docs/research-notes/24-lf1-service-modes.md)).
- **Lock 2 — Signature.** Even with the key, the camera verifies an update's signature before
  accepting it. Current evidence is mixed on how strong this is ([finding 04](docs/research-notes/04-authentication-fields.md)).

👉 Full picture: **[Feasibility & what would unblock it](docs/research-notes/26-feasibility-without-decryption.md)**.

---

## What's in here

| Area | What | Start at |
| :-- | :-- | :-- |
| 📚 **Research notes** | Container format, encryption analysis, service modes, reference-model RE, feasibility | [`docs/`](docs/README.md) |
| 🧰 **Tools** | Read-only UPD container parser, resource explorer, MN10300 analysis, film-sim engine, patch architecture | [`tools/`](tools/README.md) |
| ✅ **Tests** | Runnable test suite (synthetic fixtures — no firmware needed) | [`tests/`](tests/) |
| ⚙️ **Environment** | Reproducible build scripts (MN10300 `objdump`, emulator), USB-descriptor workflow | [`env/`](env/) |

```mermaid
flowchart TD
    subgraph Repo
      R["README.md"] --> DOCS["docs/ — research notes"]
      R --> TOOLS["tools/ — read-only analysis + prototypes"]
      R --> TESTS["tests/ — synthetic, no firmware"]
      R --> ENV["env/ — reproducible build scripts"]
    end
    DOCS -. describes .-> TOOLS
    TOOLS -. verified by .-> TESTS
```

---

## Quickstart

```bash
# 1. deps (for the film-sim engine and demos)
pip install -r requirements.txt

# 2. run the test suite (no camera / firmware required)
bash tests/run_all.sh

# 3. inspect a Panasonic UPD firmware container you legally own
python3 -I tools/pana_resource_explorer.py info /path/to/your_firmware.bin
```

> ⚠️ This repo ships **no firmware**. Point the tools at a file you downloaded yourself from
> Panasonic (or your own dump). Nothing here decrypts the LF1 or writes to a camera.

---

## What we actually found (highlights)

- The **"UPD" container format** is fully mapped (header, module table, per-module digests). → [finding 02](docs/research-notes/02-container-structure.md)
- Encryption is a **CBC-mode block cipher (AES-family), not ECB and not a simple stream cipher** — but AES is **not proven** for the LF1. → [finding 03](docs/research-notes/03-encryption-analysis.md)
- The 2013 Venus generation is **heterogeneous** (an MN10300-family main core + a separate ARM subsystem). → [finding 29](docs/research-notes/29-advanced-re-environment.md)
- A **decrypted sibling (TZ6, 2009)** is our readable window into resource formats the LF1 locks: menu text (UTF-16LE) and an OSD graphics directory. → [finding 30](docs/research-notes/30-reference-firmware-re.md)
- We built a working **MN10300 disassembly toolchain** and a **film-simulation reference engine** (the color math a future native port must reproduce). → [finding 31](docs/research-notes/31-mn10300-toolchain-disassembly.md), [finding 33](docs/research-notes/33-filmsim-and-patch-architecture.md)

---

## Can this ever work?

Maybe — but not by computation. The realistic paths are the same ones that cracked the PSP/Wii:
someone **reads the key out of a running camera** once (it's shared across all LF1 units), and/or a
**signature-check flaw / exploit** is found. There's active work on a sibling model (the GX8). None of
this exists for the LF1 today. If you love the hardware but want modern software *now*, a
**DIY Raspberry Pi camera** gives you full software freedom — our film-sim engine runs on it directly.

---

## Contributing

Issues and PRs welcome — this is meant as a shared starting point. Please read
**[CONTRIBUTING.md](CONTRIBUTING.md)** first, especially the hard rule: **never commit firmware
binaries, decryption keys, or device-specific data** (serial numbers, ROM-backup dumps, USB captures).

## Legal

Interoperability / educational research on hardware the researcher owns.
**Not affiliated with Panasonic.** Contains no Panasonic firmware and no decryption keys.
See **[DISCLAIMER.md](DISCLAIMER.md)**. Code is licensed under the **[MIT License](LICENSE)**.
