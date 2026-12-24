from pathlib import Path

import pytest

from linuxpulse.collectors.memory import collect_memory


def test_ram_and_swap(tmp_path: Path) -> None:
    path = tmp_path / "meminfo"
    ram = "MemTotal:  100 kB\nMemFree: 1 kB\nMemAvailable: 25 kB\n"
    path.write_text(ram + "SwapTotal: 10 kB\nSwapFree: 4 kB\nHugePages_Total: 0")
    info = collect_memory(tmp_path)
    assert info.used_bytes == 75 * 1024
    assert info.usage_percent == 75
    assert (info.swap_total_bytes, info.swap_free_bytes) == (10240, 4096)
    path.write_text(ram + "SwapFree: 4 kB")
    assert collect_memory(tmp_path).swap_free_bytes is None


@pytest.mark.parametrize(
    "line", ["MemFree: 2 kB", "MemAvailable: 6 MB", "MemAvailable: 11 kB"]
)
def test_invalid_memory(tmp_path: Path, line: str) -> None:
    (tmp_path / "meminfo").write_text("MemTotal: 10 kB\n" + line)
    with pytest.raises(ValueError):
        collect_memory(tmp_path)
