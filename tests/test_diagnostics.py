from unittest.mock import patch

import pytest

from linuxpulse.models import CPUInfo, DiskInfo, SystemInfo, UptimeInfo
from linuxpulse.services import diagnostics as service


def test_partial_report() -> None:
    with (
        patch.object(service, "collect_cpu", return_value=CPUInfo(2)),
        patch.object(service, "collect_disk", return_value=DiskInfo("/", 100, 40, 60)),
        patch.object(service, "collect_memory", side_effect=PermissionError),
        patch.object(service, "collect_system", return_value=SystemInfo(kernel="6.8")),
        patch.object(service, "collect_uptime", return_value=UptimeInfo(60)),
    ):
        result = service.collect_system_report()
    assert result.memory is None
    assert result.warnings == ("memory: PermissionError",)
    assert result.uptime == UptimeInfo(60)
    assert result.cpu == CPUInfo(2)


def test_selective_read() -> None:
    with (
        patch.object(service, "collect_cpu") as cpu,
        patch.object(service, "collect_uptime", side_effect=ValueError("invalid")),
    ):
        assert service.collect_system_report("uptime").warnings == ("uptime: invalid",)
        cpu.assert_not_called()
    with pytest.raises(ValueError):
        service.collect_system_report("unknown")
