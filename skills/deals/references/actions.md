---
name: orbiads-deals-actions
description: Full action catalogue for the orbiads-deals skill — per-action cost, write flags, confirmation tokens, and CLI equivalents.
user-invocable: false
---

<!--
  ⚠️ GENERATED ARTIFACT — generation source lives in the private OrbiAds monorepo.
  Do not hand-edit; open an issue or PR against documentation/examples instead.
-->

# OrbiAds GAM — Programmatic Deals, Products & Companies: Action Catalogue

Full per-tool action reference for the [`orbiads-deals`](../SKILL.md) skill. 111 actions across 8 parent tool(s); CLI coverage 66/111 actions.

**CLI column:** `orbiads <command>` = available on the CLI surface (joined from `cli/parity-matrix.json`); `MCP-only` = no CLI command — call the MCP action (or web app) instead. The two surfaces share the same billing guard and preview → confirm → execute contract.

### `orbiads:ad_products`

_Ad products (sellable packages for deals / line items) of the active GAM network — REST v1 GA._

- **Mode:** mixed · **Actions:** 8 (6 writes, 2 reads)
- **Surfaces:** MCP ✅ · CLI 8/8 actions
- **Reference:** see the public [tool matrix](../../../docs/tool-matrix/README.md) for parameter schemas.

| Action | Cost | Write? | Confirmation token | CLI |
|---|---|---|---|---|
| `batch_archive` | 0.5 | yes | — | `orbiads ad-products archive` |
| `batch_create` | 0.5 | yes | — | `orbiads ad-products batch-create` |
| `batch_unarchive` | 0.5 | yes | — | `orbiads ad-products unarchive` |
| `batch_update` | 0.5 | yes | — | `orbiads ad-products batch-update` |
| `create` | 0.5 | yes | — | `orbiads ad-products create` |
| `patch` | 0.5 | yes | — | `orbiads ad-products patch` |
| `get` | 0 | — | — | `orbiads ad-products get` |
| `list` | 0 | — | — | `orbiads ad-products list` |

### `orbiads:companies` (Epic 118)

_Companies dispatcher — single entry point for advertisers, agencies, contacts, and rich media partners._

- **Mode:** mixed · **Actions:** 23 (10 writes, 13 reads)
- **Surfaces:** MCP ✅ · CLI 18/23 actions
- **Reference:** see the public [tool matrix](../../../docs/tool-matrix/README.md) for parameter schemas.

> **Removed tools:** this parent replaces 12 older tool name(s), which can no longer be called. See [`legacy-tool-mapping.md`](../../../_docs/legacy-tool-mapping.md).

| Action | Cost | Write? | Confirmation token | CLI |
|---|---|---|---|---|
| `advertisers.archive_advertiser` | 0.5 | yes | required | MCP-only |
| `advertisers.create` | 0.5 | yes | required | `orbiads advertisers create` |
| `advertisers.find_or_create` | 0.5 | yes | required | `orbiads advertisers find-or-create` |
| `advertisers.update` | 0 | yes | required | `orbiads advertisers update` |
| `agencies.create` | 0.5 | yes | required | `orbiads advertisers agencies create` |
| `agencies.update` | 0 | yes | required | `orbiads advertisers agencies update` |
| `all.create` | 0.5 | yes | required | `orbiads advertisers companies create` |
| `contacts.create` | 0.5 | yes | required | `orbiads contacts create` |
| `contacts.update` | 0 | yes | required | `orbiads contacts update` |
| `partners.update` | 0 | yes | required | `orbiads advertisers partners update` |
| `advertisers.find` | 0 | — | — | `orbiads advertisers find` |
| `advertisers.get` | 0 | — | — | `orbiads advertisers get` |
| `advertisers.list` | 0 | — | — | `orbiads advertisers list` |
| `agencies.list` | 0 | — | — | `orbiads advertisers agencies list` |
| `all.get` | 0 | — | — | `orbiads advertisers companies get` |
| `all.list` | 0 | — | — | `orbiads advertisers companies list` |
| `contacts.list` | 0 | — | — | `orbiads contacts list` |
| `partners.get` | 0 | — | — | `orbiads advertisers partners get` |
| `partners.list` | 0 | — | — | `orbiads advertisers partners list` |
| `rich_media.get` | 0 | — | — | MCP-only |
| `rich_media.list` | 0 | — | — | MCP-only |
| `third_party.get` | 0 | — | — | MCP-only |
| `third_party.list` | 0 | — | — | MCP-only |

### `orbiads:dai_skill` (Epic 98)

_DAI (Dynamic Ad Insertion) and broadcasting operations._

- **Mode:** mixed · **Actions:** 14 (10 writes, 4 reads)
- **Surfaces:** MCP ✅ · CLI 0/14 actions
- **Reference:** see the public [tool matrix](../../../docs/tool-matrix/README.md) for parameter schemas.

| Action | Cost | Write? | Confirmation token | CLI |
|---|---|---|---|---|
| `create_cdn_configuration` | 0.5 | yes | required | MCP-only |
| `create_dai_auth_key` | 0.5 | yes | required | MCP-only |
| `create_dai_encoding_profile` | 0.5 | yes | required | MCP-only |
| `delete_cdn_configuration` | 0.5 | yes | required | MCP-only |
| `delete_dai_encoding_profile` | 0.5 | yes | required | MCP-only |
| `perform_dai_auth_key_action` | 0.5 | yes | required | MCP-only |
| `register_sessions` | 0 | yes | required | MCP-only |
| `update_cdn_configuration` | 0.5 | yes | required | MCP-only |
| `update_dai_auth_key` | 0.5 | yes | required | MCP-only |
| `update_dai_encoding_profile` | 0.5 | yes | required | MCP-only |
| `get_stream_activity` | 0 | — | — | MCP-only |
| `list_cdn_configurations` | 0 | — | — | MCP-only |
| `list_dai_auth_keys` | 0 | — | — | MCP-only |
| `list_dai_encoding_profiles` | 0 | — | — | MCP-only |

### `orbiads:deals` (Epic 64)

_Parent MCP tool for PMP, PG/PD proposal authoring, and ADCP deal flows._

- **Mode:** mixed · **Actions:** 41 (27 writes, 14 reads)
- **Surfaces:** MCP ✅ · CLI 24/41 actions
- **Reference:** see the public [tool matrix](../../../docs/tool-matrix/README.md) for parameter schemas.

> **Removed tools:** this parent replaces 29 older tool name(s), which can no longer be called. See [`legacy-tool-mapping.md`](../../../_docs/legacy-tool-mapping.md).

| Action | Cost | Write? | Confirmation token | CLI |
|---|---|---|---|---|
| `adcp_create` | 5 per PMP deal, else by deal size | yes | required | MCP-only |
| `archive_proposal` | 0 | yes | required | MCP-only |
| `archive_proposal_line_items` | 0 | yes | required | MCP-only |
| `create_auction` | 1 | yes | required | `orbiads programmatic auctions create` |
| `create_deal` | 5 (PMP), else by deal size | yes | required | `orbiads programmatic deals create` |
| `create_makegoods` | 3 per makegood | yes | required | MCP-only |
| `create_proposal` | 5 | yes | required | MCP-only |
| `create_proposal_line_items` | 3 per proposal line item | yes | required | MCP-only |
| `discard_proposal_drafts` | 0 | yes | required | `orbiads programmatic proposals discard-drafts` |
| `edit_proposal_for_negotiation` | 0 | yes | required | MCP-only |
| `pause_proposal` | 0 | yes | required | `orbiads programmatic proposals pause` |
| `pause_proposal_line_items` | 0 | yes | required | `orbiads programmatic proposal-line-items pause` |
| `push_proposal_to_order` | 0 | yes | required | `orbiads programmatic proposals push-to-order` |
| `release_proposal_line_items` | 0 | yes | required | `orbiads programmatic proposal-line-items release` |
| `request_buyer_acceptance` | 0 | yes | required | MCP-only |
| `request_buyer_review` | 0 | yes | required | `orbiads programmatic proposals request-buyer-review` |
| `reserve_proposal` | 0 | yes | required | MCP-only |
| `reserve_proposal_line_items` | 0 | yes | required | `orbiads programmatic proposal-line-items reserve` |
| `resume_proposal` | 0 | yes | required | `orbiads programmatic proposals resume` |
| `resume_proposal_line_items` | 0 | yes | required | `orbiads programmatic proposal-line-items resume` |
| `terminate_proposal_negotiations` | 0 | yes | required | MCP-only |
| `unarchive_proposal` | 0 | yes | required | `orbiads programmatic proposals unarchive` |
| `unarchive_proposal_line_items` | 0 | yes | required | `orbiads programmatic proposal-line-items unarchive` |
| `update_auction` | 1 | yes | required | `orbiads programmatic auctions update` |
| `update_deal` | 2 | yes | required | `orbiads programmatic deals update` |
| `update_proposal` | 2 | yes | required | MCP-only |
| `update_proposal_line_items` | 1 per proposal line item | yes | required | MCP-only |
| `adcp_preview` | 0 | — | — | MCP-only |
| `adcp_validate` | 0 | — | — | MCP-only |
| `estimate_deal_cost` | 0 | — | — | MCP-only |
| `get_auction` | 0 | — | — | `orbiads programmatic auctions get` |
| `get_buyer` | 0 | — | — | `orbiads programmatic buyers get` |
| `get_deal` | 0 | — | — | `orbiads programmatic deals get` |
| `get_marketplace_comments` | 0 | — | — | MCP-only |
| `get_proposal` | 0 | — | — | MCP-only |
| `get_proposal_line_item` | 0 | — | — | `orbiads programmatic proposal-line-items get` |
| `list_auctions` | 0 | — | — | `orbiads programmatic auctions list` |
| `list_buyers` | 0 | — | — | `orbiads programmatic buyers list` |
| `list_deals` | 0 | — | — | `orbiads programmatic deals list` |
| `list_proposal_line_items` | 0 | — | — | `orbiads programmatic proposal-line-items list` |
| `list_proposals` | 0 | — | — | `orbiads programmatic proposals list` |

### `orbiads:prebid_skill` (Epic 70)

_Dispatch Prebid.js / Header Bidding sub-actions through one MCP tool._

- **Mode:** mixed · **Actions:** 6 (4 writes, 2 reads)
- **Surfaces:** MCP ✅ · CLI 4/6 actions
- **Reference:** see the public [tool matrix](../../../docs/tool-matrix/README.md) for parameter schemas.

| Action | Cost | Write? | Confirmation token | CLI |
|---|---|---|---|---|
| `cleanup` | 0 | yes | required | `orbiads prebid cleanup` |
| `generate_line_items` | 10 | yes | required | `orbiads prebid generate-line-items` |
| `generate_targeting_keys` | 1 | yes | — | `orbiads prebid generate-targeting-keys` |
| `update_line_items` | 5 | yes | required | MCP-only |
| `inspect_existing_setup` | 0 | — | — | MCP-only |
| `preview_batch` | 0 | — | — | `orbiads prebid preview` |

### `orbiads:pricing_rules`

_Pricing rules (floors / target CPM) of the active GAM network — REST v1 GA._

- **Mode:** mixed · **Actions:** 7 (5 writes, 2 reads)
- **Surfaces:** MCP ✅ · CLI 7/7 actions
- **Reference:** see the public [tool matrix](../../../docs/tool-matrix/README.md) for parameter schemas.

| Action | Cost | Write? | Confirmation token | CLI |
|---|---|---|---|---|
| `batch_activate` | 0.5 | yes | — | `orbiads pricing-rules activate` |
| `batch_deactivate` | 0.5 | yes | — | `orbiads pricing-rules deactivate` |
| `batch_enable_target_cpm` | 0.5 | yes | — | `orbiads pricing-rules enable-target-cpm` |
| `create` | 0.5 | yes | — | `orbiads pricing-rules create` |
| `patch` | 0.5 | yes | — | `orbiads pricing-rules patch` |
| `get` | 0 | — | — | `orbiads pricing-rules get` |
| `list` | 0 | — | — | `orbiads pricing-rules list` |

### `orbiads:products` (Epic 68.8)

_Parent products tool for the Epic 68.8 catalogue refactor batch._

- **Mode:** mixed · **Actions:** 7 (3 writes, 4 reads)
- **Surfaces:** MCP ✅ · CLI 5/7 actions
- **Reference:** see the public [tool matrix](../../../docs/tool-matrix/README.md) for parameter schemas.

> **Removed tools:** this parent replaces 12 older tool name(s), which can no longer be called. See [`legacy-tool-mapping.md`](../../../_docs/legacy-tool-mapping.md).

| Action | Cost | Write? | Confirmation token | CLI |
|---|---|---|---|---|
| `archive` | 0 | yes | required only for an active product | `orbiads products archive` |
| `create` | 1 | yes | required only with status="active" | `orbiads products create` |
| `update` | 0 | yes | required only for an active product or one being activated | `orbiads products update` |
| `get` | 0 | — | — | `orbiads products get` |
| `get_adcp` | 0 | — | — | MCP-only |
| `list` | 0 | — | — | `orbiads products list` |
| `pricing_suggestion` | 0 | — | — | MCP-only |

### `orbiads:yield_skill` (Epic 98)

_Yield optimization group management and forecast governance._

- **Mode:** mixed · **Actions:** 5 (2 writes, 3 reads)
- **Surfaces:** MCP ✅ · CLI 0/5 actions
- **Reference:** see the public [tool matrix](../../../docs/tool-matrix/README.md) for parameter schemas.

| Action | Cost | Write? | Confirmation token | CLI |
|---|---|---|---|---|
| `create_yield_group` | 0.5 | yes | required | MCP-only |
| `update_yield_group` | 0.5 | yes | required | MCP-only |
| `list_forecast_adjustments` | 0 | — | — | MCP-only |
| `list_forecast_segments` | 0 | — | — | MCP-only |
| `list_yield_groups` | 0 | — | — | MCP-only |
