"""Response normalization — strips HATEOAS noise into compact dicts for LLM consumption."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any


# ------------------------------------------------------------------ #
# Helpers
# ------------------------------------------------------------------ #

def _fmt_dt(iso: str | None) -> str | None:
    """Convert ISO 8601 datetime to 'YYYY-MM-DD HH:MM UTC'."""
    if not iso:
        return None
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        dt = dt.astimezone(timezone.utc)
        return dt.strftime("%Y-%m-%d %H:%M UTC")
    except Exception:
        return iso


def _link_title(links: dict, key: str) -> str | None:
    entry = links.get(key)
    if not entry:
        return None
    if isinstance(entry, list):
        return [e.get("title") for e in entry] or None
    return entry.get("title")


def _link_href(links: dict, key: str) -> str | None:
    entry = links.get(key)
    if not entry or isinstance(entry, list):
        return None
    return entry.get("href")


def _parse_iso_duration(duration: str | None) -> str | None:
    """Convert ISO 8601 duration (PT8H30M) to human-readable '8h 30m'."""
    if not duration:
        return None
    try:
        import isodate
        td = isodate.parse_duration(duration)
        total_minutes = int(td.total_seconds() // 60)
        hours, mins = divmod(total_minutes, 60)
        if hours and mins:
            return f"{hours}h {mins}m"
        if hours:
            return f"{hours}h"
        return f"{mins}m"
    except Exception:
        return duration


def _raw_text(obj: Any) -> str | None:
    if not obj:
        return None
    if isinstance(obj, dict):
        return obj.get("raw") or obj.get("html") or None
    return str(obj) if obj else None


# ------------------------------------------------------------------ #
# Normalizers
# ------------------------------------------------------------------ #

def normalize_user(user: dict) -> dict:
    if not user:
        return {}
    links = user.get("_links", {})
    return {
        "id": user.get("id"),
        "name": user.get("name"),
        "login": user.get("login"),
        "email": user.get("email"),
        "status": user.get("status"),
        "created_at": _fmt_dt(user.get("createdAt")),
    }


def normalize_project(project: dict) -> dict:
    if not project:
        return {}
    links = project.get("_links", {})
    return {
        "id": project.get("id"),
        "name": project.get("name"),
        "identifier": project.get("identifier"),
        "description": _raw_text(project.get("description")),
        "status": project.get("status", {}).get("code") if isinstance(project.get("status"), dict) else project.get("active"),
        "public": project.get("public"),
        "parent": _link_title(links, "parent"),
        "created_at": _fmt_dt(project.get("createdAt")),
        "updated_at": _fmt_dt(project.get("updatedAt")),
    }


def normalize_work_package(wp: dict) -> dict:
    if not wp:
        return {}
    links = wp.get("_links", {})
    return {
        "id": wp.get("id"),
        "subject": wp.get("subject"),
        "type": _link_title(links, "type"),
        "status": _link_title(links, "status"),
        "priority": _link_title(links, "priority"),
        "assignee": _link_title(links, "assignee"),
        "responsible": _link_title(links, "responsible"),
        "project": _link_title(links, "project"),
        "version": _link_title(links, "version"),
        "category": _link_title(links, "category"),
        "parent": _link_title(links, "parent"),
        "description": _raw_text(wp.get("description")),
        "start_date": wp.get("startDate"),
        "due_date": wp.get("dueDate"),
        "estimated_time": _parse_iso_duration(wp.get("estimatedTime")),
        "spent_time": _parse_iso_duration(wp.get("spentTime")),
        "remaining_time": _parse_iso_duration(wp.get("remainingTime")),
        "percentage_done": wp.get("percentageDone"),
        "story_points": wp.get("storyPoints"),
        "created_at": _fmt_dt(wp.get("createdAt")),
        "updated_at": _fmt_dt(wp.get("updatedAt")),
    }


def normalize_activity(activity: dict) -> dict:
    if not activity:
        return {}
    links = activity.get("_links", {})
    details = activity.get("details", [])
    comment = _raw_text(activity.get("comment"))
    return {
        "id": activity.get("id"),
        "type": activity.get("version"),
        "user": _link_title(links, "user"),
        "comment": comment,
        "changes": [
            {"attribute": d.get("attribute"), "from": d.get("oldValue"), "to": d.get("newValue")}
            for d in details
            if d.get("attribute")
        ] if details else [],
        "created_at": _fmt_dt(activity.get("createdAt")),
    }


def normalize_time_entry(entry: dict) -> dict:
    if not entry:
        return {}
    links = entry.get("_links", {})
    return {
        "id": entry.get("id"),
        "hours": _parse_iso_duration(entry.get("hours")),
        "hours_raw": entry.get("hours"),
        "spent_on": entry.get("spentOn"),
        "comment": _raw_text(entry.get("comment")),
        "activity": _link_title(links, "activity"),
        "user": _link_title(links, "user"),
        "project": _link_title(links, "project"),
        "work_package": _link_title(links, "workPackage"),
        "created_at": _fmt_dt(entry.get("createdAt")),
        "updated_at": _fmt_dt(entry.get("updatedAt")),
    }


def normalize_version(version: dict) -> dict:
    if not version:
        return {}
    links = version.get("_links", {})
    return {
        "id": version.get("id"),
        "name": version.get("name"),
        "description": _raw_text(version.get("description")),
        "status": version.get("status"),
        "sharing": version.get("sharing"),
        "start_date": version.get("startDate"),
        "end_date": version.get("endDate"),
        "project": _link_title(links, "definingProject"),
        "created_at": _fmt_dt(version.get("createdAt")),
        "updated_at": _fmt_dt(version.get("updatedAt")),
    }


def normalize_status(status: dict) -> dict:
    if not status:
        return {}
    return {
        "id": status.get("id"),
        "name": status.get("name"),
        "color": status.get("color"),
        "default_done_ratio": status.get("defaultDoneRatio"),
        "is_closed": status.get("isClosed"),
        "is_default": status.get("isDefault"),
        "is_readonly": status.get("isReadonly"),
    }


def parse_duration_input(value: str) -> str:
    """Convert '2h 30m', '45m', '1.5h' etc. to ISO 8601 duration (PT2H30M)."""
    value = value.strip().lower()
    hours = 0.0
    minutes = 0.0

    h_match = re.search(r"(\d+(?:\.\d+)?)\s*h", value)
    m_match = re.search(r"(\d+)\s*m", value)

    if h_match:
        hours = float(h_match.group(1))
    if m_match:
        minutes = float(m_match.group(1))

    if not h_match and not m_match:
        # try plain number as hours
        try:
            hours = float(value)
        except ValueError:
            raise ValueError(f"Cannot parse duration: '{value}'. Use formats like '2h', '90m', '1h 30m', '1.5h'")

    total_minutes = int(hours * 60 + minutes)
    h, m = divmod(total_minutes, 60)
    if h and m:
        return f"PT{h}H{m}M"
    if h:
        return f"PT{h}H"
    return f"PT{m}M"
