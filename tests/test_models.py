from dataclasses import FrozenInstanceError

import pytest

from linuxpulse.models import (
    CPUInfo,
    DiskInfo,
    MemoryInfo,
    SystemInfo,
    SystemReport,
    UptimeInfo,
)


def test_partial_report() -> None:
    report = SystemReport(
        cpu=CPUInfo(4), system=SystemInfo(kernel="6.8"), uptime=UptimeInfo(0)
    )
    assert report.cpu == CPUInfo(4)
    assert report.disk is None
    with pytest.raises(FrozenInstanceError):
        setattr(report, "memory", None)


def test_memory() -> None:
    memory = MemoryInfo(400, 300, 0, 0)
    assert memory.used_bytes == 100
    assert memory.usage_percent == 25
    assert MemoryInfo(1, 0).usage_percent == 100


def test_reserved_blocks() -> None:
    assert DiskInfo("/", 100, 60, 35).usage_percent == 60


@pytest.mark.parametrize(
    "cores,physical,usage,load",
    [
        (0, None, None, None),
        (1, 0, None, None),
        (1, None, 101, None),
        (1, None, None, (-1, 0, 1)),
    ],
)
def test_bad_cpu(
    cores: int,
    physical: int | None,
    usage: float | None,
    load: tuple[float, float, float] | None,
) -> None:
    with pytest.raises(ValueError):
        CPUInfo(cores, physical_cores=physical, usage_percent=usage, load_average=load)


@pytest.mark.parametrize("seconds", [-1, float("inf"), float("nan")])
def test_bad_uptime(seconds: float) -> None:
    with pytest.raises(ValueError):
        UptimeInfo(seconds)


def test_bad_counters() -> None:
    with pytest.raises(ValueError):
        MemoryInfo(1, 2)
    with pytest.raises(ValueError):
        MemoryInfo(1, 1, 0, 1)
    with pytest.raises(ValueError):
        DiskInfo("/", 0, 0, 0)
    with pytest.raises(ValueError):
        DiskInfo("/", 10, 8, 3)
