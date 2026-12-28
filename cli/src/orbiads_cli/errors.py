"""Global error handler for OrbiAds CLI commands.

Every command should catch :class:`CliApiError` and delegate to
:func:`handle_error` for consistent stderr formatting and exit codes.

Usage pattern (applied in stories 55-3 through 55-8)::

    from orbiads_cli.client import CliApiError, get_client
    from orbiads_cli.errors import handle_error

    @app.command()
    def list(ctx: typer.Context):
        try:
            client = get_client()
            data = client.get("/api/campaigns")
            render(data, [...], ctx.obj)
        except CliApiError as e:
            handle_error(e)

Exit code semantics
-------------------
=====  =============  ==========================================
Code   HTTP origin    stderr message
=====  =============  ==========================================
0      2xx            *(none -- data goes to stdout)*
1      400/500/other  ``Error: {message}`` (also a 2xx whose envelope carries an ``error``,
                      and a network failure)
2      *(client)*     *(Typer auto-generates usage)*
3      404            ``Not found: {message}`` (server code) or ``Not found: {resource}``
4      401/403        token problem (``AUTH_REQUIRED`` / ``TOKEN_EXPIRED`` / ``TOKEN_REVOKED``,
                      or no server code): ``Permission denied. Run `orbiads auth login`.``;
                      any other server code (``GAM_NOT_CONNECTED``, ``WRITE_FORBIDDEN``,
                      ``MCM_NOT_ENABLED``…): ``Permission denied ({code}): {message}``
5      409            ``Conflict: {message}``
6      412 (credits)  ``Insufficient credits. Balance: X, required: Y``
7      *(client)*     ``Confirmation required: ...`` (write without ``--yes`` and without a
                      terminal; nothing was executed)
=====  =============  ==========================================
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import typer

if TYPE_CHECKING:
    from orbiads_cli.client import CliApiError

# Server codes of a 401/403 that a new login fixes (backend ``core/auth.py``). Every other
# server code is a business refusal whose message says what to do (repair
# ``repair-cli-403-server-message``, live R118b: ``MCM_NOT_ENABLED`` was shown as "auth login").
_LOGIN_FIXES = frozenset({"", "HTTP_ERROR", "AUTH_REQUIRED", "TOKEN_EXPIRED", "TOKEN_REVOKED"})


def handle_error(err: CliApiError) -> None:  # noqa: C901
    """Print a formatted error to *stderr* and raise ``typer.Exit``.

    The exit code on the raised :class:`typer.Exit` matches the semantic
    code stored on *err* so that callers (scripts, AI agents) can react
    programmatically without parsing text.
    """
    msg = _format_message(err)
    typer.echo(msg, err=True)
    raise typer.Exit(code=err.exit_code)


def mcp_only(command: str, mcp_call: str, alternative: str | None = None) -> None:
    """Fail honestly: this write has no REST route (Story 100.14 PO decision).

    Campaign writes and targeting updates exist only on the MCP server, which the CLI cannot
    reach: ``/mcp/`` accepts its own OAuth tokens (FastMCP Google provider), not the CLI's
    Firebase ID token. Never print a success message here, always exit non-zero.
    """
    typer.echo(
        f"Error: `orbiads {command}` is not available from the CLI. "
        "This write is not exposed over REST; run it from an MCP client "
        f"(Claude, Cursor, ...) connected to https://orbiads.com/mcp: {mcp_call}.",
        err=True,
    )
    if alternative:
        typer.echo(f"REST alternative: {alternative}", err=True)
    raise typer.Exit(code=1)


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def _format_message(err: CliApiError) -> str:
    """Return a human-readable single-line error string."""
    code = err.exit_code
    details = err.details

    if code == 3:
        # A JSend 404 carrying a server code (e.g. GAM_NOT_FOUND) explains WHAT is missing and
        # how to search again: show it. A bare 404 (unknown route: generic ``HTTP_ERROR``) keeps
        # the request path as the resource hint.
        if err.error_code and err.error_code != "HTTP_ERROR" and err.message:
            return f"Not found: {err.message}"
        resource = details.get("resource", err.message)
        return f"Not found: {resource}"

    if code == 4:
        server_code = err.error_code or ""
        if server_code in _LOGIN_FIXES or not err.message:
            return "Permission denied. Run `orbiads auth login`."
        return f"Permission denied ({server_code}): {err.message}"

    if code == 5:
        return f"Conflict: {err.message}"

    if code == 6:
        balance = details.get("balance", "?")
        required = details.get("required", "?")
        return (
            f"Insufficient credits. Balance: {balance}, required: {required}. "
            "Top up your balance (orbiads billing)."
        )

    # Generic fallback (exit code 1 and anything else).
    return f"Error: {err.message}"
