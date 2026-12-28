"""Which backend requests change something.

Every request that is not a GET is a write, unless its route is listed here. A command that
forgets to ask for confirmation is therefore still stopped by the client (see
``output.require_write_approval``). The lists are checked against the backend OpenAPI by
``backend/tests/test_cli_route_contract.py``.
"""

from __future__ import annotations

import re
from typing import Any

# POST routes that read, compute or validate: no GAM or OrbiAds object changes.
# ``*`` stands for one path segment.
READ_ONLY_POSTS = (
    "/api/campaigns/*/dry-run",
    "/api/jobs/*/deployment-plan",
    "/api/creatives/*/gam-preview-link",
    "/api/creatives/compress-image",
    "/api/preview/sessions",
    "/api/gam/ad-review/search",
    "/api/gam/ad-units/by-ids",
    "/api/gam/ad-units/validate-fluid-batch",
    "/api/gam/coverage",
    "/api/gam/creative-qa/pre-archive-check",
    "/api/gam/creative-qa/scan-compliance",
    "/api/gam/creative-qa/validate-ssl-batch",
    "/api/gam/creative-qa/validate-tag",
    "/api/gam/features:probe",
    "/api/gam/inventory/audit",
    "/api/gam/inventory/blueprint/export",
    "/api/gam/inventory/blueprint/generate",
    "/api/gam/inventory/blueprint/recalculate-sizes",
    "/api/gam/inventory/blueprint/validate",
    "/api/gam/inventory/forecast",
    "/api/gam/inventory/understanding/analyze",
    "/api/gam/network-init",
    "/api/gam/parse-ad-tag",
    "/api/gam/pql",
    "/api/gam/reporting/preview-kpis",
    "/api/gam/reports/*/export.csv",
    "/api/gam/reports/billing",
    "/api/gam/reports/custom",
    "/api/gam/reports/forecast/prospective",
    "/api/gam/reports/forecast/standalone",
    "/api/gam/reports/forecast/traffic",
    "/api/gam/reports/ga4/run",
    "/api/gam/reports/gam-reports/*/run",
    "/api/gam/reports/inventory",
    "/api/gam/reports/templates/*/run",
    "/api/gam/test-connection",
    "/api/gam/pricing-rules/get",
    "/api/gam/pricing-rules/list",
    "/api/gam/ad-products/get",
    "/api/gam/ad-products/list",
    "/api/prebid/preview",
)

# Routes whose ``dryRun: true`` is honoured by the server. Elsewhere the flag may be ignored,
# so it must not open the gate (``orbiads api request``).
DRY_RUN_ROUTES = (
    "/api/campaigns/archive-run",
    "/api/gam/ad-products/*",
    "/api/gam/ad-review/batch-allow",
    "/api/gam/ad-review/batch-block",
    "/api/gam/ad-units/archive-inactive",
    "/api/gam/ad-units/import",
    "/api/gam/companies",
    "/api/gam/creative-wrappers/provision",
    "/api/gam/inventory/blueprint/push",
    "/api/gam/jobs/*/line-items/archive",
    "/api/gam/licas",
    "/api/gam/licas/delete-permanent",
    "/api/gam/line-items/lifecycle",
    "/api/gam/mcm/child-publishers",
    "/api/gam/mcm/child-publishers/*",
    "/api/gam/orders/*/archive",
    "/api/gam/orders/lifecycle",
    "/api/gam/partners/*",
    "/api/gam/pricing-rules/*",
    "/api/gam/proposal-line-items/reserve",
    "/api/gam/proposals/discard-drafts",
    "/api/inventory/actions/violations/rename",
    "/api/prebid/cleanup",
    "/api/prebid/generate-line-items",
    "/api/prebid/generate-targeting-keys",
    "/api/prebid/update-line-items",
    "/api/products",
    "/api/products/*",
)

# Same rule for DELETE: on these paths, the other methods ignore the flag.
DRY_RUN_DELETES = ("/api/gam/ad-units/*",)

# ``POST /api/gam/reporting/skill`` carries its verb in the body.
_REPORTING_SKILL = "/api/gam/reporting/skill"
_REPORTING_SKILL_READS = frozenset({"historical_aggregates", "fetch_mcm_earnings"})
# These two return a preview and a token first; dryRun sits inside ``params``.
REPORTING_SKILL_TWO_STEP = frozenset({"schedule_from_template", "create_alert"})


def _compile(patterns: tuple[str, ...]) -> re.Pattern[str]:
    return re.compile("|".join(re.escape(p).replace(r"\*", "[^/]+") for p in patterns))


_READ_RE = _compile(READ_ONLY_POSTS)
_DRY_RE = _compile(DRY_RUN_ROUTES)
_DRY_DELETE_RE = _compile(DRY_RUN_DELETES)


def is_write(method: str, path: str, *, json: Any = None, params: Any = None) -> bool:
    """True when the request can change GAM, OrbiAds data or the account settings."""
    if method.upper() in ("GET", "HEAD", "OPTIONS"):
        return False
    path = path.split("?", 1)[0].rstrip("/")
    body = json if isinstance(json, dict) else {}
    if method.upper() == "POST":
        if _READ_RE.fullmatch(path):
            return False
        if path == _REPORTING_SKILL and body.get("action") in _REPORTING_SKILL_READS:
            return False
        if path == _REPORTING_SKILL and body.get("action") in REPORTING_SKILL_TWO_STEP:
            inner = body.get("params")
            inner = inner if isinstance(inner, dict) else {}
            return inner.get("dryRun", inner.get("dry_run")) is not True
    query = params if isinstance(params, dict) else {}
    dry_run = body.get("dryRun") is True or str(query.get("dryRun", "")).lower() == "true"
    honoured = _DRY_DELETE_RE if method.upper() == "DELETE" else _DRY_RE
    return not (dry_run and honoured.fullmatch(path))
