---
name: adops-deal
description: Manage programmatic deal lifecycle — PMP, private auctions, Marketplace proposals. Every write is previewed first, then run with a confirmation token.
argument-hint: "<list|get|create|update|reserve|validate> [deal-id]"
allowed-tools: mcp__orbiads__deals,mcp__orbiads__companies,mcp__orbiads__billing,mcp__orbiads__settings
model: sonnet
---

# GAM Programmatic Deals

Always confirm the tenant first: `get_my_tenant_id`.

> **Every `deals` write is previewed first.** The first call (default `dry_run: true`) writes nothing: it returns the preview, the cost and a single-use `confirmation_token` valid 5 minutes. Show the preview to the user, wait for their explicit agreement, then repeat the **same params** with `dry_run: false` and that `confirmation_token`. Changed params are refused: preview again.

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
4. Run the write below without a token to get its preview, show it with the cost, and get the user's explicit agreement.
5. PMP deal: `deals(action="create_deal", params={private_auction_id, buyer_account_id, floor_price_micros, currency_code})` — preview, then token. **5 credits** (more for PG/PD, see the estimate).
6. Private auction: `deals(action="create_auction", params={display_name, description})` — preview, then token. **1 credit**. The floor price and buyer belong to the deals created inside the auction.

**Marketplace PG/PD proposal through ADCP (token required, credits per the plan's `estimatedCost`):**

1. Validate feasibility first: `deals(action="adcp_validate", params={request})` — free. `request` is the ADCP media buy: `idempotency_key`, `account`, `brand`, `start_time`, `end_time`, `packages[]`.
2. Preview the proposal: `deals(action="adcp_preview", params={request})` — returns estimated delivery. Free.
3. Fetch buyers: `deals(action="list_buyers")`.
4. Fetch naming conventions: `settings(action="get_naming_conventions")`.
5. Estimate credit cost: `deals(action="estimate_deal_cost", params={...})`.
6. Preview ADCP: `deals(action="adcp_create", params={request, dry_run: true})` — returns a signed `ExecutionPlan` with `dealSpecs[]`, `packageCount`, `partialFailureRisk`, `estimatedCost`, and `confirmationToken`. Show the full plan to the user. If `partialFailureRisk` is present or high, call out that package 0..N-1 may remain in GAM if package N fails.
7. Execute ADCP: `deals(action="adcp_create", params={request, dry_run: false, confirmation_token: "<token>"})` — creates through `DealPipeline` (PMP REST / PG SOAP / PD SOAP).
8. Add line items when needed: `deals(action="create_proposal_line_items", params={proposal_id, line_items: [...]})` — preview, then token. **3 cr per proposal line item**.

### ADCP token contract

- `CONFIRMATION_REQUIRED`: token absent; re-run `deals(action="adcp_create", params={..., dry_run: true})`.
- `PAYLOAD_MISMATCH`: payload changed between preview and execute; re-run the dry-run.
- High `partialFailureRisk`: warn the user explicitly that if package N fails after packages 0..N-1, earlier deals remain in GAM because there is no global rollback. Require explicit confirmation before execute.

## update `<deal-id>`

Fetch current state with `deals(action="get_deal")` or `deals(action="get_proposal")`, ask what to change, then run the matching write (preview, agreement, same call with `confirmation_token`):

- PMP deal (2 cr): `deals(action="update_deal", params={deal_id, floor_price_micros})`.
- Auction (1 cr): `deals(action="update_auction", params={auction_id, display_name})`.
- Marketplace proposal in negotiation: `deals(action="edit_proposal_for_negotiation", params={proposal_ids: [...]})`.
- Proposal (general update, 2 cr): `deals(action="update_proposal", params={proposal_id, name})`.
- Proposal line items (1 cr per line item): `deals(action="update_proposal_line_items", params={line_items: [...]})`.

For Marketplace proposals requiring buyer sign-off: `deals(action="request_buyer_acceptance", params={proposal_ids: [...]})` after update.

## reserve `<proposal-id>`

Locks inventory and commits budget. Call `deals(action="reserve_proposal", params={proposal_ids: [...]})`. Preview, then token. It is irreversible — confirm with the user before executing.

To end an ongoing negotiation: `deals(action="terminate_proposal_negotiations", params={proposal_ids: [...]})` — preview, then token; confirm with the user first.

## validate

`deals(action="adcp_validate", params={request})` — free, no confirmation needed. Checks a planned ADCP media buy (not an existing deal) and lists blocking issues. Always run this before creating a Marketplace proposal.

For Marketplace commentary: `deals(action="get_marketplace_comments", params={proposal_id})`.

## Hard rules

- Never call `deals(action="adcp_create")` without a dry-run preview first.
- A preview is not a write: never report a deal as created or changed before the call with the `confirmation_token` has succeeded.
- Always run `adcp_validate` before `adcp_create`.
- Always estimate cost with `estimate_deal_cost` before proposing a write to the user.
- Never surface raw buyer IDs in public-facing output.
