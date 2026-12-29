# Install on Claude

OrbiAds is a **skill for Claude** — it gives Claude direct access to your Google Ad Manager account via MCP.

Two installation modes depending on which Claude product you use:

| Product | Mode |
| --- | --- |
| **claude.ai and Claude Desktop** (all plans) | Custom connector |
| **Claude Code** (CLI) | `install.sh` script or one-line command |

## Prerequisites

- An OrbiAds account — [sign up free at orbiads.com](https://orbiads.com) (5 credits, no card required)
- Your GAM account connected in the OrbiAds dashboard

---

## claude.ai and Claude Desktop

1. Open [claude.ai/customize/connectors](https://claude.ai/customize/connectors)
2. Choose **Add**, then **Add custom connector**
3. Paste `https://orbiads.com/mcp` and click **Continue**. Keep the sign-in method Claude detected, then click **Add**
4. Click **Connect** and choose the Google account you use for OrbiAds
5. In a chat, click **+**, then **Connectors**, and turn OrbiAds on
6. Test: *"Connect to my GAM account"*

The connector belongs to your Claude account: added on the web, it also works in Claude Desktop.
Do not add OrbiAds to `claude_desktop_config.json`, which is for local servers.

- **Free** plan: one custom connector.
- **Team and Enterprise**: an owner first adds it in **Organization settings → Connectors**, then
  each member clicks **Connect**.

Steps checked against [Claude's documentation](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp) on December 29, 2026.

---

## Claude Code (CLI)

### Option A — install.sh (recommended)

Clone this repo, then run:

```bash
./install.sh claude          # register OrbiAds for the current project
./install.sh claude --global # register globally across all projects
./install.sh skills          # print the command that loads the skills for this session
./install.sh skills --copy   # install skills permanently in ~/.claude/skills/
```

The script runs `claude mcp add --transport http orbiads https://orbiads.com/mcp` (with `--scope user` for `--global`), installs the skills and the CLI, and prints a smoke-check hint.

### Option B — no clone required

Without cloning, run this in any Claude Code session:

```text
/plugin marketplace add OrbiAds/Orbiads-GAM-MCP
/plugin install orbiads@orbiads-gam-mcp
```

### Test

> *"Connect to my GAM account"*

---

## Smoke checks

| Prompt | Expected result |
| --- | --- |
| *"What is my tenant ID?"* | Your OrbiAds tenant |
| *"List my GAM networks"* | Networks linked to your account |
| *"Check my GAM credentials"* | Auth confirmed |
