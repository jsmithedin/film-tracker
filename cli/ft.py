#!/usr/bin/env python3
"""
ft — Film Tracker CLI

Quick-start:
  pip install -r requirements.txt
  ft configure --api-endpoint https://xxx.execute-api.eu-west-2.amazonaws.com/dev \\
               --cognito-domain https://film-tracker-dev-xxx.auth.eu-west-2.amazoncognito.com \\
               --client-id <client-id>
  ft login
  ft cameras list
  ft cameras add "Nikon FM2"
  ft films add "HP5+" --format 35mm --type BW --manufacturer Ilford --iso 400
  ft shoots list --from 2025-01-01
"""

import functools
import sys

import click

import client
from auth import login as _login
from auth import logout as _logout
from config import load_config, save_config

# ─── Shared helpers ───────────────────────────────────────────────────────────


def _table(headers: list[str], rows: list[list]) -> None:
    """Print a plain aligned table.  None values render as '—'."""
    if not rows:
        click.echo("  (none)")
        return
    str_rows = [[str(v) if v is not None else "\u2014" for v in row] for row in rows]
    widths = [max(len(str(h)), max(len(r[i]) for r in str_rows)) for i, h in enumerate(headers)]
    fmt = "  ".join(f"{{:<{w}}}" for w in widths)
    click.echo(fmt.format(*headers))
    click.echo("  ".join("\u2500" * w for w in widths))
    for row in str_rows:
        click.echo(fmt.format(*row))


def _handle(fn):
    """Catch RuntimeError inside a command and exit cleanly."""

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except RuntimeError as e:
            click.echo(f"Error: {e}", err=True)
            sys.exit(1)

    return wrapper


# ─── Root group ───────────────────────────────────────────────────────────────


@click.group()
def cli():
    """Film Tracker CLI — manage your analogue photography log."""


# ─── configure ────────────────────────────────────────────────────────────────


@cli.command()
@click.option(
    "--api-endpoint",
    metavar="URL",
    default=None,
    help="API Gateway base URL  (e.g. https://xxx.execute-api.eu-west-2.amazonaws.com/dev)",
)
@click.option(
    "--cognito-domain",
    metavar="URL",
    default=None,
    help="Cognito hosted-UI domain  (e.g. https://film-tracker-dev-xxx.auth.eu-west-2.amazoncognito.com)",
)
@click.option("--client-id", metavar="ID", default=None, help="Cognito app client ID")
@click.option(
    "--callback-port",
    metavar="PORT",
    default=None,
    type=int,
    help="Local port for OAuth2 browser callback  (default: 9876)",
)
def configure(api_endpoint, cognito_domain, client_id, callback_port):
    """Set API / Cognito credentials, or show current config."""
    if any([api_endpoint, cognito_domain, client_id, callback_port]):
        save_config(
            {
                "api_endpoint": api_endpoint,
                "cognito_domain": cognito_domain,
                "client_id": client_id,
                "callback_port": callback_port,
            }
        )
        click.echo("Configuration saved.")
    else:
        cfg = load_config()
        if not cfg:
            click.echo("No configuration found.")
            click.echo("Run:  ft configure --api-endpoint URL --cognito-domain URL --client-id ID")
            return
        for k, v in cfg.items():
            click.echo(f"  {k}: {v}")


# ─── login / logout ───────────────────────────────────────────────────────────


@cli.command()
@_handle
def login():
    """Authenticate via Cognito (opens browser)."""
    tokens = _login()
    # Decode email from id_token for a friendly confirmation message
    try:
        import base64
        import json as _json

        payload = tokens["id_token"].split(".")[1]
        pad = "=" * (4 - len(payload) % 4)
        decoded = _json.loads(base64.urlsafe_b64decode(payload + pad))
        click.echo(f"Signed in as {decoded.get('email', decoded.get('sub', '?'))}")
    except Exception:
        click.echo("Signed in successfully.")


@cli.command()
def logout():
    """Clear stored tokens."""
    _logout()
    click.echo("Signed out.")


# ─── cameras ──────────────────────────────────────────────────────────────────


@cli.group()
def cameras():
    """Manage cameras."""


@cameras.command("list")
@_handle
def cameras_list():
    """List all cameras."""
    data = client.get("/api/refs/cameras")
    _table(["ID", "Name"], [[c["cameraId"], c["name"]] for c in data])


@cameras.command("add")
@click.argument("name")
@_handle
def cameras_add(name):
    """Add a new camera.\n\nNAME  Camera name (e.g. "Nikon FM2")"""
    result = client.post("/api/refs/cameras", {"name": name})
    click.echo(f"Created  {result['cameraId']}  {result['name']}")


@cameras.command("delete")
@click.argument("camera_id")
@click.option("--yes", "-y", is_flag=True, help="Skip confirmation prompt")
@_handle
def cameras_delete(camera_id, yes):
    """Delete a camera by ID."""
    if not yes:
        click.confirm(f"Delete camera {camera_id}?", abort=True)
    client.delete(f"/api/refs/cameras/{camera_id}")
    click.echo("Deleted.")


# ─── lenses ───────────────────────────────────────────────────────────────────


@cli.group()
def lenses():
    """Manage lenses."""


@lenses.command("list")
@_handle
def lenses_list():
    """List all lenses."""
    data = client.get("/api/refs/lenses")
    _table(["ID", "Name"], [[lens["lensId"], lens["name"]] for lens in data])


@lenses.command("add")
@click.argument("name")
@_handle
def lenses_add(name):
    """Add a new lens.\n\nNAME  Lens name (e.g. "50mm f/1.4")"""
    result = client.post("/api/refs/lenses", {"name": name})
    click.echo(f"Created  {result['lensId']}  {result['name']}")


@lenses.command("delete")
@click.argument("lens_id")
@click.option("--yes", "-y", is_flag=True)
@_handle
def lenses_delete(lens_id, yes):
    """Delete a lens by ID."""
    if not yes:
        click.confirm(f"Delete lens {lens_id}?", abort=True)
    client.delete(f"/api/refs/lenses/{lens_id}")
    click.echo("Deleted.")


# ─── films ────────────────────────────────────────────────────────────────────


@cli.group()
def films():
    """Manage film stocks."""


@films.command("list")
@_handle
def films_list():
    """List all film stocks."""
    data = client.get("/api/refs/films")
    _table(
        ["ID", "Manufacturer", "Name", "ISO", "Format", "Type"],
        [
            [
                f["filmId"],
                f.get("manufacturer"),
                f["name"],
                f.get("iso"),
                f["format"],
                f["filmType"],
            ]
            for f in data
        ],
    )


@films.command("add")
@click.argument("name")
@click.option(
    "--format", "fmt", required=True, type=click.Choice(["35mm", "120"]), help="Film format"
)
@click.option(
    "--type",
    "film_type",
    required=True,
    type=click.Choice(["BW", "Colour", "Slide"]),
    help="Film type",
)
@click.option("--manufacturer", "-m", default=None, help="Manufacturer name")
@click.option("--iso", type=int, default=None, help="ISO speed (1–12800)")
@_handle
def films_add(name, fmt, film_type, manufacturer, iso):
    """Add a new film stock.\n\nNAME  Film name (e.g. "HP5+")"""
    body: dict = {"name": name, "format": fmt, "filmType": film_type}
    if manufacturer:
        body["manufacturer"] = manufacturer
    if iso is not None:
        body["iso"] = iso
    result = client.post("/api/refs/films", body)
    click.echo(f"Created  {result['filmId']}  {result['name']}")


@films.command("delete")
@click.argument("film_id")
@click.option("--yes", "-y", is_flag=True)
@_handle
def films_delete(film_id, yes):
    """Delete a film stock by ID."""
    if not yes:
        click.confirm(f"Delete film {film_id}?", abort=True)
    client.delete(f"/api/refs/films/{film_id}")
    click.echo("Deleted.")


# ─── developers ───────────────────────────────────────────────────────────────


@cli.group()
def developers():
    """Manage developers."""


@developers.command("list")
@_handle
def developers_list():
    """List all developers."""
    data = client.get("/api/refs/developers")
    _table(
        ["ID", "Name", "Dilution", "Type"],
        [[d["developerId"], d["name"], d.get("dilution"), d.get("devType")] for d in data],
    )


@developers.command("add")
@click.argument("name")
@click.option("--dilution", default=None, help="Dilution ratio (e.g. 1+1)")
@click.option("--type", "dev_type", default=None, help="Developer type (e.g. Rodinal)")
@_handle
def developers_add(name, dilution, dev_type):
    """Add a new developer.\n\nNAME  Developer name (e.g. "Kodak D-76")"""
    body: dict = {"name": name}
    if dilution:
        body["dilution"] = dilution
    if dev_type:
        body["devType"] = dev_type
    result = client.post("/api/refs/developers", body)
    click.echo(f"Created  {result['developerId']}  {result['name']}")


@developers.command("delete")
@click.argument("developer_id")
@click.option("--yes", "-y", is_flag=True)
@_handle
def developers_delete(developer_id, yes):
    """Delete a developer by ID."""
    if not yes:
        click.confirm(f"Delete developer {developer_id}?", abort=True)
    client.delete(f"/api/refs/developers/{developer_id}")
    click.echo("Deleted.")


# ─── shoots ───────────────────────────────────────────────────────────────────


@cli.group()
def shoots():
    """Manage shoots."""


@shoots.command("list")
@click.option(
    "--from", "from_date", default=None, metavar="YYYY-MM-DD", help="Start date (inclusive)"
)
@click.option("--to", "to_date", default=None, metavar="YYYY-MM-DD", help="End date (inclusive)")
@click.option("--limit", default=50, show_default=True, help="Maximum results to return")
@_handle
def shoots_list(from_date, to_date, limit):
    """List shoots, most recent first."""
    data = client.get(
        "/api/shoots",
        params={
            "from": from_date,
            "to": to_date,
            "limit": limit,
        },
    )
    items = data.get("items", [])
    _table(
        ["Date", "ShootID", "Format", "Type", "Subject"],
        [
            [s["shootDate"], s["shootId"], s["format"], s["filmType"], s.get("subject")]
            for s in items
        ],
    )
    if data.get("cursor"):
        click.echo(f"\n  cursor: {data['cursor']}")


@shoots.command("add")
@click.option("--date", required=True, metavar="YYYY-MM-DD", help="Shoot date")
@click.option("--camera", "camera_id", required=True, metavar="ID", help="Camera ID")
@click.option("--film", "film_id", required=True, metavar="ID", help="Film ID")
@click.option("--format", "fmt", required=True, type=click.Choice(["35mm", "120"]))
@click.option("--film-type", required=True, type=click.Choice(["BW", "Colour", "Slide"]))
@click.option("--lens", "lens_id", default=None, metavar="ID")
@click.option("--developer", "developer_id", default=None, metavar="ID")
@click.option("--iso", type=int, default=None)
@click.option("--pushed-stops", type=float, default=None)
@click.option("--subject", default=None)
@click.option("--notes", default=None)
@_handle
def shoots_add(
    date,
    camera_id,
    film_id,
    fmt,
    film_type,
    lens_id,
    developer_id,
    iso,
    pushed_stops,
    subject,
    notes,
):
    """Log a new shoot."""
    body: dict = {
        "shootDate": date,
        "cameraId": camera_id,
        "filmId": film_id,
        "format": fmt,
        "filmType": film_type,
    }
    if lens_id:
        body["lensId"] = lens_id
    if developer_id:
        body["developerId"] = developer_id
    if iso is not None:
        body["iso"] = iso
    if pushed_stops is not None:
        body["pushedStops"] = pushed_stops
    if subject:
        body["subject"] = subject
    if notes:
        body["notes"] = notes
    result = client.post("/api/shoots", body)
    click.echo(f"Created  {result['shootId']}  {result['shootDate']}")


@shoots.command("delete")
@click.argument("shoot_id")
@click.option("--yes", "-y", is_flag=True)
@_handle
def shoots_delete(shoot_id, yes):
    """Delete a shoot by ID."""
    if not yes:
        click.confirm(f"Delete shoot {shoot_id}?", abort=True)
    client.delete(f"/api/shoots/{shoot_id}")
    click.echo("Deleted.")


# ─── stock ────────────────────────────────────────────────────────────────────


@cli.group()
def stock():
    """View and update film stock levels."""


@stock.command("list")
@_handle
def stock_list():
    """Show current stock levels."""
    data = client.get("/api/stock")
    items = data.get("items", [])
    _table(
        ["FilmID", "Manufacturer", "Name", "ISO", "Format", "On Hand"],
        [
            [
                s["filmId"],
                s["film"].get("manufacturer"),
                s["film"]["name"],
                s["film"].get("iso"),
                s["film"]["format"],
                s["quantity"],
            ]
            for s in items
        ],
    )


@stock.command("set")
@click.argument("film_id")
@click.argument("quantity", type=int)
@_handle
def stock_set(film_id, quantity):
    """Set the quantity on hand for a film.\n\nFILM_ID   Film ID\nQUANTITY  Rolls on hand (≥ 0)"""
    result = client.put(f"/api/stock/{film_id}", {"quantity": quantity})
    click.echo(f"Updated  {film_id}  quantity={result['quantity']}")


# ─── entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    cli()
