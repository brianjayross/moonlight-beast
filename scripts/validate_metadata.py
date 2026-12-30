#!/usr/bin/env python3
"""Validate Moonlight Beast per-token files or a collection-wide JSON export."""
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

def _token_id_from_name(name: Any) -> int | None:
    if not isinstance(name, str):
        return None
    match = re.search(r"#(\d+)\s*$", name)
    return int(match.group(1)) if match else None

def _integer_token_id(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value

def _derive_token_id(record: dict[str, Any], path: Path, use_filename: bool) -> int | None:
    if use_filename and path.stem.isdigit():
        return int(path.stem)
    if record.get("token_id") is not None:
        return _integer_token_id(record["token_id"])
    return _token_id_from_name(record.get("name"))

def _validate_record(data: Any, label: str, token_id: int | None, max_supply: int) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return [f"{label}: metadata record must be a JSON object"]

    if token_id is None:
        errors.append(f"{label}: cannot determine Token ID; use a numeric filename, token_id field, or name ending in #TokenID")
    elif not 1 <= token_id <= max_supply:
        errors.append(f"{label}: Token ID {token_id} is outside 1..{max_supply}")

    if "token_id" in data:
        embedded_id = _integer_token_id(data["token_id"])
        if embedded_id is None:
            errors.append(f"{label}: token_id must be an integer when supplied")
        else:
            if token_id is not None and embedded_id != token_id:
                errors.append(f"{label}: embedded token_id {embedded_id} does not match resolved ID {token_id}")

    for field in ("name", "description", "image"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{label}: required field '{field}' must be a non-empty string")

    name = data.get("name")
    name_id = _token_id_from_name(name)
    if name_id is not None and token_id is not None and name_id != token_id:
        errors.append(f"{label}: name suffix #{name_id} does not match Token ID {token_id}")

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

def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))

def validate_file(path: Path, max_supply: int = 9999) -> list[str]:
    try:
        data = _load_json(path)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"{path}: invalid or unreadable JSON ({exc})"]

    if isinstance(data, list):
        if not data:
            return [f"{path}: collection JSON array is empty"]
        errors: list[str] = []
        for index, record in enumerate(data):
            token_id = _derive_token_id(record, path, use_filename=False) if isinstance(record, dict) else None
            errors.extend(_validate_record(record, f"{path}[{index}]", token_id, max_supply))
        return errors

    if isinstance(data, dict):
        token_id = _derive_token_id(data, path, use_filename=True)
        return _validate_record(data, str(path), token_id, max_supply)

    return [f"{path}: top-level JSON must be a metadata object or an array of metadata objects"]

def _ids_in_file(path: Path) -> list[int]:
    try:
        data = _load_json(path)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return []
    if isinstance(data, list):
        return [
            token_id for record in data if isinstance(record, dict)
            for token_id in [_derive_token_id(record, path, use_filename=False)]
            if token_id is not None
        ]
    if isinstance(data, dict):
        token_id = _derive_token_id(data, path, use_filename=True)
        return [token_id] if token_id is not None else []
    return []

def validate_directory(metadata_dir: Path, max_supply: int = 9999) -> tuple[list[str], int]:
    files = sorted(metadata_dir.rglob("*.json"))
    if not files:
        return [f"No metadata JSON files found under {metadata_dir}"], 0
    errors: list[str] = []
    seen_ids: dict[int, str] = {}
    for path in files:
        for token_id in _ids_in_file(path):
            if token_id in seen_ids:
                errors.append(f"{path}: duplicate Token ID {token_id}; also found in {seen_ids[token_id]}")
            else:
                seen_ids[token_id] = str(path)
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
