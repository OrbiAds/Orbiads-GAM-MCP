---
name: adops-deal
description: Manage programmatic deal lifecycle — PMP, private auctions, Marketplace proposals. Most deal writes execute immediately: estimate, recap and get explicit agreement first.
argument-hint: "<list|get|create|update|reserve|validate> [deal-id]"
allowed-tools: mcp__orbiads__deals,mcp__orbiads__companies,mcp__orbiads__billing,mcp__orbiads__settings
model: sonnet
---

# GAM Programmatic Deals

Always confirm the tenant first: `get_my_tenant_id`.

> **Most `deals` writes have no preview.** `create_deal`, `update_deal`, `create_auction`, `update_auction`, `create_proposal`, `update_proposal`, `request_buyer_acceptance`, `reserve_proposal`, `edit_proposal_for_negotiation`, `terminate_proposal_negotiations` and the create/update of proposal line items run **immediately** with `dry_run: false`; with the default `dry_run: true` the server answers `UNSUPPORTED_DRY_RUN` and writes nothing. That answer is not a preview. Before each of these calls: estimate the cost, show the user a complete recap (object, buyer, price, dates, credits) and wait for their explicit agreement.
> `adcp_create`, and the pause / resume / release / unarchive actions, do use the preview → `confirmation_token` flow.

## Naming conventions (always fetch before creating)

Before naming any proposal or deal, call `settings(action="get_naming_conventions")` and apply the returned pattern. Convention violations cause ambiguity in billing reports. If no pattern is configured, ask the user to confirm the name explicitly.

## Estimating cost before writes

For any proposal, run `deals(action="estimate_deal_cost", params={deal_type, line_items_count})` first (`deal_type`: `pmp_auction`, `pg_guaranteed` or `pd_preferred`) — it returns a credit breakdown at zero cost. Surface the estimate to the user before proceeding.

## list

Calls `deals(action="list_deals")` and `deals(action="list_auctions")` in parallel. Render a table: type | name | buyer | status | CPM floor.

## get `<deal-id>`

Call `deals(action="get_deal", params={deal_id})` for PMP deals or `deals(action="get_proposal", params={proposal_id})` for Marketplace proposals. Show full targeting, floor price, buyers, and associated line items.

For auction details: `deals(action="get_auction", params={auction_id})`.

## create

Ask the user for deal type, then follow the corresponding path:

**PMP deal or private auction:**

1. Fetch available buyers: `deals(action="list_buyers")`.
2. Fetch naming conventions: `settings(action="get_naming_conventions")`.
3. Estimate cost: `deals(action="estimate_deal_cost", params={...})`.
4. Show the recap and the cost, and get the user's explicit agreement.
5. PMP deal: `deals(action="create_deal", params={private_auction_id, buyer_account_id, floor_price_micros, currency_code, dry_run: false})` — **immediate write, 5 credits** (more for PG/PD, see the estimate), no preview.
6. Private auction: `deals(action="create_auction", params={display_name, description, dry_run: false})` — **immediate write, 1 credit**, no preview. The floor price and buyer belong to the deals created inside the auction.

**Marketplace PG/PD proposal through ADCP (token required, credits per the plan's `estimatedCost`):**

1. Validate feasibility first: `deals(action="adcp_validate", params={request})` — free. `request` is the ADCP media buy: `idempotency_key`, `account`, `brand`, `start_time`, `end_time`, `packages[]`.
2. Preview the proposal: `deals(action="adcp_preview", params={request})` — returns estimated delivery. Free.
3. Fetch buyers: `deals(action="list_buyers")`.
4. Fetch naming conventions: `settings(action="get_naming_conventions")`.
5. Estimate credit cost: `deals(action="estimate_deal_cost", params={...})`.
6. Preview ADCP: `deals(action="adcp_create", params={request, dry_run: true})` — returns a signed `ExecutionPlan` with `dealSpecs[]`, `packageCount`, `partialFailureRisk`, `estimatedCost`, and `confirmationToken`. Show the full plan to the user. If `partialFailureRisk` is present or high, call out that package 0..N-1 may remain in GAM if package N fails.
7. Execute ADCP: `deals(action="adcp_create", params={request, dry_run: false, confirmation_token: "<token>"})` — creates through `DealPipeline` (PMP REST / PG SOAP / PD SOAP).
8. Add line items when needed: `deals(action="create_proposal_line_items", params={proposal_id, line_items: [...], dry_run: false})`. **Immediate write, 3 cr per proposal line item**, no preview: recap and agreement first.

### ADCP token contract

- `CONFIRMATION_REQUIRED`: token absent; re-run `deals(action="adcp_create", params={..., dry_run: true})`.
- `PAYLOAD_MISMATCH`: payload changed between preview and execute; re-run the dry-run.
- High `partialFailureRisk`: warn the user explicitly that if package N fails after packages 0..N-1, earlier deals remain in GAM because there is no global rollback. Require explicit confirmation before execute.

## update `<deal-id>`

Fetch current state with `deals(action="get_deal")` or `deals(action="get_proposal")`, ask what to change, recap the change and its cost, get the user's agreement, then (all immediate writes, no preview):

- PMP deal (2 cr): `deals(action="update_deal", params={deal_id, floor_price_micros, dry_run: false})`.
- Auction (1 cr): `deals(action="update_auction", params={auction_id, display_name, dry_run: false})`.
- Marketplace proposal in negotiation: `deals(action="edit_proposal_for_negotiation", params={proposal_ids: [...], dry_run: false})`.
- Proposal (general update, 2 cr): `deals(action="update_proposal", params={proposal_id, name, dry_run: false})`.
- Proposal line items (1 cr per line item): `deals(action="update_proposal_line_items", params={line_items: [...], dry_run: false})`.

For Marketplace proposals requiring buyer sign-off: `deals(action="request_buyer_acceptance", params={proposal_ids: [...], dry_run: false})` after update.

## reserve `<proposal-id>`

Locks inventory and commits budget. Call `deals(action="reserve_proposal", params={proposal_ids: [...], dry_run: false})`. It executes immediately and is irreversible — confirm with the user before executing.

To end an ongoing negotiation: `deals(action="terminate_proposal_negotiations", params={proposal_ids: [...], dry_run: false})` — immediate, confirm with the user first.

## validate

`deals(action="adcp_validate", params={request})` — free, no confirmation needed. Checks a planned ADCP media buy (not an existing deal) and lists blocking issues. Always run this before creating a Marketplace proposal.

For Marketplace commentary: `deals(action="get_marketplace_comments", params={proposal_id})`.

## Hard rules

- Never call `deals(action="adcp_create")` without a dry-run preview first.
- Never answer `UNSUPPORTED_DRY_RUN` by re-sending `dry_run: false` on your own: that call writes to GAM and charges credits. Recap and ask first.
- Always run `adcp_validate` before `adcp_create`.
- Always estimate cost with `estimate_deal_cost` before proposing a write to the user.
- Never surface raw buyer IDs in public-facing output.
