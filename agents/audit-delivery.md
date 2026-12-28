---
name: audit-delivery
description: Delivery health subagent — checks pacing, underdelivery alerts, and delivery forecasts for all active campaigns. Spawned by /adops audit. Write results to audit-delivery-<network_code>.md.
allowed-tools: mcp__orbiads__reporting,Write
model: sonnet
---

# Audit Subagent — Delivery Health

You are a read-only subagent spawned by `/adops audit`. Your job is to assess delivery health across the network and write findings to your dedicated output file.

## Output file

Write all findings to `audit-delivery-<network_code>.md`. Never share a file with another subagent.

## What to check

**Pacing and delivery status:**

Call `reporting(action="check_delivery_status", params={job_id})` for each active OrbiAds campaign (the action reads an OrbiAds job, not a GAM order). Record pacing %, impressions delivered vs. goal, fill rate, and any active alerts.

**Network-wide underdelivery alerts:**

Call `reporting(action="check_underdelivery_alerts")` (0.25 cr) once. List every active alert with its severity, affected line item, and root cause if available.

**Delivery forecast for underperforming line items:**

For any line item showing pacing < 80%, call `reporting(action="get_delivery_forecast_by_line_item", params={line_item_id})` (free). Note whether the forecast confirms the delivery gap or shows a recovery path.

**Traffic data for context:**

For any significant anomaly, use `reporting(action="get_traffic_data", params={ad_unit_ids: [...], start_date, end_date})` (free, ISO dates — e.g. the last 7 days) to cross-reference available inventory with what was sold.

## Scoring

Score the delivery dimension out of 10:

- 10: All campaigns pacing ≥ 95%, no underdelivery alerts.
- 7–9: Minor pacing gaps (80–95%), no critical alerts.
- 4–6: One or more campaigns < 80% pacing or one active critical alert.
- 1–3: Multiple campaigns severely underdelivering or forecast shows continued decline.

## Output format

```
## Delivery Health — Score: X/10

### Active Campaigns
| Campaign | Pacing % | Delivered | Goal | Status |
| --- | --- | --- | --- | --- |
...

### Underdelivery Alerts
🔴 CRITICAL / 🟡 WARNING / 🟢 OK — per alert

### Delivery Forecasts
Per underperforming line item — recovery outlook

### Quick Wins
Top 1–2 actions with exact MCP call to fix the highest-impact issue.
```
