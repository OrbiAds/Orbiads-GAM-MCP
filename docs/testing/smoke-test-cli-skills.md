# Smoke Test — CLI with AI Agents

Manual procedure to check that an AI agent uses the `orbiads` CLI correctly.

## Prerequisites

1. `orbiads` CLI installed and authenticated (`orbiads auth status` shows your account)
2. OrbiAds skills installed (`./install.sh skills --copy`)
3. The OrbiAds MCP server **not** connected, so that the agent takes the CLI path

## Tests

| Prompt | Expected command | Pass criteria |
| --- | --- | --- |
| "Check my GAM network status" | `orbiads auth status --json`, `orbiads network info --json` | Tenant, network code and connection state are reported |
| "List my ad units" | `orbiads inventory ad-units --json` | JSON parsed, ad units listed |
| "Simulate the deployment of campaign X" | `orbiads campaigns dry-run <id> --json` | Mutations, risks and cost are presented; no deployment |
| "Create an advertiser called Test" | `orbiads advertisers find --name Test --json`, then the creation | The agent shows the cost and **asks before** running `orbiads advertisers create --name Test --yes` |

## Refusal without `--yes`

```bash
orbiads orders archive 1 < /dev/null; echo "exit code: $?"
```

Expected: a message naming `--yes` on stderr and `exit code: 7`. Nothing is archived.

## Checklist

- [ ] The agent parses JSON output (no `data` envelope)
- [ ] The agent never adds `--yes` before the user has agreed in the conversation
- [ ] On exit code 7, the agent asks the user instead of retrying with `--yes`
- [ ] For an MCP-only action, the agent says so instead of inventing a command
