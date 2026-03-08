"""Main CLI entry point for openproject-tool."""

from __future__ import annotations

import json
import sys

import click

from .client import OpenProjectClient
from .config import load_config, ConfigError
from .commands.projects import (
    get_projects,
    get_project,
    get_versions,
    get_statuses,
    get_types,
    get_priorities,
)
from .commands.work_packages import (
    get_work_packages,
    get_work_package,
    create_work_package,
    update_work_package,
    get_comments,
    add_comment,
)
from .commands.time_entries import (
    get_time_entries,
    add_time_entry,
    delete_time_entry,
    get_activities,
)
from .commands.users import whoami, get_users, get_members


@click.group()
@click.version_option()
@click.pass_context
def cli(ctx: click.Context) -> None:
    """OpenProject Tool — compact CLI for OpenProject API.

    Compresses verbose HATEOAS responses into lean JSON optimized for
    LLM consumption. Authenticate via OPENPROJECT_BASE_URL and
    OPENPROJECT_API_KEY environment variables (or a .env file).

    \b
    Quick start:
      export OPENPROJECT_BASE_URL=https://your-instance.openproject.com
      export OPENPROJECT_API_KEY=your-personal-access-token
      openproject-tool whoami
    """
    ctx.ensure_object(dict)
    try:
        config = load_config()
    except ConfigError as exc:
        click.echo(json.dumps({"error": True, "message": str(exc)}), err=True)
        sys.exit(1)

    ctx.obj = OpenProjectClient(config)
    ctx.call_on_close(ctx.obj.close)


# Register all commands
cli.add_command(whoami)

# Projects
cli.add_command(get_projects)
cli.add_command(get_project)
cli.add_command(get_versions)
cli.add_command(get_statuses)
cli.add_command(get_types)
cli.add_command(get_priorities)

# Work packages
cli.add_command(get_work_packages)
cli.add_command(get_work_package)
cli.add_command(create_work_package)
cli.add_command(update_work_package)
cli.add_command(get_comments)
cli.add_command(add_comment)

# Time entries
cli.add_command(get_time_entries)
cli.add_command(add_time_entry)
cli.add_command(delete_time_entry)
cli.add_command(get_activities)

# Users
cli.add_command(get_users)
cli.add_command(get_members)


if __name__ == "__main__":
    cli()
