from linuxpulse.formatters.text import format_text, size
from linuxpulse.models import (
    CPUInfo,
    DiskInfo,
    MemoryInfo,
    SystemInfo,
    SystemReport,
    UptimeInfo,
)


def test_text() -> None:
    report = SystemReport(
        cpu=CPUInfo(4, usage_percent=0, load_average=(1, 2, 3)),
        memory=MemoryInfo(2**30, 2**28),
        disk=DiskInfo("/", 1024, 512, 512),
        system=SystemInfo(hostname="demo"),
        uptime=UptimeInfo(90061.9),
    )
    output = format_text(report)
    for part in [
        "demo",
        "0.0%",
        "1.00  2.00  3.00",
        "1.0 GiB",
        "75.0%",
        "512 B",
        "1d 01h 01m 01s",
        "Unavailable",
    ]:
        assert part in output
    assert "CPU" not in format_text(report, "memory")
    assert size(0) == "0 B"


def test_warning() -> None:
    output = format_text(SystemReport(warnings=("memory: denied",)), "memory")
    assert output == "MEMORY\n  Unavailable\n\nWARNINGS\n  memory: denied"
