import runpy
import sys
from importlib.metadata import version
from unittest.mock import patch

import pytest

from linuxpulse.cli import main
from linuxpulse.models import SystemReport, UptimeInfo
from linuxpulse.services.diagnostics import SECTIONS


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with (
        patch.object(sys, "argv", ["linuxpulse", "--version"]),
        pytest.raises(SystemExit) as result,
    ):
        runpy.run_module("linuxpulse", run_name="__main__")
    assert result.value.code == 0
    assert capsys.readouterr().out == f"LinuxPulse v{version('linuxpulse')}\n"


@pytest.mark.parametrize("section", [None, *SECTIONS])
def test_dispatch(section: str | None) -> None:
    with (
        patch.object(sys, "platform", "linux"),
        patch(
            "linuxpulse.cli.collect_system_report", return_value=SystemReport()
        ) as collect,
    ):
        assert main([section] if section else []) == 0
        collect.assert_called_once_with(section)


def test_errors(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as invalid:
        main(["invalid"])
    assert invalid.value.code == 2
    with patch.object(sys, "platform", "win32"):
        assert main([]) == 1
    assert "WSL" in capsys.readouterr().err
    with (
        patch.object(sys, "platform", "linux"),
        patch("linuxpulse.cli.collect_system_report") as collect,
    ):
        collect.return_value = SystemReport(warnings=("disk: denied",))
        assert main(["disk"]) == 1
        collect.return_value = SystemReport(
            uptime=UptimeInfo(60), warnings=("disk: denied",)
        )
        assert main([]) == 3


def test_output_failure(capsys: pytest.CaptureFixture[str]) -> None:
    with (
        patch.object(sys, "platform", "linux"),
        patch("linuxpulse.cli.collect_system_report", return_value=SystemReport()),
        patch.object(sys.stdout, "write", side_effect=OSError("disk full")),
    ):
        assert main([]) == 1
    assert "Cannot write report: disk full" in capsys.readouterr().err
