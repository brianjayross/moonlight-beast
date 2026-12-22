#!/usr/bin/env python3
"""Validate Moonlight Beast per-token NFT metadata JSON files."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_TRAITS = ["Head Features", "Eyes", "Face", "Background", "Body Type", "Accessory"]
OPTIONAL_TRAITS = ["Aura"]
ALLOWED_TRAITS = set(REQUIRED_TRAITS + OPTIONAL_TRAITS)

def _valid_cid(cid: str) -> bool:
    if re.fullmatch(r"Qm[1-9A-HJ-NP-Za-km-z]{44}", cid):
        return True
    return bool(re.fullmatch(r"b[a-z2-7]{20,}", cid))

def validate_file(path: Path, max_supply: int = 9999) -> list[str]:
    errors: list[str] = []
    label = str(path)
    try:
        data: Any = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"{label}: invalid or unreadable JSON ({exc})"]
    if not isinstance(data, dict):
        return [f"{label}: top-level JSON value must be an object"]

    token_id: int | None = None
    if path.stem.isdigit():
        token_id = int(path.stem)
    else:
        errors.append(f"{label}: filename must be the numeric Token ID, e.g. 123.json")
    if token_id is not None and not 1 <= token_id <= max_supply:
        errors.append(f"{label}: Token ID {token_id} is outside 1..{max_supply}")

    if "token_id" in data and token_id is not None:
        try:
            embedded_id = int(data["token_id"])
            if embedded_id != token_id:
                errors.append(f"{label}: embedded token_id {embedded_id} does not match filename ID {token_id}")
        except (TypeError, ValueError):
            errors.append(f"{label}: token_id must be an integer when supplied")

    for field in ("name", "description", "image"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{label}: required field '{field}' must be a non-empty string")

    name = data.get("name")
    if isinstance(name, str) and token_id is not None:
        match = re.search(r"#(\d+)\s*$", name)
        if match and int(match.group(1)) != token_id:
            errors.append(f"{label}: name suffix #{match.group(1)} does not match filename ID {token_id}")

    image = data.get("image")
    if isinstance(image, str) and image.strip():
        if not image.startswith("ipfs://"):
            errors.append(f"{label}: image must use an ipfs:// URI")
        else:
            target = image[len("ipfs://"):]
            cid, separator, asset_path = target.partition("/")
            if (not separator or not asset_path.strip() or not _valid_cid(cid)
                or any(marker in image.lower() for marker in ("placeholder", "...", "<cid>", "your_cid"))):
                errors.append(f"{label}: image URI must contain a real-looking IPFS CID and asset path")

    attributes = data.get("attributes")
    if not isinstance(attributes, list):
        errors.append(f"{label}: 'attributes' must be an array")
        return errors

    found: list[str] = []
    for index, attribute in enumerate(attributes):
        if not isinstance(attribute, dict):
            errors.append(f"{label}: attributes[{index}] must be an object")
            continue
        trait_type = attribute.get("trait_type")
        value = attribute.get("value")
        if not isinstance(trait_type, str) or not trait_type.strip():
            errors.append(f"{label}: attributes[{index}] is missing a valid trait_type")
            continue
        found.append(trait_type)
        if trait_type not in ALLOWED_TRAITS:
            errors.append(f"{label}: unsupported trait_type '{trait_type}'")
        if not isinstance(value, (str, int, float)) or isinstance(value, bool) or str(value).strip() == "":
            errors.append(f"{label}: trait '{trait_type}' must have a non-empty value")

    duplicates = sorted({trait for trait in found if found.count(trait) > 1})
    if duplicates:
        errors.append(f"{label}: duplicate trait_type(s): {', '.join(duplicates)}")
    missing = [trait for trait in REQUIRED_TRAITS if trait not in found]
    if missing:
        errors.append(f"{label}: missing required trait(s): {', '.join(missing)}")
    expected = [trait for trait in REQUIRED_TRAITS if trait in found]
    if "Aura" in found:
        expected.append("Aura")
    if found != expected:
        errors.append(f"{label}: trait order must be {', '.join(expected)}; found {', '.join(found)}")
    return errors

def validate_directory(metadata_dir: Path, max_supply: int = 9999) -> tuple[list[str], int]:
    files = sorted(metadata_dir.rglob("*.json"))
    if not files:
        return [f"No metadata JSON files found under {metadata_dir}"], 0
    errors: list[str] = []
    seen_ids: dict[int, Path] = {}
    for path in files:
        if path.stem.isdigit():
            token_id = int(path.stem)
            if token_id in seen_ids:
                errors.append(f"{path}: duplicate Token ID {token_id}; also found in {seen_ids[token_id]}")
            else:
                seen_ids[token_id] = path
        errors.extend(validate_file(path, max_supply=max_supply))
    return errors, len(files)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata-dir", type=Path, default=Path("metadata"))
    parser.add_argument("--max-supply", type=int, default=9999)
    args = parser.parse_args()
    if args.max_supply < 1:
        print("ERROR: --max-supply must be at least 1", file=sys.stderr)
        return 2
    if not args.metadata_dir.exists() or not args.metadata_dir.is_dir():
        print(f"ERROR: metadata directory does not exist: {args.metadata_dir}", file=sys.stderr)
        return 2
    errors, count = validate_directory(args.metadata_dir, args.max_supply)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"Validation failed: {len(errors)} issue(s) across {count} file(s).")
        return 1
    print(f"Validation passed: {count} metadata file(s); Token IDs and traits are consistent.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
