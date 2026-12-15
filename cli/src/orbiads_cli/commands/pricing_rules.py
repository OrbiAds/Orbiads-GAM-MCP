"""GAM pricing rules (floors / target CPM) — REST v1 GA, `networks.pricingRules`."""

from __future__ import annotations

import typer

from orbiads_cli.client import get_client
from orbiads_cli.commands._pricing_catalog import load_json, read_call, write_call

app = typer.Typer(help="List, create and manage GAM pricing rules", no_args_is_help=True)


def _post(action: str):
    """One POST to ``/api/gam/pricing-rules/<action>`` (client resolved at call time)."""
    return lambda body: get_client().post(f"/api/gam/pricing-rules/{action}", json=body)

_FILE = typer.Option(..., "--file", "-f", help="JSON file (camelCase, API field names)")
_YES = typer.Option(False, "--yes", "-y")


@app.command("list")
def list_rules(
    ctx: typer.Context,
    filter: str | None = typer.Option(None, "--filter", help="API filter (displayName, name, status)"),
    order_by: str | None = typer.Option(None, "--order-by"),
    page_size: int | None = typer.Option(None, "--page-size", min=1, max=1000),
    page_token: str | None = typer.Option(None, "--page-token"),
    skip: int | None = typer.Option(None, "--skip", min=0),
):
    """List pricing rules."""
    body = {"filter": filter, "orderBy": order_by, "pageSize": page_size,
            "pageToken": page_token, "skip": skip}
    read_call(ctx, _post("list"), {k: v for k, v in body.items() if v is not None})


@app.command("get")
def get_rule(ctx: typer.Context, rule_id: str = typer.Argument(..., help="Id or full name")):
    """Get one pricing rule."""
    read_call(ctx, _post("get"), {"pricingRuleId": rule_id})


@app.command("create")
def create_rule(ctx: typer.Context, file: str = _FILE, yes: bool = _YES):
    """Create a pricing rule from a PricingRule JSON body."""
    write_call(ctx, _post("create"), {"pricingRule": load_json(file)},
               "Create this pricing rule?", yes)


@app.command("patch")
def patch_rule(
    ctx: typer.Context,
    rule_id: str = typer.Argument(...),
    file: str = _FILE,
    update_mask: str | None = typer.Option(None, "--update-mask", help="Comma-separated paths"),
    yes: bool = _YES,
):
    """Patch a pricing rule (updateMask defaults to the body's top-level keys)."""
    body: dict = {"pricingRuleId": rule_id, "pricingRule": load_json(file)}
    if update_mask:
        body["updateMask"] = update_mask
    write_call(ctx, _post("patch"), body, f"Patch pricing rule {rule_id}?", yes)


def _batch(verb: str, route: str, label: str):
    @app.command(verb)
    def _cmd(
        ctx: typer.Context,
        rule_ids: list[str] = typer.Argument(..., help="Pricing rule ids or full names"),
        yes: bool = _YES,
    ):
        write_call(ctx, _post(route), {"pricingRuleIds": rule_ids},
                   f"{label} {len(rule_ids)} pricing rule(s)?", yes)

    _cmd.__doc__ = f"{label} pricing rules."


_batch("activate", "batch-activate", "Activate")
_batch("deactivate", "batch-deactivate", "Deactivate")
_batch("enable-target-cpm", "batch-enable-target-cpm", "Enable target CPM on")
