from collections.abc import Callable
from typing import TypeVar

from linuxpulse.collectors.cpu import collect_cpu
from linuxpulse.collectors.disk import collect_disk
from linuxpulse.collectors.memory import collect_memory
from linuxpulse.collectors.system import collect_system
from linuxpulse.collectors.uptime import collect_uptime
from linuxpulse.models import SystemReport

SECTIONS = ("system", "cpu", "memory", "disk", "uptime")
T = TypeVar("T")


def collect_system_report(section: str | None = None) -> SystemReport:
    """Only sample the requested metrics. Isolate expected collection failures."""
    if section is not None and section not in SECTIONS:
        raise ValueError(f"Unknown section: {section}")
    warnings: list[str] = []

    def read(name: str, collector: Callable[[], T]) -> T | None:
        if section is not None and name != section:
            return None
        try:
            return collector()
        except (OSError, ValueError, OverflowError) as error:
            reason = " ".join(str(error).splitlines()) or type(error).__name__
            warnings.append(f"{name}: {reason}")
            return None

    return SystemReport(
        system=read("system", collect_system),
        cpu=read("cpu", collect_cpu),
        memory=read("memory", collect_memory),
        disk=read("disk", collect_disk),
        uptime=read("uptime", collect_uptime),
        warnings=tuple(warnings),
    )
