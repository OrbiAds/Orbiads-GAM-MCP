"""Manage GAM line items — Story 61.4 (REST-ONLY sweep).

Maps the 8 REST-ONLY line-item MCP tools onto thin CLI commands:
  - activate_line_items       -> POST /api/gam/jobs/{job_id}/line-items/activate
  - pause_line_items          -> POST /api/gam/jobs/{job_id}/line-items/pause
  - archive_line_item         -> POST /api/gam/jobs/{job_id}/line-items/archive
  - update_line_item          -> POST /api/gam/jobs/{job_id}/line-items/{li}/update
  - duplicate_line_item       -> POST /api/gam/line-items/{li}/duplicate
  - verify_line_item_setup    -> GET  /api/gam/jobs/{job_id}/verify
  - update_line_item_targeting -> PATCH /api/campaigns/{id}/line-items/{li}/targeting

The MCP tools `get_line_item`, `list_line_items_by_order`, `approve_line_item`,
`create_adexchange_line_item`, `create_open_bidding_line_item`,
`create_preferred_deal_line_item`, `list_private_deals` are MCP-ONLY (no REST
route yet) and will land via Epic 62 → 63.
"""

from __future__ import annotations

import json as _json
import os
from typing import Optional

import typer

from orbiads_cli.client import CliApiError, get_client
from orbiads_cli.errors import handle_error
from orbiads_cli.guarded import run_guarded_post
from orbiads_cli.output import OutputContext, confirm, render_detail, success

app = typer.Typer(help="Manage GAM line items (Epic 61.4)", no_args_is_help=True)


def _with_type_column(items):
    """The API returns ``lineItemType``; the table shows it as ``type`` (audit 117-2, avert. 5)."""
    if not isinstance(items, list):
        return items
    return [
        {**it, "type": it.get("type") or it.get("lineItemType")} if isinstance(it, dict) else it
        for it in items
    ]


def _load_json_payload(path: str) -> dict:
    if not os.path.isfile(path):
        typer.echo(f"Error: file not found: {path}", err=True)
        raise typer.Exit(code=2)
    try:
        return _json.loads(open(path, "r", encoding="utf-8").read())
    except _json.JSONDecodeError as e:
        typer.echo(f"Error: invalid JSON in {path}: {e}", err=True)
        raise typer.Exit(code=2)


@app.command()
def activate(
    ctx: typer.Context,
    job_id: str = typer.Argument(..., help="Job ID owning the line items"),
    yes: bool = typer.Option(False, "--yes", "-y"),
):
    """Activate all line items for a job."""
    out: OutputContext = ctx.obj
    effective_ctx = OutputContext(format=out.format, yes=out.yes or yes)
    if not confirm(f"Activate line items of job {job_id}?", effective_ctx):
        raise typer.Exit(code=0)
    try:
        get_client().post(f"/api/gam/jobs/{job_id}/line-items/activate")
        success(f"Line items of job {job_id} activated.")
    except CliApiError as e:
        handle_error(e)


@app.command()
def pause(
    ctx: typer.Context,
    job_id: str = typer.Argument(..., help="Job ID owning the line items"),
    yes: bool = typer.Option(False, "--yes", "-y"),
):
    """Pause all line items for a job."""
    out: OutputContext = ctx.obj
    effective_ctx = OutputContext(format=out.format, yes=out.yes or yes)
    if not confirm(f"Pause line items of job {job_id}?", effective_ctx):
        raise typer.Exit(code=0)
    try:
        get_client().post(f"/api/gam/jobs/{job_id}/line-items/pause")
        success(f"Line items of job {job_id} paused.")
    except CliApiError as e:
        handle_error(e)


@app.command()
def archive(
    ctx: typer.Context,
    job_id: str = typer.Argument(..., help="Job ID owning the line items"),
    yes: bool = typer.Option(False, "--yes", "-y"),
):
    """Archive all line items for a job."""
    out: OutputContext = ctx.obj
    effective_ctx = OutputContext(format=out.format, yes=out.yes or yes)
    try:
        client = get_client()
        run_guarded_post(
            lambda body: client.post(f"/api/gam/jobs/{job_id}/line-items/archive", json=body),
            {},
            ctx=effective_ctx,
            prompt=f"Archive line items of job {job_id}?",
            confirm_fn=confirm,
            two_step=True,
        )
        success(f"Line items of job {job_id} archived.")
    except CliApiError as e:
        handle_error(e)


@app.command()
def lifecycle(
    ctx: typer.Context,
    action: str = typer.Argument(
        ...,
        help=(
            "Lifecycle action: activate, pause, resume, archive, unarchive, reserve, release, "
            "reserve_and_overbook, resume_and_overbook, delete."
        ),
    ),
    ids: str = typer.Option(
        ...,
        "--ids",
        help="Comma-separated GAM Line Item IDs (1 to 50, e.g. '12345,67890'). Direct GAM IDs — no Firestore job_id required.",
    ),
    acknowledge_overbook: bool = typer.Option(
        False,
        "--acknowledge-overbook",
        help="Required for reserve_and_overbook / resume_and_overbook: inventory is reserved beyond forecast availability.",
    ),
    yes: bool = typer.Option(False, "--yes", "-y"),
):
    """Run a lifecycle action on Line Items by direct GAM ID (Epic 68 §9).

    Works on Line Items created directly in GAM, bypassing the
    Firestore job model. REST parity for MCP `line_item_lifecycle`.
    `delete` is irreversible (GAM refuses it once the line item served; prefer
    `archive`). GAM reports one aggregated numChanges, not a per-item outcome.
    """
    out: OutputContext = ctx.obj
    line_item_ids = [s.strip() for s in ids.split(",") if s.strip()]
    if not line_item_ids:
        typer.echo("Error: --ids must contain at least one numeric ID", err=True)
        raise typer.Exit(code=2)

    effective_ctx = OutputContext(format=out.format, yes=out.yes or yes)
    # Story 116-10: delete and *_and_overbook are two-step (preview -> token); the server
    # refuses them otherwise. Reversible actions stay one call, confirmed up front.
    two_step = action == "delete" or action.endswith("_and_overbook")
    prompt = f"Run lifecycle action '{action}' on {len(line_item_ids)} line item(s)?"
    if not two_step and not confirm(prompt, effective_ctx):
        raise typer.Exit(code=0)
    payload: dict = {"line_item_ids": line_item_ids, "action": action}
    if acknowledge_overbook:
        payload["acknowledge_overbook"] = True
    try:
        client = get_client()
        data = run_guarded_post(
            lambda body: client.post("/api/gam/line-items/lifecycle", json=body),
            payload,
            ctx=effective_ctx,
            prompt=prompt,
            confirm_fn=confirm,
            two_step=two_step,
        )
        render_detail(data, out)
    except CliApiError as e:
        handle_error(e)


@app.command()
def update(
    ctx: typer.Context,
    job_id: str = typer.Argument(..., help="Job ID"),
    line_item_id: str = typer.Argument(..., help="Line Item ID"),
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the update body"),
):
    """Update a single line item under a job context."""
    out: OutputContext = ctx.obj
    payload = _load_json_payload(file)
    try:
        data = get_client().post(
            f"/api/gam/jobs/{job_id}/line-items/{line_item_id}/update", json=payload
        )
        render_detail(data, out)
    except CliApiError as e:
        handle_error(e)


@app.command("update-all")
def update_all(
    ctx: typer.Context,
    job_id: str = typer.Argument(..., help="Job ID"),
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the update body"),
    yes: bool = typer.Option(False, "--yes", "-y"),
):
    """Bulk-update every line item under a job."""
    out: OutputContext = ctx.obj
    payload = _load_json_payload(file)
    effective_ctx = OutputContext(format=out.format, yes=out.yes or yes)
    if not confirm(f"Update ALL line items of job {job_id}?", effective_ctx):
        raise typer.Exit(code=0)
    try:
        data = get_client().post(
            f"/api/gam/jobs/{job_id}/line-items/update-all", json=payload
        )
        render_detail(data, out)
    except CliApiError as e:
        handle_error(e)


@app.command()
def duplicate(
    ctx: typer.Context,
    line_item_id: str = typer.Argument(..., help="Line Item ID to duplicate"),
):
    """Duplicate a line item."""
    out: OutputContext = ctx.obj
    try:
        data = get_client().post(f"/api/gam/line-items/{line_item_id}/duplicate")
        render_detail(data, out)
    except CliApiError as e:
        handle_error(e)


@app.command()
def verify(
    ctx: typer.Context,
    job_id: str = typer.Argument(..., help="Job ID"),
):
    """Verify line-item setup for a job (read-only health check)."""
    out: OutputContext = ctx.obj
    try:
        data = get_client().get(f"/api/gam/jobs/{job_id}/verify")
        render_detail(data, out)
    except CliApiError as e:
        handle_error(e)


@app.command("update-targeting")
def update_targeting(
    ctx: typer.Context,
    campaign_id: str = typer.Argument(..., help="Campaign ID"),
    line_item_id: str = typer.Argument(..., help="Line Item ID"),
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the targeting patch"),
):
    """Patch the targeting of a line item under a campaign."""
    out: OutputContext = ctx.obj
    payload = _load_json_payload(file)
    try:
        data = get_client().patch(
            f"/api/campaigns/{campaign_id}/line-items/{line_item_id}/targeting",
            json=payload,
        )
        render_detail(data, out)
    except CliApiError as e:
        handle_error(e)


# === Story 62.3 — get / approve / list-by-order / private-deals ============


@app.command()
def get(
    ctx: typer.Context,
    line_item_id: str = typer.Argument(..., help="Line item ID"),
):
    """Get a line item's details."""
    try:
        data = get_client().get(f"/api/gam/line-items/{line_item_id}")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command()
def approve(
    ctx: typer.Context,
    line_item_id: str = typer.Argument(..., help="Line item ID"),
    yes: bool = typer.Option(False, "--yes", "-y"),
):
    """Approve a line item (transition draft -> approved in GAM)."""
    out: OutputContext = ctx.obj
    effective_ctx = OutputContext(format=out.format, yes=out.yes or yes)
    if not confirm(f"Approve line item {line_item_id}?", effective_ctx):
        raise typer.Exit(code=0)
    try:
        get_client().post(f"/api/gam/line-items/{line_item_id}/approve")
        success(f"Line item {line_item_id} approved.")
    except CliApiError as e:
        handle_error(e)


@app.command("list-by-order")
def list_by_order(
    ctx: typer.Context,
    order_id: str = typer.Argument(..., help="Order ID"),
    limit: int = typer.Option(50, "--limit", "-l", min=1, max=200),
    offset: int = typer.Option(0, "--offset", min=0),
):
    """List line items for an order."""
    from orbiads_cli.output import render
    try:
        data = get_client().get(
            f"/api/gam/orders/{order_id}/line-items",
            params={"limit": limit, "offset": offset},
        )
        if isinstance(data, dict):
            items = data.get("lineItems", data.get("results", []))
        else:
            items = data if isinstance(data, list) else []
        render(_with_type_column(items), ["id", "name", "status", "type"], ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("list")
def list_line_items(
    ctx: typer.Context,
    order_id: Optional[str] = typer.Option(None, "--order-id", help="Only this order's line items"),
    status: Optional[str] = typer.Option(
        None, "--status", help="Computed status: DELIVERING, READY, PAUSED, DRAFT, COMPLETED, ..."
    ),
    li_type: Optional[str] = typer.Option(
        None, "--type", help="LineItemType: STANDARD, SPONSORSHIP, NETWORK, HOUSE, ..."
    ),
    start_after: Optional[str] = typer.Option(
        None, "--start-after", help="Starting on/after this ISO 8601 date or date-time"
    ),
    end_before: Optional[str] = typer.Option(
        None, "--end-before", help="Ending on/before this ISO 8601 date or date-time"
    ),
    order_by: Optional[str] = typer.Option(
        None, "--order-by", help="Sort: '<field> [asc|desc]' (id, name, startDateTime, ...)"
    ),
    page_token: Optional[str] = typer.Option(
        None, "--page-token", help="nextPageToken of the previous page"
    ),
    limit: int = typer.Option(50, "--limit", "-l", min=1, max=500),
):
    """List line items with typed filters (status, type, order, dates), sort and pagination."""
    from orbiads_cli.output import render

    params: dict = {"limit": limit}
    for key, value in (
        ("order_id", order_id),
        ("status", status),
        ("type", li_type),
        ("start_after", start_after),
        ("end_before", end_before),
        ("order_by", order_by),
        ("page_token", page_token),
    ):
        if value is not None:
            params[key] = value
    try:
        data = get_client().get("/api/gam/line-items", params=params)
        items = data.get("lineItems", []) if isinstance(data, dict) else data
        render(_with_type_column(items), ["id", "name", "status", "type"], ctx.obj)
        if isinstance(data, dict) and data.get("hasMore") and ctx.obj.format != "json":
            typer.echo(f"More results: --page-token {data.get('nextPageToken')}", err=True)
    except CliApiError as e:
        handle_error(e)


@app.command("private-deals")
def private_deals(
    ctx: typer.Context,
    limit: int = typer.Option(50, "--limit", "-l", min=1, max=200),
    offset: int = typer.Option(0, "--offset", min=0),
):
    """List GAM private (programmatic) deals."""
    from orbiads_cli.output import render
    try:
        data = get_client().get(
            "/api/gam/private-deals", params={"limit": limit, "offset": offset}
        )
        if isinstance(data, dict):
            items = data.get("deals", data.get("proposals", data.get("results", [])))
        else:
            items = data if isinstance(data, list) else []
        render(items, ["id", "name", "status", "advertiserId"], ctx.obj)
    except CliApiError as e:
        handle_error(e)


# === Story 62.3a — advanced line-item creation (LineItemCreationService unblocked) ===


@app.command("create-adexchange")
def create_adexchange(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON body with orderId/adUnitIds/name + optional overrides"),
):
    """Create an Ad Exchange line item (Story 62.3a)."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/line-items/adexchange", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("create-open-bidding")
def create_open_bidding(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON body for Open Bidding line item"),
):
    """Create an Open Bidding line item (Story 62.3a)."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/line-items/open-bidding", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("create-preferred-deal")
def create_preferred_deal(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON body for Preferred Deal line item (must include dealId)"),
):
    """Create a Preferred Deal line item (Story 62.3a)."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/line-items/preferred-deal", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)
