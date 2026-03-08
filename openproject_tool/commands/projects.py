"""Commands: projects."""

from __future__ import annotations

import json
from typing import Any

import click

from ..client import OpenProjectClient, APIError
from ..models import normalize_project, normalize_version, normalize_status


@click.command("get-projects")
@click.option("--filter", "filter_str", default=None, help="JSON filter array, e.g. '[{\"status\":{\"operator\":\"=\",\"values\":[\"on_track\"]}}]'")
@click.option("--sort-by", default=None, help="JSON sort array, e.g. '[[\"name\",\"asc\"]]'")
@click.pass_obj
def get_projects(client: OpenProjectClient, filter_str: str | None, sort_by: str | None) -> None:
    """List all projects accessible to the authenticated user."""
    params: dict[str, Any] = {}
    if filter_str:
        params["filters"] = filter_str
    if sort_by:
        params["sortBy"] = sort_by

    try:
        elements = client.get_paginated("/projects", params=params)
        result = [normalize_project(p) for p in elements]
        click.echo(json.dumps(result, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("get-project")
@click.argument("project_id")
@click.pass_obj
def get_project(client: OpenProjectClient, project_id: str) -> None:
    """Get a single project by ID or identifier."""
    try:
        data = client.get(f"/projects/{project_id}")
        click.echo(json.dumps(normalize_project(data), ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("get-versions")
@click.argument("project_id")
@click.pass_obj
def get_versions(client: OpenProjectClient, project_id: str) -> None:
    """List versions (sprints/milestones) for a project."""
    try:
        data = client.get(f"/projects/{project_id}/versions")
        elements = data.get("_embedded", {}).get("elements", [])
        result = [normalize_version(v) for v in elements]
        click.echo(json.dumps(result, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("get-statuses")
@click.pass_obj
def get_statuses(client: OpenProjectClient) -> None:
    """List all work package statuses."""
    try:
        data = client.get("/statuses")
        elements = data.get("_embedded", {}).get("elements", [])
        result = [normalize_status(s) for s in elements]
        click.echo(json.dumps(result, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("get-types")
@click.option("--project-id", default=None, help="Filter types for a specific project")
@click.pass_obj
def get_types(client: OpenProjectClient, project_id: str | None) -> None:
    """List work package types (Bug, Feature, Task, etc.)."""
    try:
        path = f"/projects/{project_id}/types" if project_id else "/types"
        data = client.get(path)
        elements = data.get("_embedded", {}).get("elements", [])
        result = [{"id": t.get("id"), "name": t.get("name"), "color": t.get("color")} for t in elements]
        click.echo(json.dumps(result, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("get-priorities")
@click.pass_obj
def get_priorities(client: OpenProjectClient) -> None:
    """List work package priorities."""
    try:
        data = client.get("/priorities")
        elements = data.get("_embedded", {}).get("elements", [])
        result = [{"id": p.get("id"), "name": p.get("name"), "color": p.get("color"), "is_default": p.get("isDefault")} for p in elements]
        click.echo(json.dumps(result, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))
