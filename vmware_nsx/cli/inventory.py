"""Inventory commands (read-only): segments, gateways, transport zones/nodes, edge clusters."""

from __future__ import annotations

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
    inventory_app,
)
from vmware_policy import audited


def _format_values(values: object) -> str:
    """Join list-valued API fields into one table cell, or ``-`` when empty."""
    if isinstance(values, (list, tuple, set)):
        parts = [str(v) for v in values if v is not None and str(v) != ""]
        return ", ".join(parts) or "-"
    if values is None or values == "":
        return "-"
    return str(values)


def _format_subnets(subnets: object) -> str:
    """Render segment subnets as gateway (network) pairs for the table."""
    if not isinstance(subnets, list):
        return _format_values(subnets)
    parts: list[str] = []
    for subnet in subnets:
        if isinstance(subnet, dict):
            gateway = subnet.get("gateway", "")
            network = subnet.get("network", "")
            if gateway and network:
                parts.append(f"{gateway} ({network})")
            elif gateway or network:
                parts.append(str(gateway or network))
        elif subnet:
            parts.append(str(subnet))
    return ", ".join(parts) or "-"


@inventory_app.command("list-segments")
@_cli_errors
@audited("list_segments")
def inventory_list_segments(
    limit: LimitOption = 50,
    offset: OffsetOption = 0,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """List all network segments."""
    from vmware_nsx.ops.inventory import list_segments

    client, _ = cli._get_connection(target, config)
    _result = list_segments(client, limit=limit, offset=offset)
    segments = _result["items"]
    table = Table(title=f"Segments ({len(segments)})")
    table.add_column("ID", style="cyan")
    table.add_column("Display Name")
    table.add_column("Type / VLAN")
    table.add_column("Subnet")
    table.add_column("Admin State")
    table.add_column("Ports", justify="right")
    for s in segments:
        state_style = "green" if s["admin_state"] == "UP" else "red"
        segment_type = s.get("type", "-")
        vlan_ids = _format_values(s.get("vlan_ids"))
        if vlan_ids != "-":
            segment_type = f"{segment_type} (VLAN {vlan_ids})"
        table.add_row(
            s["id"],
            s["display_name"],
            escape(str(segment_type)),
            escape(_format_subnets(s.get("subnet"))),
            f"[{state_style}]{s['admin_state']}[/]",
            str(s.get("port_count", "-")),
        )
    console.print(table)
    print_next_page(_result)


@inventory_app.command("get-segment")
@_cli_errors
@audited("get_segment")
def inventory_get_segment(
    segment_id: str,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """Get detailed info for a specific segment."""
    from vmware_nsx.ops.inventory import get_segment

    client, _ = cli._get_connection(target, config)
    info = get_segment(client, segment_id)
    for k, v in info.items():
        console.print(f"  [cyan]{k}:[/] {v}")


@inventory_app.command("list-tier0s")
@_cli_errors
@audited("list_tier0_gateways")
def inventory_list_tier0s(
    limit: LimitOption = 50,
    offset: OffsetOption = 0,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """List all Tier-0 gateways."""
    from vmware_nsx.ops.inventory import list_tier0_gateways

    client, _ = cli._get_connection(target, config)
    _result = list_tier0_gateways(client, limit=limit, offset=offset)
    gateways = _result["items"]
    table = Table(title=f"Tier-0 Gateways ({len(gateways)})")
    table.add_column("ID", style="cyan")
    table.add_column("Display Name")
    table.add_column("HA Mode")
    table.add_column("Transit Subnets")
    for gw in gateways:
        table.add_row(
            gw["id"],
            gw["display_name"],
            gw.get("ha_mode", "-"),
            escape(_format_values(gw.get("transit_subnets"))),
        )
    console.print(table)
    print_next_page(_result)


@inventory_app.command("get-tier0")
@_cli_errors
@audited("get_tier0_gateway")
def inventory_get_tier0(
    tier0_id: str,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """Get detailed info for a Tier-0 gateway."""
    from vmware_nsx.ops.inventory import get_tier0_gateway

    client, _ = cli._get_connection(target, config)
    info = get_tier0_gateway(client, tier0_id)
    for k, v in info.items():
        console.print(f"  [cyan]{k}:[/] {v}")


@inventory_app.command("list-tier1s")
@_cli_errors
@audited("list_tier1_gateways")
def inventory_list_tier1s(
    limit: LimitOption = 50,
    offset: OffsetOption = 0,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """List all Tier-1 gateways."""
    from vmware_nsx.ops.inventory import list_tier1_gateways

    client, _ = cli._get_connection(target, config)
    _result = list_tier1_gateways(client, limit=limit, offset=offset)
    gateways = _result["items"]
    table = Table(title=f"Tier-1 Gateways ({len(gateways)})")
    table.add_column("ID", style="cyan")
    table.add_column("Display Name")
    table.add_column("Tier-0 Path")
    table.add_column("Route Advertisement")
    for gw in gateways:
        table.add_row(gw["id"], gw["display_name"], gw.get("tier0_path", "-"), gw.get("route_advertisement", "-"))
    console.print(table)
    print_next_page(_result)


@inventory_app.command("get-tier1")
@_cli_errors
@audited("get_tier1_gateway")
def inventory_get_tier1(
    tier1_id: str,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """Get detailed info for a Tier-1 gateway."""
    from vmware_nsx.ops.inventory import get_tier1_gateway

    client, _ = cli._get_connection(target, config)
    info = get_tier1_gateway(client, tier1_id)
    for k, v in info.items():
        console.print(f"  [cyan]{k}:[/] {v}")


@inventory_app.command("list-transport-zones")
@_cli_errors
@audited("list_transport_zones")
def inventory_list_transport_zones(
    limit: LimitOption = 50,
    offset: OffsetOption = 0,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """List all transport zones."""
    from vmware_nsx.ops.inventory import list_transport_zones

    client, _ = cli._get_connection(target, config)
    _result = list_transport_zones(client, limit=limit, offset=offset)
    zones = _result["items"]
    table = Table(title=f"Transport Zones ({len(zones)})")
    table.add_column("ID", style="cyan")
    table.add_column("Display Name")
    table.add_column("Type")
    for z in zones:
        table.add_row(z["id"], z["display_name"], z["transport_type"])
    console.print(table)
    print_next_page(_result)


@inventory_app.command("list-transport-nodes")
@_cli_errors
@audited("list_transport_nodes")
def inventory_list_transport_nodes(
    limit: LimitOption = 50,
    offset: OffsetOption = 0,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """List all transport nodes."""
    from vmware_nsx.ops.inventory import list_transport_nodes

    client, _ = cli._get_connection(target, config)
    _result = list_transport_nodes(client, limit=limit, offset=offset)
    nodes = _result["items"]
    table = Table(title=f"Transport Nodes ({len(nodes)})")
    table.add_column("ID", style="cyan")
    table.add_column("Display Name")
    table.add_column("Node Type")
    table.add_column("Status")
    for n in nodes:
        raw_status = str(n.get("status") or "").strip()
        status = raw_status if raw_status and raw_status.upper() != "UNKNOWN" else "n/a"
        style = "green" if status.upper() == "UP" else "red" if status.upper() == "DOWN" else "yellow"
        table.add_row(n["id"], n["display_name"], n.get("node_type", "-"), f"[{style}]{escape(status)}[/]")
    console.print(table)
    print_next_page(_result)


@inventory_app.command("list-edge-clusters")
@_cli_errors
@audited("list_edge_clusters")
def inventory_list_edge_clusters(
    limit: LimitOption = 50,
    offset: OffsetOption = 0,
    target: TargetOption = None,
    config: ConfigOption = None,
) -> None:
    """List all edge clusters."""
    from vmware_nsx.ops.inventory import list_edge_clusters

    client, _ = cli._get_connection(target, config)
    _result = list_edge_clusters(client, limit=limit, offset=offset)
    clusters = _result["items"]
    table = Table(title=f"Edge Clusters ({len(clusters)})")
    table.add_column("ID", style="cyan")
    table.add_column("Display Name")
    table.add_column("Members", justify="right")
    table.add_column("Deployment Type")
    for c in clusters:
        table.add_row(c["id"], c["display_name"], str(c.get("member_count", "-")), c.get("deployment_type", "-"))
    console.print(table)
    print_next_page(_result)
