"""Copy the Bedrock packs from a Geyser export into bedrock/ and print the Geyser config block.

Usage:
  python tools/publish_bedrock.py [source_dir]      (default: _incoming)

What it does for each pack in PACKS:
  * reads it from source_dir (Geyser's packs/ files, plus ModelEngine's generated_pack.zip)
  * compares its files with the copy already in bedrock/ (manifest.json and zip timestamps are ignored)
  * if the content changed, writes it to bedrock/<name>.zip with a higher version in manifest.json,
    because Bedrock clients cache packs by UUID + version and would keep the old copy otherwise
  * prints the resource-pack-urls block for Geyser's config.yml

It does not commit or push. Run `git add bedrock && git commit && git push` after checking the output.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "bedrock")
RAW = "https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/"

# source file (relative to source_dir) -> published name in bedrock/
PACKS = {
    "PF_main.mcpack": "PF_main.zip",
    "zFuseDungeons-Vault-Bedrock.mcpack": "FuseDungeons-Vault.zip",
    "extensions/geysermodelengineextension/ResourcePack/generated_pack.zip": "GeyserModelEngine.zip",
    "FuseCrates-Items.mcpack": "FuseCrates-Items.zip",
    "unicodes_guis.mcpack": "unicodes_guis.zip",
    # Small, but they must be URL packs too: one pack sent from Geyser's own disk makes Geyser send every pack
    # that way ("Mixing pack codecs will result in all UrlPackCodec delivered packs to fall back to non-cdn delivery")
    "FuseDungeons-MushroomFix.mcpack": "FuseDungeons-MushroomFix.zip",
    "GeyserDisplayEntityPack.mcpack": "GeyserDisplayEntityPack.zip",
    "GeyserOptionalPack.mcpack": "GeyserOptionalPack.zip",
    # Geyser's cache/player_skulls.mcpack. Geyser still makes it on every start, so GeyserDisplayEntity's
    # packs.skip-local-packs must name it. Its UUID changes when the custom skulls change: publish it again then.
    "player_skulls.mcpack": "player_skulls.zip",
    # The ACTIONS panel (FuseActions plugin). Built in the FuseActions repo: copy pack/FuseActions.mcpack to _incoming/.
    "FuseActions.mcpack": "FuseActions.zip",
}


def read_zip(path: str) -> tuple[dict, dict[str, bytes]]:
    with zipfile.ZipFile(path) as z:
        files = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir()}
    # Geyser's player_skulls.mcpack keeps everything in one top-level folder; Geyser accepts that, but a pack
    # downloaded by the client from a URL is safest with manifest.json at the top
    tops = {name.split("/", 1)[0] for name in files}
    if "manifest.json" not in files and len(tops) == 1 and f"{next(iter(tops))}/manifest.json" in files:
        prefix = next(iter(tops)) + "/"
        files = {name[len(prefix):]: data for name, data in files.items()}
    if "manifest.json" not in files:
        sys.exit(f"ERROR: {path} has no manifest.json at the top level")
    # Bedrock manifests may carry comments or trailing commas; the ones here are plain JSON
    manifest = json.loads(files["manifest.json"].decode("utf-8-sig"))
    return manifest, files


def shorten_paths(files: dict[str, bytes]) -> dict[str, bytes]:
    """Keep controller file paths under 80 characters, which some Bedrock platforms need.

    Only for folders where the client finds things by the identifier inside the JSON, so the file name is free.
    Textures, models and other files are referenced by path and are never renamed.
    """
    out = {}
    for name, data in files.items():
        folder = name.split("/", 1)[0]
        if len(name) >= 80 and folder in ("animation_controllers", "render_controllers"):
            suffix = "_" + hashlib.sha1(name.encode()).hexdigest()[:8] + ".json"
            stem = name.rsplit("/", 1)[1].split(".animation_controllers.json")[0].removesuffix(".json")
            name = f"{folder}/{stem[:79 - len(folder) - 1 - len(suffix)]}{suffix}"
        out[name] = data
    return out


def content_hash(files: dict[str, bytes]) -> str:
    h = hashlib.sha256()
    for name in sorted(files):
        if name == "manifest.json":
            continue
        h.update(name.encode() + b"\0" + hashlib.sha256(files[name]).digest())
    return h.hexdigest()


def version(manifest: dict) -> list[int]:
    return list(manifest["header"]["version"])


def set_version(manifest: dict, v: list[int]) -> None:
    manifest["header"]["version"] = v
    for module in manifest.get("modules", []):
        module["version"] = v


def write_zip(path: str, manifest: dict, files: dict[str, bytes]) -> None:
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("manifest.json", json.dumps(manifest, indent=2) + "\n")
        for name in sorted(files):
            if name != "manifest.json":
                z.writestr(name, files[name])
    os.replace(tmp, path)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # accents in the reminder survive pipes on Windows
    src = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "_incoming"))
    os.makedirs(OUT, exist_ok=True)
    urls = []
    for rel, name in PACKS.items():
        path = os.path.join(src, rel)
        dest = os.path.join(OUT, name)
        if not os.path.exists(path):
            print(f"skip    {name}: {rel} not in {src}")
            if os.path.exists(dest):
                urls.append(RAW + name)
            continue
        manifest, files = read_zip(path)
        files = shorten_paths(files)
        new_hash = content_hash(files)
        if os.path.exists(dest):
            old_manifest, old_files = read_zip(dest)
            if content_hash(old_files) == new_hash:
                print(f"same    {name} {'.'.join(map(str, version(old_manifest)))}")
                urls.append(RAW + name)
                continue
            v = max(version(manifest), version(old_manifest))
            if v == version(old_manifest):
                v = v[:2] + [v[2] + 1]
            note = "changed"
        else:
            v = version(manifest)
            note = "new    "
        set_version(manifest, v)
        write_zip(dest, manifest, files)
        size = os.path.getsize(dest)
        if size > 95 * 1024 * 1024:
            sys.exit(f"ERROR: {name} is {size >> 20} MB; GitHub refuses files over 100 MB")
        print(f"{note} {name} {'.'.join(map(str, v))} ({size / 1048576:.1f} MB) uuid {manifest['header']['uuid']}")
        urls.append(RAW + name)

    print("\nGeyser config.yml, under advanced:")
    print("    resource-pack-urls:")
    for u in urls:
        print(f"        - {u}")

    print("\nRECORDATORIO: ModelEngine ya no se actualiza solo. Si cambiaste modelos, copiá el generated_pack.zip\n"
          "nuevo a _incoming/extensions/geysermodelengineextension/ResourcePack/, corré este script, pusheá y\n"
          "reiniciá Geyser. Si no, los jugadores de Bedrock ven los modelos viejos.")


if __name__ == "__main__":
    main()
