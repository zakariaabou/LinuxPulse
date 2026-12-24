from pathlib import Path

import pytest

from linuxpulse.collectors.uptime import collect_uptime


def test_uptime(tmp_path: Path) -> None:
    (tmp_path / "uptime").write_text("95123.42 245678.12\n")
    assert collect_uptime(tmp_path).seconds == 95123.42


@pytest.mark.parametrize("data", ["", "-1 0", "invalid", "inf 2"])
def test_invalid_uptime(tmp_path: Path, data: str) -> None:
    (tmp_path / "uptime").write_text(data)
    with pytest.raises(ValueError):
        collect_uptime(tmp_path)
