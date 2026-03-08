"""Commands: time entries."""

from __future__ import annotations

import json
from datetime import date
from typing import Any

import click

from ..client import OpenProjectClient, APIError
from ..models import normalize_time_entry, parse_duration_input


@click.command("get-time-entries")
@click.option("--project-id", default=None, help="Filter by project ID")
@click.option("--work-package-id", default=None, help="Filter by work package ID")
@click.option("--user-id", default=None, help="Filter by user ID (use 'me' for current user)")
@click.option("--from-date", default=None, help="Start date (YYYY-MM-DD)")
@click.option("--to-date", default=None, help="End date (YYYY-MM-DD)")
@click.pass_obj
def get_time_entries(
    client: OpenProjectClient,
    project_id: str | None,
    work_package_id: str | None,
    user_id: str | None,
    from_date: str | None,
    to_date: str | None,
) -> None:
    """List time entries with optional filtering."""
    filters: list[dict] = []

    if project_id:
        filters.append({"project": {"operator": "=", "values": [project_id]}})
    if work_package_id:
        filters.append({"work_package": {"operator": "=", "values": [work_package_id]}})
    if user_id:
        val = "me" if user_id.lower() == "me" else user_id
        filters.append({"user": {"operator": "=", "values": [val]}})
    if from_date:
        filters.append({"spentOn": {"operator": ">=", "values": [from_date]}})
    if to_date:
        filters.append({"spentOn": {"operator": "<=", "values": [to_date]}})

    params: dict[str, Any] = {"filters": json.dumps(filters) if filters else "[]"}

    try:
        elements = client.get_paginated("/time_entries", params=params)
        result = [normalize_time_entry(e) for e in elements]
        click.echo(json.dumps(result, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("add-time-entry")
@click.option("--work-package-id", required=True, help="Work package ID to log time on")
@click.option("--hours", required=True, help="Duration e.g. '2h', '1h 30m', '90m', '1.5h'")
@click.option("--activity-id", required=True, help="Activity ID (get IDs via get-activities)")
@click.option("--spent-on", default=None, help="Date (YYYY-MM-DD), defaults to today")
@click.option("--comment", default=None, help="Optional comment")
@click.pass_obj
def add_time_entry(
    client: OpenProjectClient,
    work_package_id: str,
    hours: str,
    activity_id: str,
    spent_on: str | None,
    comment: str | None,
) -> None:
    """Log time on a work package."""
    try:
        iso_hours = parse_duration_input(hours)
    except ValueError as exc:
        click.echo(json.dumps({"error": True, "message": str(exc)}))
        return

    body: dict[str, Any] = {
        "hours": iso_hours,
        "spentOn": spent_on or str(date.today()),
        "_links": {
            "workPackage": {"href": f"/api/v3/work_packages/{work_package_id}"},
            "activity": {"href": f"/api/v3/time_entries/activities/{activity_id}"},
        },
    }
    if comment:
        body["comment"] = {"format": "plain", "raw": comment}

    try:
        data = client.post("/time_entries", body)
        click.echo(json.dumps(normalize_time_entry(data), ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("delete-time-entry")
@click.argument("time_entry_id")
@click.pass_obj
def delete_time_entry(client: OpenProjectClient, time_entry_id: str) -> None:
    """Delete a time entry by ID."""
    try:
        client.delete(f"/time_entries/{time_entry_id}")
        click.echo(json.dumps({"success": True, "deleted_id": time_entry_id}))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("get-activities")
@click.pass_obj
def get_activities(client: OpenProjectClient) -> None:
    """List time entry activity types (e.g. Development, Design, Meetings)."""
    try:
        data = client.get("/time_entries/activities")
        elements = data.get("_embedded", {}).get("elements", [])
        result = [
            {
                "id": a.get("id"),
                "name": a.get("name"),
                "position": a.get("position"),
                "is_default": a.get("default"),
            }
            for a in elements
        ]
        click.echo(json.dumps(result, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))
