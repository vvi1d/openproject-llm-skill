"""Response normalizers — compress verbose API payloads into compact dicts."""

from __future__ import annotations

import re
from typing import Any


def _href_id(link: Any) -> str | None:
    """Extract numeric ID from a HAL _links href."""
    if not isinstance(link, dict):
        return None
    href = link.get("href", "")
    if not href:
        return None
    m = re.search(r"/(\d+)$", href)
    return m.group(1) if m else href.split("/")[-1]


def _link_title(link: Any) -> str | None:
    if not isinstance(link, dict):
        return None
    return link.get("title") or _href_id(link)


def _iso_duration_to_hours(duration: str | None) -> str | None:
    """Convert ISO 8601 duration (PT4H30M) to human-readable (4h 30m)."""
    if not duration:
        return None
    m = re.match(r"PT?(?:(\d+)H)?(?:(\d+)M)?", duration)
    if not m:
        return duration
    hours = int(m.group(1) or 0)
    minutes = int(m.group(2) or 0)
    if hours and minutes:
        return f"{hours}h {minutes}m"
    if hours:
        return f"{hours}h"
    return f"{minutes}m"


def _fmt_date(value: str | None) -> str | None:
    """Return only the date portion of an ISO-8601 datetime."""
    if not value:
        return None
    return value[:10]


def normalize_project(p: dict) -> dict:
    links = p.get("_links", {})
    return {
        "id": p.get("id"),
        "name": p.get("name"),
        "identifier": p.get("identifier"),
        "description": (p.get("description") or {}).get("raw"),
        "status": _link_title(links.get("status")),
        "active": p.get("active"),
        "public": p.get("public"),
        "createdAt": _fmt_date(p.get("createdAt")),
        "updatedAt": _fmt_date(p.get("updatedAt")),
    }


def normalize_work_package(wp: dict) -> dict:
    links = wp.get("_links", {})
    return {
        "id": wp.get("id"),
        "subject": wp.get("subject"),
        "description": (wp.get("description") or {}).get("raw"),
        "type": _link_title(links.get("type")),
        "status": _link_title(links.get("status")),
        "priority": _link_title(links.get("priority")),
        "project": _link_title(links.get("project")),
        "projectId": _href_id(links.get("project")),
        "assignee": _link_title(links.get("assignee")),
        "assigneeId": _href_id(links.get("assignee")),
        "author": _link_title(links.get("author")),
        "version": _link_title(links.get("version")),
        "parent": _href_id(links.get("parent")),
        "percentageDone": wp.get("percentageDone"),
        "storyPoints": wp.get("storyPoints"),
        "dueDate": wp.get("dueDate"),
        "startDate": wp.get("startDate"),
        "estimatedTime": _iso_duration_to_hours(wp.get("estimatedTime")),
        "spentTime": _iso_duration_to_hours(wp.get("spentTime")),
        "createdAt": _fmt_date(wp.get("createdAt")),
        "updatedAt": _fmt_date(wp.get("updatedAt")),
        "lockVersion": wp.get("lockVersion"),
    }


def normalize_comment(c: dict) -> dict:
    links = c.get("_links", {})
    return {
        "id": c.get("id"),
        "comment": (c.get("comment") or {}).get("raw"),
        "author": _link_title(links.get("user")),
        "authorId": _href_id(links.get("user")),
        "createdAt": c.get("createdAt", "")[:16].replace("T", " "),
    }


def normalize_time_entry(t: dict) -> dict:
    links = t.get("_links", {})
    return {
        "id": t.get("id"),
        "hours": _iso_duration_to_hours(t.get("hours")),
        "spentOn": t.get("spentOn"),
        "comment": (t.get("comment") or {}).get("raw"),
        "activity": _link_title(links.get("activity")),
        "project": _link_title(links.get("project")),
        "workPackage": _link_title(links.get("workPackage")),
        "workPackageId": _href_id(links.get("workPackage")),
        "user": _link_title(links.get("user")),
        "createdAt": _fmt_date(t.get("createdAt")),
    }


def normalize_user(u: dict) -> dict:
    return {
        "id": u.get("id"),
        "login": u.get("login"),
        "name": u.get("name"),
        "email": u.get("email"),
        "status": u.get("status"),
        "admin": u.get("admin"),
    }


def normalize_status(s: dict) -> dict:
    return {"id": s.get("id"), "name": s.get("name"), "isDefault": s.get("isDefault"), "isClosed": s.get("isClosed")}


def normalize_type(t: dict) -> dict:
    return {"id": t.get("id"), "name": t.get("name"), "isDefault": t.get("isDefault")}


def normalize_priority(p: dict) -> dict:
    return {"id": p.get("id"), "name": p.get("name"), "isDefault": p.get("isDefault")}


def normalize_version(v: dict) -> dict:
    return {
        "id": v.get("id"),
        "name": v.get("name"),
        "status": v.get("status"),
        "startDate": v.get("startDate"),
        "endDate": v.get("endDate"),
    }
