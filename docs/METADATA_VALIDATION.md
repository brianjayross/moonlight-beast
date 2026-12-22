# Metadata Validation

The Moonlight Beast validator checks each per-token JSON file before IPFS upload or minting.

## File convention

Store one JSON metadata file per Token ID:

~~~text
metadata/
  1.json
  2.json
  ...
  9999.json
~~~

The filename stem is the Token ID. The validator checks that IDs are within the 1–9,999 supply range, that no ID appears twice, and that a trailing `#TokenID` in the NFT name agrees with the filename when present.

## Required metadata fields

Each record must include non-empty `name`, `description`, `image`, and `attributes` fields. The image must use an IPFS URI with a CID and asset path. Placeholder CIDs are rejected.

The required trait order is:

1. Head Features
2. Eyes
3. Face
4. Background
5. Body Type
6. Accessory
7. Aura (optional; when present it must be last)

Trait labels must match exactly. Each trait type may appear only once, and each value must be non-empty. The validator reports issues; it never rewrites metadata.

## Run locally

~~~bash
python scripts/validate_metadata.py --metadata-dir metadata --max-supply 9999
PYTHONPATH=scripts python -m unittest discover -s tests -v
~~~

## GitHub Actions

The Metadata Validation workflow runs the unit tests on relevant pushes and pull requests. If a `metadata/` folder with JSON files is present, it validates the full folder. Until production JSON files are committed to this repository, CI reports that metadata validation was skipped rather than pretending the collection passed.

This workflow is validation-only. It does not upload to IPFS, write to a spreadsheet, or submit blockchain transactions.

## Token Registry handoff

On a successful push to `main`, the validation workflow can hand off each changed per-token JSON file to the private Zapier Token Registry automation. It sends only the numeric filename Token ID and the metadata `name`. The Zapier workflow checks the matching NFT row and writes only the Token ID cell in column C when that cell is blank.

To enable this handoff, add a GitHub Actions repository secret named `MOONLIGHT_TOKEN_REGISTRY_WEBHOOK` containing the active webhook URL shown by the Zapier workflow trigger. Until that secret is configured, CI still validates metadata and reports that the handoff is waiting; it does not claim that records were synchronized.
