import runpy
from importlib.metadata import version

import pytest

from linuxpulse.cli import main


def test_cli(capsys: pytest.CaptureFixture[str]) -> None:
    assert main() == 0
    assert capsys.readouterr().out == f"LinuxPulse v{version('linuxpulse')}\n"


def test_module(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as result:
        runpy.run_module("linuxpulse", run_name="__main__")
    assert result.value.code == 0
    assert capsys.readouterr().out.startswith("LinuxPulse v")
