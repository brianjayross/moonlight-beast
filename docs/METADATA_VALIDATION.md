# Metadata Validation

The Moonlight Beast validator checks metadata before IPFS upload or minting. It supports both individual token files and one collection-wide JSON array export.

## Supported file layouts

Individual files:

~~~text
metadata/
  1.json
  2.json
  ...
  9999.json
~~~

Or one collection export:

~~~text
metadata/
  moonlightbeastmetadata.json
~~~

For individual files, the numeric filename is the Token ID. For collection arrays, the validator derives the Token ID from an optional `token_id` property or a trailing `#TokenID` in the NFT name.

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

Trait labels must match exactly. Each trait type may appear only once, each value must be non-empty, and Token IDs must be unique and within 1–9,999. The validator reports issues; it never rewrites metadata.

## Run locally

~~~bash
python scripts/validate_metadata.py --metadata-dir metadata --max-supply 9999
PYTHONPATH=scripts python -m unittest discover -s tests -v
~~~

## GitHub Actions

The Metadata Validation workflow runs unit tests on relevant pushes and pull requests. If a `metadata/` folder with JSON files is present, it validates every JSON file, whether it is a single-token object or a collection array.

On a successful push to `main`, changed numeric per-token JSON files can be handed off to the private Zapier Token Registry automation. The handoff sends the Token ID and NFT name only; Zapier verifies the corresponding spreadsheet row and writes only the Token ID cell in column C when blank.

To enable this handoff, add a GitHub Actions repository secret named `MOONLIGHT_TOKEN_REGISTRY_WEBHOOK` containing the active webhook URL shown by the Zapier workflow trigger. Until that secret is configured, CI validates metadata and reports that the handoff is waiting; it does not claim that records were synchronized.

This workflow is validation-only. It does not upload to IPFS or submit blockchain transactions.

**Important handoff detail:** the validator accepts either a collection-wide JSON array or individual numeric files. The current GitHub-to-Zapier handoff deliberately sends only changed numeric per-token files (for example, `123.json`). It does not fan out a 9,999-record collection array into thousands of Zapier runs. If you keep one collection-wide file, validation works, but Token Registry synchronization remains a separate controlled batch step.
