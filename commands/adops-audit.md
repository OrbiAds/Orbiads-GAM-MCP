---
name: adops-audit
description: Multi-dimensional GAM audit: delivery health, inventory hygiene, security baseline, creative compliance, billing alignment. Read-only, but a full audit costs credits: estimate first, then ask.
argument-hint: "[delivery|inventory|security|creative|billing|all] [--framework=orbiads_baseline|iso27001_adops|nist_csf_subset]"
allowed-tools: Task,mcp__orbiads__audit_skill,mcp__orbiads__line_items,mcp__orbiads__creatives,mcp__orbiads__reporting,mcp__orbiads__inventory,mcp__orbiads__creative_qa,mcp__orbiads__billing,Read,Write
model: sonnet
---

# GAM Account Audit

Always start by confirming the tenant: call `get_my_tenant_id`. All audit operations are read-only, but several cost credits.

## Cost — ask before running

| Step | Credits |
| --- | --- |
| `check_underdelivery_alerts`, `check_budget_alerts`, `find_inactive_ad_units` | 0.25 each |
| `generate_billing_report` | 0.5 |
| `audit_order_tracking` / `audit_creative_tracking` | 0.5 per order / per creative |
| `wrapper_coverage` | 1 |
| `standards_baseline` | 5 (`orbiads_baseline`), 4 (`iso27001_adops`, `nist_csf_subset`) |

A full audit costs at least **7.25 credits** plus 0.5 per audited order; a new account starts with 5. Before any paid call:

1. Read the balance with `billing(action="get_credit_balance")` (free) and estimate the security part with `audit_skill(action="estimate_cost", params={scope: "security_baseline", framework: "orbiads_baseline"})` (free).
2. Show the user the dimensions, the total cost and the balance.
3. Wait for their explicit agreement. Without it, run only the free checks and say which ones were skipped.

## Dimensions

Parse `$ARGUMENTS` to decide which dimensions to run.

| Dimension | Condition | Primary tool |
| --- | --- | --- |
| `delivery` | Always | `reporting(action="check_delivery_status")` + `reporting(action="check_underdelivery_alerts")` (0.25 cr) |
| `inventory` | Always | `inventory(action="audit_inventory")` (free) + `inventory(action="find_inactive_ad_units")` (0.25 cr) |
| `security` | If `security` or `all` | `audit_skill(action="standards_baseline", params={framework})` (4–5 cr) + `audit_skill(action="wrapper_coverage")` (1 cr) |
| `creative` | If `creative` or `all` and line items > 0 | `creative_qa(action="validate_creative_ssl")` (free) + `creative_qa(action="audit_order_tracking")` (0.5 cr per order) |
| `billing` | If `billing` or `all` | `reporting(action="generate_billing_report")` (0.5 cr) + `reporting(action="check_budget_alerts")` (0.25 cr) |

Default (no argument): propose all dimensions with their cost (see above) and run the ones the user accepts.

For `--framework`, pass to `audit_skill(action="standards_baseline", params={framework})`. The accepted framework identifiers are **exactly** (any other value → `VALIDATION_ERROR`):

- `orbiads_baseline` (default) — 12 checks. ✅ Implemented.
- `iso27001_adops` — ISO 27001 ad-ops subset, 8 controls. ✅ Implemented.
- `nist_csf_subset` — NIST CSF subset, 8 controls. ✅ Implemented.
- `iab_anti_tampering` — declared but **not implemented**: it returns `NOT_IMPLEMENTED` (advertiser-side anti-tampering, inapplicable to a publisher-side GAM audit). Do **not** offer it as a working option.

Use the full identifier (`iso27001_adops`, not `iso27001`) — the short names are rejected at validation.

## Running the audit

Probe line item count first via `line_items(action="list")` (free). Once the cost is accepted, spawn each applicable subagent in parallel via the `Task` tool with `context: fork`. Each subagent writes to its own output file — never share a file between subagents.

Output file naming: `audit-<dimension>-<network_code>.md`

**Subagent routing:**

| Dimension | Subagent file |
| --- | --- |
| `delivery` | `agents/audit-delivery.md` |
| `inventory` | `agents/audit-inventory.md` |
| `security` | `agents/audit-security-baseline.md` |
| `creative` | `agents/audit-creative.md` |
| `billing` | `agents/audit-billing.md` |

Wait for all tasks to complete before aggregating.

## Per-dimension tool calls

**Delivery** — `reporting(action="check_delivery_status", params={job_id})` for each active campaign. Then `reporting(action="check_underdelivery_alerts")` (0.25 cr) for network-wide anomalies. `reporting(action="get_delivery_forecast_by_line_item", params={line_item_id})` for any line item showing < 80% pacing.

**Inventory** — `inventory(action="audit_inventory")` for orphaned units, naming, obsolete sizes and placement overload. `inventory(action="find_inactive_ad_units")` (0.25 cr) to surface units without impressions. No action reads `ads.txt`.

**Security** — `audit_skill(action="standards_baseline", params={framework})` runs the full standards-based audit for the selected framework and returns a markdown report. `audit_skill(action="wrapper_coverage")` (1 cr) checks the network's GAM CreativeWrappers against a policy.

**Creative** — `creative_qa(action="validate_creative_ssl", params={creative_id})` (free) per active creative. `creative_qa(action="audit_creative_tracking", params={creative_id})` (0.5 cr) for one creative in doubt. `creative_qa(action="audit_order_tracking", params={order_id})` (0.5 cr) for tracking coverage across an order.

**Billing** — `reporting(action="generate_billing_report", params={start_date, end_date})` (0.5 cr) for the current or previous month. `reporting(action="check_budget_alerts")` (0.25 cr) for budget overruns.

## Aggregation

After all subagents finish, read their output files and produce three documents:

**`AUDIT-REPORT-<network_code>.md`** — Full findings, one section per dimension. Score each dimension out of 10. Flag findings as 🔴 CRITICAL, 🟡 WARNING, or 🟢 OK.

**`AUDIT-QUICK-WINS-<network_code>.md`** — Top 5 findings by impact-to-effort ratio. One action per finding with the exact MCP call needed to fix it.

**`AUDIT-ACTION-PLAN-<network_code>.md`** — Sequenced remediation: P0 blockers first, then P1, then P2. Include credit cost estimate per step.

Present the Quick Wins inline to the user. Offer to run the highest-priority fix immediately.
