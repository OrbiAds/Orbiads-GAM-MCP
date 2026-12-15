"""Shared helpers of the `pricing-rules` / `ad-products` command groups (REST v1 GA 2026-12)."""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from typing import Any

import typer

from orbiads_cli.client import CliApiError
from orbiads_cli.errors import handle_error
from orbiads_cli.guarded import run_guarded_post
from orbiads_cli.output import OutputContext, confirm, render_detail


def load_json(path: str) -> dict:
    if not os.path.isfile(path):
        typer.echo(f"Error: file not found: {path}", err=True)
        raise typer.Exit(code=2)
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except json.JSONDecodeError as exc:
        typer.echo(f"Error: invalid JSON in {path}: {exc}", err=True)
        raise typer.Exit(code=2) from exc


Post = Callable[[dict[str, Any]], Any]


def read_call(ctx: typer.Context, post: Post, payload: dict[str, Any]) -> None:
    """``post(body)`` sends one request (the command module owns the literal route)."""
    try:
        render_detail(post(payload), ctx.obj)
    except CliApiError as exc:
        handle_error(exc)


def write_call(ctx: typer.Context, post: Post, payload: dict[str, Any], prompt: str, yes: bool) -> None:
    """Always two-step (preview -> token); ``--yes`` only skips the human prompt."""
    out: OutputContext = ctx.obj
    effective = OutputContext(format=out.format, yes=out.yes or yes)
    try:
        data = run_guarded_post(
            post,
            payload,
            ctx=effective,
            prompt=prompt,
            confirm_fn=confirm,
            two_step=True,
        )
        render_detail(data, ctx.obj)
    except CliApiError as exc:
        handle_error(exc)
