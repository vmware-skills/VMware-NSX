"""The static-route CLI must reach Tier-0 as well as Tier-1.

The ops layer and the three MCP tools already take ``gateway_type`` (issue
#10), and the skill documents static routes on Tier-0/Tier-1. The CLI did
not: ``route create-static`` and ``route delete-static`` hardcoded the
Tier-1 resource in both the request and the ``--dry-run`` preview, and
``networking list-static-routes`` never passed the type down. A Tier-0 route
therefore could not be managed from the CLI at all.
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from vmware_nsx import cli

CREATE_ARGS = [
    "route", "create-static", "--tier1", "gw-1", "--route-id", "r1",
    "--network", "10.0.0.0/8", "--next-hop", "192.168.1.254",
]
DELETE_ARGS = ["route", "delete-static", "--tier1", "gw-1", "--route-id", "r1"]


def _invoke(args: list[str], client: MagicMock | None = None):
    client = client or MagicMock(name="NsxClient")
    with (
        patch.object(cli, "_get_connection", return_value=(client, None)),
        patch.object(cli, "_resolve_target", return_value="test-target"),
        patch.object(cli, "_double_confirm"),
    ):
        return CliRunner().invoke(cli.app, args)


@pytest.mark.parametrize(
    ("args", "verb"),
    [
        (CREATE_ARGS, "PUT"),
        (DELETE_ARGS, "DELETE"),
    ],
)
def test_dry_run_defaults_to_tier1(args: list[str], verb: str) -> None:
    result = _invoke([*args, "--dry-run"])
    assert result.exit_code == 0, result.output
    assert f"{verb} /policy/api/v1/infra/tier-1s/gw-1/static-routes/r1" in result.output


@pytest.mark.parametrize(
    ("args", "verb"),
    [
        (CREATE_ARGS, "PUT"),
        (DELETE_ARGS, "DELETE"),
    ],
)
def test_dry_run_tier0_previews_the_tier0_path(args: list[str], verb: str) -> None:
    result = _invoke([*args, "--gateway-type", "tier0", "--dry-run"])
    assert result.exit_code == 0, result.output
    assert f"{verb} /policy/api/v1/infra/tier-0s/gw-1/static-routes/r1" in result.output


def test_create_without_dry_run_passes_gateway_type_to_ops() -> None:
    client = MagicMock(name="NsxClient")
    with patch("vmware_nsx.ops.nat_route_mgmt.create_static_route", return_value={"id": "r1"}) as create:
        result = _invoke([*CREATE_ARGS, "--gateway-type", "tier0"], client)
    assert result.exit_code == 0, result.output
    assert create.call_args.kwargs["gateway_type"] == "tier0"


def test_list_static_routes_defaults_to_tier1() -> None:
    envelope = {"items": [], "next_offset": None}
    with patch("vmware_nsx.ops.networking.list_static_routes", return_value=envelope) as listing:
        result = _invoke(["networking", "list-static-routes", "gw-1"])
    assert result.exit_code == 0, result.output
    assert listing.call_args.kwargs["gateway_type"] == "tier1"


def test_list_static_routes_forwards_tier0() -> None:
    envelope = {"items": [], "next_offset": None}
    with patch("vmware_nsx.ops.networking.list_static_routes", return_value=envelope) as listing:
        result = _invoke(["networking", "list-static-routes", "gw-0", "--gateway-type", "tier0"])
    assert result.exit_code == 0, result.output
    assert listing.call_args.kwargs["gateway_type"] == "tier0"


@pytest.mark.parametrize(
    "args",
    [
        [*CREATE_ARGS, "--gateway-type", "tier9", "--dry-run"],
        ["networking", "list-static-routes", "gw-1", "--gateway-type", "tier9"],
    ],
)
def test_an_invalid_gateway_type_is_rejected(args: list[str]) -> None:
    result = _invoke(args)
    assert result.exit_code == 2, result.output
    assert "tier9" in result.output
    assert "tier0" in result.output and "tier1" in result.output
