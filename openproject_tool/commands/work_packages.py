"""Commands: work packages."""

from __future__ import annotations

import json
from typing import Any

import click

from ..client import OpenProjectClient, APIError
from ..models import normalize_work_package, normalize_activity


@click.command("get-work-packages")
@click.option("--project-id", default=None, help="Limit to a specific project (ID or identifier)")
@click.option("--status", default=None, help="Filter by status name or ID")
@click.option("--assignee", default=None, help="Filter by assignee user ID (use 'me' for current user)")
@click.option("--type", "wp_type", default=None, help="Filter by type name")
@click.option("--version", default=None, help="Filter by version/sprint name or ID")
@click.option("--filter", "filter_str", default=None, help="Raw JSON filter array")
@click.option("--sort-by", default=None, help="JSON sort array, e.g. '[[\"updatedAt\",\"desc\"]]'")
@click.option("--page-size", default=50, show_default=True, help="Results per page (max 100)")
@click.pass_obj
def get_work_packages(
    client: OpenProjectClient,
    project_id: str | None,
    status: str | None,
    assignee: str | None,
    wp_type: str | None,
    version: str | None,
    filter_str: str | None,
    sort_by: str | None,
    page_size: int,
) -> None:
    """List work packages with optional filtering."""
    filters: list[dict] = []

    if filter_str:
        try:
            filters = json.loads(filter_str)
        except json.JSONDecodeError as exc:
            click.echo(json.dumps({"error": True, "message": f"Invalid JSON filter: {exc}"}))
            return

    if status:
        filters.append({"status": {"operator": "=", "values": [status]}})
    if assignee:
        val = "me" if assignee.lower() == "me" else assignee
        filters.append({"assignee": {"operator": "=", "values": [val]}})
    if wp_type:
        filters.append({"type": {"operator": "=", "values": [wp_type]}})
    if version:
        filters.append({"version": {"operator": "=", "values": [version]}})

    params: dict[str, Any] = {
        "pageSize": min(page_size, 100),
        "filters": json.dumps(filters) if filters else "[]",
    }
    if sort_by:
        params["sortBy"] = sort_by

    try:
        path = f"/projects/{project_id}/work_packages" if project_id else "/work_packages"
        elements = client.get_paginated(path, params=params)
        result = [normalize_work_package(wp) for wp in elements]
        click.echo(json.dumps(result, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("get-work-package")
@click.argument("work_package_id")
@click.pass_obj
def get_work_package(client: OpenProjectClient, work_package_id: str) -> None:
    """Get a single work package by ID."""
    try:
        data = client.get(f"/work_packages/{work_package_id}")
        click.echo(json.dumps(normalize_work_package(data), ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("create-work-package")
@click.option("--project-id", required=True, help="Project ID or identifier")
@click.option("--subject", required=True, help="Work package title")
@click.option("--type-id", default=None, help="Type ID (get IDs via get-types)")
@click.option("--status-id", default=None, help="Status ID (get IDs via get-statuses)")
@click.option("--assignee-id", default=None, help="Assignee user ID")
@click.option("--priority-id", default=None, help="Priority ID (get IDs via get-priorities)")
@click.option("--description", default=None, help="Work package description (plain text)")
@click.option("--start-date", default=None, help="Start date (YYYY-MM-DD)")
@click.option("--due-date", default=None, help="Due date (YYYY-MM-DD)")
@click.option("--estimated-hours", default=None, help="Estimated time e.g. '4h', '1h 30m'")
@click.option("--version-id", default=None, help="Version/sprint ID")
@click.option("--parent-id", default=None, help="Parent work package ID")
@click.pass_obj
def create_work_package(
    client: OpenProjectClient,
    project_id: str,
    subject: str,
    type_id: str | None,
    status_id: str | None,
    assignee_id: str | None,
    priority_id: str | None,
    description: str | None,
    start_date: str | None,
    due_date: str | None,
    estimated_hours: str | None,
    version_id: str | None,
    parent_id: str | None,
) -> None:
    """Create a new work package."""
    from ..models import parse_duration_input

    api_root = client._config.api_root

    body: dict[str, Any] = {"subject": subject, "_links": {}}

    body["_links"]["project"] = {"href": f"/api/v3/projects/{project_id}"}

    if type_id:
        body["_links"]["type"] = {"href": f"/api/v3/types/{type_id}"}
    if status_id:
        body["_links"]["status"] = {"href": f"/api/v3/statuses/{status_id}"}
    if assignee_id:
        body["_links"]["assignee"] = {"href": f"/api/v3/users/{assignee_id}"}
    if priority_id:
        body["_links"]["priority"] = {"href": f"/api/v3/priorities/{priority_id}"}
    if version_id:
        body["_links"]["version"] = {"href": f"/api/v3/versions/{version_id}"}
    if parent_id:
        body["_links"]["parent"] = {"href": f"/api/v3/work_packages/{parent_id}"}
    if description:
        body["description"] = {"format": "markdown", "raw": description}
    if start_date:
        body["startDate"] = start_date
    if due_date:
        body["dueDate"] = due_date
    if estimated_hours:
        try:
            body["estimatedTime"] = parse_duration_input(estimated_hours)
        except ValueError as exc:
            click.echo(json.dumps({"error": True, "message": str(exc)}))
            return

    try:
        data = client.post("/work_packages", body)
        click.echo(json.dumps(normalize_work_package(data), ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("update-work-package")
@click.argument("work_package_id")
@click.option("--subject", default=None, help="New title")
@click.option("--status-id", default=None, help="New status ID")
@click.option("--assignee-id", default=None, help="New assignee user ID")
@click.option("--priority-id", default=None, help="New priority ID")
@click.option("--description", default=None, help="New description (plain text)")
@click.option("--start-date", default=None, help="New start date (YYYY-MM-DD)")
@click.option("--due-date", default=None, help="New due date (YYYY-MM-DD)")
@click.option("--estimated-hours", default=None, help="New estimated time e.g. '4h'")
@click.option("--percentage-done", default=None, type=int, help="Progress percentage (0-100)")
@click.option("--version-id", default=None, help="New version/sprint ID")
@click.pass_obj
def update_work_package(
    client: OpenProjectClient,
    work_package_id: str,
    subject: str | None,
    status_id: str | None,
    assignee_id: str | None,
    priority_id: str | None,
    description: str | None,
    start_date: str | None,
    due_date: str | None,
    estimated_hours: str | None,
    percentage_done: int | None,
    version_id: str | None,
) -> None:
    """Update an existing work package (partial update)."""
    from ..models import parse_duration_input

    # Fetch current lockVersion (required for optimistic locking)
    try:
        current = client.get(f"/work_packages/{work_package_id}")
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))
        return

    body: dict[str, Any] = {
        "lockVersion": current.get("lockVersion", 0),
        "_links": {},
    }

    if subject is not None:
        body["subject"] = subject
    if description is not None:
        body["description"] = {"format": "markdown", "raw": description}
    if start_date is not None:
        body["startDate"] = start_date
    if due_date is not None:
        body["dueDate"] = due_date
    if percentage_done is not None:
        body["percentageDone"] = percentage_done
    if estimated_hours is not None:
        try:
            body["estimatedTime"] = parse_duration_input(estimated_hours)
        except ValueError as exc:
            click.echo(json.dumps({"error": True, "message": str(exc)}))
            return
    if status_id:
        body["_links"]["status"] = {"href": f"/api/v3/statuses/{status_id}"}
    if assignee_id:
        body["_links"]["assignee"] = {"href": f"/api/v3/users/{assignee_id}"}
    if priority_id:
        body["_links"]["priority"] = {"href": f"/api/v3/priorities/{priority_id}"}
    if version_id:
        body["_links"]["version"] = {"href": f"/api/v3/versions/{version_id}"}

    try:
        data = client.patch(f"/work_packages/{work_package_id}", body)
        click.echo(json.dumps(normalize_work_package(data), ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("get-comments")
@click.argument("work_package_id")
@click.option("--only-comments", is_flag=True, default=False, help="Show only comments, skip change-log entries")
@click.pass_obj
def get_comments(client: OpenProjectClient, work_package_id: str, only_comments: bool) -> None:
    """Get activity (comments and changes) for a work package."""
    try:
        data = client.get(f"/work_packages/{work_package_id}/activities")
        elements = data.get("_embedded", {}).get("elements", [])
        normalized = [normalize_activity(a) for a in elements]
        if only_comments:
            normalized = [a for a in normalized if a.get("comment")]
        click.echo(json.dumps(normalized, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))


@click.command("add-comment")
@click.argument("work_package_id")
@click.argument("comment")
@click.pass_obj
def add_comment(client: OpenProjectClient, work_package_id: str, comment: str) -> None:
    """Add a comment to a work package."""
    body = {"comment": {"format": "markdown", "raw": comment}}
    try:
        data = client.post(f"/work_packages/{work_package_id}/activities", body)
        result = normalize_activity(data)
        click.echo(json.dumps({"success": True, "activity": result}, ensure_ascii=False))
    except APIError as exc:
        click.echo(json.dumps(exc.as_dict()))
