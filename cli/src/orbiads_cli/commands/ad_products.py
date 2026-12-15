"""GAM ad products — REST v1 GA, `networks.adProducts`."""

from __future__ import annotations

import typer

from orbiads_cli.client import get_client
from orbiads_cli.commands._pricing_catalog import load_json, read_call, write_call

app = typer.Typer(help="List, create and manage GAM ad products", no_args_is_help=True)


def _post(action: str):
    """One POST to ``/api/gam/ad-products/<action>`` (client resolved at call time)."""
    return lambda body: get_client().post(f"/api/gam/ad-products/{action}", json=body)

_FILE = typer.Option(..., "--file", "-f", help="JSON file (camelCase, API field names)")
_YES = typer.Option(False, "--yes", "-y")


@app.command("list")
def list_products(
    ctx: typer.Context,
    filter: str | None = typer.Option(None, "--filter", help="API filter (displayName, status, inventoryType...)"),
    order_by: str | None = typer.Option(None, "--order-by"),
    page_size: int | None = typer.Option(None, "--page-size", min=1, max=1000),
    page_token: str | None = typer.Option(None, "--page-token"),
    skip: int | None = typer.Option(None, "--skip", min=0),
):
    """List ad products."""
    body = {"filter": filter, "orderBy": order_by, "pageSize": page_size,
            "pageToken": page_token, "skip": skip}
    read_call(ctx, _post("list"), {k: v for k, v in body.items() if v is not None})


@app.command("get")
def get_product(ctx: typer.Context, product_id: str = typer.Argument(..., help="Id or full name")):
    """Get one ad product."""
    read_call(ctx, _post("get"), {"adProductId": product_id})


@app.command("create")
def create_product(ctx: typer.Context, file: str = _FILE, yes: bool = _YES):
    """Create an ad product from an AdProduct JSON body."""
    write_call(ctx, _post("create"), {"adProduct": load_json(file)},
               "Create this ad product?", yes)


@app.command("batch-create")
def batch_create(ctx: typer.Context, file: str = _FILE, yes: bool = _YES):
    """Create up to 100 ad products from a JSON array of AdProduct bodies."""
    products = load_json(file)
    if not isinstance(products, list):
        typer.echo("Error: the file must hold a JSON array of AdProduct objects", err=True)
        raise typer.Exit(code=2)
    write_call(ctx, _post("batch-create"), {"adProducts": products},
               f"Create {len(products)} ad product(s)?", yes)


@app.command("patch")
def patch_product(
    ctx: typer.Context,
    product_id: str = typer.Argument(...),
    file: str = _FILE,
    update_mask: str | None = typer.Option(None, "--update-mask", help="Comma-separated paths"),
    yes: bool = _YES,
):
    """Patch an ad product (updateMask defaults to the body's top-level keys)."""
    body: dict = {"adProductId": product_id, "adProduct": load_json(file)}
    if update_mask:
        body["updateMask"] = update_mask
    write_call(ctx, _post("patch"), body, f"Patch ad product {product_id}?", yes)


@app.command("batch-update")
def batch_update(ctx: typer.Context, file: str = _FILE, yes: bool = _YES):
    """Update up to 100 ad products from [{adProductId, adProduct, updateMask?}, ...]."""
    updates = load_json(file)
    if not isinstance(updates, list):
        typer.echo("Error: the file must hold a JSON array", err=True)
        raise typer.Exit(code=2)
    write_call(ctx, _post("batch-update"), {"updates": updates},
               f"Update {len(updates)} ad product(s)?", yes)


def _batch(verb: str, route: str, label: str):
    @app.command(verb)
    def _cmd(
        ctx: typer.Context,
        product_ids: list[str] = typer.Argument(..., help="Ad product ids or full names"),
        yes: bool = _YES,
    ):
        write_call(ctx, _post(route), {"adProductIds": product_ids},
                   f"{label} {len(product_ids)} ad product(s)?", yes)

    _cmd.__doc__ = f"{label} ad products."


_batch("archive", "batch-archive", "Archive")
_batch("unarchive", "batch-unarchive", "Unarchive")
