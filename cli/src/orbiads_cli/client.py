"""HTTP client with auto-refresh, retry, and JSend envelope parsing."""

from __future__ import annotations

import os
import re
import sys
import time
from typing import Any

import httpx
import typer

from orbiads_cli import __version__, config, output
from orbiads_cli.config import DEFAULT_FIREBASE_API_KEY, DEFAULT_FIREBASE_REFERER
from orbiads_cli.write_policy import is_write

# Firebase Web API keys are public client identifiers, not server secrets.
# ORBIADS_FIREBASE_KEY remains as an override for staging/self-hosted builds.
def _get_firebase_refresh_url() -> str:
    import os
    key = os.environ.get("ORBIADS_FIREBASE_KEY") or DEFAULT_FIREBASE_API_KEY
    return f"https://securetoken.googleapis.com/v1/token?key={key}"

# Exponential backoff delays for 429 retries (seconds).
_BACKOFF_DELAYS = [1, 2, 4]

# The backend kills a request after 300 s: wait that long for an answer, so that a slow
# analysis or write is never cut while the server is still working on it.
_TIMEOUT = httpx.Timeout(30.0, read=310.0)

# Failures raised before the request reached the server: nothing was executed.
_NOT_SENT = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout, httpx.UnsupportedProtocol)

_CONTEXT_ENV_KEYS = {
    "claude": "CLAUDECODE",
    "cursor": "CURSOR_TRACE_ID",
    "github_actions": "GITHUB_ACTIONS",
    "gitlab": "GITLAB_CI",
    "ci": "CI",
    "jetbrains": "JETBRAINS_IDE",
    "idea": "IDEA_INITIAL_DIRECTORY",
    "vscode_pid": "VSCODE_PID",
    "term_program": "TERM_PROGRAM",
    "windows_terminal": "WT_SESSION",
    "wsl": "WSL_DISTRO_NAME",
}


def _is_truthy(value: str | None) -> bool:
    return (value or "").lower() in {"1", "true", "yes", "on"}


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def _stdin_is_tty() -> bool:
    try:
        return sys.stdin.isatty()
    except Exception:
        return True


def _detect_context() -> str:
    """Detect the agent/terminal context once per CLI process."""
    env = os.environ
    if env.get(_CONTEXT_ENV_KEYS["claude"]) == "1":
        return "claude-code"
    if env.get(_CONTEXT_ENV_KEYS["cursor"]) is not None:
        return "cursor"
    if _is_truthy(env.get(_CONTEXT_ENV_KEYS["github_actions"])):
        return "github-actions"
    if _is_truthy(env.get(_CONTEXT_ENV_KEYS["gitlab"])):
        return "gitlab-ci"
    if _is_truthy(env.get(_CONTEXT_ENV_KEYS["ci"])):
        return "ci"
    if env.get(_CONTEXT_ENV_KEYS["jetbrains"]) or env.get(_CONTEXT_ENV_KEYS["idea"]):
        return "jetbrains"
    term_program = env.get(_CONTEXT_ENV_KEYS["term_program"], "")
    if env.get(_CONTEXT_ENV_KEYS["vscode_pid"]) or term_program.lower() == "vscode":
        return "vscode"
    if term_program.lower() == "iterm.app":
        return "iterm"
    if env.get(_CONTEXT_ENV_KEYS["windows_terminal"]) is not None:
        return "windows-terminal"
    if distro := env.get(_CONTEXT_ENV_KEYS["wsl"]):
        return f"wsl-{_slug(distro)}"
    if not _stdin_is_tty():
        return "scripted"
    return "terminal-unknown"


# ---------------------------------------------------------------------------
# Exit-code mapping
# ---------------------------------------------------------------------------

_STATUS_TO_EXIT: dict[int, int] = {
    404: 3,
    401: 4,
    403: 4,
    409: 5,
    412: 6,
}


def _exit_code(status: int) -> int:
    """Map HTTP status to CLI exit code."""
    return _STATUS_TO_EXIT.get(status, 1)


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------


class CliApiError(Exception):
    """API error with semantic exit code for CLI commands."""

    def __init__(
        self,
        exit_code: int,
        message: str,
        error_code: str = "",
        details: dict[str, Any] | None = None,
    ):
        super().__init__(message)
        self.exit_code = exit_code
        self.message = message
        self.error_code = error_code
        self.details: dict[str, Any] = details or {}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

# Story 117-19: the backend message is the MCP one, "Insufficient credits (available: 0.2,
# required: 0.5). Top up your balance." - credits are fractional (0.25 / 0.5 steps).
_CREDITS_RE = re.compile(
    r"(?:[Bb]alance|[Aa]vailable)[:\s]+(\d+(?:\.\d+)?).*?[Rr]equired[:\s]+(\d+(?:\.\d+)?)"
)


def _credit_number(raw: str) -> int | float:
    value = float(raw)
    return int(value) if value.is_integer() else value


def _parse_credits_message(message: str, details: dict[str, Any]) -> None:
    """Best-effort extraction of balance/required from an error message."""
    m = _CREDITS_RE.search(message)
    if m:
        details["balance"] = _credit_number(m.group(1))
        details["required"] = _credit_number(m.group(2))


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------


class OrbiAdsClient:
    """Thin wrapper around ``httpx.Client`` with auth and retry logic."""

    _cli_context = "terminal-unknown"

    def __init__(self, cfg: dict) -> None:
        self._cfg = cfg
        self._cli_context = _detect_context()
        # X-OrbiAds-Client identifies CLI-originated requests on the backend so
        # `CliAnalyticsMiddleware` can fire `cli_command_called` GA4 events
        # (Story 74.2). Format must be `cli/<version>` — the middleware
        # enforces the `cli/` prefix and caps the version to 32 chars.
        self._http = httpx.Client(
            base_url=cfg["apiUrl"],
            headers={
                "Authorization": f"Bearer {cfg['token']}",
                "X-OrbiAds-Client": f"cli/{__version__}",
                "X-OrbiAds-Client-Context": self._cli_context,
            },
            timeout=_TIMEOUT,
        )
        self._refreshed = False  # guard: at most one refresh per request

    # -- public convenience methods ------------------------------------------

    def get(self, path: str, **kwargs: Any) -> Any:
        return self._request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> Any:
        return self._request("POST", path, **kwargs)

    def post_raw(self, path: str, **kwargs: Any) -> Any:
        return self._request_raw("POST", path, **kwargs)

    def patch(self, path: str, **kwargs: Any) -> Any:
        return self._request("PATCH", path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> Any:
        # Added Story 61.5 — `reporting templates update` is a PUT.
        return self._request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> Any:
        return self._request("DELETE", path, **kwargs)

    def post_multipart(
        self,
        path: str,
        file_path: str,
        field_name: str = "file",
        extra_fields: dict[str, str] | None = None,
    ) -> Any:
        """Multipart upload helper — Story 61.3.

        Sends ``file_path`` as a multipart/form-data field named ``field_name``
        (default ``"file"``, matching FastAPI ``UploadFile = File(...)``).
        Content-type is inferred from the file extension. Optional non-file
        fields can be passed via ``extra_fields``.
        """
        import mimetypes
        import os

        ctype, _ = mimetypes.guess_type(file_path)
        ctype = ctype or "application/octet-stream"
        filename = os.path.basename(file_path)
        # File handle stays open for the duration of _request (httpx streams it).
        with open(file_path, "rb") as fh:
            files = {field_name: (filename, fh, ctype)}
            kwargs: dict[str, Any] = {"files": files}
            if extra_fields:
                kwargs["data"] = extra_fields
            return self._request("POST", path, **kwargs)

    # -- core request loop ---------------------------------------------------

    def _send(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        """One HTTP round trip; a transport failure becomes a :class:`CliApiError`."""
        try:
            return self._http.request(method, path, **kwargs)
        except httpx.HTTPError as exc:
            reason = str(exc) or type(exc).__name__
            if isinstance(exc, _NOT_SENT):
                raise CliApiError(
                    1,
                    f"Cannot reach the OrbiAds server ({reason}). Nothing was executed.",
                    "NETWORK_ERROR",
                ) from exc
            if is_write(method, path, json=kwargs.get("json"), params=kwargs.get("params")):
                raise CliApiError(
                    1,
                    f"No answer from the server ({reason}). The outcome of this write is "
                    "UNKNOWN: it may have been executed. Check in GAM or OrbiAds before "
                    "running it again.",
                    "WRITE_OUTCOME_UNKNOWN",
                ) from exc
            raise CliApiError(
                1, f"No answer from the server ({reason}). Retry later.", "NETWORK_ERROR"
            ) from exc

    def _exchange(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        """Approve (writes), send, then handle one token refresh and the 429 backoff."""
        if is_write(method, path, json=kwargs.get("json"), params=kwargs.get("params")):
            output.require_write_approval(f"{method} {path}")

        self._refreshed = False
        resp = self._send(method, path, **kwargs)

        # 401 → attempt one token refresh then retry
        if resp.status_code == 401 and not self._refreshed:
            if self._refresh_token():
                self._refreshed = True
                resp = self._send(method, path, **kwargs)
            else:
                raise CliApiError(
                    4, "Session expired. Run `orbiads auth login`."
                )

        # 429 → exponential backoff (max 3 retries)
        if resp.status_code == 429:
            resp = self._retry_with_backoff(method, path, **kwargs)
        return resp

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        return self._parse_response(self._exchange(method, path, **kwargs))

    def _request_raw(self, method: str, path: str, **kwargs: Any) -> Any:
        return self._parse_raw_response(self._exchange(method, path, **kwargs))

    # -- token refresh -------------------------------------------------------

    def _refresh_token(self) -> bool:
        """Refresh Firebase ID token using the stored refresh token.

        Returns ``True`` on success, ``False`` otherwise.
        """
        refresh_token = self._cfg.get("refreshToken")
        if not refresh_token:
            return False

        try:
            resp = httpx.post(
                _get_firebase_refresh_url(),
                headers={"Referer": DEFAULT_FIREBASE_REFERER},
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token,
                },
                timeout=15.0,
            )
        except httpx.HTTPError:
            return False

        if resp.status_code != 200:
            return False

        data = resp.json()
        new_token = data.get("id_token", "")
        new_refresh = data.get("refresh_token", "")
        if not new_token:
            return False

        # Persist new tokens
        config.set_token(new_token, new_refresh)
        self._cfg["token"] = new_token
        self._cfg["refreshToken"] = new_refresh
        self._http.headers["Authorization"] = f"Bearer {new_token}"
        return True

    # -- 429 backoff ---------------------------------------------------------

    def _retry_with_backoff(
        self, method: str, path: str, **kwargs: Any
    ) -> httpx.Response:
        resp: httpx.Response | None = None
        for delay in _BACKOFF_DELAYS:
            typer.echo(
                f"Rate limited, retrying in {delay}s...", err=True
            )
            time.sleep(delay)
            resp = self._send(method, path, **kwargs)
            if resp.status_code != 429:
                return resp
        # Return the last 429 so the caller can raise the appropriate error.
        assert resp is not None
        return resp

    # -- response parsing ----------------------------------------------------

    @staticmethod
    def _parse_response(resp: httpx.Response) -> Any:
        """Parse a JSend-style envelope.

        On success returns the ``data`` field (the raw text for a ``text/csv`` body).
        On error raises :class:`CliApiError` with the correct exit code. An envelope whose
        ``error`` is set is an error whatever the HTTP status: several routes answer 200.
        """
        if resp.status_code < 400:
            if resp.headers.get("content-type", "").startswith("text/csv"):
                return resp.text
            if resp.status_code == 204:
                return None
        try:
            body = resp.json()
        except ValueError:
            raise CliApiError(
                _exit_code(resp.status_code),
                f"HTTP {resp.status_code} (non-JSON response)",
            ) from None
        if not isinstance(body, dict):
            raise CliApiError(
                _exit_code(resp.status_code),
                f"HTTP {resp.status_code} (unexpected response body)",
            )

        if resp.status_code >= 400 or body.get("error"):
            err = body.get("error")
            if not isinstance(err, dict):
                err = {"message": str(err)} if err else {}
            code = err.get("code") or ""
            message = err.get("message") or f"HTTP {resp.status_code}"
            details: dict[str, Any] = {}

            # Extract structured details from the error payload.
            if isinstance(err.get("details"), dict):
                details = err["details"]
            # FastAPI validation errors (422 VALIDATION_ERROR) list the offending fields
            # at the top of the error object; keep them so callers can tell an
            # ``extra_forbidden`` field (server older than this CLI) from a bad value.
            if isinstance(err.get("fields"), list) and "fields" not in details:
                details = {**details, "fields": err["fields"]}

            # Map INSUFFICIENT_CREDITS (HTTP 412) to exit code 6 with
            # balance/required details parsed from the message or payload.
            exit = _exit_code(resp.status_code)
            if code == "INSUFFICIENT_CREDITS":
                exit = 6
                # Backend may include balance/required in details or message.
                if "balance" not in details:
                    _parse_credits_message(message, details)

            # For 404, include the request path as the resource hint.
            if resp.status_code == 404 and "resource" not in details:
                try:
                    details["resource"] = resp.request.url.path
                except RuntimeError:
                    pass  # request not set (e.g. in tests)

            raise CliApiError(exit, message, code, details)

        return body.get("data")

    @staticmethod
    def _parse_raw_response(resp: httpx.Response) -> Any:
        """Parse non-JSend JSON responses such as MCP JSON-RPC payloads."""
        try:
            body = resp.json()
        except ValueError:
            raise CliApiError(
                _exit_code(resp.status_code),
                f"HTTP {resp.status_code} (non-JSON response)",
            ) from None

        if resp.status_code >= 400:
            err = body.get("error") if isinstance(body, dict) else None
            message = err.get("message", f"HTTP {resp.status_code}") if isinstance(err, dict) else f"HTTP {resp.status_code}"
            code = err.get("code", "") if isinstance(err, dict) else ""
            details = err.get("details", {}) if isinstance(err, dict) and isinstance(err.get("details"), dict) else {}
            raise CliApiError(_exit_code(resp.status_code), message, code, details)

        if isinstance(body, dict) and isinstance(body.get("error"), dict):
            err = body["error"]
            message = str(err.get("message", "MCP request failed"))
            code = str(err.get("code", ""))
            details = err.get("data", {}) if isinstance(err.get("data"), dict) else {}
            raise CliApiError(1, message, code, details)

        if isinstance(body, dict) and "result" in body:
            return body["result"]
        return body

    # -- cleanup -------------------------------------------------------------

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "OrbiAdsClient":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

_singleton: OrbiAdsClient | None = None


def get_client() -> OrbiAdsClient:
    """Return a configured :class:`OrbiAdsClient`.

    Reuses a single instance within the process (singleton).
    Exits with code 4 if the user is not authenticated.
    """
    global _singleton
    if _singleton is not None:
        return _singleton

    cfg = config.load()
    if not cfg or not cfg.get("token"):
        typer.echo(
            "Not authenticated. Run `orbiads auth login` first.", err=True
        )
        raise typer.Exit(code=4)

    _singleton = OrbiAdsClient({**cfg, "apiUrl": config.api_url(cfg)})
    return _singleton
