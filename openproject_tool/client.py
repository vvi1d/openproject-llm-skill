"""HTTP client for OpenProject API v3."""

import time
from typing import Any

import httpx

from .config import Config


class OpenProjectError(Exception):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


class OpenProjectClient:
    def __init__(self, config: Config, timeout: float = 30.0):
        self._config = config
        self._timeout = timeout
        self._client = httpx.Client(
            base_url=config.base_url,
            auth=config.auth,
            headers={"Content-Type": "application/json"},
            timeout=timeout,
        )

    def _request(
        self,
        method: str,
        path: str,
        params: dict | None = None,
        json: dict | None = None,
        retries: int = 3,
    ) -> Any:
        delay = 1.0
        for attempt in range(retries + 1):
            try:
                resp = self._client.request(method, path, params=params, json=json)
                if resp.status_code == 429:
                    retry_after = float(resp.headers.get("Retry-After", delay))
                    time.sleep(retry_after)
                    delay *= 2
                    continue
                if resp.status_code >= 400:
                    try:
                        detail = resp.json().get("message", resp.text)
                    except Exception:
                        detail = resp.text
                    raise OpenProjectError(detail, status_code=resp.status_code)
                if resp.status_code == 204:
                    return None
                return resp.json()
            except httpx.RequestError as exc:
                if attempt == retries:
                    raise OpenProjectError(f"Request failed: {exc}") from exc
                time.sleep(delay)
                delay *= 2
        raise OpenProjectError("Max retries exceeded")

    def get(self, path: str, params: dict | None = None) -> Any:
        return self._request("GET", path, params=params)

    def post(self, path: str, json: dict | None = None) -> Any:
        return self._request("POST", path, json=json)

    def patch(self, path: str, json: dict | None = None) -> Any:
        return self._request("PATCH", path, json=json)

    def delete(self, path: str) -> None:
        self._request("DELETE", path)

    def close(self) -> None:
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    # ------------------------------------------------------------------ #
    # Projects                                                             #
    # ------------------------------------------------------------------ #

    def list_projects(self, page_size: int = 50) -> list[dict]:
        data = self.get("/projects", params={"pageSize": page_size, "sortBy": '[["name","asc"]]'})
        return data.get("_embedded", {}).get("elements", [])

    def get_project(self, project_id: int | str) -> dict:
        return self.get(f"/projects/{project_id}")

    # ------------------------------------------------------------------ #
    # Work Packages                                                        #
    # ------------------------------------------------------------------ #

    def list_work_packages(
        self,
        project_id: int | str | None = None,
        filters: list | None = None,
        page_size: int = 50,
        sort_by: str = '[["updatedAt","desc"]]',
    ) -> list[dict]:
        params: dict = {"pageSize": page_size, "sortBy": sort_by}
        if filters:
            import json
            params["filters"] = json.dumps(filters)
        if project_id is not None:
            path = f"/projects/{project_id}/work_packages"
        else:
            path = "/work_packages"
        data = self.get(path, params=params)
        return data.get("_embedded", {}).get("elements", [])

    def get_work_package(self, wp_id: int | str) -> dict:
        return self.get(f"/work_packages/{wp_id}")

    def create_work_package(self, project_id: int | str, payload: dict) -> dict:
        return self.post(f"/projects/{project_id}/work_packages", json=payload)

    def update_work_package(self, wp_id: int | str, payload: dict, lock_version: int) -> dict:
        payload["lockVersion"] = lock_version
        return self.patch(f"/work_packages/{wp_id}", json=payload)

    def list_comments(self, wp_id: int | str) -> list[dict]:
        data = self.get(f"/work_packages/{wp_id}/activities")
        elements = data.get("_embedded", {}).get("elements", [])
        # Only return comment-type activities
        return [e for e in elements if e.get("comment", {}).get("raw")]

    def add_comment(self, wp_id: int | str, text: str) -> dict:
        return self.post(
            f"/work_packages/{wp_id}/activities",
            json={"comment": {"raw": text}},
        )

    # ------------------------------------------------------------------ #
    # Time Entries                                                         #
    # ------------------------------------------------------------------ #

    def list_time_entries(
        self,
        project_id: int | str | None = None,
        wp_id: int | str | None = None,
        page_size: int = 50,
    ) -> list[dict]:
        filters = []
        if project_id is not None:
            filters.append({"project": {"operator": "=", "values": [str(project_id)]}})
        if wp_id is not None:
            filters.append({"workPackage": {"operator": "=", "values": [str(wp_id)]}})
        params: dict = {"pageSize": page_size, "sortBy": '[["spentOn","desc"]]'}
        if filters:
            import json
            params["filters"] = json.dumps(filters)
        data = self.get("/time_entries", params=params)
        return data.get("_embedded", {}).get("elements", [])

    def log_time(self, payload: dict) -> dict:
        return self.post("/time_entries", json=payload)

    def delete_time_entry(self, entry_id: int | str) -> None:
        self.delete(f"/time_entries/{entry_id}")

    # ------------------------------------------------------------------ #
    # Users                                                                #
    # ------------------------------------------------------------------ #

    def get_me(self) -> dict:
        return self.get("/users/me")

    def get_user(self, user_id: int | str) -> dict:
        return self.get(f"/users/{user_id}")

    def list_users(self, page_size: int = 100) -> list[dict]:
        data = self.get("/users", params={"pageSize": page_size, "status": "active"})
        return data.get("_embedded", {}).get("elements", [])

    def list_project_assignees(self, project_id: int | str) -> list[dict]:
        data = self.get(f"/projects/{project_id}/available_assignees")
        return data.get("_embedded", {}).get("elements", [])

    # ------------------------------------------------------------------ #
    # Metadata                                                             #
    # ------------------------------------------------------------------ #

    def list_statuses(self) -> list[dict]:
        data = self.get("/statuses")
        return data.get("_embedded", {}).get("elements", [])

    def list_types(self) -> list[dict]:
        data = self.get("/types")
        return data.get("_embedded", {}).get("elements", [])

    def list_priorities(self) -> list[dict]:
        data = self.get("/priorities")
        return data.get("_embedded", {}).get("elements", [])

    def list_versions(self, project_id: int | str) -> list[dict]:
        data = self.get(f"/projects/{project_id}/versions")
        return data.get("_embedded", {}).get("elements", [])
