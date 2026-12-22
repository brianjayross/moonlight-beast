# Moonlight Beast — Technical Guide

This guide records current project specifications and launch-readiness procedures. It distinguishes planned configuration from verified deployment facts.

## Current specification

| Property | Project specification |
|---|---|
| Collection | Moonlight Beast |
| Planned token standard | ERC-1155 |
| Target network | Polygon |
| Planned collection supply | 9,999 |
| Creator royalty target | 10% |
| Metadata format | JSON |
| Asset and metadata storage | IPFS |

**Deployment status:** This repository does not document a verified contract address, deployment transaction, explorer page, or completed independent audit. Do not describe the contract as deployed, audited, immutable, or live until evidence is recorded here.

## ERC-1155 implementation review

Review the actual contract source and tests before release. Verify:

- Collection supply cap and per-token supply rules.
- Authorized minting and role administration.
- Batch mint behavior and recipient validation.
- Token URI behavior and metadata consistency.
- ERC-1155 transfer and approval behavior.
- Pause/emergency controls, if implemented, and their authority model.
- Royalty interface support and configured recipient/rate.
- Access-control boundaries and unauthorized-mint protection.
- Reentrancy and other relevant risks in custom external-call paths.

Do not assume ERC-2981 or another optional interface is implemented until confirmed in source and tests.

## Metadata structure

Example metadata record (trait values are placeholders):

~~~json
{
  "name": "Moonlight Beast #1",
  "description": "A mythic digital creature from the Moonlight Beast collection.",
  "image": "ipfs://<IMAGE_CID>/HaloBonesBlueMoonlightBeast.png",
  "attributes": [
    { "trait_type": "Head Features", "value": "Example" },
    { "trait_type": "Eyes", "value": "Example" },
    { "trait_type": "Face", "value": "Example" },
    { "trait_type": "Background", "value": "Example" },
    { "trait_type": "Body Type", "value": "Example" },
    { "trait_type": "Accessory", "value": "Example" },
    { "trait_type": "Aura", "value": "Example" }
  ]
}
~~~

Omit Aura when a token has no aura. Preserve this attribute order: Head Features, Eyes, Face, Background, Body Type, Accessory, Aura (when present).

## IPFS conventions

- Store final images using approved filenames.
- Use the resulting image CID in the metadata image field.
- Upload completed JSON metadata and record its metadata CID.
- Distinguish image URIs from token metadata URIs.
- Verify every URI resolves and matches the intended Token ID.
- Record CIDs and upload status in the collection registry; never use placeholder CIDs in production metadata.

Example image URI:

~~~text
ipfs://<IMAGE_CID>/HaloBonesBlueMoonlightBeast.png
~~~

Example gateway URL for browser testing:

~~~text
https://<IPFS_GATEWAY>/ipfs/<IMAGE_CID>/HaloBonesBlueMoonlightBeast.png
~~~

## Minting and registry controls

Before a production batch:

1. Confirm the Token ID range and recipient wallet.
2. Validate unique Token IDs and collection limits.
3. Validate metadata JSON and required trait labels.
4. Confirm image and metadata URIs resolve.
5. Run a test transaction and inspect its result.
6. Review network fee estimates and batch parameters.
7. Record transaction hashes, results, and failures.
8. Retry failed items only after identifying the cause.

Keep signing credentials and recovery phrases out of source control, issue comments, logs, public spreadsheets, and Slack messages.

## Deployment record — to be completed

| Field | Verified value |
|---|---|
| Network / chain ID | Pending verification |
| Contract address | Pending deployment |
| Deployment transaction | Pending deployment |
| Explorer link | Pending deployment |
| Deployer / admin roles | Document securely; never publish secrets |
| Audit provider and report | Pending independent verification |
| Source verification link | Pending deployment |

## Repository development

The inspected repository root contains documentation and workflow files, but no application package or contract implementation was verified there. Add and verify the actual source, test runner, and supported toolchain before documenting install/build/test commands as executable procedures.

---

**Document status:** Specification and readiness guide  
**Last reviewed:** 2026-12-22
