#!/usr/bin/env python3
"""Build FHD_Nanotech v2.0 and FHD_Nanogenesis v2.0 release builds + GitHub-ready SOURCE archives."""
import hashlib
import os
import sys
import zipfile
import tempfile

def decode_cachedata_bytes(data: bytes):
    with tempfile.NamedTemporaryFile(suffix=".dat", delete=False) as tf:
        tf.write(data)
        tp = tf.name
    try:
        res = decode_cachedata(tp)
        return res[0] if isinstance(res, tuple) else res
    finally:
        os.unlink(tp)

def decode_dat_bytes(data: bytes):
    with tempfile.NamedTemporaryFile(suffix=".dat", delete=False) as tf:
        tf.write(data)
        tp = tf.name
    try:
        res = decode_dat(tp); return res[0], res[1]
    finally:
        os.unlink(tp)

def encode_dat_bytes(tree, seed: int) -> bytes:
    return encode_dat(tree, seed)

sys.path.insert(0, os.path.abspath("work"))
from build_nanotech_v28_9 import decode_dat, encode_dat, find_block, set_block
from build_nanotech_v28_14 import decode_cachedata

OUT_DIR = os.path.abspath("artifacts/file_generation/ttl=63d/output")

SRC_NT = os.path.join(OUT_DIR, "FHD_Nanotech_V28_99bf_TEST_PKG_LOSSLESS.zip")
SRC_NG_LOSS = os.path.join(OUT_DIR, "FHD_Nanogenesis_V28_14_PKG_LOSSLESS.zip")
SRC_NG_HALF = os.path.join(OUT_DIR, "FHD_Nanogenesis_V28_14_HALF_FPS.zip")

DST_NT = os.path.join(OUT_DIR, "FHD_Nanotech_v2.0_PKG_LOSSLESS.zip")
DST_NT_SRC = os.path.join(OUT_DIR, "FHD_Nanotech_v2.0_SOURCE.zip")
DST_NG_LOSS = os.path.join(OUT_DIR, "FHD_Nanogenesis_v2.0_PKG_LOSSLESS.zip")
DST_NG_HALF = os.path.join(OUT_DIR, "FHD_Nanogenesis_v2.0_HALF_FPS.zip")
DST_NG_SRC = os.path.join(OUT_DIR, "FHD_Nanogenesis_v2.0_SOURCE.zip")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def render_blockpar_txt(tree, indent=0) -> str:
    lines = []
    pad = "  " * indent
    for kind, name, val in tree.get("entries", []):
        if kind == "param":
            s = str(val)
            if "\n" in s:
                lines.append(f"{pad}{name}=~")
                for ln in s.splitlines():
                    lines.append(f"{pad}  {ln}")
                lines.append(f"{pad}~")
            else:
                lines.append(f"{pad}{name}={s}")
        elif kind == "block":
            srt = " ^" if val.get("sorted") else ""
            lines.append(f"{pad}{name}{srt} {{")
            lines.append(render_blockpar_txt(val, indent + 1))
            lines.append(f"{pad}}}")
    return "\n".join(lines)


def set_param_value(blk, key, new_val):
    for i, (kind, name, val) in enumerate(blk["entries"]):
        if kind == "param" and name == key:
            blk["entries"][i] = (kind, name, new_val)
            return True
    raise KeyError(f"Param {key} not found")


def get_param_value(blk, key):
    for kind, name, val in blk["entries"]:
        if kind == "param" and name == key:
            return val
    raise KeyError(f"Param {key} not found")


NT_MODULE_INFO = (
    "Name=FHD_Nanotech\r\n"
    "Section=FHD_MODS\r\n"
    "Author=Prolog_D\r\n"
    "Dependence=\r\n"
    "Conflict=\r\n"
    "Priority=5\r\n"
    "Languages=Rus,Eng\r\n"
    "SmallDescription=<color=0,132,15>Нанотехник (FHD_Nanotech)</color>\r\n"
    "SmallDescription=<color=255,215,0>ver.2.0</color>\r\n"
    "SmallDescription=Прокачиваемый корпус 0-40 ур., 20 талантов, 3 Бога, шкала сложности 50-200%, без DLL.\r\n"
    "FullDescription=Добавляет прокачиваемый корпус Нанотехника (0-40 ур., 20 ребалансированных талантов, выбор Бога на 20 ур. — Блазер/Келлер/Террон, динамический масштаб опыта и размера корпуса по сложности 50/100/150/200%, обмен нодов и протоплазмы 10:1). До ГТУ 5 корпус продаётся на Научных и Военных станциях через штатный диалог «Купить нанокорпус» (всегда 0 ур. по расчётной цене от ГТУ; там же доступен сброс любого таланта за 500 нодов и 100000 cr), а с ГТУ 5 появляется и в обычных магазинах. Без FHD_Nanogenesis смена облика продолжается на 20, 22, 25, 27, 31, 34, 37 и 39 ур.; при подключённом FHD_Nanogenesis 8 уникальных обликов выпадают на 20, 23, 26, 29, 32, 35, 38 и 40 ур., а обычные/модовые корпуса чередуются на 22, 25, 27, 31, 34, 37 и 39 ур. Поддерживает нативное масштабирование FHD_GameScale2 (100%-200%), авто-адаптацию с FHD_LeftStats, совместимость с FHD_Artifacts и «Трансформацию генов» на 40 ур. Этот мод можно безопасно отключить в настройках игры в разделе «FHD ОТКЛЮЧИТЬ», следуя инструкции в разделе.\r\n"
    "FullDescription=<color=0,132,15>Установка:</color> Mods\\FHD_MODS\\FHD_Nanotech\r\n"
    "SmallDescription=------------------------------------  <color=0,200,255>ENG</color>  ----------------------------------------\r\n"
    "FullDescription=------------------------------------  <color=0,200,255>ENG</color>  ----------------------------------------\r\n"
    "Languages=Eng,Rus\r\n"
    "SmallDescription=<color=0,132,15>Nanotech Hull (FHD_Nanotech)</color>\r\n"
    "SmallDescription=<color=255,215,0>ver.2.0</color>\r\n"
    "SmallDescription=Upgradeable Lv.0-40 hull, 20 talents, 3 Gods, 50-200% difficulty scaling, zero DLL.\r\n"
    "FullDescription=Adds an upgradeable Nanotech hull (Lv.0-40, 20 rebalanced talents, Lv.20 God choice — Blazer/Keller/Terron, dynamic 50/100/150/200% difficulty scaling for XP and hull size, 10:1 nodes and protoplasm exchange). Before GTU 5 the hull is sold via a native dialog at Science/Military stations (always Lv.0 at GTU-calculated price; also offers resetting any talent for 500 nodes + 100000 cr), and spawns in regular shops from GTU 5+. Without FHD_Nanogenesis hull evolution continues at Lv.20, 22, 25, 27, 31, 34, 37 and 39; with FHD_Nanogenesis installed, all 8 unique skins appear at Lv.20, 23, 26, 29, 32, 35, 38 and 40 while standard/mod hulls interleave at Lv.22, 25, 27, 31, 34, 37 and 39. Features native FHD_GameScale2 (100%-200%) scaling, automatic FHD_LeftStats mirroring, FHD_Artifacts integration, and Lv.40 Gene Transformation. This mod can be safely uninstalled in the game Settings under the \"FHD Uninstall\" section by following the instructions there.\r\n"
    "FullDescription=<color=0,132,15>Installation:</color> Mods\\FHD_MODS\\FHD_Nanotech\r\n"
)

NG_MODULE_INFO = (
    "Name=FHD_Nanogenesis\r\n"
    "Section=FHD_MODS\r\n"
    "Author=Prolog_D\r\n"
    "Dependence=FHD_Nanotech\r\n"
    "Conflict=\r\n"
    "Priority=6\r\n"
    "Languages=Rus,Eng\r\n"
    "SmallDescription=<color=0,132,15>Наногенезис (FHD_Nanogenesis)</color>\r\n"
    "SmallDescription=<color=255,215,0>ver.2.0</color>\r\n"
    "SmallDescription=8 уникальных обликов корпуса (20, 23, 26, 29, 32, 35, 38, 40 ур.) для FHD_Nanotech.\r\n"
    "FullDescription=Добавляет 8 уникальных обликов корпуса (Наногенез, Симбионт, Эон, Конструкт, Атлас, Аврора, Гелиос, Ирида) для мода FHD_Nanotech v2.0 на чистых слотах 171-178 без конфликтов с доминаторами и сторонними модами. Облики открываются в процессе эволюции на уровнях 20, 23, 26, 29, 32, 35, 38 и 40 и доступны в меню «Трансформ» на 40 уровне. Этот мод можно безопасно отключить вместе с FHD_Nanotech в настройках игры в разделе «FHD ОТКЛЮЧИТЬ», следуя инструкции в разделе.\r\n"
    "FullDescription=<color=0,132,15>Установка:</color> Mods\\FHD_MODS\\FHD_Nanogenesis\r\n"
    "SmallDescription=------------------------------------  <color=0,200,255>ENG</color>  ----------------------------------------\r\n"
    "FullDescription=------------------------------------  <color=0,200,255>ENG</color>  ----------------------------------------\r\n"
    "Languages=Eng,Rus\r\n"
    "SmallDescription=<color=0,132,15>Nanogenesis (FHD_Nanogenesis)</color>\r\n"
    "SmallDescription=<color=255,215,0>ver.2.0</color>\r\n"
    "SmallDescription=8 unique hull skins (Lv.20, 23, 26, 29, 32, 35, 38, 40) for FHD_Nanotech.\r\n"
    "FullDescription=Adds 8 unique hull appearances (Nanogenesis, Symbiont, Aeon, Construct, Atlas, Aurora, Helios, Irida) for FHD_Nanotech v2.0 on clean slots 171-178 without conflicting with Dominators or other hull mods. Skins unlock during evolution at levels 20, 23, 26, 29, 32, 35, 38 and 40 and are selectable via the Lv.40 Transform menu. This mod can be safely uninstalled alongside FHD_Nanotech in the game Settings under the \"FHD Uninstall\" section by following the instructions there.\r\n"
    "FullDescription=<color=0,132,15>Installation:</color> Mods\\FHD_MODS\\FHD_Nanogenesis\r\n"
)


def build_nanotech_v2_0():
    print("[1/4] Building FHD_Nanotech_v2.0_PKG_LOSSLESS.zip ...")
    cfg_dumps = {}
    asset_hashes = {}
    install_txt_utf8 = ""

    with zipfile.ZipFile(SRC_NT, "r") as zin, zipfile.ZipFile(DST_NT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zout:
        for info in zin.infolist():
            fn = info.filename
            if fn.lower().endswith(".dll"):
                raise RuntimeError(f"DLL forbidden in release: {fn}")
            data = zin.read(fn)

            if fn.endswith("/ModuleInfo.txt"):
                data = NT_MODULE_INFO.encode("cp1251")
            elif fn.endswith("/CFG/Rus/Lang.dat") or fn.endswith("/CFG/Eng/Lang.dat"):
                lang_key = "Rus_Lang" if "/Rus/" in fn else "Eng_Lang"
                tree, seed = decode_dat_bytes(data)
                fhdnt = find_block(tree, "FHDNT")
                old_tm = get_param_value(fhdnt, "TestMode")
                set_param_value(fhdnt, "TestMode", "0")
                data = encode_dat_bytes(tree, seed)
                # Round-trip verify
                tree_rt, _ = decode_dat_bytes(data)
                new_tm = get_param_value(find_block(tree_rt, "FHDNT"), "TestMode")
                assert new_tm == "0", f"TestMode roundtrip failed for {lang_key}"
                print(f"  {lang_key}: TestMode {old_tm} -> {new_tm} (round-trip OK)")
                cfg_dumps[lang_key] = render_blockpar_txt(tree_rt)
            elif fn.endswith("/CFG/Main.dat"):
                tree, _ = decode_dat_bytes(data)
                cfg_dumps["Main"] = render_blockpar_txt(tree)
            elif fn.endswith("/CFG/CacheData.dat"):
                tree = decode_cachedata_bytes(data)
                cfg_dumps["CacheData"] = render_blockpar_txt(tree)
            elif fn.endswith("/INSTALL.TXT"):
                install_txt_utf8 = data.decode("utf-16")
            elif fn.endswith(".pkg") or fn.endswith(".scr"):
                asset_hashes[fn] = (len(data), sha256_bytes(data))

            # Preserve STORE for .pkg? Actually ZIP_DEFLATED is fine or keep original compress_type
            ctype = zipfile.ZIP_STORED if fn.endswith(".pkg") else zipfile.ZIP_DEFLATED
            zout.writestr(fn, data, compress_type=ctype)

    print(f"  -> {DST_NT} ({os.path.getsize(DST_NT)/1048576:.2f} MB, SHA256={sha256_file(DST_NT)[:16]}...)")

    print("[2/4] Building FHD_Nanotech_v2.0_SOURCE.zip ...")
    readme = """# FHD_Nanotech v2.0 — Source Package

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
"""
    gitignore = """*.dat
*.pkg
*.scr
*.dll
*.zip
__pycache__/
*.pyc
.DS_Store
"""
    workflow = """name: Validate FHD_Nanotech Source
on: [push, pull_request]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Check text sources exist
        run: |
          test -f cfg_txt/Main.txt
          test -f cfg_txt/CacheData.txt
          test -f cfg_txt/Rus_Lang.txt
          test -f cfg_txt/Eng_Lang.txt
          test -f ModuleInfo.txt
          test -f INSTALL.TXT
          grep -q "TestMode=0" cfg_txt/Rus_Lang.txt
          grep -q "TestMode=0" cfg_txt/Eng_Lang.txt
"""
    manifest_lines = [
        "# FHD_Nanotech v2.0 Binary Asset SHA-256 Manifest",
        f"# Release Archive: FHD_Nanotech_v2.0_PKG_LOSSLESS.zip",
        f"# Release SHA-256: {sha256_file(DST_NT)}",
        "",
    ]
    for fn, (sz, h) in sorted(asset_hashes.items()):
        manifest_lines.append(f"{h}  {sz:>10d}  {fn}")

    with open(__file__, "r", encoding="utf-8") as sf:
        build_script_src = sf.read()

    with zipfile.ZipFile(DST_NT_SRC, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zsrc:
        prefix = "FHD_Nanotech_v2.0_SOURCE/"
        zsrc.writestr(prefix + "README.md", readme.encode("utf-8"))
        zsrc.writestr(prefix + ".gitignore", gitignore.encode("utf-8"))
        zsrc.writestr(prefix + ".github/workflows/build.yml", workflow.encode("utf-8"))
        zsrc.writestr(prefix + "ModuleInfo.txt", NT_MODULE_INFO.replace("\r\n", "\n").encode("utf-8"))
        zsrc.writestr(prefix + "INSTALL.TXT", install_txt_utf8.replace("\r\n", "\n").encode("utf-8"))
        zsrc.writestr(prefix + "MANIFEST_ASSETS.txt", "\n".join(manifest_lines).encode("utf-8"))
        zsrc.writestr(prefix + "scripts/build_v2_0_release.py", build_script_src.encode("utf-8"))
        for k, txt in sorted(cfg_dumps.items()):
            zsrc.writestr(prefix + f"cfg_txt/{k}.txt", txt.encode("utf-8"))

    print(f"  -> {DST_NT_SRC} ({os.path.getsize(DST_NT_SRC)/1024:.1f} KB, SHA256={sha256_file(DST_NT_SRC)[:16]}...)")


def build_nanogenesis_v2_0():
    print("[3/4] Building FHD_Nanogenesis v2.0 (PKG_LOSSLESS + HALF_FPS) ...")
    cfg_dumps = {}
    asset_hashes = {}
    install_txt_utf8 = ""

    for label, src_zip, dst_zip in [
        ("PKG_LOSSLESS", SRC_NG_LOSS, DST_NG_LOSS),
        ("HALF_FPS", SRC_NG_HALF, DST_NG_HALF),
    ]:
        with zipfile.ZipFile(src_zip, "r") as zin, zipfile.ZipFile(dst_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zout:
            for info in zin.infolist():
                fn = info.filename
                if fn.lower().endswith(".dll"):
                    raise RuntimeError(f"DLL forbidden in release: {fn}")
                data = zin.read(fn)

                if fn.endswith("/ModuleInfo.txt"):
                    data = NG_MODULE_INFO.encode("cp1251")
                elif label == "PKG_LOSSLESS":
                    if fn.endswith("/CFG/Rus/Lang.dat"):
                        cfg_dumps["Rus_Lang"] = render_blockpar_txt(decode_dat_bytes(data)[0])
                    elif fn.endswith("/CFG/Eng/Lang.dat"):
                        cfg_dumps["Eng_Lang"] = render_blockpar_txt(decode_dat_bytes(data)[0])
                    elif fn.endswith("/CFG/Main.dat"):
                        cfg_dumps["Main"] = render_blockpar_txt(decode_dat_bytes(data)[0])
                    elif fn.endswith("/CFG/CacheData.dat"):
                        cfg_dumps["CacheData"] = render_blockpar_txt(decode_cachedata_bytes(data))
                    elif fn.endswith("/INSTALL.TXT"):
                        install_txt_utf8 = data.decode("utf-16")

                if fn.endswith(".pkg"):
                    asset_hashes[f"{label}:{fn}"] = (len(data), sha256_bytes(data))

                ctype = zipfile.ZIP_STORED if fn.endswith(".pkg") else zipfile.ZIP_DEFLATED
                zout.writestr(fn, data, compress_type=ctype)
        print(f"  -> {dst_zip} ({os.path.getsize(dst_zip)/1048576:.2f} MB, SHA256={sha256_file(dst_zip)[:16]}...)")

    print("[4/4] Building FHD_Nanogenesis_v2.0_SOURCE.zip ...")
    readme = """# FHD_Nanogenesis v2.0 — Source Package

Addon mod for **FHD_Nanotech v2.0** (Space Rangers HD: A War Apart / КР2HD) by **Prolog_D**.

## Overview / Описание
- **Zero DLL**, zero script overrides — pure data & art addon (`Priority=6`, `Dependence=FHD_Nanotech`).
- Adds **8 unique hull skins** on clean non-conflicting slots **171–178**:
  `171` Nanogenesis, `172` Symbiont, `173` Aeon, `174` Construct, `175` Atlas, `176` Aurora, `177` Helios, `178` Irida.
- Evolution levels: **20, 23, 26, 29, 32, 35, 38, 40** + selectable at Lv.40 Transform menu.
- Full bilingual **Rus + Eng** localization.
- Available in two asset variants:
  - `FHD_Nanogenesis_v2.0_PKG_LOSSLESS.zip` — full-FPS lossless GI/GAI animations (recommended).
  - `FHD_Nanogenesis_v2.0_HALF_FPS.zip` — lightweight half-FPS animations (~50% smaller footprint).

## Repository Layout
- `cfg_txt/Main.txt`, `cfg_txt/CacheData.txt`, `cfg_txt/Rus_Lang.txt`, `cfg_txt/Eng_Lang.txt`
- `ModuleInfo.txt`, `INSTALL.TXT`, `MANIFEST_ASSETS.txt`
"""
    gitignore = """*.dat
*.pkg
*.dll
*.zip
__pycache__/
*.pyc
.DS_Store
"""
    workflow = """name: Validate FHD_Nanogenesis Source
on: [push, pull_request]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Check text sources exist
        run: |
          test -f cfg_txt/Main.txt
          test -f cfg_txt/CacheData.txt
          test -f cfg_txt/Rus_Lang.txt
          test -f cfg_txt/Eng_Lang.txt
          test -f ModuleInfo.txt
          test -f INSTALL.TXT
"""
    manifest_lines = [
        "# FHD_Nanogenesis v2.0 Binary Asset SHA-256 Manifest",
        f"# PKG_LOSSLESS SHA-256: {sha256_file(DST_NG_LOSS)}",
        f"# HALF_FPS     SHA-256: {sha256_file(DST_NG_HALF)}",
        "",
    ]
    for fn, (sz, h) in sorted(asset_hashes.items()):
        manifest_lines.append(f"{h}  {sz:>10d}  {fn}")

    with zipfile.ZipFile(DST_NG_SRC, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zsrc:
        prefix = "FHD_Nanogenesis_v2.0_SOURCE/"
        zsrc.writestr(prefix + "README.md", readme.encode("utf-8"))
        zsrc.writestr(prefix + ".gitignore", gitignore.encode("utf-8"))
        zsrc.writestr(prefix + ".github/workflows/build.yml", workflow.encode("utf-8"))
        zsrc.writestr(prefix + "ModuleInfo.txt", NG_MODULE_INFO.replace("\r\n", "\n").encode("utf-8"))
        zsrc.writestr(prefix + "INSTALL.TXT", install_txt_utf8.replace("\r\n", "\n").encode("utf-8"))
        zsrc.writestr(prefix + "MANIFEST_ASSETS.txt", "\n".join(manifest_lines).encode("utf-8"))
        for k, txt in sorted(cfg_dumps.items()):
            zsrc.writestr(prefix + f"cfg_txt/{k}.txt", txt.encode("utf-8"))

    print(f"  -> {DST_NG_SRC} ({os.path.getsize(DST_NG_SRC)/1024:.1f} KB, SHA256={sha256_file(DST_NG_SRC)[:16]}...)")


if __name__ == "__main__":
    build_nanotech_v2_0()
    build_nanogenesis_v2_0()
    print("ALL v2.0 ARCHIVES BUILT SUCCESSFULLY.")
