import json
import sys
from unittest.mock import patch

import pytest

from linuxpulse.cli import main
from linuxpulse.models import CPUInfo, DiskInfo, MemoryInfo, SystemReport, UptimeInfo


def test_partial_json(capsys: pytest.CaptureFixture[str]) -> None:
    report = SystemReport(
        cpu=CPUInfo(4),
        memory=MemoryInfo(1024, 256),
        disk=DiskInfo("/", 100, 33, 66),
        uptime=UptimeInfo(1.25),
        warnings=("system: denied",),
    )
    with (
        patch.object(sys, "platform", "linux"),
        patch("linuxpulse.cli.collect_system_report", return_value=report),
    ):
        assert main(["--json"]) == 3
    captured = capsys.readouterr()
    assert captured.err == ""
    data = json.loads(captured.out)
    assert data["memory"]["used_bytes"] == 768
    assert data["memory"]["usage_percent"] == 75
    assert data["disk"]["usage_percent"] == 33
    assert data["uptime"]["seconds"] == 1.25
    assert data["system"] is None
    assert data["warnings"] == ["system: denied"]


@pytest.mark.parametrize("args", [["--json", "uptime"], ["uptime", "--json"]])
def test_json_only(args: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    with (
        patch.object(sys, "platform", "linux"),
        patch(
            "linuxpulse.services.diagnostics.collect_uptime", return_value=UptimeInfo(0)
        ),
    ):
        assert main(args) == 0
    assert json.loads(capsys.readouterr().out) == {
        "uptime": {"seconds": 0},
        "warnings": [],
    }
