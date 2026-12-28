---
name: adops-campaign
description: Read, plan, deploy, preview, pause or check a GAM campaign — live recap, ExecutionPlan preview, creative association, preview→confirm→execute gate.
argument-hint: "<read|dry-run|plan-deployment|deploy-media|deploy|preview|pause|status|rollback> [campaign-id]"
allowed-tools: mcp__orbiads__campaign,mcp__orbiads__companies,mcp__orbiads__orders,mcp__orbiads__line_items,mcp__orbiads__creatives,mcp__orbiads__creative_qa,mcp__orbiads__reporting,mcp__orbiads__targeting,mcp__orbiads__billing
model: sonnet
---

# GAM Campaign Lifecycle

Always start by confirming the tenant: call `get_my_tenant_id`. If unauthenticated, stop and ask the user to run `orbiads auth login`.

## read

Call `campaign(action="read", params={campaign_id})`.

This returns a live `CampaignRecap`: order, groups, line items, LICAs, creatives, and targeting assembled from GAM. It is free and performs zero GAM writes.

Use this recap as the source of truth before edit-intents, diagnostics, or resume work. It reflects **GAM live state**, not a Firestore mirror or previous LLM context that may have drifted.

## dry-run

Call `campaign(action="dry_run", params={campaign_id})` or `campaign(action="dry_run", params={job_id})`.

The server returns a signed `ExecutionPlan`:

```text
{
  operation,
  resourceType: "campaign",
  preview,
  mutations[],
  risks[],
  warnings[],
  estimatedCost,
  confirmationToken,
  expiresIn: 300
}
```

This step is free and performs zero GAM or Firestore writes. The `confirmationToken` produced here is consumed by `campaign(action="deploy")`.

Error handling:

- `CONFIRMATION_REQUIRED`: no token was supplied for execute; re-run `dry_run`.
- `PAYLOAD_MISMATCH`: the payload drifted between dry-run and deploy; re-run `dry_run`.
- `TOKEN_EXPIRED`: the token is older than 300 seconds; re-run `dry_run`.

## plan-deployment

Call `campaign(action="plan_deployment", params={preset, params: {...}})`.

Available presets: `display_banner`, `video_vast`, `video_hosted`, `audio_vast`, `audio_hosted`, `custom_spec`. Pass `product_id` when an ADCP Product should prefill placements, pricing, and formats.

The server returns a signed `ExecutionPlan` with `dry_run=true` implied. It is free, and the resulting token is consumed by `campaign(action="deploy_media")`.

## deploy-media

Call `campaign(action="deploy_media", params={preset, params, confirmation_token})` with the **same** `preset` and `params` as the plan.

This executes through the unified `CampaignPipeline.deploy` saga. It costs 1 credit per line item, and it requires the `confirmation_token` from `plan_deployment`.

Non-regression: `campaign(action="deploy")` remains the entry point for campaigns coming from a Firestore `CampaignDocument` or a legacy job.

## Full deploy flow (new campaign)

Credits: advertiser created 0.5 · deploy **5** · line items created outside this flow 1 each. Reads and forecasts are free. The `dry_run` gives the exact `estimatedCost`.

### 1 — Advertiser (0.5 cr if it has to be created)

Look the advertiser up first with `companies(area="advertisers", action="find", params={name})` (free). If it does not exist, `companies(area="advertisers", action="find_or_create", params={name, dry_run: true})` previews the creation; execute it with `dry_run: false` and the `confirmation_token` after the user agrees. `companies` takes `area` + `action`, not a dotted `action="advertisers.find_or_create"`.

Do **not** create the order here: describe it by `orderName` in step 3 and the deployment creates it. To add to an existing order, check it with `orders(action="get", params={order_id})` and pass its id as `meta.orderId`.

### 2 — Inventory forecast (free, mandatory before any write)

Before writing anything, verify the campaign can actually deliver. Call:

```text
reporting(action="get_standalone_forecast", params={
  ad_unit_ids: [...],
  start_date,
  end_date,
  primary_goal_units,
  creative_sizes: [{width, height}],
  geo_targeting,
  key_values,
  line_item_type,
  cpm_micro_amount
})
```

If `availableUnits` < the goal, warn the user with the exact numbers and ask how to proceed (reduce goal, change targeting, or accept overbooking). Never silently continue with an impossible goal.

For an existing line item being updated, use `reporting(action="get_delivery_forecast_by_line_item", params={line_item_id})` instead.

### 3 — Draft (free, no GAM write)

`campaign(action="create_draft", params={meta: {advertiserId, orderName}, delivery: {...}, groups: [...]})` stores the campaign in OrbiAds: order, line items, creatives and targeting in one object. Preview, confirm, then execute with the `confirmation_token`; the answer carries the `campaign_id`.

Before adding a third-party tag, check it with `creative_qa(action="validate_tag_snippet", params={snippet})` (free) — do not use a non-SSL creative without warning the user.

### 4 — Preview and deploy (5 credits)

Call `campaign(action="dry_run", params={campaign_id})` to get the signed `ExecutionPlan`. Show the user:

- Mutations: orders, line items, creatives, and LICAs to be written
- Risks and warnings
- Estimated credit cost
- `confirmationToken`
- Token expiry (300 seconds)

Then wait for explicit confirmation. Call `campaign(action="deploy", params={campaign_id, dry_run: false, confirmation_token: "<token>"})` to execute.

On `CONFIRMATION_REQUIRED`: token missing, re-run `dry_run`. On `PAYLOAD_MISMATCH`: payload changed, re-run `dry_run`. On `TOKEN_EXPIRED`: token expired, re-run `dry_run`.

### 5 — Order approval (free)

After deploy, approve the order: `orders(action="approve", params={order_id})` — preview, confirm, then execute with the token. Then verify delivery has started: `reporting(action="check_delivery_status", params={job_id})`.

### Adding creatives to existing line items

`campaign(action="create_licas", params={creative_id, line_item_ids: [...]})` associates one creative with several line items (free, token required). Check the creative first with `creative_qa(action="validate_creative_ssl", params={creative_id})`.

---

## status

`campaign(action="read", params={campaign_id})` + `orders(action="get")` + `reporting(action="check_delivery_status")` (free). Show name, GAM status, pacing %, impressions vs. goal, and any active alerts from `reporting(action="check_underdelivery_alerts")` (0.25 cr).

## pause

`campaign(action="pause", params={job_id})` — pauses all line items of the OrbiAds job. Requires confirmation token. Provide a resume path: `line_items(action="activate_batch", params={job_id})`.

## rollback

`campaign(action="rollback", params={line_item_ids: [...], lica_ids: [...], native_style_ids: [...]})` — removes the GAM resources you list, i.e. the ids returned by the deployment. Requires confirmation token. Surface any SOAP fault verbatim. Do not retry more than twice.

---

## Hard rules

- Never skip the inventory forecast (step 2). An unforecasted deploy is a blind deploy.
- Never call `campaign(action="deploy")` without a `confirmation_token` from `dry_run` or `plan_deployment` less than 5 minutes old.
- For media campaigns (video/audio), prefer `plan_deployment` -> `deploy_media` over the raw deploy path.
- Never call a write action without a `confirmation_token` less than 5 minutes old.
- Never retry a failed write more than twice. GAM SOAP is not idempotent.
- Never invent a `tenantId` or `networkCode`.
