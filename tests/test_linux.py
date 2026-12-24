import sys
from pathlib import Path

import pytest

from linuxpulse.collectors.cpu import collect_cpu
from linuxpulse.collectors.disk import collect_disk
from linuxpulse.collectors.memory import collect_memory
from linuxpulse.collectors.system import collect_system
from linuxpulse.collectors.uptime import collect_uptime


@pytest.mark.skipif(
    sys.platform != "linux" or not Path("/proc/stat").exists(),
    reason="requires Linux procfs",
)
def test_live_linux() -> None:
    assert collect_cpu().logical_cores >= 1
    assert collect_memory().total_bytes > 0
    assert collect_disk().total_bytes > 0
    assert collect_uptime().seconds >= 0
    assert collect_system().kernel
