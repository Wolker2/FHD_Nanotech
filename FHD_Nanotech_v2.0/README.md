# FHD_Nanotech v2.0 — Source Package

Space Rangers HD: A War Apart (SRHD / КР2HD) mod by **Prolog_D**.

## Overview / Описание
- **Zero DLL** pure BlockPar + RScript + native `.scr` v8 mod.
- Upgradeable Nanotech hull **Lv.0–40**, **20 rebalanced talents**, Lv.20 **God choice** (Blazer / Keller / Terron), **FHD_Artifacts** synergy, **FHD_LeftStats** & **FHD_GameScale2** (100%–200%) native UI scaling.
- Dynamic difficulty scaling anchored at 100%: **50% / 100% / 150% / 200%** (`XPScaleDiff = 75/100/125/150`, `DiffSizeScale = 90/100/115/135`), 10:1 Nodes & Protoplasm exchange, talent reset for 500 nodes + 100,000 cr.
- Interleaved Lv.20–40 evolution schedule:
  - With `FHD_Nanogenesis v2.0`: NanoGenesis unique skins on **20, 23, 26, 29, 32, 35, 38, 40**; standard/mod skins on **22, 25, 27, 31, 34, 37, 39**.
  - Without `FHD_Nanogenesis`: standard/mod skins on **0..20, 22, 25, 27, 31, 34, 37, 39**.
- Autonomous **FHD_SafeUninstall** (slot 1, CodeV2 `srt=1`, embedded in `MainPanel.Panel[0]`).
- Release build has `FHDNT.TestMode=0` in both `Rus/Lang.dat` and `Eng/Lang.dat`.

## Repository Layout
- `cfg_txt/Main.txt` — Human-readable BlockPar dump of `CFG/Main.dat`
- `cfg_txt/CacheData.txt` — Human-readable BlockPar dump of `CFG/CacheData.dat`
- `cfg_txt/Rus_Lang.txt` — Human-readable BlockPar dump of `CFG/Rus/Lang.dat`
- `cfg_txt/Eng_Lang.txt` — Human-readable BlockPar dump of `CFG/Eng/Lang.dat`
- `ModuleInfo.txt` — UTF-8 readable metadata (release build encodes to CP1251 + CRLF)
- `INSTALL.TXT` — UTF-8 readable PKG mount manifest (release build encodes to UTF-16LE BOM)
- `MANIFEST_ASSETS.txt` — SHA-256 verification manifest of release binary assets (`FHD_Nanotech.pkg`, `FHDNT_BuyHull.scr`)
- `scripts/build_v2_0_release.py` — Release packaging script

> Binary assets (`.pkg`, `.dat`, `.scr`) are intentionally omitted from the GitHub source package and published in the companion release archive `FHD_Nanotech_v2.0_PKG_LOSSLESS.zip`.
