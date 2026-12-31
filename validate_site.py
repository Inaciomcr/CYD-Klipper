import json
from pathlib import Path


SITE_ROOT = Path("_site")
SITE_URL = "https://inaciomcr.github.io/CYD-Klipper"

index_path = SITE_ROOT / "index.html"
if not index_path.is_file():
    raise SystemExit(f"Generated installer page is missing: {index_path}")

index = index_path.read_text(encoding="utf-8")
manifest_reference = f'manifest="{SITE_URL}/${{esp}}.json"'
if manifest_reference not in index:
    raise SystemExit("Installer page does not reference the fork's manifest URL")

ota_path = SITE_ROOT / "OTA.json"
if not ota_path.is_file():
    raise SystemExit(f"Generated OTA manifest is missing: {ota_path}")

ota_manifest = json.loads(ota_path.read_text(encoding="utf-8"))
configurations = ota_manifest.get("Configurations", [])
if not configurations:
    raise SystemExit("No OTA configurations were generated")

site_root = SITE_ROOT.resolve()
for configuration in configurations:
    board = configuration["Board"]
    manifest_path = SITE_ROOT / f"{board}.json"
    if not manifest_path.is_file():
        raise SystemExit(f"Installer manifest is missing for {board}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    builds = manifest.get("builds", [])
    if not builds:
        raise SystemExit(f"No firmware build data in {manifest_path.name}")

    for build in builds:
        for part in build.get("parts", []):
            asset_path = (SITE_ROOT / part["path"]).resolve()
            if not asset_path.is_relative_to(site_root) or not asset_path.is_file():
                raise SystemExit(
                    f"Missing installer asset {part['path']} from {manifest_path.name}"
                )

    expected_url = f"{SITE_URL}/out/{board}/firmware.bin"
    firmware_path = SITE_ROOT / "out" / board / "firmware.bin"
    if configuration["URL"] != expected_url or not firmware_path.is_file():
        raise SystemExit(f"Invalid OTA URL or missing firmware for {board}")

print(f"Validated the installer and OTA assets for {len(configurations)} boards")
