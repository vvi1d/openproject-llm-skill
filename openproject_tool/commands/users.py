"""Commands: users and current user."""

from __future__ import annotations

import json

import click

from ..client import OpenProjectClient, APIError
from ..models import normalize_user


@click.command("whoami")
@click.pass_obj
def whoami(client: OpenProjectClient) -> None:
    """Display the currently authenticated user and verify connection."""
    try:
        data = client.get("/users/me")
        user = normalize_user(data)
        click.echo(json.dumps({"connected": True, "user": user}, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps({"connected": False, **exc.as_dict()}))


@click.command("get-users")
@click.option("--status", default=None, help="Filter by status: active, invited, registered, locked")
@click.option("--name", default=None, help="Filter by name (partial match)")
@click.pass_obj
def get_users(client: OpenProjectClient, status: str | None, name: str | None) -> None:
    """List users (requires admin or manage_members permission)."""
    params: dict = {}
    if status:
        params["status"] = status
    if name:
        params["name"] = name

    try:
        elements = client.get_paginated("/users", params=params)
        result = [normalize_user(u) for u in elements]
        click.echo(json.dumps(result, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("get-members")
@click.argument("project_id")
@click.pass_obj
def get_members(client: OpenProjectClient, project_id: str) -> None:
    """List members of a project with their roles."""
    try:
        elements = client.get_paginated(f"/projects/{project_id}/memberships")
        result = []
        for m in elements:
            links = m.get("_links", {})
            roles_raw = links.get("roles", [])
            roles = [r.get("title") for r in roles_raw] if isinstance(roles_raw, list) else []
            result.append({
                "id": m.get("id"),
                "user": links.get("principal", {}).get("title"),
                "roles": roles,
                "created_at": m.get("createdAt"),
            })
        click.echo(json.dumps(result, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))
