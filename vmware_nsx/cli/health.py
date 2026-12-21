"""Health commands (read-only): alarms, transport node / edge cluster / manager status."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated

import typer
from rich.markup import escape
from rich.table import Table

from vmware_nsx import cli
from vmware_nsx.cli._base import (
    ConfigOption,
    LimitOption,
    OffsetOption,
    TargetOption,
    _cli_errors,
    console,
    print_next_page,
    health_app,
)
from vmware_policy import audited


def _cell(value: object) -> str:
    """Escape free text before passing it to Rich table markup."""
    if value is None or value == "":
        return "-"
    return escape(str(value))


def _format_alarm_time(value: object) -> str:
    """Render NSX epoch-millisecond timestamps as local readable time."""
    if isinstance(value, bool) or value is None:
        return "-"
    if isinstance(value, (int, float)):
        try:
            return datetime.fromtimestamp(value / 1000).strftime("%Y-%m-%d %H:%M:%S")
        except (OSError, OverflowError, ValueError):
            return str(value)
    text = str(value).strip()
    return text or "-"


@health_app.command("alarms")
@_cli_errors
@audited("list_nsx_alarms")
def health_alarms(
    severity: Annotated[
        str,
        typer.Option(
            "--severity",
            help="Severity filter, exact match (not 'and above'): LOW, MEDIUM, HIGH, CRITICAL",
        ),
    ] = "MEDIUM",
    limit: LimitOption = 1000,
    offset: OffsetOption = 0,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """Show active NSX alarms at one severity (exact match)."""
    from vmware_nsx.ops.health import list_alarms

    client, _ = cli._get_connection(target, config)
    _result = list_alarms(client, severity=severity, limit=limit, offset=offset)
    alarms = _result["items"]
    if not alarms:
        console.print(f"[green]No active {severity.upper()} alarms.[/]")
        return
    table = Table(title=f"NSX Alarms ({len(alarms)})")
    table.add_column("Severity")
    table.add_column("Feature")
    table.add_column("Description")
    table.add_column("Entity")
    table.add_column("Time")
    for a in alarms:
        sev = str(a.get("severity") or "UNKNOWN")
        sev_style = "red" if sev == "CRITICAL" else "yellow" if sev == "WARNING" else "white"
        table.add_row(
            f"[{sev_style}]{_cell(sev)}[/]",
            _cell(a.get("feature_name", "-")),
            _cell(a.get("description", "-")),
            _cell(a.get("entity_id", "-")),
            _cell(_format_alarm_time(a.get("last_reported_time", "-"))),
        )
    console.print(table)
    print_next_page(_result)


@health_app.command("transport-node-status")
@_cli_errors
@audited("get_transport_node_status")
def health_transport_node_status(
    node_id: str,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """Check status of a specific transport node."""
    from vmware_nsx.ops.health import get_transport_node_status

    client, _ = cli._get_connection(target, config)
    status = get_transport_node_status(client, node_id)
    for k, v in status.items():
        console.print(f"  [cyan]{k}:[/] {v}")


@health_app.command("edge-cluster-status")
@_cli_errors
@audited("get_edge_cluster_status")
def health_edge_cluster_status(
    cluster_id: str,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """Check status of an edge cluster."""
    from vmware_nsx.ops.health import get_edge_cluster_status

    client, _ = cli._get_connection(target, config)
    status = get_edge_cluster_status(client, cluster_id)
    for k, v in status.items():
        console.print(f"  [cyan]{k}:[/] {v}")


@health_app.command("manager-status")
@_cli_errors
@audited("get_nsx_manager_status")
def health_manager_status(
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """Show NSX Manager cluster status."""
    from vmware_nsx.ops.health import get_manager_status

    client, _ = cli._get_connection(target, config)
    status = get_manager_status(client)
    for k, v in status.items():
        console.print(f"  [cyan]{k}:[/] {v}")
