# OrbiAds CLI

Google Ad Manager from the command line. Deploy campaigns, check inventory, run reports — without opening a browser.

---

## Version

`orbiads --version` prints the installed version. The latest published version is on
[PyPI](https://pypi.org/project/orbiads-cli/).

**2.0.0 — breaking change:** outside a terminal, every write now needs `--yes`; without it the
command writes nothing and exits with code 7. See [Coming from 1.x](#coming-from-1x).

---

## Install (30 seconds)

```bash
# Option 1 — pipx (recommended, auto-handles PATH)
pipx install orbiads-cli

# Option 2 — pip
pip install orbiads-cli

# Option 3 — from this repo
./install.sh cli
```

Verify:

```bash
orbiads --version
```

> **`command not found`?** See [Troubleshooting](#troubleshooting) below.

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

## Authenticate (one time)

```bash
orbiads auth login
```

A code and URL are displayed. Open the URL, enter the code, authorize with Google. Done.

```bash
orbiads auth status
# Authenticated as user@example.com (network: 12345678)
```

---

## Quick Start

```bash
# See your GAM network
orbiads network info

# List campaigns
orbiads campaigns list

# Get JSON output (default outside a terminal)
orbiads campaigns list --json

# Run a delivery report
orbiads reporting run --dimensions DATE,ORDER_NAME --metrics AD_SERVER_IMPRESSIONS,AD_SERVER_CLICKS \
  --start 2026-01-01 --end 2026-01-31 --json

# Check inventory before trafficking
orbiads inventory ad-units

# Check credit balance
orbiads billing balance
```

---

## All Commands

| Group | Commands | Description |
|-------|----------|-------------|
| `auth` | `login`, `logout`, `status`, `disconnect-gam` | Sign in; `disconnect-gam` revokes the access OrbiAds holds to your GAM account |
| `network` | `info`, `list`, `switch` | GAM network context |
| `campaigns` | `list`, `get`, `dry-run` | Campaign reading and simulation (to deploy: MCP server or web app; `deploy --job-id` for a job prepared in the web app) |
| `orders` | `list`, `get`, `create` | Order management |
| `creatives` | `list`, `get`, `upload` | Creative management |
| `advertisers` | `list`, `get`, `create` | Advertiser management |
| `inventory` | `ad-units`, `placements`, `keys` | Inventory browsing |
| `reporting` | `run`, `templates` | Reports and exports |
| `billing` | `balance`, `transactions` | Credit balance and history |
| `config` | `show`, `set` | CLI configuration |

The table shows the main commands; `orbiads --help` and `orbiads <group> --help` list them all.

### Global Flags

They are accepted anywhere on the line, before or after the command.

| Flag | Description |
|------|-------------|
| `--json` | Raw JSON output (for piping to `jq`, scripts) |
| `--output table\|json\|csv` | Output format |
| `--yes`, `-y` | Confirm a write without a question (required outside a terminal) |
| `--version` | Show CLI version |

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

## CLI + MCP + Skills — How They Work Together

OrbiAds has 3 integration layers that complement each other:

```
┌─────────────────────────────────────────────────┐
│  Skills (orchestrator + 6 domains)              │
│  /orbiads:orbiads  /adops-campaign  ...         │
│  → Load in Claude Code, ChatGPT, Gemini         │
├─────────────────────────────────────────────────┤
│  MCP Server                                     │
│  https://orbiads.com/mcp                        │
│  → AI agents call tools via MCP protocol        │
├─────────────────────────────────────────────────┤
│  CLI                                            │
│  orbiads campaigns list --json                  │
│  → Terminal, scripts, CI/CD, automation          │
└─────────────────────────────────────────────────┘
         ↓           ↓           ↓
      Same API · Same credits · Same guardrails
```

| Use case | Best tool |
|----------|-----------|
| Explore GAM interactively with AI | **MCP** (via Claude/ChatGPT) |
| Guided campaign deployment | **Skills** (`/adops-campaign`) |
| Scripted automation, CI/CD | **CLI** (`orbiads campaigns list --json`) |
| Quick checks from terminal | **CLI** (`orbiads network info`) |
| Complex multi-step workflows | **Skills** + MCP combined |

### Use CLI inside Claude Code

Claude Code can call the CLI directly:

```
> Run `orbiads campaigns list --json` and summarize the active campaigns
```

Or use it as a data source for Skills:

```
> /adops-report
> Use `orbiads reporting templates run <template-id>` to check delivery
```

---

## Configuration

Settings are stored in `~/.orbiads/config.json`:

```bash
orbiads config show                        # show all settings
orbiads config set --default-output json   # default output format (table, json, csv)
orbiads network switch --network-code 12345 --yes   # change the active GAM network
```

The active network is stored on the OrbiAds server, not in the local file: `network switch`
is the only command that changes it, and it applies to every tool connected to your account.

Environment variables:

| Variable | Effect |
|---|---|
| `ORBIADS_API_URL` | Backend URL for this run; wins over the saved one |
| `ORBIADS_FIREBASE_KEY` | Replaces the built-in Firebase **Web** API key (a public client identifier) used to refresh the session |

---

## Troubleshooting

### `command not found: orbiads`

The Python scripts directory is not in your PATH.

**Quick fix (any OS):**
```bash
python -c "from orbiads_cli.main import app; app()" --version
```

**Permanent fix — use pipx (recommended):**
```bash
pip install pipx
pipx ensurepath   # adds ~/.local/bin to PATH automatically
pipx install orbiads-cli
# restart your terminal
```

**Manual fix by OS:**

| OS | Command |
|----|---------|
| **macOS** | `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc` |
| **Linux** | `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc` |
| **Windows** | In PowerShell (no admin needed): `$p = python -c "import sysconfig; print(sysconfig.get_path('scripts'))"; [Environment]::SetEnvironmentVariable('PATH', [Environment]::GetEnvironmentVariable('PATH', 'User') + ";$p", 'User')` |

### `Authentication failed`

```bash
orbiads auth logout
orbiads auth login   # re-authenticate
```

### `Network not found`

```bash
orbiads network list                             # see available networks
orbiads network switch --network-code <code>     # activate the correct one
```

---

## PyPI Release Policy

Publish a new `orbiads-cli` package only when the CLI package itself changes:
CLI source code, commands, local auth/config behavior, runtime or dev
dependencies, packaging metadata, or documentation rendered on PyPI.

Do not publish PyPI for backend-only, hosted MCP-only, or remote server behavior
changes that remain compatible with the existing CLI client.

Before publishing:

1. Verify the latest PyPI version.
2. Ensure `pyproject.toml`, `src/orbiads_cli/__init__.py`, and this README agree.
3. Run the CLI tests: `uv run pytest -q`.
4. Build the package: `uv build`.
5. Check the distributions: `twine check dist/*`.
6. Upload, then verify from a clean environment with `pip install orbiads-cli==<version>`.

---

## Links

- [Full documentation](https://orbiads.com/docs/cli)
- [Command reference](https://orbiads.com/docs/cli/commands)
- [MCP vs CLI comparison](https://orbiads.com/docs/cli/compare)
- [OrbiAds Dashboard](https://orbiads.com)
- [GitHub](https://github.com/OrbiAds/Orbiads-GAM-MCP)
