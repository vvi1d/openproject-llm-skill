"""CLI entry point for openproject-tool."""

from __future__ import annotations

import json
import sys
from typing import Any

import click

from .client import OpenProjectClient, OpenProjectError
from .config import load_config
from .normalizer import (
    normalize_comment,
    normalize_priority,
    normalize_project,
    normalize_status,
    normalize_time_entry,
    normalize_type,
    normalize_user,
    normalize_version,
    normalize_work_package,
)


def _out(data: Any) -> None:
    click.echo(json.dumps(data, ensure_ascii=False, indent=2))


def _err(msg: str) -> None:
    click.echo(json.dumps({"error": msg}), err=True)
    sys.exit(1)


def _make_client() -> OpenProjectClient:
    try:
        cfg = load_config()
    except RuntimeError as e:
        _err(str(e))
    return OpenProjectClient(cfg)


@click.group()
def cli():
    """OpenProject CLI toolkit for Claude."""


# ------------------------------------------------------------------ #
# Connection                                                           #
# ------------------------------------------------------------------ #

@cli.command("whoami")
def whoami():
    """Show current authenticated user and connection status."""
    with _make_client() as c:
        try:
            me = c.get_me()
            _out({
                "status": "ok",
                "user": normalize_user(me),
                "instance": load_config().url,
            })
        except OpenProjectError as e:
            _err(str(e))


# ------------------------------------------------------------------ #
# Projects                                                             #
# ------------------------------------------------------------------ #

@cli.command("get-projects")
@click.option("--limit", default=50, show_default=True, help="Max results.")
def get_projects(limit: int):
    """List all accessible projects."""
    with _make_client() as c:
        try:
            items = c.list_projects(page_size=limit)
            _out([normalize_project(p) for p in items])
        except OpenProjectError as e:
            _err(str(e))


@cli.command("get-project")
@click.argument("project_id")
def get_project(project_id: str):
    """Get a single project by ID or identifier."""
    with _make_client() as c:
        try:
            _out(normalize_project(c.get_project(project_id)))
        except OpenProjectError as e:
            _err(str(e))


# ------------------------------------------------------------------ #
# Work Packages                                                        #
# ------------------------------------------------------------------ #

@cli.command("get-work-packages")
@click.option("--project", "project_id", default=None, help="Project ID or identifier.")
@click.option("--status", "status_name", default=None, help="Filter by status name.")
@click.option("--type", "type_name", default=None, help="Filter by type name (e.g. Task, Bug).")
@click.option("--assignee", "assignee_id", default=None, help="Filter by assignee user ID.")
@click.option("--limit", default=50, show_default=True, help="Max results.")
def get_work_packages(
    project_id: str | None,
    status_name: str | None,
    type_name: str | None,
    assignee_id: str | None,
    limit: int,
):
    """List work packages with optional filters."""
    filters = []
    if status_name:
        filters.append({"status": {"operator": "=", "values": [status_name]}})
    if type_name:
        filters.append({"type": {"operator": "=", "values": [type_name]}})
    if assignee_id:
        filters.append({"assignee": {"operator": "=", "values": [assignee_id]}})

    with _make_client() as c:
        try:
            items = c.list_work_packages(project_id=project_id, filters=filters or None, page_size=limit)
            _out([normalize_work_package(wp) for wp in items])
        except OpenProjectError as e:
            _err(str(e))


@cli.command("get-work-package")
@click.argument("wp_id")
def get_work_package(wp_id: str):
    """Get a single work package by ID."""
    with _make_client() as c:
        try:
            _out(normalize_work_package(c.get_work_package(wp_id)))
        except OpenProjectError as e:
            _err(str(e))


@cli.command("create-work-package")
@click.argument("project_id")
@click.argument("subject")
@click.option("--type-id", default=None, help="Type ID (get-types to list).")
@click.option("--status-id", default=None, help="Status ID (get-statuses to list).")
@click.option("--priority-id", default=None, help="Priority ID (get-priorities to list).")
@click.option("--assignee-id", default=None, help="Assignee user ID.")
@click.option("--description", default=None, help="Work package description (plain text).")
@click.option("--start-date", default=None, help="Start date YYYY-MM-DD.")
@click.option("--due-date", default=None, help="Due date YYYY-MM-DD.")
@click.option("--story-points", default=None, type=int, help="Story points.")
def create_work_package(
    project_id: str,
    subject: str,
    type_id: str | None,
    status_id: str | None,
    priority_id: str | None,
    assignee_id: str | None,
    description: str | None,
    start_date: str | None,
    due_date: str | None,
    story_points: int | None,
):
    """Create a new work package in PROJECT_ID with SUBJECT."""
    links: dict = {}
    if type_id:
        links["type"] = {"href": f"/api/v3/types/{type_id}"}
    if status_id:
        links["status"] = {"href": f"/api/v3/statuses/{status_id}"}
    if priority_id:
        links["priority"] = {"href": f"/api/v3/priorities/{priority_id}"}
    if assignee_id:
        links["assignee"] = {"href": f"/api/v3/users/{assignee_id}"}

    payload: dict = {"subject": subject}
    if description:
        payload["description"] = {"format": "markdown", "raw": description}
    if start_date:
        payload["startDate"] = start_date
    if due_date:
        payload["dueDate"] = due_date
    if story_points is not None:
        payload["storyPoints"] = story_points
    if links:
        payload["_links"] = links

    with _make_client() as c:
        try:
            result = c.create_work_package(project_id, payload)
            _out(normalize_work_package(result))
        except OpenProjectError as e:
            _err(str(e))


@cli.command("update-work-package")
@click.argument("wp_id")
@click.option("--subject", default=None, help="New subject.")
@click.option("--status-id", default=None, help="New status ID.")
@click.option("--assignee-id", default=None, help="New assignee user ID.")
@click.option("--priority-id", default=None, help="New priority ID.")
@click.option("--due-date", default=None, help="New due date YYYY-MM-DD.")
@click.option("--start-date", default=None, help="New start date YYYY-MM-DD.")
@click.option("--story-points", default=None, type=int, help="Story points.")
@click.option("--percent-done", default=None, type=int, help="Completion percentage 0-100.")
@click.option("--description", default=None, help="New description (plain text).")
def update_work_package(
    wp_id: str,
    subject: str | None,
    status_id: str | None,
    assignee_id: str | None,
    priority_id: str | None,
    due_date: str | None,
    start_date: str | None,
    story_points: int | None,
    percent_done: int | None,
    description: str | None,
):
    """Update fields of an existing work package."""
    with _make_client() as c:
        try:
            wp = c.get_work_package(wp_id)
            lock_version = wp.get("lockVersion", 0)

            links: dict = {}
            payload: dict = {}

            if subject:
                payload["subject"] = subject
            if description:
                payload["description"] = {"format": "markdown", "raw": description}
            if due_date:
                payload["dueDate"] = due_date
            if start_date:
                payload["startDate"] = start_date
            if story_points is not None:
                payload["storyPoints"] = story_points
            if percent_done is not None:
                payload["percentageDone"] = percent_done
            if status_id:
                links["status"] = {"href": f"/api/v3/statuses/{status_id}"}
            if assignee_id:
                links["assignee"] = {"href": f"/api/v3/users/{assignee_id}"}
            if priority_id:
                links["priority"] = {"href": f"/api/v3/priorities/{priority_id}"}
            if links:
                payload["_links"] = links

            if not payload:
                _err("No fields to update provided.")

            result = c.update_work_package(wp_id, payload, lock_version)
            _out(normalize_work_package(result))
        except OpenProjectError as e:
            _err(str(e))


@cli.command("get-comments")
@click.argument("wp_id")
def get_comments(wp_id: str):
    """List comments on a work package."""
    with _make_client() as c:
        try:
            items = c.list_comments(wp_id)
            _out([normalize_comment(cm) for cm in items])
        except OpenProjectError as e:
            _err(str(e))


@cli.command("add-comment")
@click.argument("wp_id")
@click.argument("text")
def add_comment(wp_id: str, text: str):
    """Add a comment to a work package."""
    with _make_client() as c:
        try:
            result = c.add_comment(wp_id, text)
            _out(normalize_comment(result))
        except OpenProjectError as e:
            _err(str(e))


# ------------------------------------------------------------------ #
# Time Entries                                                         #
# ------------------------------------------------------------------ #

@cli.command("get-time-entries")
@click.option("--project", "project_id", default=None, help="Filter by project ID.")
@click.option("--wp", "wp_id", default=None, help="Filter by work package ID.")
@click.option("--limit", default=50, show_default=True, help="Max results.")
def get_time_entries(project_id: str | None, wp_id: str | None, limit: int):
    """List time entries, optionally filtered by project or work package."""
    with _make_client() as c:
        try:
            items = c.list_time_entries(project_id=project_id, wp_id=wp_id, page_size=limit)
            _out([normalize_time_entry(t) for t in items])
        except OpenProjectError as e:
            _err(str(e))


@cli.command("log-time")
@click.argument("wp_id")
@click.argument("hours", type=float)
@click.option("--date", "spent_on", default=None, help="Date YYYY-MM-DD (defaults to today).")
@click.option("--comment", default=None, help="Comment for the time entry.")
@click.option("--activity-id", default=None, help="Activity ID (get-activities to list).")
def log_time(wp_id: str, hours: float, spent_on: str | None, comment: str | None, activity_id: str | None):
    """Log time on a work package. HOURS can be decimal (e.g. 1.5)."""
    import datetime

    if not spent_on:
        spent_on = datetime.date.today().isoformat()

    # Convert decimal hours to ISO 8601 duration (PT1H30M)
    total_minutes = int(round(hours * 60))
    h, m = divmod(total_minutes, 60)
    duration = f"PT{h}H{m}M" if m else f"PT{h}H"

    # Fetch the work package to get project link
    with _make_client() as c:
        try:
            wp = c.get_work_package(wp_id)
            project_href = wp.get("_links", {}).get("project", {}).get("href", "")

            links: dict = {
                "workPackage": {"href": f"/api/v3/work_packages/{wp_id}"},
                "project": {"href": project_href},
            }
            if activity_id:
                links["activity"] = {"href": f"/api/v3/time_entries/activities/{activity_id}"}

            payload: dict = {"hours": duration, "spentOn": spent_on, "_links": links}
            if comment:
                payload["comment"] = {"format": "plain", "raw": comment}

            result = c.log_time(payload)
            _out(normalize_time_entry(result))
        except OpenProjectError as e:
            _err(str(e))


@cli.command("delete-time-entry")
@click.argument("entry_id")
def delete_time_entry(entry_id: str):
    """Delete a time entry by ID."""
    with _make_client() as c:
        try:
            c.delete_time_entry(entry_id)
            _out({"deleted": True, "id": entry_id})
        except OpenProjectError as e:
            _err(str(e))


# ------------------------------------------------------------------ #
# Users                                                                #
# ------------------------------------------------------------------ #

@cli.command("get-me")
def get_me():
    """Show the currently authenticated user."""
    with _make_client() as c:
        try:
            _out(normalize_user(c.get_me()))
        except OpenProjectError as e:
            _err(str(e))


@cli.command("get-users")
@click.option("--limit", default=100, show_default=True, help="Max results.")
def get_users(limit: int):
    """List active users."""
    with _make_client() as c:
        try:
            items = c.list_users(page_size=limit)
            _out([normalize_user(u) for u in items])
        except OpenProjectError as e:
            _err(str(e))


@cli.command("get-assignees")
@click.argument("project_id")
def get_assignees(project_id: str):
    """List users assignable to work packages in a project."""
    with _make_client() as c:
        try:
            items = c.list_project_assignees(project_id)
            _out([normalize_user(u) for u in items])
        except OpenProjectError as e:
            _err(str(e))


# ------------------------------------------------------------------ #
# Metadata                                                             #
# ------------------------------------------------------------------ #

@cli.command("get-statuses")
def get_statuses():
    """List all work package statuses."""
    with _make_client() as c:
        try:
            items = c.list_statuses()
            from .normalizer import normalize_status
            _out([normalize_status(s) for s in items])
        except OpenProjectError as e:
            _err(str(e))


@cli.command("get-types")
def get_types():
    """List all work package types."""
    with _make_client() as c:
        try:
            items = c.list_types()
            _out([normalize_type(t) for t in items])
        except OpenProjectError as e:
            _err(str(e))


@cli.command("get-priorities")
def get_priorities():
    """List all work package priorities."""
    with _make_client() as c:
        try:
            items = c.list_priorities()
            _out([normalize_priority(p) for p in items])
        except OpenProjectError as e:
            _err(str(e))


@cli.command("get-versions")
@click.argument("project_id")
def get_versions(project_id: str):
    """List versions (sprints/milestones) for a project."""
    with _make_client() as c:
        try:
            items = c.list_versions(project_id)
            _out([normalize_version(v) for v in items])
        except OpenProjectError as e:
            _err(str(e))


def main():
    cli()


if __name__ == "__main__":
    main()
