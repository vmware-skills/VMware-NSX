"""Regression tests for NSX 9.1.2 read-only CLI rendering and status parameters.

Covers the VCF 9 read-only findings:

* list tables must format list-valued fields (segment subnets/VLAN IDs, Tier-0
  transit subnets) instead of handing lists to Rich;
* alarm times are epoch milliseconds on the wire: keep that raw value in the
  ops/MCP payload and render a readable local time in the CLI, escaping
  free-text cells;
* edge cluster status requires ``source=realtime`` on NSX 9.1.2;
* the transport-node list API omits runtime status, so the CLI shows ``n/a``
  instead of inventing ``UNKNOWN`` because of a missing field.
"""

from __future__ import annotations

from datetime import datetime
from unittest.mock import patch

from typer.testing import CliRunner


class _FakeClient:
    def __init__(self, pages: dict[str, list[dict]] | None = None) -> None:
        self.pages = pages or {}

    def get_all(
        self,
        path: str,
        params: dict | None = None,
        max_items: int = 1000,
        *,
        page_size: int | None = None,
        limit: int | None = None,
        total_sink=None,
    ) -> list[dict]:
        rows = self.pages.get(path, [])
        if total_sink is not None:
            total_sink.value = len(rows)
        return rows[:limit] if limit is not None else list(rows)


def _invoke(args: list[str], client: _FakeClient):
    from vmware_nsx import cli

    with (
        patch.object(cli, "_get_connection", return_value=(client, None)),
        patch.object(cli, "_resolve_target", return_value="test-target"),
        patch.object(cli, "_audit"),
    ):
        return CliRunner().invoke(cli.app, args, env={"COLUMNS": "300"})


def test_list_segments_formats_subnet_list_and_vlan_ids() -> None:
    client = _FakeClient(
        {
            "/policy/api/v1/infra/segments": [
                {
                    "id": "seg-routed",
                    "display_name": "seg-routed",
                    "type": "ROUTED",
                    "subnets": [
                        {
                            "gateway_address": "10.10.11.254/24",
                            "network": "10.10.11.0/24",
                        }
                    ],
                    "admin_state": "UP",
                },
                {
                    "id": "seg-vlan",
                    "display_name": "seg-vlan",
                    "type": "DISCONNECTED",
                    "vlan_ids": ["339"],
                    "admin_state": "UP",
                },
            ]
        }
    )
    result = _invoke(["inventory", "list-segments"], client)

    assert result.exit_code == 0, result.output
    assert "10.10.11.254/24 (10.10.11.0/24)" in result.output
    assert "DISCONNECTED (VLAN 339)" in result.output


def test_list_tier0s_formats_transit_subnet_list() -> None:
    client = _FakeClient(
        {
            "/policy/api/v1/infra/tier-0s": [
                {
                    "id": "t0-1",
                    "display_name": "t0-1",
                    "ha_mode": "ACTIVE_ACTIVE",
                    "transit_subnets": ["100.64.0.0/16"],
                }
            ]
        }
    )
    result = _invoke(["inventory", "list-tier0s"], client)

    assert result.exit_code == 0, result.output
    assert "ACTIVE_ACTIVE" in result.output
    assert "100.64.0.0/16" in result.output


def test_health_alarms_formats_epoch_ms_and_escapes_free_text() -> None:
    epoch_ms = 1797843984067
    rows = [
        {
            "id": "alarm-1",
            "severity": "MEDIUM",
            "feature_name": "capacity",
            "description": "threshold [/] breached",
            "entity_id": "entity-1",
            "last_reported_time": epoch_ms,
        }
    ]
    client = _FakeClient({"/api/v1/alarms": rows})
    result = _invoke(["health", "alarms"], client)

    expected = datetime.fromtimestamp(epoch_ms / 1000).strftime("%Y-%m-%d %H:%M:%S")
    assert result.exit_code == 0, result.output
    assert expected in result.output
    assert str(epoch_ms) not in result.output
    assert "threshold [/] breached" in result.output

    from vmware_nsx.ops.health import list_alarms

    raw = list_alarms(client, severity="MEDIUM")["items"]
    assert raw[0]["last_reported_time"] == epoch_ms


def test_edge_cluster_status_requests_realtime_source() -> None:
    from unittest.mock import MagicMock

    from vmware_nsx.ops.health import get_edge_cluster_status

    client = MagicMock(name="NsxClient")
    client.get.return_value = {
        "edge_cluster_status": "UP",
        "member_status": [
            {
                "status": "UP",
                "transport_node": {
                    "target_id": "tn-1",
                    "target_display_name": "edge-01",
                },
            }
        ],
    }

    result = get_edge_cluster_status(client, "ec-1")

    client.get.assert_called_once_with(
        "/api/v1/edge-clusters/ec-1/status", params={"source": "realtime"}
    )
    assert result["edge_cluster_status"] == "UP"
    assert result["members"][0]["status"] == "UP"


def test_list_transport_nodes_shows_na_when_api_omits_status() -> None:
    client = _FakeClient(
        {
            "/api/v1/transport-nodes": [
                {
                    "id": "tn-1",
                    "display_name": "esx-01",
                    "node_deployment_info": {"resource_type": "HostNode"},
                }
            ]
        }
    )
    result = _invoke(["inventory", "list-transport-nodes"], client)

    assert result.exit_code == 0, result.output
    assert "esx-01" in result.output
    assert "n/a" in result.output
    assert "UNKNOWN" not in result.output


def test_list_transport_nodes_shows_supplied_status() -> None:
    client = _FakeClient(
        {
            "/api/v1/transport-nodes": [
                {
                    "id": "tn-up",
                    "display_name": "esx-up",
                    "node_deployment_info": {"resource_type": "HostNode"},
                    "status": "UP",
                },
                {
                    "id": "tn-degraded",
                    "display_name": "edge-degraded",
                    "node_deployment_info": {"resource_type": "EdgeNode"},
                    "status": "DEGRADED",
                },
            ]
        }
    )
    result = _invoke(["inventory", "list-transport-nodes"], client)

    assert result.exit_code == 0, result.output
    assert "esx-up" in result.output
    assert "UP" in result.output
    assert "DEGRADED" in result.output
    assert "n/a" not in result.output


def test_new_list_cells_preserve_rich_markup_as_literal_text() -> None:
    client = _FakeClient({
        '/policy/api/v1/infra/tier-0s': [{
            'id': 't0', 'display_name': 'test', 'ha_mode': 'ACTIVE_ACTIVE',
            'transit_subnets': ['[/bold]'],
        }],
    })
    result = _invoke(['inventory', 'list-tier0s'], client)
    assert result.exit_code == 0, result.output
    assert '[/bold]' in result.output


def test_api_transport_status_is_literal_text_not_markup() -> None:
    client = _FakeClient({
        '/api/v1/transport-nodes': [{
            'id': 'tn', 'display_name': 'test', 'status': '[/bold]',
        }],
    })
    result = _invoke(['inventory', 'list-transport-nodes'], client)
    assert result.exit_code == 0, result.output
    assert '[/bold]' in result.output
