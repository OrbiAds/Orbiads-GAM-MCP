# Install on OpenAI Codex

OrbiAds gives Codex (CLI, IDE extension and the Codex app) access to your Google Ad
Manager account through **Agent Skills** (the working method) + a **remote MCP server**
(the tools). Both use Codex-native mechanisms — no `.mcp.json`, no repo clone.

## Prerequisites

- An OrbiAds account — [sign up free at orbiads.com](https://orbiads.com) (5 credits, no card required)
- Your GAM account connected in the OrbiAds dashboard
- Codex with MCP support

---

## Step 1 — Add the Skills

Codex discovers skills from `.agents/skills/` (current folder / repo root) and
`~/.agents/skills/` (user-wide). Download the Skills from the release and unzip them there:

```bash
mkdir -p ~/.agents/skills
# Download the .zip files from:
# https://github.com/OrbiAds/Orbiads-GAM-MCP/releases/tag/skills-latest
unzip orbiads.zip            -d ~/.agents/skills/   # router — required
unzip orbiads-reporting.zip  -d ~/.agents/skills/   # add the domains you want
```

Each `.zip` extracts to `<skill-name>/SKILL.md`. No restart needed — Codex picks them up.
Official reference: <https://developers.openai.com/codex/skills>

> Optional: drop the repo-root `AGENTS.md` into your workspace for the cross-LLM
> operating contract.

---

## Step 2 — Add the MCP server (the tools)

```bash
codex mcp add orbiads --url https://orbiads.com/mcp
```

Codex detects OAuth and opens your browser: choose the Google account you use for OrbiAds. To sign
in again later, run `codex mcp login orbiads`. Tested with codex-cli 0.138.0.

The command writes this to `~/.codex/config.toml`:

```toml
[mcp_servers.orbiads]
url = "https://orbiads.com/mcp"
```

In the ChatGPT desktop app: **Settings → MCP servers → Add server**, choose **Streamable HTTP**,
paste the address, save, click **Restart**, then **Authenticate**.

---

## Step 3 — Test

Open a Codex session in your workspace:

> *"Connect to my GAM account"*

---

## Smoke checks

| Prompt | Expected result |
| --- | --- |
| *"What is my tenant ID?"* | Your OrbiAds tenant |
| *"List my GAM networks"* | Your GAM networks |
| *"Check inventory on the homepage 300x250 next week"* | An availability forecast |
