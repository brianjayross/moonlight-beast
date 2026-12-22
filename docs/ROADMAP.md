# Moonlight Beast Roadmap

This roadmap reflects the project's current production priorities. Dates and milestone status should be updated only when supported by completed work and verifiable evidence.

## Project direction

Moonlight Beast is a mythic digital brand of moonlit creatures and cosmic lore. The collection plan is 9,999 ERC-1155 collectibles on Polygon, with a 10% creator royalty target. These are project specifications; deployment, minting, and marketplace availability must be independently verified before being announced as live.

## Phase 1 — Collection production

**Goal:** Establish a complete, internally consistent collection package.

- [ ] Finalize artwork and approved filenames.
- [ ] Reconcile trait files with the master metadata workbook.
- [ ] Standardize trait labels and values.
- [ ] Confirm attribute order: Head Features, Eyes, Face, Background, Body Type, Accessory, Aura (when present).
- [ ] Validate the metadata set for required fields, valid JSON, duplicates, and trait consistency.
- [ ] Confirm collection supply and Token ID mapping.

**Exit criteria:** The collection registry and metadata pass validation, and every asset maps to its intended token record.

## Phase 2 — IPFS and metadata registry

**Goal:** Make collection assets and metadata reliably addressable.

- [ ] Upload final artwork to IPFS.
- [ ] Record and verify image CIDs and filenames.
- [ ] Generate metadata JSON using verified image URIs.
- [ ] Upload metadata JSON to IPFS.
- [ ] Record metadata CIDs and Token ID mappings.
- [ ] Test gateway resolution and inspect representative metadata records.
- [ ] Establish a repeatable upload and validation procedure.

**Exit criteria:** Every production metadata record resolves to the correct image and has a recorded metadata URI.

## Phase 3 — Contract and minting readiness

**Goal:** Validate the ERC-1155 minting path before production execution.

- [ ] Review contract source against the 9,999-token collection plan.
- [ ] Verify access controls, mint limits, batch behavior, and URI handling.
- [ ] Verify the intended royalty implementation and recipient.
- [ ] Run automated contract tests and test-network transactions.
- [ ] Review deployment configuration and administrative roles.
- [ ] Complete an independent security review appropriate to the final contract.
- [ ] Record deployment address, transaction, chain ID, and source verification after deployment.
- [ ] Test minting against the registry, including failure handling and retry procedures.

**Exit criteria:** Contract behavior is tested, deployment details are recorded, and minting passes a controlled test.

## Phase 4 — Launch operations

**Goal:** Launch with accurate public information and reliable support.

- [ ] Publish verified contract and marketplace links.
- [ ] Publish the collection website and official community links.
- [ ] Prepare launch announcements and educational content.
- [ ] Publish wallet-safety and contract-verification guidance.
- [ ] Establish customer/community support procedures.
- [ ] Monitor mint transactions, metadata resolution, and marketplace display.
- [ ] Reconcile sales and royalty reporting.

**Exit criteria:** Public launch information is verified, operational ownership is assigned, and post-launch monitoring is active.

## Phase 5 — Brand and ecosystem development

**Goal:** Expand the Moonlight Beast brand after the core collection is stable.

- [ ] Expand mythic lore and character storytelling.
- [ ] Develop consistent social and educational content.
- [ ] Explore merchandise and other brand extensions.
- [ ] Evaluate holder experiences and community benefits.
- [ ] Assess future token or Moon Coin concepts only after legal, technical, and economic review.
- [ ] Explore partnerships and additional digital experiences.

These items are exploratory and are not promises of delivery, token issuance, yield, or financial return.

## Operating priorities

1. Metadata and asset correctness.
2. IPFS upload and URI verification.
3. Smart-contract review and minting tests.
4. Wallet and credential security.
5. Launch communications and community operations.
6. Longer-term utility and brand expansion.

## Release checklist

A production release should not be marked complete until:

- [ ] Collection supply and Token IDs reconcile.
- [ ] Metadata and image links resolve correctly.
- [ ] Contract address and network are independently verified.
- [ ] Mint tests and access-control checks pass.
- [ ] Wallet security procedures are in place.
- [ ] Public links and launch statements are accurate.
- [ ] Operational records and transaction hashes are retained.

## Roadmap governance

- Use evidence-based statuses: **Not started**, **In progress**, **Blocked**, or **Complete**.
- Record an owner and target date for each active milestone in the project tracker.
- Do not mark audits, deployments, integrations, listings, or launches complete without evidence.
- Revisit priorities as production results and business requirements change.

---

**Last reviewed:** 2026-12-22
