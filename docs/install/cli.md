# OrbiAds CLI — Installation Guide

## Prerequisites

- **Python 3.10+** (check with `python3 --version` or `python --version`)
- **pip** or **pipx** (pipx recommended — auto-manages PATH and isolation)
- An **OrbiAds account** ([sign up free](https://orbiads.com) — 5 credits, no card)
- A **Google Ad Manager** account connected to OrbiAds

---

## Installation

### Method 1: pipx (recommended)

[pipx](https://pipx.pypa.io/) installs Python CLI tools in isolated environments and automatically adds them to PATH. No PATH headaches.

```bash
# Install pipx if you don't have it
pip install pipx
pipx ensurepath    # restart your terminal after this

# Install OrbiAds CLI
pipx install orbiads-cli
```

### Method 2: pip

```bash
pip install orbiads-cli
```

> If `orbiads` is not found after install, your Python scripts directory is not in PATH. See [Troubleshooting](#troubleshooting).

### Method 3: From the repository

```bash
git clone https://github.com/OrbiAds/Orbiads-GAM-MCP.git
cd Orbiads-GAM-MCP
./install.sh cli
```

The `install.sh` script detects your environment, prefers pipx if available, and guides you through PATH configuration if needed.

### Verify installation

```bash
orbiads --version
```

Expected: `orbiads <version>` — the latest one is on [PyPI](https://pypi.org/project/orbiads-cli/).

If you get `command not found`, try:
```bash
python -c "from orbiads_cli.main import app; app()" --version
```

---

## Update

```bash
pipx upgrade orbiads-cli              # installed with pipx
pip install --upgrade orbiads-cli     # installed with pip
orbiads --version                     # check the result
```

Your sign-in and settings are kept. Installed from the repository? Run `git pull`, then
`./install.sh cli` again.

### Coming from 1.x

2.0.0 can stop a script that worked with 1.x. Check these points before updating a server or a CI job:

| In 1.x | Since 2.0.0 |
|---|---|
| Some writes ran in a script without confirmation | Every write needs `--yes` outside a terminal; without it nothing is written and the exit code is 7 |
| `orbiads config set --network-code <code>` | Removed. Use `orbiads network switch --network-code <code> --yes` |
| `orbiads live-stream …` | Removed: Google withdrew ad breaks from its API |
| `orbiads line-items update-targeting` | No longer available from the CLI: use the MCP server |
| `orbiads prebid` amounts in EUR by default | The currency of the network by default; set it with `--currency` |

To stay on the previous version for now: `pip install "orbiads-cli<2"`.

---

## Authentication

OrbiAds CLI uses **Google OAuth 2.0 Device Flow** — no passwords are stored locally.

### Step 1: Log in

```bash
orbiads auth login
```

The CLI displays:

```
Open this URL in your browser:
  https://orbiads.com/auth/device?code=ABCD-1234

Waiting for authorization...
```

1. Open the URL
2. Authorize with your Google account
3. Check that the page shows the same code as the terminal, then confirm
4. The CLI confirms: `Authenticated as user@example.com`

### Step 2: Verify

```bash
orbiads auth status
```

Expected: `Authenticated as user@example.com (network: 12345678)`

### Token storage

Tokens are stored in `~/.orbiads/config.json` with restricted file permissions (0600 on Unix). To remove them from this computer:

```bash
orbiads auth logout
```

`logout` only clears the local file. To revoke the access to Google Ad Manager that OrbiAds keeps (encrypted) on its server:

```bash
orbiads auth disconnect-gam
```

---

## First Commands

```bash
# Show your GAM network details
orbiads network info

# List all accessible networks
orbiads network list

# List active campaigns
orbiads campaigns list

# Get JSON output (for scripts and piping)
orbiads campaigns list --json | jq '.[] | .name'

# Check your credit balance
orbiads billing balance
```

---

## Configuration

The CLI stores settings in `~/.orbiads/config.json`:

```bash
orbiads config show                        # show all settings
orbiads config set --default-output json   # default output format (table, json, csv)
orbiads network switch --network-code 12345 --yes   # change the active GAM network
```

The active network is stored on the OrbiAds server, not in the local file: `network switch`
is the only command that changes it, and it applies to every tool connected to your account.

### Writes, `--yes` and exit codes

Every command that changes something asks for confirmation. In a terminal it asks a
question. Outside a terminal (script, CI, pipe, AI agent) it cannot ask: without `--yes`
it writes nothing, says so on stderr and exits with code **7**.

```bash
orbiads orders archive 123          # terminal: asks; script: refused, exit code 7
orbiads orders archive 123 --yes    # runs without a question
```

Commands with a server preview print that preview before asking or refusing, so you can
review it first and re-run with `--yes`. Do not add `--yes` to a command nobody has reviewed.

| Exit code | Meaning |
|---|---|
| 0 | Success (or the user answered "no" in a terminal) |
| 1 | Error (server, network, action not available from the CLI) |
| 2 | Wrong usage |
| 3 | Not found |
| 4 | Not signed in, or permission denied |
| 5 | Conflict |
| 6 | Not enough credits |
| 7 | Write refused: confirmation needed, add `--yes` |

If the connection drops during a write, the CLI says that the outcome is unknown: check in
Google Ad Manager before running the command again.

---

## CLI + Skills + MCP — Complete Integration

OrbiAds provides three complementary layers. Here's when to use each:

### The 3 layers

| Layer | Interface | Best for |
|-------|-----------|----------|
| **CLI** | Terminal, scripts | Quick lookups, CI/CD, automation, piped workflows |
| **MCP** | AI agents (Claude, ChatGPT, Gemini) | Interactive exploration, conversational workflows |
| **Skills** | Claude Code slash commands | Guided multi-step workflows with guardrails |

All three share the **same backend, same credits, same safety guardrails**.

### Install all three together

```bash
# 1. CLI — for terminal and scripts
./install.sh cli

# 2. MCP — for AI agents
./install.sh claude            # Claude Code (current project)
./install.sh claude --global   # Claude Code (all projects, user scope)

# 3. Skills — for guided workflows
./install.sh skills --copy     # install permanently
```

Or install everything at once:

```bash
./install.sh all
```

### Using CLI inside Claude Code

Claude Code can execute CLI commands directly. This is powerful for combining AI reasoning with structured data:

```
You: Run `orbiads campaigns list --json` and tell me which campaigns
     have less than 50% delivery after 7 days

Claude: [executes CLI] Here are the underperforming campaigns...
```

### Using Skills with CLI data

Skills provide guided workflows. You can feed CLI output into Skills:

```
You: /adops-creative
     Here's the campaign data: [paste orbiads campaigns get 123 --json]

Claude: [runs QA checks using the skill's guardrails]
```

### Automation with CLI + jq

```bash
# Export all campaigns as CSV
orbiads campaigns list --output csv > campaigns.csv

# Run a report and keep the rows
orbiads reporting run --dimensions DATE,ORDER_NAME --metrics AD_SERVER_IMPRESSIONS \
  --start 2026-01-01 --end 2026-01-31 --output csv > delivery.csv

# Pipe into another command
CAMPAIGN_ID=$(orbiads campaigns list --json | jq -r '.[0].id')
orbiads campaigns get "$CAMPAIGN_ID" --json
```

---

## Available Skills (Claude Code)

| Skill | What it covers |
|-------|-------------|
| `orbiads` | Entry point: checks the session, picks MCP or CLI, routes to the others |
| `orbiads-campaigns` | Orders, line items, creatives, creative QA, deployment |
| `orbiads-inventory` | Ad units, placements, targeting, blueprints |
| `orbiads-reporting` | Reports, delivery, forecasts |
| `orbiads-deals` | Programmatic deals, proposals, companies |
| `orbiads-audit` | Account audits, credits, change history |
| `orbiads-admin` | Teams, sites, labels, network settings |

---

## Troubleshooting

### `command not found: orbiads`

Your Python scripts directory is not in your system or user `PATH`. 

> [!IMPORTANT]
> **Why this matters for AI Agents**: If `orbiads` is not in your `PATH`, local AI agents (like Claude Code, Cursor, or Gemini) running on your machine will fail to execute `orbiads` CLI commands, resulting in "command not found" errors.

Three solutions to fix this:

**1. Use pipx (recommended — fixes PATH automatically):**
```bash
pip install pipx
pipx ensurepath
pipx install orbiads-cli
# restart your terminal
```

**2. Add Python scripts to PATH manually:**

| OS | Command |
|----|---------|
| macOS | `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc` |
| Linux | `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc` |
| Windows (PowerShell - No Admin needed) | `$p = python -c "import sysconfig; print(sysconfig.get_path('scripts'))"; [Environment]::SetEnvironmentVariable('PATH', [Environment]::GetEnvironmentVariable('PATH', 'User') + ";$p", 'User')` |

*Note: Restart your terminal/IDE for the PATH changes to take effect.*

**3. Run it through Python (no PATH change needed):**
```bash
python -c "from orbiads_cli.main import app; app()" --version
python -c "from orbiads_cli.main import app; app()" auth login
python -c "from orbiads_cli.main import app; app()" campaigns list
```

### `Authentication failed`

```bash
orbiads auth logout
orbiads auth login   # re-authenticate from scratch
```

Verify your Google account has access to OrbiAds and GAM.

### `Network not found`

```bash
orbiads network list                             # see available networks
orbiads network switch --network-code <code>     # activate the correct one
```

### Proxy / corporate firewall

```bash
export HTTPS_PROXY=http://proxy.corp.com:8080
orbiads auth login
```

---

## Next Steps

- [Command Reference](https://orbiads.com/docs/cli/commands) — detailed docs for every command
- [MCP vs CLI](https://orbiads.com/docs/cli/compare) — choose the right tool for the job
- [Skills Guide](https://orbiads.com/docs/cli/skills) — guided workflows in Claude Code
- [OrbiAds Dashboard](https://orbiads.com) — manage credits and GAM connections
