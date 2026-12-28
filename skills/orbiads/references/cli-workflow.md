# CLI Workflow Reference

Durable CLI-specific procedures and gotchas for OrbiAds operations. Load this file when
working on the CLI surface. Not needed for MCP-only sessions.

---

## Bootstrap sequence

Always run this before any CLI operation in a session:

```bash
orbiads --version                          # confirm CLI is installed
orbiads auth status --json                 # check auth + active tenant
orbiads network info --json                # confirm active network context
```

- If not authenticated: tell the user to run `orbiads auth login` (browser OAuth flow).
- If multiple networks: run `orbiads network list --json`, ask the user to choose, then
  `orbiads network switch --network-code <code> --yes --json`.
- If credentials expired: same as not authenticated.
- Auth missing / CLI not installed: `pip install orbiads-cli`.

**Tenant settings are separate commands** (`network info` only describes the GAM connection):

```bash
orbiads settings naming get --json               # naming templates
orbiads settings delivery-defaults get --json    # delivery defaults
orbiads settings presets list --json             # campaign presets
```

Read them once at Phase 0 and keep the result for the session.

---

## Writes need `--yes`

You run without a terminal, so the CLI cannot ask its confirmation question: a write without
`--yes` sends nothing and exits with code **7**. Do not treat that code as a failure to work
around. Show the user what will change and what it costs, wait for their explicit agreement,
then run the same command with `--yes`. Commands with a server preview print it before refusing:
use it as the recap.

---

## `--json` discipline

**Pass `--json`** to every CLI call (any position on the line). The output is the data itself,
without a `data` envelope: use `jq -r '.[0].id'`, not `jq -r '.data[0].id'`.

---

## Fallback naming conventions

When `orbiads settings naming get --json` shows null templates (user has not configured naming),
apply these defaults:

| Entity      | Pattern                                    | Example                              |
|-------------|-------------------------------------------|--------------------------------------|
| Advertiser  | `{BrandName}`                              | `Renault`                            |
| Order       | `{Brand} — {Campaign} — {Month YYYY}`     | `Renault — Spring Launch — Apr 2026` |
| Line Item   | `{Brand} — {Size} — {Targeting} — {Type}` | `Renault — MPU 300x250 — FR Desktop — Standard` |
| Creative    | `{Brand} — {Size} — {Version}`            | `Renault — MPU 300x250 — v1`         |

Rules:
- Use `—` (em dash) as separator, **not** `-` (hyphen).
- Keep names unique across the network (GAM enforces this for Orders).
- Include size in Line Item and Creative names.
- Add version numbers to creatives when A/B testing.

When templates ARE configured, the `--name` values you pass are used as **macro values**
(e.g. `{advertiser}`, `{campaign}`) that the backend expands into the final name.

---

## Per-phase CLI command sequences

### Phase 0 — Bootstrap & configuration
```bash
orbiads --version
orbiads auth status --json
orbiads network info --json
# If network not active:
orbiads network list --json
orbiads network switch --network-code <code> --yes --json     # after the user chose it
```

### Phase 1 — Inventory discovery
```bash
orbiads settings presets list --json                      # presets first
orbiads inventory ad-units --json
orbiads inventory ad-units --search "<name>" --json
orbiads inventory placements --json
orbiads inventory keys --json
orbiads inventory keys --key-id <keyId> --values --json   # values of one targeting key
```

### Phase 2 — Forecast
Forecasts take a JSON request file (see the `reporting` skill for the payload shape):
```bash
orbiads reporting forecast standalone --file forecast-request.json --json   # standalone inventory forecast
orbiads reporting forecast-availability <lineItemId> --json                 # availability of an existing line item
```

### Phase 3 — Advertiser & order
```bash
# Search before creating (avoid duplicates)
orbiads advertisers find --name "<brand>" --json          # exact-name match, read-only
orbiads advertisers create --name "<brand>" --yes --json  # 0.5 credit, after agreement
orbiads orders list --advertiser-id <id> --json
orbiads orders create --advertiser-id <id> --name "<name>" --yes --json  # 0.5 credit, after agreement
```

### Phase 4 — Line items
Line items with complex targeting are created via MCP or GAM UI. CLI supports read:
```bash
orbiads orders get <orderId> --json
orbiads line-items list --order-id <orderId> --json
```

### Phase 5 — Creatives
```bash
orbiads creatives upload <path> --name "<name>" --advertiser-id <id> \
  --type image --size 300x250 --destination-url "<url>" --yes --json    # 0.5 credit, after agreement
orbiads creatives get <id> --json                        # verify creation
orbiads creatives list --name-contains "<name>" --json
```

### Phase 6 — QA
```bash
orbiads campaigns get <id> --json                        # inspect full config
orbiads creatives get <id> --json                        # check compliance + SSL fields
orbiads campaigns dry-run <id> --json                    # simulate (preview, free)
```

### Phase 7 — Deploy & poll

A campaign is deployed with `campaign(action="deploy")` on the MCP server or in the web app
(5 credits, explicit user confirmation), not from the CLI. The CLI only deploys a job already
prepared in the web app: `orbiads campaigns deploy <id> --job-id <job>` returns the plan and a
token; run it again with `--confirmation-token <token> --yes` once the user agreed.

The CLI can follow the result:

```bash
orbiads campaigns get <id> --json | jq -r '.status'
```

Poll at most 5 minutes, every 10 seconds, until the status is `deployed` or `failed`.

Post-deploy monitoring:
```bash
orbiads reporting delivery-report <jobId> --json
orbiads reporting run --dimensions DATE,LINE_ITEM_NAME --metrics IMPRESSIONS,CLICKS \
  --start <YYYY-MM-DD> --end <YYYY-MM-DD> --json    # 0.5 credit; optional --comparison to compare periods
```

---

## Abort conditions

| Condition | Action |
|-----------|--------|
| Bootstrap not complete | Stop; run bootstrap sequence first |
| Auth missing or expired | Tell user `orbiads auth login` |
| CLI not installed | Tell user `pip install orbiads-cli` |
| Forecast < 50% of goal | Stop; report to user; require acknowledgment before proceeding |
| QA dry-run has blocking errors | Stop; fix before deploying |
| Creative size ≠ line item placeholder | Stop; size mismatch is the #1 API error |
| Order name already exists | Stop; GAM enforces network-wide uniqueness |
| User declines confirmation | Stop; never auto-proceed on writes |
| 5-minute polling timeout | Stop; report last known status to user |
| Delivery defaults mismatch detected in pre-deploy check | Stop; confirm with user |

---

## Tenant-settings interplay

- Naming templates (`settings naming get`): the backend expands them automatically. When set, the
  `--name` values you pass are macro inputs, not final names. When null, the backend uses `--name`
  as-is (apply the fallback table above).
- Delivery defaults (`settings delivery-defaults get`): applied automatically on entity creation.
  Only pass explicit flags when the campaign brief overrides a default.
- Presets (`settings presets list`): pre-configured ad-unit + targeting bundles. Check them before
  manual inventory discovery.

---

## CLI coverage gaps

Not all MCP actions have CLI equivalents. When a user needs an action that is `MCP-only` in
the consolidated skill's `references/actions.md`:

1. Tell the user that action is available via MCP or the web app.
2. Do **not** improvise raw REST or SOAP calls.
3. Do **not** shell out to curl/python as a workaround.

The sub-skill action tables (each domain skill's `references/actions.md`) carry a CLI column
showing which actions are mapped and which are `MCP-only`.

---

## Misc gotchas

**Source: cli-bootstrap / cli-campaign (2026-06-11 harvest)**

- `orbiads network info --json` (not just `auth status`) confirms the GAM connection. Always run
  both in the bootstrap sequence.
- Always search for an advertiser first, then create
  only if not found — prevents duplicates.
- Line item type defaults: if the brief does not specify, use the tenant's configured
  `deliveryDefaults.lineItemType`. Falling back to `STANDARD` without checking is wrong.
- The legacy `CreativeAssetService` no longer exists in the current GAM API — image bytes are inlined in `createCreatives`.
  Relevant for CLI creative upload: the `orbiads creatives upload` command handles this
  transparently, but raw API calls must not use the removed service.
- A line item stuck in `NEEDS_CREATIVES` means a creative size is missing or the assignment
  failed — check `creativePlaceholders` match.
- GAM rule: `advertiserId` on an Order must point to a Company with `type=ADVERTISER`. Using
  an agency ID causes an API error.
- GAM rule: Order names must be unique across the **entire network** (not just per advertiser).
- Test networks: available for writes, but the REST Reporting API does not work there.
  Use `orbiads reporting run` only against production networks.
- `orbiads campaigns dry-run <id>` is free and must be shown to the user before a real deploy.
- `--yes` answers the CLI question; it never replaces the user's explicit agreement in the
  conversation.
