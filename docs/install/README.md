# Installation by Platform

The OrbiAds MCP server is hosted: `https://orbiads.com/mcp` (streamable HTTP, OAuth 2.0 with your
Google account). There is nothing to run locally, and no `npm` package.

| Platform | Install | Guide |
| --- | --- | --- |
| Claude Code | `./install.sh claude`, or `claude mcp add --transport http orbiads https://orbiads.com/mcp` | [claude.md](./claude.md) |
| Claude Desktop, claude.ai | custom connector: `claude.ai/customize/connectors` | [claude.md](./claude.md) |
| ChatGPT | custom MCP server: `chatgpt.com/plugins` (Business, Enterprise, Edu) | [chatgpt.md](./chatgpt.md) |
| OpenAI Codex | `./install.sh openai` prints the configuration to copy | [openai-codex.md](./openai-codex.md) |
| Gemini CLI | `./install.sh gemini` prints the configuration to copy | [gemini.md](./gemini.md) |
| Terminal, scripts, CI | `pip install orbiads-cli` or `./install.sh cli` | [cli.md](./cli.md) |

## Smoke check

Ask: *"Confirm my active GAM tenant and network — read-only, no writes."* The assistant must
answer with your tenant and network code before you ask for anything else. The guardrails are in
[`../safety/README.md`](../safety/README.md).
