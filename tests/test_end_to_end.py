"""Exercise the installed module and its actual process exit status."""

import json
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path
from unittest.mock import patch

import pytest

from linuxpulse.cli import main
from linuxpulse.models import MemoryInfo
from linuxpulse.services import diagnostics


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "linuxpulse", *args],
        capture_output=True,
        text=True,
        timeout=20,
    )


def test_installed_module() -> None:
    result = run_cli("--version")
    assert result.returncode == 0
    assert result.stdout.strip() == f"LinuxPulse v{version('linuxpulse')}"
    assert not result.stderr
    help_result = run_cli("--help")
    assert help_result.returncode == 0
    assert "--json" in help_result.stdout


@pytest.mark.parametrize("flag", ["--js", "--unknown", "ram"])
def test_usage_error(flag: str) -> None:
    result = run_cli(flag)
    assert result.returncode == 2
    assert not result.stdout
    assert "usage:" in result.stderr.lower()


def test_platform() -> None:
    result = run_cli("uptime", "--json")
    if sys.platform == "linux":
        assert result.returncode == 0
        assert json.loads(result.stdout)["uptime"]["seconds"] >= 0
        assert not result.stderr
    else:
        assert result.returncode == 1
        assert "WSL" in result.stderr
        assert not result.stdout


@pytest.mark.skipif(sys.platform != "linux", reason="requires Linux procfs")
def test_redirected_report(tmp_path: Path) -> None:
    path = tmp_path / "report.json"
    with path.open("wb") as stream:
        result = subprocess.run(
            [sys.executable, "-m", "linuxpulse", "--json"],
            stdout=stream,
            stderr=subprocess.PIPE,
            timeout=20,
        )
    assert result.returncode == 0, result.stderr
    report = json.loads(path.read_bytes())
    assert report["warnings"] == []
    assert report["memory"]["total_bytes"] > 0
    assert report["cpu"]["logical_cores"] >= 1
    assert report["disk"]["total_bytes"] > 0
    assert report["system"]["kernel"]
    assert report["uptime"]["seconds"] >= 0


def test_restricted_host(capsys: pytest.CaptureFixture[str]) -> None:
    with (
        patch.object(sys, "platform", "linux"),
        patch.object(diagnostics, "collect_memory", return_value=MemoryInfo(10, 4)),
        patch.object(
            diagnostics, "collect_cpu", side_effect=OverflowError("counter\noverflow")
        ),
        patch.object(
            diagnostics, "collect_disk", side_effect=PermissionError("denied")
        ),
        patch.object(diagnostics, "collect_system", side_effect=FileNotFoundError()),
        patch.object(diagnostics, "collect_uptime", side_effect=ValueError("invalid")),
    ):
        assert main(["--json"]) == 3
        data = json.loads(capsys.readouterr().out)
        assert data["memory"]["used_bytes"] == 6
        assert len(data["warnings"]) == 4
        assert "cpu: counter overflow" in data["warnings"]
        assert main(["disk", "--json"]) == 1
        assert json.loads(capsys.readouterr().out) == {
            "disk": None,
            "warnings": ["disk: denied"],
        }
