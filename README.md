# OrbiAds — Google Ad Manager MCP Server

[English](README.md) · [Français](README.fr.md)

<p align="center">
  <img src="./logo/example-en.png" alt="Example exchange: an assistant previews a three-size display campaign, flags a shortage on 320x50, then creates the order as a draft after confirmation" width="620"/>
  <br/>
  <sub>Hosted MCP for AI agents, plus a Python CLI for terminal and CI workflows.</sub>
</p>

[![MCP Protocol](https://img.shields.io/badge/MCP-2025--03--26-blue)](https://modelcontextprotocol.io)
[![GAM API](https://img.shields.io/badge/GAM_API-v202608-orange)](https://developers.google.com/ad-manager/api/rel_notes)
[![Version](https://img.shields.io/badge/version-1.11.0-green)](./version.json)
[![PyPI](https://img.shields.io/pypi/v/orbiads-cli?label=PyPI)](https://pypi.org/project/orbiads-cli/)
[![Python](https://img.shields.io/pypi/pyversions/orbiads-cli)](./docs/install/cli.md)
[![License](https://img.shields.io/github/license/OrbiAds/Orbiads-GAM-MCP)](./LICENSE)
[![Docs](https://img.shields.io/badge/docs-orbiads.com-0a7cff)](https://orbiads.com/docs)
[![GitHub stars](https://img.shields.io/github/stars/OrbiAds/Orbiads-GAM-MCP?style=social)](https://github.com/OrbiAds/Orbiads-GAM-MCP/stargazers)
[![Works with Claude](https://img.shields.io/badge/Claude-ready-purple)](./docs/install/claude.md)
[![Works with ChatGPT](https://img.shields.io/badge/ChatGPT-ready-teal)](./docs/install/chatgpt.md)
[![Works with Gemini](https://img.shields.io/badge/Gemini-ready-blue)](./docs/install/gemini.md)
[![Glama](https://img.shields.io/badge/Glama-indexed-blue)](https://glama.ai/mcp/servers/OrbiAds/Orbiads-GAM-MCP)
[![MCP.so](https://img.shields.io/badge/MCP.so-indexed-111827)](https://mcp.so/server/OrbiAds/Orbiads-GAM-MCP)
[![Smithery](https://img.shields.io/badge/Smithery-submission_ready-f59e0b)](https://smithery.ai/new)

**OrbiAds is a hosted Google Ad Manager MCP server** that gives AI assistants — Claude, ChatGPT, Gemini, Cursor, and OpenAI Codex — direct, natural-language access to Google Ad Manager. It covers **518 operations** across campaigns, orders, line items, creatives, inventory, targeting, and reporting, on the **current GAM API (v202608)**, with OAuth and confirm-before-write guardrails.

[**→ Get started free at orbiads.com**](https://orbiads.com) · [**★ Star this repo**](https://github.com/OrbiAds/Orbiads-GAM-MCP)

---

## Try in 3 Minutes

### Hosted MCP, no local install

1. Create a free OrbiAds account at [orbiads.com](https://orbiads.com) and connect Google Ad Manager.
2. Add this MCP endpoint to Claude, ChatGPT, Gemini, Cursor, Codex, or Warp:
   ```text
   https://orbiads.com/mcp
   ```
3. Ask your agent:
   ```text
   Connect to my GAM account and show me my active networks.
   ```

### CLI smoke test

```bash
pip install orbiads-cli
orbiads auth login
orbiads network info
```

Want a deeper setup path? Start with the [CLI guide](./docs/install/cli.md) or the [agent install guides](./docs/install/README.md).

---

## Trust Signals

| Signal | Status | Link |
| --- | --- | --- |
| Public repo | MIT licensed mirror of the OrbiAds MCP distribution | [LICENSE](./LICENSE) |
| PyPI CLI | Published as `orbiads-cli` for terminal and CI workflows | [pypi.org/project/orbiads-cli](https://pypi.org/project/orbiads-cli/) |
| Hosted MCP | Remote Streamable HTTP endpoint with OAuth | `https://orbiads.com/mcp` |
| Glama | Indexed MCP registry page | [glama.ai](https://glama.ai/mcp/servers/OrbiAds/Orbiads-GAM-MCP) |
| MCP.so | Indexed MCP directory page | [mcp.so](https://mcp.so/server/OrbiAds/Orbiads-GAM-MCP) |
| Official MCP registry | Published as `io.github.OrbiAds/gam` | [server.json](./server.json) |
| Smithery | Listing target for hosted MCP servers | [smithery.ai/new](https://smithery.ai/new) |
| Safety model | Plan → confirm → execute on write actions | [Safety docs](./docs/safety/README.md) |

---

## Two Ways to Connect

OrbiAds offers two integration methods — choose the one that fits your workflow.

### Option A: MCP Server (AI agents)

Connect your AI assistant (Claude, ChatGPT, Gemini) to GAM via the hosted MCP endpoint. Conversational, guided, zero-install.

```
MCP endpoint: https://orbiads.com/mcp
```

### Option B: CLI (terminal & scripts)

A lightweight Python CLI for developers, CI/CD pipelines, and headless automation. Same API, same credits, same guardrails.

```bash
pip install orbiads-cli
orbiads auth login
orbiads network info
```

Already installed? Run `pipx upgrade orbiads-cli` or `pip install --upgrade orbiads-cli`. Version 2.0.0 changes how scripts confirm writes: read [Coming from 1.x](docs/install/cli.md#coming-from-1x) first.

> [!IMPORTANT]
> **Windows/macOS/Linux PATH Warning**: If you install the CLI via `pip` (especially with `--user`), ensure the Python scripts directory is added to your user `PATH`. Without this, your terminal and local AI agents (like Claude Code, Cursor, or Gemini) will fail to find or execute the `orbiads` command. See the [Troubleshooting section in the CLI Guide](docs/install/cli.md#troubleshooting) for quick setup commands.

### Comparison

| Criteria | MCP Server | CLI |
| --- | --- | --- |
| Interface | AI agent (Claude, ChatGPT, Gemini) | Terminal / command line |
| Installation | URL to paste into agent settings | `pip install orbiads-cli` |
| Authentication | OAuth via browser (automatic) | OAuth Device Flow (code displayed) |
| Best for | Exploration, conversations, guided workflows | Local files, scripts, CI/CD |
| Output format | Natural language via the agent | JSON or structured table |
| Credits | Same consumption grid | Same consumption grid |
| Offline | No — requires internet | No — requires internet |
| Python required | No | Yes (3.10+) |

> Both methods share the same backend, credits, and safety guardrails.

### CLI Quick Reference

| Command | Description |
| --- | --- |
| `orbiads auth login` | Authenticate via Google OAuth Device Flow |
| `orbiads auth status` | Check authentication status |
| `orbiads network info` | Show current GAM network details |
| `orbiads network list` | List accessible GAM networks |
| `orbiads orders list` | List orders in the network |
| `orbiads line-items list --order-id ID` | List line items for an order |
| `orbiads creatives list` | List creatives |
| `orbiads creatives upload banner.png --name "Banner" --advertiser-id 5012345678 --size 300x250` | Upload a local image, HTML5 ZIP, video or audio file |
| `orbiads inventory ad-units` | List ad units |
| `orbiads reporting forecast standalone --file FILE` | Run a standalone inventory forecast |
| `orbiads reporting templates run ID` | Run a report from a template |

> Full command reference: [orbiads.com/docs/cli/commands](https://orbiads.com/docs/cli/commands)

---

## Installation Guide

OrbiAds offers three integration pathways depending on your environment.

### 1. Zero-Install MCP Server (ChatGPT, Gemini, Claude Desktop)
Connect your AI assistant to our hosted server using the Model Context Protocol:
- **Claude (web and Desktop)**: Open `claude.ai/customize/connectors` → **Add** → **Add custom connector** → paste `https://orbiads.com/mcp`
- **Gemini CLI**: `gemini mcp add --transport http orbiads https://orbiads.com/mcp`, then `/mcp auth orbiads`
- **ChatGPT (Business, Enterprise, Edu)**: Open `chatgpt.com/plugins` → **+** → **Add custom MCP server** → paste `https://orbiads.com/mcp`
- **GLAMA / MCP Registry**: Access, test, and connect the server directly in your browser via [glama.ai/mcp/servers/OrbiAds/Orbiads-GAM-MCP](https://glama.ai/mcp/servers/OrbiAds/Orbiads-GAM-MCP)
- **Other environments (Cursor, Codex, Warp)**: Add the `https://orbiads.com/mcp` endpoint to your configuration and copy [`AGENTS.md`](./AGENTS.md) to your project root.

### 2. Claude Code Plugin (Slash Commands)
Add the `/adops` command set directly into your Claude Code CLI terminal:
```bash
claude plugin marketplace add OrbiAds/Orbiads-GAM-MCP
claude plugin install orbiads@orbiads-gam-mcp
```

### 3. Agent Skills (Structured Workflows)
Install our markdown-based guidelines permanently into Claude Code's memory:
1. Clone this repository locally.
2. Run the skill installer:
   ```bash
   ./install.sh skills --copy
   ```
This copies our 6 consolidated skill files to your `~/.claude/skills/` directory. Claude Code will automatically leverage them to prevent hallucinations and strictly apply the plan-before-mutate workflow.

→ Installation guides: [Claude](./docs/install/claude.md) · [ChatGPT](./docs/install/chatgpt.md) · [Gemini](./docs/install/gemini.md) · [OpenAI Codex](./docs/install/openai-codex.md)

---

## What is OrbiAds?

OrbiAds is a hosted **MCP server** that connects your AI assistant directly to Google Ad Manager (GAM). Instead of clicking through the GAM interface or writing API scripts, you describe what you want in plain language — OrbiAds handles the API calls, guardrails, and audit trail.

### Example: a display campaign

The image at the top of this page shows the full exchange. In short:

1. **You ask:** *"Prepare the Winter Sale campaign for Ocrelune, January 6 to February 2, in France, on the Homepage ad unit. 100,000 impressions per size, €4.50 CPM."*
2. **OrbiAds previews:** it checks the forecast for each size, warns that 320×50 will probably miss its goal, and gives the cost. Nothing exists in your network yet.
3. **You confirm.** OrbiAds creates the order as a draft and returns preview links. It delivers only once the order is approved.

<sub>The advertiser and the figures are fictional.</sub>

No scripts. No API tokens to manage. No switching tabs.

---

## Upload creatives: assistant or CLI?

It depends on where the creative is. An assistant sends text to OrbiAds over MCP: a URL or a tag gets through, a file on your disk does not. That is what the CLI is for.

| Your creative is… | Use | Example |
| --- | --- | --- |
| A tag or a redirect | Your assistant | *"Create the creative 'Ocrelune 728x90' for advertiser 5012345678 with this CM360 redirect: …"* |
| Online: cloud, CDN or agency server | Your assistant | *"Create the Ocrelune campaign with these three images:"* followed by the URLs |
| A file on your computer | The CLI | See below |

**A folder of HTML5 ZIPs received by email:**

```bash
for f in lorme-*-300x250.zip; do
  orbiads --yes creatives upload "$f" \
    --name "${f%.zip}" \
    --advertiser-id 5012345678 \
    --size 300x250
done
```

Run it with `--dry-run` instead of `--yes` first: nothing is sent.

- **Several creatives by URL:** in a campaign, OrbiAds downloads all the images, shows one preview and waits for one confirmation. Without a campaign, you confirm them one at a time.
- **Tracking:** give the impression pixel, the HTML5 click tracker or the video and audio events with the creative, or add them later without uploading it again.
- **Why not attach the file to the chat?** The assistant would have to copy it out as text. A 1 MB image is about 1.4 million characters.

Formats and size limits: [orbiads.com/docs/upload-creatives](https://orbiads.com/docs/upload-creatives)

---

## Who is this for?

- **AdOps managers** who traffic campaigns daily and want to move faster without making mistakes
- **Publishers** who manage their own GAM network and want AI-assisted workflows
- **Media agencies** running multiple GAM accounts who want a consistent, auditable process
- **Developers** building AdOps automation on top of Claude, ChatGPT, or Gemini

---

## Supported AI Platforms

| Platform | Setup guide | Mode |
| --- | --- | --- |
| **Claude** (Desktop / claude.ai / Claude Code) | [docs/install/claude.md](./docs/install/claude.md) | Plugin + MCP remote |
| **ChatGPT** (Pro connector) | [docs/install/chatgpt.md](./docs/install/chatgpt.md) | MCP remote (HTTP) |
| **Gemini** | [docs/install/gemini.md](./docs/install/gemini.md) | MCP remote |
| **GLAMA** (MCP registry) | [glama.ai/mcp/servers/OrbiAds/Orbiads-GAM-MCP](https://glama.ai/mcp/servers/OrbiAds/Orbiads-GAM-MCP) | MCP registry |
| **Cursor / Codex / Warp / other** | [AGENTS.md](./AGENTS.md) | AGENTS.md + MCP wiring |

All platforms connect to the same hosted MCP endpoint at `https://orbiads.com/mcp`.

---

## 7 Slash Commands

After installing the plugin, these `/adops` commands are available directly in Claude Code.

| Command | What it does |
| --- | --- |
| `/adops campaign` | Read live state, plan deployment, dry-run (`ExecutionPlan`), deploy, pause, rollback — with mandatory plan→confirm→execute gate |
| `/adops audit` | Multi-dimensional account audit: delivery, inventory, security, creatives, billing |
| `/adops report` | Custom reports, delivery queries, CSV export, billing summaries, forecasts |
| `/adops deal` | PMP deals, private auctions, Marketplace PG/PD proposals |
| `/adops creative` | Upload creatives, QA compliance, SSL validation, preview URLs, line item association |
| `/adops inventory` | Browse ad units, manage placements and targeting taxonomy, run blueprints |
| `/adops admin` | Teams, sites, labels, custom fields, network settings (MCP surface only) |

## What's Inside (MCP Tools & Skills)

The OrbiAds surface maps the Google Ad Manager API into parent tools and hundreds of actions, organized into **6 core domain Agent Skills** plus an orchestrator, to keep context usage clean. See [`docs/tool-matrix/README.md`](./docs/tool-matrix/README.md) for the live generated tool and action counts.

Click on any domain below to see which tools and capabilities are included:

<details>
<summary><b>1. Campaigns & Creative QA (orbiads-campaigns)</b></summary>

*   `campaign` — Read live campaign state, plan deployment, dry-run, deploy, pause, and rollback campaigns.
*   `orders` — Create and list orders, contacts, and roles.
*   `line_items` — Define line item delivery rules, CPMs, and targeting logic.
*   `creatives` — Upload creatives (images, HTML5, video/audio) and configure native styles.
*   `creative_assets` — Manage associated image and file assets.
*   `creative_qa` — Audit click-trackers, perform compliance scans, and validate SSL certificates.
*   `creative_wrapper_skill` — Manage third-party wrappers and delivery presets.
*   `formats` — Discover and configure ad creative formats.
*   `jobs` & `gam_jobs` — Monitor async campaign compilation and deployment workflows.
</details>

<details>
<summary><b>2. Inventory & Targeting (orbiads-inventory)</b></summary>

*   `inventory` — Retrieve ad unit trees, sizes, and generate ads.json manifests.
*   `placements` — Create, update, and list ad placement groups.
*   `targeting` — Manage custom targeting keys/values, countries, and categories.
*   `audiences` — Retrieve and modify first-party audience segments.
*   `blueprint` — Generate and push structured network inventory blueprints.
</details>

<details>
<summary><b>3. Reporting & Forecasting (orbiads-reporting)</b></summary>

*   `reporting` — Run custom reports from templates, check line item delivery, and integrate GA4.
*   `preview` — Verify inventory coverage and export preview URLs.
*   `pql` — Run raw PQL database queries.
</details>

<details>
<summary><b>4. Programmatic Deals (orbiads-deals)</b></summary>

*   `deals` — Manage PMP deals, private auctions, and marketplace buyers.
*   `companies` — Manage agency and advertiser company profiles.
</details>

<details>
<summary><b>5. Network Admin (orbiads-admin)</b></summary>

*   `gam_admin` — Access advanced fields, network labels, teams, and site records.
*   `gam_features` — Query active Google Ad Manager beta and system features.
*   `network` — List accessible networks and switch active network context.
*   `settings` — Configure default CPMs, pacing, and brand naming templates.
*   `tenant_catalog` — Access tenant-specific catalogs.
</details>

<details>
<summary><b>6. Audits & Billing (orbiads-audit)</b></summary>

*   `audit_skill` — Run automated security, hygiene, and wrapper coverage audits.
*   `billing` — Fetch credit balances and transaction histories.
*   `audit` — Search network audit logs and read GAM change history (`list_change_events` / `get_change_event`: GAM's own change events on the active network, read-only).
</details>

> See [`docs/tool-matrix/README.md`](./docs/tool-matrix/README.md) for the complete parity matrix detailing exact costs, writes, and parameters for all 518 actions.

---

## Safety by Design

Writes on campaigns, orders, line items, deals, products and guarded `companies` operations require a preview (dry-run) and a single-use confirmation token. No campaign goes live by accident.

- **Plan-before-mutate** on campaign, deal, and product writes — preview the signed `ExecutionPlan` before you push
- **Dry-run mode** on all deployment actions — `confirmationToken` TTL 300 seconds
- **Forecast gate** before inventory commits — availability verified upfront
- **Audit trail** on every action — who did what, when, with what result
- **Credit guard** — most reads are free (report runs, exports, alerts and audits cost credits), writes deduct credits transparently

---

## Quick Start (3 steps)

### 1. Create your free account

Go to [orbiads.com](https://orbiads.com) and sign up. You get **5 free credits** — no credit card required.

### 2. Connect Google Ad Manager

From the OrbiAds dashboard, click **Connect GAM** and authorize with your Google account. OrbiAds uses OAuth: it never sees your Google password. It stores the access token you grant, encrypted (Cloud KMS), and you can revoke it at any time — from OrbiAds, with `orbiads auth disconnect-gam`, or in your Google account.

### 3. Configure your AI assistant

Pick your platform and follow the guide:

- [Claude setup →](./docs/install/claude.md)
- [ChatGPT setup →](./docs/install/chatgpt.md)
- [Gemini setup →](./docs/install/gemini.md)
- [Other tools (Cursor, Codex, Warp) →](./AGENTS.md)

Then start with:

> *"Connect to my GAM account and show me my active networks"*

---

## MCP Server Details

| Property | Value |
| --- | --- |
| Endpoint | `https://orbiads.com/mcp` |
| Transport | `streamable-http` (default) · `sse` |
| Auth | OAuth 2.0 — Google account via OrbiAds |
| GAM API version | `v202608` |
| MCP Protocol | `2025-03-26` |

---

## Repository Structure

```text
skills/           ← orchestrator skill + 6 consolidated dual-surface domain skills (generated)
                     Each domain skill has SKILL.md (thin) + references/actions.md (full catalogue)
commands/         ← 7 /adops slash commands for Claude Code
agents/           ← Parallel audit subagents (audit-delivery, audit-inventory, …)
hooks/            ← Claude Code hooks (hooks.json)
cli/              ← OrbiAds CLI package (pip install orbiads-cli)
docs/             ← Installation guides, tool matrix, custom-skill authoring guide
_docs/            ← Internal: legacy tool mapping, anti-collision rules
.claude-plugin/   ← Claude plugin manifest (plugin.json, marketplace.json)
AGENTS.md         ← Cross-LLM contract for Cursor, Codex, Gemini, Warp, etc.
CLAUDE.md         ← Claude Code project guidance
```

> Skills and the tool matrix are **generated** from the backend catalogue — do not hand-edit them. See `CLAUDE.md` for the generated vs. hand-authored breakdown.

---

## Pricing

| Plan | Price | Credits |
| --- | --- | --- |
| Trial | Free | 5 credits (no card) |
| Starter | €39/month | 50 credits/month |
| Early Access | **€29/month** ← locked for life | 50 credits/month |
| Pack S | €29 one-time | +50 credits |
| Pack L | €45 one-time | +100 credits |

Most reads are free. Report runs and exports (0.5 credit), alerts, tracking audits and account audits cost credits, as do write and deploy operations — see the [tool matrix](./docs/tool-matrix/README.md).

[**Start free →**](https://orbiads.com)

---

## License

The contents of this repository — distribution scaffold, skills, agents, workflows, JSON schemas, CLI client, platform integration manifests, documentation, and examples — are released under the [MIT License](./LICENSE).

The OrbiAds MCP server backend and Cloud Run services that the hosted endpoint at `https://orbiads.com/mcp` connects to are NOT in this repository and are governed by separate proprietary terms — [see terms at orbiads.com](https://orbiads.com).

<p align="center">
  <br/>
  <img src="./logo/orbiads-logo-brand.png" alt="OrbiAds Brand Logo" width="220"/>
</p>
