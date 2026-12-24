from pathlib import Path
from unittest.mock import patch

import pytest

from linuxpulse.collectors.cpu import collect_cpu


def test_cpu(tmp_path: Path) -> None:
    (tmp_path / "cpuinfo").write_text(
        "\n\n".join(
            f"processor : {i}\nmodel name : Demo\nphysical id : {i // 2}\ncore id : 0"
            for i in range(4)
        )
    )
    (tmp_path / "loadavg").write_text("0.5 1 2 3/40 12")
    stat = tmp_path / "stat"
    stat.write_text("cpu 10 0 0 10 0 0 0 0 0 0\ncpu0 0")
    with patch(
        "linuxpulse.collectors.cpu.time.sleep",
        side_effect=lambda _: stat.write_text("cpu 15 0 0 22 3 0 0 0 4 0"),
    ):
        cpu = collect_cpu(tmp_path)
    assert (cpu.logical_cores, cpu.physical_cores, cpu.model) == (4, 2, "Demo")
    assert cpu.usage_percent == 25
    assert cpu.load_average == (0.5, 1, 2)


@pytest.mark.parametrize("line", ["", "cpu 0 0 0 0", "cpu 1 -1 0 0", "cpu X 0 1 1"])
def test_missing_usage(tmp_path: Path, line: str) -> None:
    (tmp_path / "stat").write_text(line)
    with patch("os.cpu_count", return_value=2):
        cpu = collect_cpu(tmp_path, 0)
    assert cpu.logical_cores == 2
    assert cpu.usage_percent is None
    assert cpu.physical_cores is None
    assert cpu.load_average is None


def test_unavailable(tmp_path: Path) -> None:
    with (
        patch.object(Path, "open", side_effect=PermissionError),
        patch("os.cpu_count", return_value=None),
        pytest.raises(ValueError),
    ):
        collect_cpu(tmp_path)
    with pytest.raises(ValueError):
        collect_cpu(tmp_path, -1)


def test_reset(tmp_path: Path) -> None:
    with patch(
        "linuxpulse.collectors.cpu._sample", side_effect=[(5, 0, 0, 0), (0, 0, 0, 9)]
    ):
        assert collect_cpu(tmp_path, 0).usage_percent is None
