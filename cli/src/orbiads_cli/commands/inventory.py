"""Explore GAM inventory."""

from __future__ import annotations

from typing import Optional

import typer

from orbiads_cli.client import CliApiError, get_client
from orbiads_cli.errors import handle_error
from orbiads_cli.guarded import run_guarded_post
from orbiads_cli.output import OutputContext, confirm, info, render, render_detail

app = typer.Typer(help="Explore GAM inventory", no_args_is_help=True)

_AD_UNIT_COLUMNS = ["id", "name", "sizes", "parentPath"]
_PLACEMENT_COLUMNS = ["id", "name", "adUnitCount"]
_AD_UNIT_TYPED_COLUMNS = ["id", "name", "adUnitCode", "parentId", "status", "sizes"]
_PLACEMENT_TYPED_COLUMNS = ["id", "name", "status", "placementCode", "adUnitIds"]
_KEY_COLUMNS = ["id", "name", "type", "valuesCount"]
_VALUE_COLUMNS = ["id", "name"]
_BP_TEMPLATE_COLUMNS = ["id", "name", "description", "icon"]
_BP_BUNDLE_COLUMNS = ["id", "name", "createdAt"]
_BP_POSITION_COLUMNS = ["id", "name", "label", "usageCount"]


def _typed_params(limit: int, **options: Optional[str]) -> dict:
    """Query string of a typed listing: only the options that were passed."""
    params: dict = {"limit": limit}
    params.update({key: value for key, value in options.items() if value is not None})
    return params


def _echo_page_notes(data: object, out: OutputContext, client_side_note: str) -> None:
    """Footer of a typed listing (stderr, table output only): client-side note + next page."""
    if not isinstance(data, dict) or out.format == "json":
        return
    if data.get("clientSideFilters"):
        typer.echo(client_side_note, err=True)
    if data.get("hasMore"):
        typer.echo(f"More results: --page-token {data.get('nextPageToken')}", err=True)


@app.command("ad-units")
def ad_units(
    ctx: typer.Context,
    search: Optional[str] = typer.Option(None, "--search", "-s", help="Search by name"),
    parent_id: Optional[str] = typer.Option(
        None, "--parent-id", help="Only the direct children of this ad unit"
    ),
    status: Optional[str] = typer.Option(
        None,
        "--status",
        help="ACTIVE, INACTIVE or ARCHIVED (filtered listing: omitted = every status)",
    ),
    code: Optional[str] = typer.Option(None, "--code", help="Exact adUnitCode"),
    name_contains: Optional[str] = typer.Option(
        None, "--name-contains", help="Ad unit name substring"
    ),
    size: Optional[str] = typer.Option(
        None,
        "--size",
        help="Keep units carrying this size, e.g. 300x250 (applied client-side to each page)",
    ),
    since: Optional[str] = typer.Option(
        None,
        "--since",
        help="Modified on/after this ISO 8601 date or date-time (a date alone = 00:00 UTC)",
    ),
    order_by: Optional[str] = typer.Option(
        None, "--order-by", help="Sort: '<field> [asc|desc]' (id, name, lastModifiedDateTime)"
    ),
    page_token: Optional[str] = typer.Option(
        None, "--page-token", help="nextPageToken of the previous page"
    ),
    limit: int = typer.Option(50, "--limit", "-l", help="Max results", min=1, max=500),
):
    """List ad units (any status, with typed filters, sort and pagination).

    With only --search/--limit the historical listing is used. Any of --parent-id, --status,
    --code, --name-contains, --since, --order-by or --page-token switches to the filtered
    listing (``GET /api/gam/ad-units``, Story 117-4); --size is then applied client-side.
    """
    out: OutputContext = ctx.obj
    typed = any(
        v is not None
        for v in (parent_id, status, code, name_contains, since, order_by, page_token)
    )
    if typed and search is not None:
        typer.echo("Error: --search cannot be combined with the filter options.", err=True)
        raise typer.Exit(code=2)
    try:
        client = get_client()
        if typed:
            data = client.get(
                "/api/gam/ad-units",
                params=_typed_params(
                    limit,
                    parent_id=parent_id,
                    status=status,
                    code=code,
                    name_contains=name_contains,
                    size=size,
                    since=since,
                    order_by=order_by,
                    page_token=page_token,
                ),
            )
            items = data.get("items", []) if isinstance(data, dict) else data
            rows = []
            for item in items:
                sizes = item.get("adUnitSizes")
                if isinstance(sizes, list):
                    item = {
                        **item,
                        "sizes": ", ".join(
                            f"{s.get('width', '?')}x{s.get('height', '?')}"
                            for s in sizes
                            if isinstance(s, dict)
                        ),
                    }
                rows.append(item)
            render(rows, _AD_UNIT_TYPED_COLUMNS, out)
            _echo_page_notes(
                data,
                out,
                "Note: --size is applied to each page after the read; a page may hold fewer "
                "than --limit items.",
            )
            return
        params: dict[str, str | int] = {"limit": limit}
        if search is not None:
            # B5 (repair): the route reads `q`, it ignores `search`.
            params["q"] = search
        if size is not None:
            params["size"] = size
        data = client.get("/api/gam/ad-units", params=params)
        # Response may be a list or a dict; the route returns `data.items`.
        if isinstance(data, dict):
            items = data.get("items", data.get("adUnits", data.get("results", [])))
        else:
            items = data if isinstance(data, list) else []
        # Sizes may be a list of objects — join them as strings for display
        for item in items:
            sizes = item.get("sizes")
            if isinstance(sizes, list):
                item["sizes"] = ", ".join(
                    f"{s.get('width', '?')}x{s.get('height', '?')}"
                    if isinstance(s, dict)
                    else str(s)
                    for s in sizes
                )
        render(items, _AD_UNIT_COLUMNS, out)
    except CliApiError as e:
        handle_error(e)


@app.command()
def placements(
    ctx: typer.Context,
    status: Optional[str] = typer.Option(None, "--status", help="ACTIVE, INACTIVE or ARCHIVED"),
    name_contains: Optional[str] = typer.Option(
        None, "--name-contains", help="Placement name substring"
    ),
    code: Optional[str] = typer.Option(None, "--code", help="Exact placementCode"),
    ad_unit_id: Optional[str] = typer.Option(
        None,
        "--ad-unit-id",
        help="Keep placements targeting this ad unit (applied client-side to each page)",
    ),
    since: Optional[str] = typer.Option(
        None,
        "--since",
        help="Modified on/after this ISO 8601 date or date-time (a date alone = 00:00 UTC)",
    ),
    order_by: Optional[str] = typer.Option(
        None, "--order-by", help="Sort: '<field> [asc|desc]' (id, name, lastModifiedDateTime)"
    ),
    page_token: Optional[str] = typer.Option(
        None, "--page-token", help="nextPageToken of the previous page"
    ),
    limit: int = typer.Option(50, "--limit", "-l", help="Max results", min=1, max=500),
):
    """List placements (any status, with typed filters, sort and pagination).

    Without filter options the historical listing is used. Any of --status, --name-contains,
    --code, --ad-unit-id, --since, --order-by or --page-token switches to the filtered listing
    (``GET /api/gam/placements``, Story 117-4); --ad-unit-id is then applied client-side.
    """
    out: OutputContext = ctx.obj
    typed = any(
        v is not None
        for v in (status, name_contains, code, ad_unit_id, since, order_by, page_token)
    )
    try:
        client = get_client()
        if typed:
            data = client.get(
                "/api/gam/placements",
                params=_typed_params(
                    limit,
                    status=status,
                    name_contains=name_contains,
                    code=code,
                    ad_unit_id=ad_unit_id,
                    since=since,
                    order_by=order_by,
                    page_token=page_token,
                ),
            )
            items = data.get("items", []) if isinstance(data, dict) else data
            render(items, _PLACEMENT_TYPED_COLUMNS, out)
            _echo_page_notes(
                data,
                out,
                "Note: --ad-unit-id is applied to each page after the read; a page may hold "
                "fewer than --limit items.",
            )
            return
        params: dict[str, str | int] = {"limit": limit}
        data = client.get("/api/gam/placements", params=params)
        if isinstance(data, dict):
            items = data.get("items", [])
        else:
            items = data if isinstance(data, list) else []
        render(items, _PLACEMENT_COLUMNS, out)
    except CliApiError as e:
        handle_error(e)


@app.command()
def keys(
    ctx: typer.Context,
    key_id: Optional[str] = typer.Option(None, "--key-id", help="Targeting key ID"),
    values: bool = typer.Option(False, "--values", help="Show values for key"),
    limit: int = typer.Option(50, "--limit", "-l", help="Max results", min=1, max=500),
):
    """List custom targeting keys.

    Without --key-id: lists all targeting keys.
    With --key-id and --values: lists all values for that key.
    """
    out: OutputContext = ctx.obj
    try:
        client = get_client()

        if key_id and values:
            params_vals: dict[str, str | int] = {"keyId": key_id, "limit": limit}
            data_vals = client.get(
                "/api/gam/custom-targeting-values", params=params_vals
            )
            if isinstance(data_vals, dict):
                items_vals = data_vals.get(
                    "values", data_vals.get("results", data_vals.get("items", []))
                )
            else:
                items_vals = data_vals if isinstance(data_vals, list) else []
            render(items_vals, _VALUE_COLUMNS, out)
        else:
            # List all targeting keys.
            # Story 61.2 — backend serves `/api/gam/custom-targeting-keys`
            # (network.py:268). The legacy `/api/gam/targeting-keys` path 404'd.
            params: dict[str, str | int] = {"limit": limit}
            data = client.get("/api/gam/custom-targeting-keys", params=params)
            if isinstance(data, dict):
                # CustomTargetingKeysResult.model_dump(by_alias=True) -> {"keys": [...]}
                # see server-side CustomTargetingKeysResult (gam_targeting domain).
                items = data.get("keys", data.get("results", []))
            else:
                items = data if isinstance(data, list) else []
            render(items, _KEY_COLUMNS, out)
    except CliApiError as e:
        handle_error(e)


# === Story 61.6 — REST-ONLY sweep (inventory + targeting + placements) ======


def _load_json_payload(path: str) -> dict:
    import json as _json
    import os

    if not os.path.isfile(path):
        typer.echo(f"Error: file not found: {path}", err=True)
        raise typer.Exit(code=2)
    try:
        return _json.loads(open(path, "r", encoding="utf-8").read())
    except _json.JSONDecodeError as e:
        typer.echo(f"Error: invalid JSON in {path}: {e}", err=True)
        raise typer.Exit(code=2)


# ── ad-unit mutations ────────────────────────────────────────────────────


def _compact_params(params: dict[str, object | None]) -> dict[str, object]:
    return {key: value for key, value in params.items() if value is not None}


@app.command("save-adunits")
def save_adunits(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file: selectedAdUnitIds array"
    ),
):
    """Save selected ad units (batch create/import)."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/ad-units/save-adunits", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("create-ad-units")
def create_ad_units(
    ctx: typer.Context,
    file: str = typer.Option(
        ...,
        "--file",
        "-f",
        help=(
            "JSON file containing a single ad-unit object OR a list of ad-unit objects "
            "(name, adUnitCode, parentId, sizes, description, tempId, and — mobile apps "
            "only — refreshRate 30-120 / refreshRateType DISABLED|OPTIMIZED|FIXED_INTERVAL)."
        ),
    ),
):
    """Create one or more ad units."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/ad-units", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("import-ad-units")
def import_ad_units(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with {units: [...], dryRun: bool}"
    ),
    dry_run: Optional[bool] = typer.Option(
        None,
        "--dry-run/--no-dry-run",
        help="Override body's dryRun. If unset, the file's dryRun is used as-is.",
    ),
):
    """Bulk import ad units with dependency resolution."""
    payload = _load_json_payload(file)
    if dry_run is not None and isinstance(payload, dict):
        payload["dryRun"] = dry_run
    try:
        data = get_client().post("/api/gam/ad-units/import", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("update-ad-unit")
def update_ad_unit(
    ctx: typer.Context,
    ad_unit_id: str = typer.Argument(..., help="Ad unit ID"),
    file: Optional[str] = typer.Option(
        None,
        "--file",
        "-f",
        help=(
            "JSON file with patch body (name, description, adUnitSizes, refreshRate, "
            "refreshRateType). Flags below override file values."
        ),
    ),
    refresh_rate: Optional[int] = typer.Option(
        None,
        "--refresh-rate",
        help="Mobile apps only: auto-refresh interval in seconds (30-120); implies FIXED_INTERVAL",
    ),
    refresh_rate_type: Optional[str] = typer.Option(
        None,
        "--refresh-rate-type",
        help=(
            "Mobile apps only: DISABLED | OPTIMIZED | FIXED_INTERVAL "
            "(DISABLED/OPTIMIZED clear the stored refresh rate)"
        ),
    ),
):
    """Update an ad unit (PATCH)."""
    payload = _load_json_payload(file) if file else {}
    if not isinstance(payload, dict):
        typer.echo("Error: the JSON file must contain an object.", err=True)
        raise typer.Exit(code=2)
    payload.update(
        _compact_params(
            {"refreshRate": refresh_rate, "refreshRateType": refresh_rate_type}
        )
    )
    if not payload:
        typer.echo("Error: nothing to update (pass --file and/or a flag).", err=True)
        raise typer.Exit(code=2)
    try:
        data = get_client().patch(f"/api/gam/ad-units/{ad_unit_id}", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("archive-ad-unit")
def archive_ad_unit(
    ctx: typer.Context,
    ad_unit_id: str = typer.Argument(..., help="Ad unit ID"),
    yes: bool = typer.Option(False, "--yes", "-y"),
):
    """Archive an ad unit (preview, then confirmation; not reversible from the CLI)."""
    effective_ctx = OutputContext(format=ctx.obj.format, yes=ctx.obj.yes or yes)
    try:
        client = get_client()
        run_guarded_post(
            lambda body: client.delete(
                f"/api/gam/ad-units/{ad_unit_id}",
                params={k: "true" if v is True else v for k, v in body.items()},
            ),
            {},
            ctx=effective_ctx,
            prompt=f"Archive ad unit {ad_unit_id}?",
            confirm_fn=confirm,
            two_step=True,
        )
        info(f"Ad unit {ad_unit_id} archived.")
    except CliApiError as e:
        handle_error(e)


@app.command()
def audit(
    ctx: typer.Context,
    file: str = typer.Option(
        None, "--file", "-f", help="Optional JSON body for the audit request"
    ),
):
    """Run an inventory audit."""
    payload = _load_json_payload(file) if file else {}
    try:
        data = get_client().post("/api/gam/inventory/audit", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("ads-json")
def ads_json(ctx: typer.Context):
    """Fetch the ads.json manifest for the network."""
    try:
        data = get_client().get("/api/gam/inventory/manifest/ads.json")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


# Inventory understanding and size mappings (Story 73.7) ----------------------
understanding_app = typer.Typer(
    help="Inventory understanding analyses", no_args_is_help=True
)
app.add_typer(understanding_app, name="understanding")

size_mappings_app = typer.Typer(
    help="Manage GAM responsive size mappings", no_args_is_help=True
)
app.add_typer(size_mappings_app, name="size-mappings")


@understanding_app.command("analyze")
def understanding_analyze(
    ctx: typer.Context,
    reuse_latest: bool = typer.Option(
        False,
        "--reuse-latest/--no-reuse-latest",
        help=(
            "Return the latest cached analysis if one exists. Default: run a "
            "fresh synchronous analysis, which can take several minutes on "
            "large GAM networks."
        ),
    ),
):
    """Run or reuse an inventory understanding analysis.

    Note: this call runs synchronously and can take several minutes on large
    GAM networks. Until Epic 71 ships an async pattern, use --reuse-latest for
    fast cached reads when possible.
    """
    try:
        data = get_client().post(
            "/api/gam/inventory/understanding/analyze",
            json={"reuseLatest": reuse_latest},
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@understanding_app.command("latest")
def understanding_latest(ctx: typer.Context):
    """Return the most recent non-expired inventory analysis (Story 71.2).

    Reads the L1 in-process cache first, then falls back to the Firestore
    L2 cache that survives Cloud Run cold starts. Returns 404
    NO_LATEST_ANALYSIS if neither layer has a valid candidate.
    """
    try:
        data = get_client().get("/api/gam/inventory/understanding/analyses/latest")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@understanding_app.command("get")
def understanding_get(
    ctx: typer.Context,
    analysis_id: str = typer.Argument(..., help="Analysis ID"),
):
    """Fetch a previously run inventory understanding analysis by ID."""
    try:
        data = get_client().get(
            f"/api/gam/inventory/understanding/analyses/{analysis_id}"
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@size_mappings_app.command("create")
def size_mappings_create(
    ctx: typer.Context,
    file: str = typer.Option(
        ...,
        "--file",
        "-f",
        help='JSON file with {"adUnitId": "...", "mappings": [...]}',
    ),
):
    """Create a size mapping for an ad unit."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/inventory/size-mappings", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@size_mappings_app.command("get")
def size_mappings_get(
    ctx: typer.Context,
    ad_unit_id: str = typer.Argument(..., help="Ad unit ID"),
):
    """Get the size mapping for an ad unit."""
    try:
        data = get_client().get(f"/api/gam/inventory/size-mappings/{ad_unit_id}")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@size_mappings_app.command("update")
def size_mappings_update(
    ctx: typer.Context,
    ad_unit_id: str = typer.Argument(..., help="Ad unit ID"),
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with the mappings body"
    ),
):
    """Replace the size mapping for an ad unit."""
    payload = _load_json_payload(file)
    payload["adUnitId"] = ad_unit_id
    try:
        data = get_client().put(
            f"/api/gam/inventory/size-mappings/{ad_unit_id}", json=payload
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@size_mappings_app.command("delete")
def size_mappings_delete(
    ctx: typer.Context,
    ad_unit_id: str = typer.Argument(..., help="Ad unit ID"),
    yes: bool = typer.Option(False, "--yes", "-y"),
):
    """Delete the size mapping for an ad unit."""
    out: OutputContext = ctx.obj
    effective_ctx = OutputContext(format=out.format, yes=out.yes or yes)
    if not confirm(f"Delete size mapping for {ad_unit_id}?", effective_ctx):
        raise typer.Exit(code=0)
    try:
        get_client().delete(f"/api/gam/inventory/size-mappings/{ad_unit_id}")
        info(f"Size mapping for {ad_unit_id} deleted.")
    except CliApiError as e:
        handle_error(e)


@app.command("health")
def inventory_health(
    ctx: typer.Context,
    period: str = typer.Option(
        "30d", "--period", help="Lookback window: 7d, 30d, or 90d"
    ),
):
    """Inventory health snapshot."""
    try:
        data = get_client().get("/api/gam/inventory/health", params={"period": period})
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


# Inventory blueprint sub-Typer (Story 73.6) ----------------------------------
blueprint_app = typer.Typer(help="Manage inventory blueprints", no_args_is_help=True)
app.add_typer(blueprint_app, name="blueprint")

catalog_app = typer.Typer(help="Read custom targeting catalog", no_args_is_help=True)
app.add_typer(catalog_app, name="catalog")

blocks_app = typer.Typer(help="Read Blueprint V2 block versions", no_args_is_help=True)
app.add_typer(blocks_app, name="blocks")

packages_app = typer.Typer(help="Read generated tag packages", no_args_is_help=True)
app.add_typer(packages_app, name="packages")

preview_app = typer.Typer(help="Read hosted preview URLs", no_args_is_help=True)
app.add_typer(preview_app, name="preview")

bp_templates_app = typer.Typer(help="Browse blueprint templates", no_args_is_help=True)
blueprint_app.add_typer(bp_templates_app, name="templates")

bp_bundles_app = typer.Typer(help="Manage size bundles", no_args_is_help=True)
blueprint_app.add_typer(bp_bundles_app, name="size-bundles")

bp_positions_app = typer.Typer(help="Manage custom positions", no_args_is_help=True)
blueprint_app.add_typer(bp_positions_app, name="custom-positions")

# Story 83-4-11 — Blueprint V2 intelligent starters (Type A scan-based, Type B template-based).
bp_starter_app = typer.Typer(
    help="Generate Blueprint V2 starters (Type A from latest inventory scan, Type B from a template)",
    no_args_is_help=True,
)
blueprint_app.add_typer(bp_starter_app, name="starter")


@bp_starter_app.command("type-a")
def blueprint_starter_type_a(
    ctx: typer.Context,
    blueprint_id: str = typer.Argument("active", help="Target Blueprint ID"),
    network_code: str | None = typer.Option(
        None, "--network-code", help="GAM network code (defaults to session network)"
    ),
):
    """Normalize from the latest inventory scan and write a draft to the target blueprint.

    Requires a recent ``InventoryUnderstandingAnalysis`` for the selected
    network (run ``orbiads inventory analyze`` first). Pattern, sections
    and naming violations are derived from that scan; nothing is pushed
    to GAM — only a Blueprint V2 draft is persisted.
    """
    payload = _compact_params(
        {"blueprintId": blueprint_id, "networkCode": network_code}
    )
    try:
        data = get_client().post(
            "/api/inventory/blueprints/starters/type-a", json=payload or {}
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@bp_starter_app.command("type-b")
def blueprint_starter_type_b(
    ctx: typer.Context,
    template_id: str = typer.Argument(
        ..., help="Template ID: site-editorial | e-commerce | premium-publisher"
    ),
    site_prefix: str = typer.Option(
        ..., "--site-prefix", help="Site prefix slug (e.g. lemonde)"
    ),
    blueprint_id: str = typer.Argument("active", help="Target Blueprint ID"),
    lang: str = typer.Option("fr", "--lang", help="Static lang Key-Value value"),
    structure: str = typer.Option(
        "medium", "--structure", help="Section count: small | medium | large"
    ),
    network_code: str | None = typer.Option(
        None, "--network-code", help="GAM network code (defaults to session network)"
    ),
):
    """Generate a Blueprint V2 draft from a named template + site prefix.

    Three templates ship with the platform: ``site-editorial`` (news /
    editorial), ``e-commerce`` (catalog / product / cart) and
    ``premium-publisher`` (display + native + video premium).
    """
    payload = _compact_params(
        {
            "templateId": template_id,
            "sitePrefix": site_prefix,
            "blueprintId": blueprint_id,
            "lang": lang,
            "structure": structure,
            "networkCode": network_code,
        }
    )
    try:
        data = get_client().post(
            "/api/inventory/blueprints/starters/type-b", json=payload or {}
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@blueprint_app.command("get")
def blueprint_get(
    ctx: typer.Context,
    blueprint_id: str = typer.Argument("active", help="Blueprint ID"),
    version: str = typer.Option("v2", "--version", help="Blueprint schema version"),
):
    """Read a persisted Blueprint V2 document."""
    try:
        data = get_client().get(
            f"/api/inventory/blueprints/{blueprint_id}",
            params={"version": version},
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@blueprint_app.command("list-drafts")
def blueprint_list_drafts(
    ctx: typer.Context,
    blueprint_id: str = typer.Argument("active", help="Blueprint ID"),
    network_code: str | None = typer.Option(
        None, "--network-code", help="GAM network code"
    ),
):
    """List scoped Blueprint V2 drafts."""
    try:
        params = _compact_params({"networkCode": network_code})
        kwargs = {"params": params} if params else {}
        data = get_client().get(
            f"/api/inventory/blueprints/{blueprint_id}/drafts", **kwargs
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@blueprint_app.command("diff")
def blueprint_diff(
    ctx: typer.Context,
    blueprint_id: str = typer.Argument("active", help="Blueprint ID"),
    draft_id: str = typer.Option(..., "--draft-id", help="Draft ID"),
    network_code: str | None = typer.Option(
        None, "--network-code", help="GAM network code"
    ),
):
    """Read the in-memory planning diff for a draft."""
    try:
        params = _compact_params({"draftId": draft_id, "networkCode": network_code})
        data = get_client().get(
            f"/api/inventory/blueprints/{blueprint_id}/diff", params=params
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@catalog_app.command("get")
def catalog_get(
    ctx: typer.Context,
    network_code: str | None = typer.Option(
        None, "--network-code", help="GAM network code"
    ),
):
    """Read the custom targeting catalog."""
    try:
        params = _compact_params({"networkCode": network_code})
        kwargs = {"params": params} if params else {}
        data = get_client().get("/api/inventory/catalog", **kwargs)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@blocks_app.command("list-versions")
def blocks_list_versions(
    ctx: typer.Context,
    block_id: str = typer.Argument(..., help="Block ID"),
    limit: int | None = typer.Option(
        None, "--limit", min=1, max=100, help="Max versions"
    ),
    cursor: str | None = typer.Option(None, "--cursor", help="Pagination cursor"),
    network_code: str | None = typer.Option(
        None, "--network-code", help="GAM network code"
    ),
):
    """List released versions for a Blueprint V2 block."""
    try:
        params = _compact_params(
            {"limit": limit, "cursor": cursor, "networkCode": network_code}
        )
        kwargs = {"params": params} if params else {}
        data = get_client().get(f"/api/inventory/blocks/{block_id}/versions", **kwargs)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@blocks_app.command("get-version")
def blocks_get_version(
    ctx: typer.Context,
    block_id: str = typer.Argument(..., help="Block ID"),
    version: str = typer.Argument(..., help="Version, for example 1.0.0"),
    network_code: str | None = typer.Option(
        None, "--network-code", help="GAM network code"
    ),
):
    """Read one released block version."""
    try:
        params = _compact_params({"networkCode": network_code})
        kwargs = {"params": params} if params else {}
        data = get_client().get(
            f"/api/inventory/blocks/{block_id}/versions/{version}", **kwargs
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@packages_app.command("list")
def packages_list(
    ctx: typer.Context,
    blueprint_id: str = typer.Argument("active", help="Blueprint ID"),
):
    """List generated tag package metadata for a blueprint."""
    try:
        data = get_client().get(f"/api/inventory/blueprints/{blueprint_id}/packages")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@preview_app.command("get-url")
def preview_get_url(
    ctx: typer.Context,
    blueprint_id: str = typer.Argument("active", help="Blueprint ID"),
    site: str = typer.Argument(..., help="Site ID"),
    grouping_id: str = typer.Argument(..., help="Grouping ID"),
    network_code: str | None = typer.Option(
        None, "--network-code", help="GAM network code"
    ),
):
    """Create and return a signed hosted preview URL."""
    try:
        params = _compact_params({"networkCode": network_code})
        kwargs = {"params": params} if params else {}
        data = get_client().post(
            "/api/preview/sessions",
            json={"blueprintId": blueprint_id, "site": site, "groupingId": grouping_id},
            **kwargs,
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@blueprint_app.command("validate")
def blueprint_validate(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with the blueprint to validate"
    ),
):
    """Validate a blueprint against best-practice rules."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/inventory/blueprint/validate", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@blueprint_app.command("export")
def blueprint_export(
    ctx: typer.Context,
    file: str = typer.Option(
        ...,
        "--file",
        "-f",
        help='JSON file with {"blueprint": {...}, "format": "json"|"csv"|"gam_batch"}',
    ),
):
    """Export a blueprint to JSON, CSV, or GAM Batch."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/inventory/blueprint/export", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@bp_templates_app.command("list")
def bp_templates_list(ctx: typer.Context):
    """List predefined blueprint templates."""
    try:
        data = get_client().get("/api/gam/inventory/blueprint/templates")
        if isinstance(data, dict):
            items = data.get("templates", data.get("results", []))
        else:
            items = data if isinstance(data, list) else []
        render(items, _BP_TEMPLATE_COLUMNS, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@bp_templates_app.command("get")
def bp_templates_get(
    ctx: typer.Context,
    template_id: str = typer.Argument(..., help="Template ID"),
):
    """Fetch a blueprint template by ID."""
    try:
        data = get_client().get(f"/api/gam/inventory/blueprint/templates/{template_id}")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@bp_bundles_app.command("list")
def bp_bundles_list(ctx: typer.Context):
    """List size bundles."""
    try:
        data = get_client().get("/api/gam/inventory/blueprint/size-bundles")
        if isinstance(data, dict):
            items = data.get(
                "sizeBundles", data.get("bundles", data.get("results", []))
            )
        else:
            items = data if isinstance(data, list) else []
        render(items, _BP_BUNDLE_COLUMNS, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@bp_bundles_app.command("create")
def bp_bundles_create(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with the bundle body"
    ),
):
    """Create a size bundle."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post(
            "/api/gam/inventory/blueprint/size-bundles", json=payload
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@bp_bundles_app.command("delete")
def bp_bundles_delete(
    ctx: typer.Context,
    bundle_id: str = typer.Argument(..., help="Bundle ID"),
    yes: bool = typer.Option(False, "--yes", "-y"),
):
    """Delete a size bundle."""
    out: OutputContext = ctx.obj
    effective_ctx = OutputContext(format=out.format, yes=out.yes or yes)
    if not confirm(f"Delete size bundle {bundle_id}?", effective_ctx):
        raise typer.Exit(code=0)
    try:
        get_client().delete(f"/api/gam/inventory/blueprint/size-bundles/{bundle_id}")
        info(f"Size bundle {bundle_id} deleted.")
    except CliApiError as e:
        handle_error(e)


@blueprint_app.command("recalculate-sizes")
def blueprint_recalculate_sizes(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with the blueprint / selector body"
    ),
):
    """Recalculate sizes for a blueprint."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post(
            "/api/gam/inventory/blueprint/recalculate-sizes", json=payload
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@bp_positions_app.command("list")
def bp_positions_list(ctx: typer.Context):
    """List custom positions."""
    try:
        data = get_client().get("/api/gam/inventory/blueprint/custom-positions")
        if isinstance(data, dict):
            items = data.get(
                "customPositions", data.get("positions", data.get("results", []))
            )
        else:
            items = data if isinstance(data, list) else []
        render(items, _BP_POSITION_COLUMNS, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@bp_positions_app.command("create")
def bp_positions_create(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with the custom position body"
    ),
):
    """Create a custom position."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post(
            "/api/gam/inventory/blueprint/custom-positions", json=payload
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("blueprint-generate")
def blueprint_generate(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with the blueprint request"
    ),
):
    """Generate an inventory blueprint (dry run)."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/inventory/blueprint/generate", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("blueprint-push")
def blueprint_push(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with the blueprint to push"
    ),
):
    """Push an inventory blueprint to GAM."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/inventory/blueprint/push", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


# ── targeting / forecast / reference data ────────────────────────────────


@app.command("validate-fluid")
def validate_fluid(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with adUnitIds[] + jobId"
    ),
):
    """Validate that the selected ad units support Fluid sizing."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/ad-units/validate-fluid", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("validate-fluid-batch")
def validate_fluid_batch(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with {adUnitIds: [...]}"
    ),
):
    """Batch-validate Fluid ad-unit compatibility."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/ad-units/validate-fluid-batch", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command()
def forecast(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with the forecast request"
    ),
):
    """Run an inventory forecast (line-item probabilistic delivery)."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/inventory/forecast", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command()
def countries(ctx: typer.Context):
    """List available geo-targets (countries)."""
    try:
        data = get_client().get("/api/gam/geo-targets")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("device-categories")
def device_categories(ctx: typer.Context):
    """List available device categories."""
    try:
        data = get_client().get("/api/gam/device-categories")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


# ── custom targeting key mutations ───────────────────────────────────────


@app.command("technology-targets")
def technology_targets(
    ctx: typer.Context,
    target_type: str = typer.Option(
        ..., "--type", help="Target type: device, os, browser"
    ),
):
    """List available technology targets."""
    try:
        data = get_client().get(
            "/api/gam/technology-targets", params={"type": target_type}
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("create-key")
def create_key(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the key body"),
):
    """Create a custom targeting key."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/custom-targeting-keys", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("update-key")
def update_key(
    ctx: typer.Context,
    key_id: str = typer.Argument(..., help="Custom targeting key ID"),
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the patch body"),
):
    """Update a custom targeting key (PATCH)."""
    payload = _load_json_payload(file)
    try:
        data = get_client().patch(
            f"/api/gam/custom-targeting-keys/{key_id}", json=payload
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("delete-key")
def delete_key(
    ctx: typer.Context,
    key_id: str = typer.Argument(..., help="Custom targeting key ID"),
):
    """Delete a custom targeting key."""
    if not confirm(f"Delete custom targeting key {key_id} and its values?", ctx.obj):
        raise typer.Exit(code=0)
    try:
        get_client().delete(f"/api/gam/custom-targeting-keys/{key_id}")
        info(f"Custom targeting key {key_id} deleted.")
    except CliApiError as e:
        handle_error(e)


# ── placement mutations ──────────────────────────────────────────────────


@app.command("placement-update")
def placement_update(
    ctx: typer.Context,
    placement_id: str = typer.Argument(..., help="Placement ID"),
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the patch body"),
):
    """Update a placement (PATCH)."""
    payload = _load_json_payload(file)
    try:
        data = get_client().patch(f"/api/gam/placements/{placement_id}", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("placement-archive")
def placement_archive(
    ctx: typer.Context,
    placement_id: str = typer.Argument(..., help="Placement ID"),
):
    """Archive a placement."""
    if not confirm(f"Archive placement {placement_id}?", ctx.obj):
        raise typer.Exit(code=0)
    try:
        get_client().delete(f"/api/gam/placements/{placement_id}")
        info(f"Placement {placement_id} archived.")
    except CliApiError as e:
        handle_error(e)


# === Story 62.5 — inventory residual + new placement create + targeting search ===


@app.command("placement-create")
def placement_create(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with the placement body"
    ),
):
    """Create a placement."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/placements", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("search-ad-units")
def search_ad_units(
    ctx: typer.Context,
    q: str = typer.Option(..., "--query", "-q", help="Search query"),
    limit: int = typer.Option(50, "--limit", "-l", min=1, max=500),
    offset: int = typer.Option(0, "--offset", min=0),
):
    """Search ad units by name/code."""
    try:
        data = get_client().get(
            "/api/gam/ad-units/search",
            params={"q": q, "limit": limit, "offset": offset},
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("ad-units-by-ids")
def ad_units_by_ids(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON file: {adUnitIds: [...]}"),
):
    """Bulk-fetch ad units by ID."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/ad-units/by-ids", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command()
def sizes(ctx: typer.Context):
    """List all distinct ad-unit sizes in the network."""
    try:
        data = get_client().get("/api/gam/ad-units/sizes")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("search-custom-targeting")
def search_custom_targeting(
    ctx: typer.Context,
    q: str = typer.Option(..., "--query", "-q", help="Search query (keys + values)"),
):
    """Search custom-targeting keys + values by name."""
    try:
        data = get_client().get("/api/gam/custom-targeting/search", params={"q": q})
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command()
def languages(
    ctx: typer.Context,
    q: str = typer.Option(None, "--query", "-q"),
    limit: int = typer.Option(50, "--limit", "-l", min=1, max=500),
):
    """List available targeting languages."""
    params: dict[str, str | int] = {"limit": limit}
    if q:
        params["q"] = q
    try:
        data = get_client().get("/api/gam/languages", params=params)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


# === Story 62.5a — find/archive inactive ad-units (InventoryService unblocked) ===


@app.command("list-inactive")
def list_inactive(
    ctx: typer.Context,
    days: int = typer.Option(
        90, "--days", "-d", min=1, max=365, help="Look-back window in days"
    ),
):
    """List ad units with zero impressions in the last N days (Story 62.5a)."""
    try:
        data = get_client().get("/api/gam/ad-units/inactive", params={"days": days})
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("archive-inactive")
def archive_inactive(
    ctx: typer.Context,
    file: str = typer.Option(
        ..., "--file", "-f", help="JSON file with {adUnitIds: [...]}"
    ),
    yes: bool = typer.Option(False, "--yes", "-y"),
):
    """Archive a batch of inactive ad units (preview, then confirmation; Story 62.5a)."""
    payload = _load_json_payload(file)
    effective_ctx = OutputContext(format=ctx.obj.format, yes=ctx.obj.yes or yes)
    ids = payload.get("adUnitIds") if isinstance(payload, dict) else None
    if not isinstance(ids, list) or not ids:
        typer.echo("Error: the JSON file must hold a non-empty adUnitIds array.", err=True)
        raise typer.Exit(code=2)
    try:
        client = get_client()
        data = run_guarded_post(
            lambda body: client.post("/api/gam/ad-units/archive-inactive", json=body),
            payload,
            ctx=effective_ctx,
            prompt=f"Archive {len(ids)} ad unit(s): {', '.join(map(str, ids))}?",
            confirm_fn=confirm,
            two_step=True,
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)
