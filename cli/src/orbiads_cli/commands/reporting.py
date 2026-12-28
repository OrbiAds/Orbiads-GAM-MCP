"""Run and export reports."""

import json
import sys
from urllib.parse import quote

import typer

from orbiads_cli.client import CliApiError, get_client
from orbiads_cli.errors import handle_error
from orbiads_cli.guarded import run_guarded_post
from orbiads_cli.output import OutputContext, confirm, info, render, render_detail
from orbiads_cli.write_policy import REPORTING_SKILL_TWO_STEP

app = typer.Typer(help="Run and export reports", no_args_is_help=True)


@app.command()
def run(
    ctx: typer.Context,
    dimensions: str = typer.Option(..., "--dimensions", help="Comma-separated dimensions (e.g. DATE,AD_UNIT_NAME)"),
    metrics: str = typer.Option(..., "--metrics", help="Comma-separated metrics (e.g. IMPRESSIONS,CLICKS)"),
    start: str = typer.Option(..., "--start", help="Start date YYYY-MM-DD"),
    end: str = typer.Option(..., "--end", help="End date YYYY-MM-DD"),
    comparison: str | None = typer.Option(
        None,
        "--comparison",
        help=(
            "Comparison period (Story 117-6): PREVIOUS_PERIOD, SAME_PERIOD_PREVIOUS_YEAR, "
            "a relative range (LAST_7_DAYS...) or FIXED (implied by --comparison-from/--comparison-to)"
        ),
    ),
    comparison_from: str | None = typer.Option(
        None, "--comparison-from", help="Comparison start date YYYY-MM-DD (FIXED comparison)"
    ),
    comparison_to: str | None = typer.Option(
        None, "--comparison-to", help="Comparison end date YYYY-MM-DD (FIXED comparison)"
    ),
):
    """Run a custom report (optionally compared with another period)."""
    try:
        client = get_client()
        dim_list = [d.strip() for d in dimensions.split(",") if d.strip()]
        met_list = [m.strip() for m in metrics.split(",") if m.strip()]

        payload: dict = {
            "dimensions": dim_list,
            "metrics": met_list,
            # --start/--end are a fixed range: without dateRangeType the backend
            # defaulted to LAST_MONTH and silently ignored the dates.
            "dateRangeType": "FIXED",
            "startDate": start,
            "endDate": end,
        }
        if comparison_from or comparison_to:
            payload["comparisonDateRangeType"] = (comparison or "FIXED").upper()
            payload["comparisonStartDate"] = comparison_from
            payload["comparisonEndDate"] = comparison_to
        elif comparison:
            payload["comparisonDateRangeType"] = comparison.upper()

        data = client.post("/api/gam/reports/custom", json=payload)

        # The API returns a report result with headers and rows
        if isinstance(data, dict):
            rows = data.get("rows", [])
            headers = data.get("headers", dim_list + met_list)
            if rows:
                render(rows, headers, ctx.obj)
            else:
                render_detail(data, ctx.obj)
        elif isinstance(data, list):
            columns = dim_list + met_list
            render(data, columns, ctx.obj)
        else:
            info("No results returned.")
    except CliApiError as e:
        handle_error(e)


# === Story 61.5 — REST-ONLY sweep (reporting setup) =========================
# Helpers shared across the new templates / gam-reports / catalogue verbs.


def _load_json_payload(path: str) -> dict:
    import os
    if not os.path.isfile(path):
        typer.echo(f"Error: file not found: {path}", err=True)
        raise typer.Exit(code=2)
    try:
        return json.loads(open(path, "r", encoding="utf-8").read())
    except json.JSONDecodeError as e:
        typer.echo(f"Error: invalid JSON in {path}: {e}", err=True)
        raise typer.Exit(code=2)


# ── reporting templates sub-group (6 verbs) ────────────────────────────────
templates_app = typer.Typer(help="Manage report templates (Story 61.5)", no_args_is_help=True)
app.add_typer(templates_app, name="templates")

_TEMPLATE_LIST_COLUMNS = ["id", "name", "updatedAt"]


@templates_app.command("list")
def templates_list(ctx: typer.Context):
    """List report templates."""
    try:
        data = get_client().get("/api/gam/reports/templates")
        if isinstance(data, dict):
            items = data.get("templates", data.get("results", []))
        else:
            items = data if isinstance(data, list) else []
        render(items, _TEMPLATE_LIST_COLUMNS, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@templates_app.command("get")
def templates_get(
    ctx: typer.Context,
    template_id: str = typer.Argument(..., help="Template ID"),
):
    """Fetch a single report template by ID."""
    try:
        data = get_client().get(f"/api/gam/reports/templates/{template_id}")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@templates_app.command("save")
def templates_save(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the template body"),
):
    """Save a new report template."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/reports/templates", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@templates_app.command("update")
def templates_update(
    ctx: typer.Context,
    template_id: str = typer.Argument(..., help="Template ID"),
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the update body"),
):
    """Update a report template (PUT)."""
    payload = _load_json_payload(file)
    try:
        data = get_client().put(f"/api/gam/reports/templates/{template_id}", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@templates_app.command("delete")
def templates_delete(
    ctx: typer.Context,
    template_id: str = typer.Argument(..., help="Template ID"),
):
    """Delete a report template."""
    if not confirm(f"Delete report template {template_id}?", ctx.obj):
        raise typer.Exit(code=0)
    try:
        get_client().delete(f"/api/gam/reports/templates/{template_id}")
        info(f"Template {template_id} deleted.")
    except CliApiError as e:
        handle_error(e)


@templates_app.command("favorite")
def templates_favorite(
    ctx: typer.Context,
    template_id: str = typer.Argument(..., help="Template ID"),
):
    """Toggle the favorite flag on a report template."""
    try:
        data = get_client().post(f"/api/gam/reports/templates/{template_id}/favorite")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@templates_app.command("duplicate")
def templates_duplicate(
    ctx: typer.Context,
    template_id: str = typer.Argument(..., help="Template ID to clone"),
):
    """Duplicate a report template."""
    try:
        data = get_client().post(f"/api/gam/reports/templates/{template_id}/clone")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@templates_app.command("run")
def templates_run(
    ctx: typer.Context,
    template_id: str = typer.Argument(..., help="Template ID"),
):
    """Run a report from an existing template."""
    try:
        data = get_client().post(f"/api/gam/reports/templates/{template_id}/run")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


# --- reporting links sub-group (Story 73.5) ---------------------------------
links_app = typer.Typer(help="Manage GAM report links (Story 73.5)", no_args_is_help=True)
app.add_typer(links_app, name="links")

_LINK_LIST_COLUMNS = ["id", "templateId", "gamReportId", "syncStatus"]


@links_app.command("list")
def links_list(ctx: typer.Context):
    """List GAM report links."""
    try:
        data = get_client().get("/api/gam/reports/links")
        if isinstance(data, dict):
            items = data.get("links", data.get("results", []))
        else:
            items = data if isinstance(data, list) else []
        render(items, _LINK_LIST_COLUMNS, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@links_app.command("sync")
def links_sync(
    ctx: typer.Context,
    link_id: str = typer.Argument(..., help="Link ID"),
):
    """Recompute the fingerprint and sync status for a link."""
    try:
        data = get_client().patch(f"/api/gam/reports/links/{link_id}/sync", json={})
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@links_app.command("resolve")
def links_resolve(
    ctx: typer.Context,
    link_id: str = typer.Argument(..., help="Link ID"),
    directive: str = typer.Option(
        ...,
        "--directive",
        help="One of: applyTemplate, importGam, ignore",
    ),
):
    """Resolve drift between an OrbiAds template and linked GAM report."""
    try:
        data = get_client().patch(
            f"/api/gam/reports/links/{link_id}/resolve",
            json={"directive": directive},
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@links_app.command("diff")
def links_diff(
    ctx: typer.Context,
    link_id: str = typer.Argument(..., help="Link ID"),
):
    """Show the diff between an OrbiAds template and linked GAM report."""
    try:
        data = get_client().get(f"/api/gam/reports/links/{link_id}/diff")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@links_app.command("delete")
def links_delete(
    ctx: typer.Context,
    link_id: str = typer.Argument(..., help="Link ID"),
    yes: bool = typer.Option(False, "--yes", "-y"),
):
    """Delete a GAM report link."""
    out: OutputContext = ctx.obj
    effective_ctx = OutputContext(format=out.format, yes=out.yes or yes)
    if not confirm(f"Delete link {link_id}?", effective_ctx):
        raise typer.Exit(code=0)
    try:
        get_client().delete(f"/api/gam/reports/links/{link_id}")
        info(f"Link {link_id} deleted.")
    except CliApiError as e:
        handle_error(e)


# --- reporting gam-reports sub-group ----------------------------------------
gam_reports_app = typer.Typer(help="Manage GAM reports linked to OrbiAds templates", no_args_is_help=True)
app.add_typer(gam_reports_app, name="gam-reports")

_GAM_REPORT_LIST_COLUMNS = ["id", "name", "templateId", "status"]


@gam_reports_app.command("list")
def gam_reports_list(ctx: typer.Context):
    """List GAM reports."""
    try:
        data = get_client().get("/api/gam/reports/gam-reports")
        if isinstance(data, dict):
            items = data.get(
                "reports",
                data.get("items", data.get("gamReports", data.get("results", []))),
            )
        else:
            items = data if isinstance(data, list) else []
        render(items, _GAM_REPORT_LIST_COLUMNS, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@gam_reports_app.command("get")
def gam_reports_get(
    ctx: typer.Context,
    gam_report_id: str = typer.Argument(..., help="GAM report ID"),
):
    """Get a GAM report's metadata."""
    try:
        data = get_client().get(f"/api/gam/reports/gam-reports/{gam_report_id}")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@gam_reports_app.command("link")
def gam_reports_link(
    ctx: typer.Context,
    gam_report_id: str = typer.Argument(..., help="GAM report ID"),
    file: str = typer.Option(
        ...,
        "--file",
        "-f",
        help='JSON file with {"templateId": "...", "linkMode": "manual"|"auto"}',
    ),
):
    """Link a GAM report to an OrbiAds template."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post(
            f"/api/gam/reports/gam-reports/{gam_report_id}/link",
            json=payload,
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@gam_reports_app.command("clone-to-template")
def gam_reports_clone_to_template(
    ctx: typer.Context,
    gam_report_id: str = typer.Argument(..., help="GAM report ID"),
    file: str = typer.Option(
        ...,
        "--file",
        "-f",
        help='JSON file with {"templateName": "..."}',
    ),
):
    """Clone a GAM report as a new OrbiAds template."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post(
            f"/api/gam/reports/gam-reports/{gam_report_id}/clone-to-template",
            json=payload,
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@gam_reports_app.command("open-url")
def gam_reports_open_url(
    ctx: typer.Context,
    gam_report_id: str = typer.Argument(..., help="GAM report ID"),
):
    """Print the GAM UI URL for a saved GAM report."""
    try:
        data = get_client().get(f"/api/gam/reports/gam-reports/{gam_report_id}/open-url")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@gam_reports_app.command("create-from-template")
def gam_reports_create_from_template(
    ctx: typer.Context,
    template_id: str = typer.Argument(..., help="OrbiAds template ID to publish to GAM"),
):
    """Publish an OrbiAds template as a saved GAM report."""
    try:
        data = get_client().post(
            f"/api/gam/reports/templates/{template_id}/publish-to-gam"
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@gam_reports_app.command("update-from-template")
def gam_reports_update_from_template(
    ctx: typer.Context,
    template_id: str = typer.Argument(..., help="OrbiAds template ID"),
):
    """Push template changes to the linked GAM report."""
    try:
        data = get_client().post(
            f"/api/gam/reports/templates/{template_id}/update-in-gam"
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


# ── catalogue + executions + delivery / forecast / alerts (10 verbs) ──────


@app.command()
def dimensions(
    ctx: typer.Context,
    api: str = typer.Option(
        "rest",
        "--api",
        help="Catalogue mode: rest, soap, or all",
    ),
):
    """List available report dimensions (REST catalogue)."""
    if api not in {"rest", "soap", "all"}:
        typer.echo("Error: --api must be one of: rest, soap, all", err=True)
        raise typer.Exit(code=2)
    try:
        data = get_client().get(
            "/api/gam/reports/available-dimensions",
            params={"api": api},
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command()
def metrics(
    ctx: typer.Context,
    api: str = typer.Option(
        "rest",
        "--api",
        help="Catalogue mode: rest, soap, or all",
    ),
):
    """List available report metrics (REST catalogue)."""
    if api not in {"rest", "soap", "all"}:
        typer.echo("Error: --api must be one of: rest, soap, all", err=True)
        raise typer.Exit(code=2)
    try:
        data = get_client().get(
            "/api/gam/reports/available-metrics",
            params={"api": api},
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("date-ranges")
def date_ranges(ctx: typer.Context):
    """List available report date ranges (REST catalogue)."""
    try:
        data = get_client().get("/api/gam/reports/available-date-ranges")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command()
def executions(ctx: typer.Context):
    """List recent report executions."""
    try:
        data = get_client().get("/api/gam/reports/executions")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command()
def inventory(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the inventory-report request"),
):
    """Run an inventory report (POST body in --file)."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/reports/inventory", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("delivery-status")
def delivery_status(
    ctx: typer.Context,
    job_id: str = typer.Argument(..., help="Job ID"),
):
    """Get delivery status for a job."""
    try:
        data = get_client().get(f"/api/gam/jobs/{job_id}/delivery-status")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("delivery-report")
def delivery_report(
    ctx: typer.Context,
    job_id: str = typer.Argument(..., help="Job ID"),
):
    """Fetch the delivery report for a job."""
    try:
        data = get_client().get(f"/api/jobs/{job_id}/report")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("forecast-line-item")
def forecast_line_item(
    ctx: typer.Context,
    job_id: str = typer.Argument(..., help="Job ID"),
):
    """Get the delivery forecast for the line items of a job."""
    try:
        data = get_client().get(f"/api/jobs/{job_id}/forecast")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("alerts-underdelivery")
def alerts_underdelivery(ctx: typer.Context):
    """List under-delivery alerts across campaigns."""
    try:
        data = get_client().get("/api/campaigns/alerts")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("alerts-budget")
def alerts_budget(
    ctx: typer.Context,
    campaign_id: str = typer.Argument(..., help="Campaign ID"),
):
    """List budget alerts for a campaign."""
    try:
        data = get_client().get(f"/api/campaigns/{campaign_id}/health-alerts")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command()
def export(
    ctx: typer.Context,
    report_id: str = typer.Option(..., "--report-id", help="GAM report ID"),
    fmt: str = typer.Option("csv", "--format", help="Export format: csv, json"),
):
    """Run a saved GAM report and print its rows, when the server returns them.

    The current server only starts the run and answers with an operation name: the command
    then fails (exit code 1) instead of writing an empty file. For rows, use `reporting run`
    or `reporting export-csv` with the same dimensions and metrics.
    """
    try:
        data = get_client().post(f"/api/gam/reports/gam-reports/{report_id}/run")
        rows = data.get("rows") if isinstance(data, dict) else data
        if not isinstance(rows, list):
            operation = data.get("operationName") if isinstance(data, dict) else None
            raise CliApiError(
                1,
                f"GAM started report {report_id} (operation: {operation or 'unknown'}) but the "
                "server returned no rows, so nothing was exported. Open the report in Ad "
                "Manager, or use `orbiads reporting run` / `reporting export-csv`.",
                "REPORT_ROWS_UNAVAILABLE",
            )
        if fmt == "json":
            print(json.dumps(data, indent=2, default=str))
            return
        headers = (data.get("headers") if isinstance(data, dict) else None) or (
            list(rows[0]) if rows else []
        )
        render(rows, headers, OutputContext(format="csv"))
    except CliApiError as e:
        handle_error(e)


# === Story 62.2 — GA4 + forecast sub-nouns + export-csv + delete gam-report ===

# ── ga4 sub-noun (3 verbs) ────────────────────────────────────────────────
ga4_app = typer.Typer(help="GA4 reporting (Story 62.2)", no_args_is_help=True)
app.add_typer(ga4_app, name="ga4")


@ga4_app.command("run")
def ga4_run(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the GA4 report request"),
):
    """Run a GA4 report."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/reports/ga4/run", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@ga4_app.command("dimensions")
def ga4_dimensions(ctx: typer.Context):
    """List GA4 available dimensions."""
    try:
        data = get_client().get("/api/gam/reports/ga4/dimensions")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@ga4_app.command("metrics")
def ga4_metrics(ctx: typer.Context):
    """List GA4 available metrics."""
    try:
        data = get_client().get("/api/gam/reports/ga4/metrics")
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


# ── forecast sub-noun (3 verbs) ───────────────────────────────────────────
forecast_app = typer.Typer(help="GAM forecasting (Story 62.2)", no_args_is_help=True)
app.add_typer(forecast_app, name="forecast")


@forecast_app.command("standalone")
def forecast_standalone(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the forecast request"),
):
    """Run a standalone inventory forecast."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/reports/forecast/standalone", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@app.command("forecast-availability")
def forecast_availability(
    ctx: typer.Context,
    line_item_id: str = typer.Argument(..., help="Existing GAM line item ID"),
    include_contending: bool = typer.Option(
        False, "--include-contending", help="Include contending line items"
    ),
    include_breakdown: bool = typer.Option(
        False, "--include-breakdown", help="Include the per-targeting-criterion breakdown"
    ),
):
    """Availability forecast for an existing line item (SPONSORSHIP / STANDARD only)."""
    params: dict = {}
    if include_contending:
        params["includeContendingLineItems"] = "true"
    if include_breakdown:
        params["includeTargetingCriteriaBreakdown"] = "true"
    try:
        data = get_client().get(
            f"/api/gam/reports/forecast/availability/{quote(line_item_id, safe='')}",
            params=params or None,
        )
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@forecast_app.command("prospective")
def forecast_prospective(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the forecast request"),
):
    """Prospective delivery forecast."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/reports/forecast/prospective", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@forecast_app.command("traffic")
def forecast_traffic(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the forecast request"),
):
    """Get inventory traffic data."""
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/reports/forecast/traffic", json=payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


# ── top-level: export-csv + gam-reports delete ───────────────────────────


@app.command("export-csv")
def export_csv(
    ctx: typer.Context,
    execution_id: str = typer.Argument(..., help="Execution / correlation ID"),
    file: str = typer.Option(..., "--file", "-f", help="JSON file with the report spec (dimensions/metrics/dates)"),
):
    """Stream a custom-report result as CSV (text/csv body to stdout).

    Backend route is POST /api/gam/reports/{execution_id}/export.csv; the
    execution_id is a correlation token echoed back via X-Execution-Id. Story
    62.2: backend doesn't fetch pre-existing GAM executions — every call
    re-runs the spec (same as MCP behaviour).
    """
    payload = _load_json_payload(file)
    try:
        data = get_client().post(
            f"/api/gam/reports/{execution_id}/export.csv", json=payload
        )
        if isinstance(data, str):  # text/csv body
            sys.stdout.write(data)
        else:
            render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


@gam_reports_app.command("delete")
def gam_reports_delete(
    ctx: typer.Context,
    gam_report_id: str = typer.Argument(..., help="GAM report ID"),
):
    """Delete a saved GAM report."""
    if not confirm(f"Delete GAM report {gam_report_id} from Ad Manager?", ctx.obj):
        raise typer.Exit(code=0)
    try:
        get_client().delete(f"/api/gam/reports/gam-reports/{gam_report_id}")
        info(f"GAM report {gam_report_id} deleted.")
    except CliApiError as e:
        handle_error(e)


# === Story 62.2a — billing-report (extracted from MCP 501 stub) ============


@app.command("billing-report")
def billing_report(
    ctx: typer.Context,
    file: str = typer.Option(..., "--file", "-f", help="JSON with startDate/endDate/exportFormat/lineItemTypes/orderIds"),
):
    """Generate a per-order billing report (JSON envelope or streamed CSV).

    Story 62.2a — replaces the previous 501 stub (services/billing_report_service.py
    extracted from src/mcp/tools/reporting.py inline body). When `exportFormat:csv`,
    the backend streams text/csv; otherwise the JSON envelope is returned.
    """
    payload = _load_json_payload(file)
    try:
        data = get_client().post("/api/gam/reports/billing", json=payload)
        if isinstance(data, str):  # text/csv body
            sys.stdout.write(data)
        else:
            render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


# === Story 87.2 — saved-queries verb ==========================================


@app.command("saved-queries")
def saved_queries(
    ctx: typer.Context,
    limit: int = typer.Option(200, "--limit", help="Page size (1-200)", min=1, max=200),
    offset: int = typer.Option(0, "--offset", help="Page offset"),
    name: str | None = typer.Option(None, "--name", help="Substring match on saved query name"),
):
    """List GAM saved queries from the console (Story 87.2).

    Returns queries either created by or shared with the current user.
    Mirrors ``reporting_skill(action='list_saved_queries')``.
    """
    query_params: dict = {"limit": limit, "offset": offset}
    if name is not None:
        query_params["nameFilter"] = name
    try:
        data = get_client().get(
            "/api/gam/reporting/saved-queries",
            params={k: v for k, v in query_params.items() if v is not None},
        )
        if isinstance(data, dict):
            items = data.get("savedQueries", [])
            render(items, ["id", "name", "isCompatibleWithApiVersion"], ctx.obj)
            total = data.get("totalResultSetSize", len(items))
            info(f"Total: {total} | limit={data.get('limit', limit)} offset={data.get('offset', offset)}")
        else:
            render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)


# === Story 66.1 (Epic 66) — reporting_skill parent>child tool =================


@app.command("skill")
def skill(
    ctx: typer.Context,
    action: str = typer.Option(
        ...,
        "--action",
        help=(
            "One of: schedule_from_template | create_alert | cancel_run | "
            "historical_aggregates | fetch_mcm_earnings"
        ),
    ),
    params_file: str = typer.Option(
        None,
        "--params-file",
        "-f",
        help="JSON file path containing the action params (use this OR --params-json).",
    ),
    params_json: str = typer.Option(
        None,
        "--params-json",
        help="Inline JSON string of the action params (use this OR --params-file).",
    ),
):
    """Dispatch a reporting skill action via the parent>child orchestration tool.

    Posts to `POST /api/gam/reporting/skill` with `{action, params}`. The
    server validates `params` via a Pydantic discriminated union (one schema
    per action) and routes to the right service method.

    schedule_from_template and create_alert first show a preview, ask for
    confirmation (`--yes` outside a terminal), then run with the token.

    Examples :

      orbiads reporting skill --action cancel_run \\
        --params-json '{"operationName":"networks/123/operations/reports/runs/456"}'

      orbiads reporting skill --action create_alert --params-file alert.json
    """
    if (params_file is None) == (params_json is None):
        info("Provide exactly one of --params-file or --params-json.")
        raise typer.Exit(code=2)
    if params_file:
        payload = _load_json_payload(params_file)
    else:
        try:
            payload = json.loads(params_json)
        except json.JSONDecodeError as exc:
            info(f"Invalid JSON in --params-json: {exc}")
            raise typer.Exit(code=2)
    try:
        client = get_client()

        def send(params: dict):
            return client.post("/api/gam/reporting/skill", json={"action": action, "params": params})

        # A payload that already says dryRun=true or carries a token is one step of the flow.
        manual = isinstance(payload, dict) and (
            payload.get("dryRun", payload.get("dry_run")) is True
            or payload.get("confirmationToken")
            or payload.get("confirmation_token")
        )
        if action in REPORTING_SKILL_TWO_STEP and isinstance(payload, dict) and not manual:
            data = run_guarded_post(
                send,
                {k: v for k, v in payload.items() if k not in ("dryRun", "dry_run")},
                ctx=ctx.obj,
                prompt=f"Run {action}?",
                confirm_fn=confirm,
                two_step=True,
            )
        else:
            data = send(payload)
        render_detail(data, ctx.obj)
    except CliApiError as e:
        handle_error(e)
