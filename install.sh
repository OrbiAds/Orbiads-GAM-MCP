#!/usr/bin/env bash
# install.sh — OrbiAds Plugin Installer
#
# Usage:
#   ./install.sh claude          — register MCP in Claude Code (current project)
#   ./install.sh claude --global — register MCP globally in Claude Code
#   ./install.sh openai          — print the Codex MCP config to copy
#   ./install.sh gemini          — print the Gemini CLI config to copy
#   ./install.sh cli             — install orbiads-cli and the skills
#   ./install.sh all             — run all commands

set -euo pipefail
# Audit 2026-04-27 phase 4 — aligned with other critical scripts (release.sh,
# us-done.sh, setup-budget-alert.sh) : -u catches unset vars, -o pipefail
# catches failures in piped commands.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MCP_URL="https://orbiads.com/mcp"
PLUGIN_NAME="orbiads"

# ── colours ──────────────────────────────────────────────────────────────────
GREEN="\033[0;32m"
YELLOW="\033[0;33m"
RED="\033[0;31m"
RESET="\033[0m"

ok()   { echo -e "${GREEN}✅ $*${RESET}"; }
warn() { echo -e "${YELLOW}⚠️  $*${RESET}"; }
fail() { echo -e "${RED}❌ $*${RESET}"; exit 1; }

# ── claude ───────────────────────────────────────────────────────────────────
install_claude() {
  # Claude Code scopes: "local" (this project) or "user" (every project).
  local scope="local"
  [[ "${2:-}" == "--global" ]] && scope="user"

  echo ""
  echo "Installing OrbiAds MCP for Claude Code..."

  if ! command -v claude &>/dev/null; then
    fail "Claude Code CLI not found. Install it first: https://claude.ai/download"
  fi

  # Remove stale entry if it exists, ignore error if not present
  claude mcp remove --scope "$scope" "$PLUGIN_NAME" 2>/dev/null || true

  # Register the MCP server
  claude mcp add --transport http --scope "$scope" "$PLUGIN_NAME" "$MCP_URL"

  ok "Claude Code: OrbiAds MCP registered at $MCP_URL"

  # Smoke check hint
  echo ""
  echo "  Smoke check (run inside a Claude Code session):"
  echo "    > Confirm my active GAM tenant and network — read-only, no writes."
}

# ── openai ───────────────────────────────────────────────────────────────────
install_openai() {
  echo ""
  echo "OrbiAds MCP for OpenAI Codex"
  echo ""
  echo "  Add to ~/.codex/config.toml:"
  echo ""
  echo "    [mcp_servers.$PLUGIN_NAME]"
  echo "    url = \"$MCP_URL\""
  echo ""
  echo "  Then sign in:  codex mcp login $PLUGIN_NAME"
  echo "  Optional: copy \"$SCRIPT_DIR/AGENTS.md\" to your workspace root."
  echo ""
  echo "  Smoke check:"
  echo "    > Confirm my active GAM tenant and network — read-only, no writes."
}

# ── gemini ───────────────────────────────────────────────────────────────────
install_gemini() {
  echo ""
  echo "OrbiAds MCP for Gemini CLI"
  echo ""
  echo "  Add to ~/.gemini/settings.json:"
  echo ""
  echo "    { \"mcpServers\": { \"$PLUGIN_NAME\": { \"httpUrl\": \"$MCP_URL\" } } }"
  echo ""
  echo "  Smoke check:"
  echo "    > Confirm my active GAM tenant and network — read-only, no writes."
}

# ── skills ──# ── skills ───────────────────────────────────────────────────────────────────
# Two modes:
#   (default)   print the claude --plugin-dir command for this session
#   --copy      copy the skills permanently into ~/.claude/skills/
_copy_skills() {
  local skills_dir="$HOME/.claude/skills"
  local count=0 skill_dir target
  for skill_dir in "$SCRIPT_DIR/skills"/*/; do
    target="$skills_dir/orbiads-$(basename "$skill_dir")"
    mkdir -p "$target"
    # Whole folder: SKILL.md points to references/ (costs, confirmation rules).
    cp -R "$skill_dir." "$target/"
    count=$((count + 1))
  done
  ok "$count skills installed in $skills_dir"
}

install_skills() {
  local mode="${2:-}"

  echo ""
  echo "Installing OrbiAds skills for Claude Code..."

  if ! command -v claude &>/dev/null; then
    fail "Claude Code CLI not found. Install it first: https://claude.ai/download"
  fi

  if [[ "$mode" == "--copy" ]]; then
    _copy_skills
    echo ""
    echo "  Skills are now available in all Claude Code sessions."
  else
    echo ""
    echo "  Start Claude Code with the OrbiAds plugin for this session:"
    echo ""
    echo "    claude --plugin-dir \"$SCRIPT_DIR\""
    echo ""
    echo "  Skills available once loaded:"
    for skill_dir in "$SCRIPT_DIR/skills"/*/; do
      echo "    /orbiads:$(basename "$skill_dir")"
    done
    echo ""
    ok "To install permanently: ./install.sh skills --copy"
  fi

  echo ""
  echo "  Smoke check:"
  echo "    > Confirm my active GAM tenant and network — read-only, no writes."
}

# ── cli (pip/pipx install only) ──────────────────────────────────────────────
_install_cli_binary() {
  local cli_dir="$SCRIPT_DIR/cli"

  echo ""
  echo "Installing OrbiAds CLI..."

  # ── Prefer pipx (auto-handles PATH isolation) ──
  if command -v pipx &>/dev/null; then
    echo "  Using pipx (recommended)..."
    pipx install "$cli_dir" --force
    ok "OrbiAds CLI installed via pipx"
  else
    if ! command -v pip &>/dev/null && ! command -v pip3 &>/dev/null; then
      fail "pip not found. Install Python 3.10+ first: https://python.org"
    fi

    if [[ ! -d "$cli_dir" ]]; then
      fail "CLI directory not found at $cli_dir. Ensure the repo is complete."
    fi

    local pip_cmd="pip"
    command -v pip3 &>/dev/null && pip_cmd="pip3"

    $pip_cmd install -e "$cli_dir"
    ok "OrbiAds CLI installed via pip"
  fi

  # ── Verify orbiads is on PATH ──
  echo ""
  if command -v orbiads &>/dev/null; then
    ok "orbiads is on PATH — $(orbiads --version 2>/dev/null || echo 'ready')"
  else
    warn "orbiads is not on PATH. Fix it with one of these:"
    echo ""
    case "$(uname -s)" in
      MINGW*|MSYS*|CYGWIN*|Windows*)
        local win_path
        win_path="$(python -c 'import sysconfig; print(sysconfig.get_path("scripts"))' 2>/dev/null || echo '%APPDATA%\Python\Python3xx\Scripts')"
        echo "  Windows — add to PATH (run in PowerShell, no admin needed):"
        echo "    [Environment]::SetEnvironmentVariable('PATH', [Environment]::GetEnvironmentVariable('PATH', 'User') + ';$win_path', 'User')"
        echo ""
        echo "  Or install with pipx (handles PATH automatically):"
        echo "    pip install pipx && pipx ensurepath && pipx install $cli_dir"
        ;;
      Darwin*)
        echo "  macOS — add to your shell profile:"
        echo "    echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.zshrc && source ~/.zshrc"
        echo ""
        echo "  Or use pipx:  brew install pipx && pipx ensurepath && pipx install $cli_dir"
        ;;
      *)
        echo "  Linux — add to your shell profile:"
        echo "    echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc && source ~/.bashrc"
        echo ""
        echo "  Or use pipx:  pip install pipx && pipx ensurepath && pipx install $cli_dir"
        ;;
    esac
    echo ""
    echo "  Workaround (no PATH change):"
    echo "    python -c \"from orbiads_cli.main import app; app()\" --version"
    echo ""
  fi
}

# ── cli (full: binary + skills) ──────────────────────────────────────────────
install_cli() {
  _install_cli_binary
  _copy_skills
  echo ""
  echo "  Ready to go:"
  echo "    1. orbiads auth login       — authenticate with Google"
  echo "    2. orbiads network info     — verify your GAM connection"
  echo "    3. orbiads --help           — see all commands"
  echo ""
}

# ── claude (MCP + skills + CLI) ──────────────────────────────────────────────
install_claude_full() {
  install_claude "$@"
  _copy_skills
  _install_cli_binary

  echo ""
  echo "  ━━━ Installation complete ━━━"
  echo "  MCP server : registered at $MCP_URL"
  echo "  CLI binary : $(orbiads --version 2>/dev/null || echo 'installed, not on PATH yet')"
  echo ""
}

# ── all ───────────────────────────────────────────────────────────────────────
install_all() {
  install_claude_full "$@"
  echo ""
  install_openai
  install_gemini
}

# ── dispatch ──────────────────────────────────────────────────────────────────
case "${1:-}" in
  skills) install_skills "$@" ;;
  claude) install_claude_full "$@" ;;
  openai) install_openai ;;
  gemini) install_gemini ;;
  cli)    install_cli ;;
  all)    install_all "$@" ;;
  *)
    echo ""
    echo "Usage: ./install.sh <command> [options]"
    echo ""
    echo "  Commands:"
    echo "    claude              full setup: MCP + skills + CLI (recommended)"
    echo "    claude --global     same, registered for all projects"
    echo "    cli                 install CLI binary + skills"
    echo "    openai              print the Codex MCP config"
    echo "    gemini              print the Gemini CLI config"
    echo "    skills              print the claude --plugin-dir command (session)"
    echo "    skills --copy       copy skills permanently into ~/.claude/skills/"
    echo "    all                 claude + openai + gemini"
    echo ""
    echo "  Quick start (plugin for this session):"
    echo "    claude --plugin-dir \"$SCRIPT_DIR\""
    echo ""
    echo "  MCP endpoint: $MCP_URL"
    echo "  Version:      $(cat "$SCRIPT_DIR/version.json" | grep '"version"' | head -1 | cut -d'"' -f4)"
    echo ""
    exit 1
    ;;
esac
