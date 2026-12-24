"""Immutable measurements. Missing information is represented by None."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class CPUInfo:
    logical_cores: int
    model: str | None = None
    physical_cores: int | None = None
    usage_percent: float | None = None
    load_average: tuple[float, float, float] | None = None

    def __post_init__(self) -> None:
        if self.logical_cores < 1:
            raise ValueError("Expected at least one logical core")
        if self.physical_cores is not None and self.physical_cores < 1:
            raise ValueError("Invalid physical core count")
        if self.usage_percent is not None and not 0 <= self.usage_percent <= 100:
            raise ValueError("CPU usage must be between 0 and 100")
        if self.load_average is not None and any(
            x < 0 or not isfinite(x) for x in self.load_average
        ):
            raise ValueError("Invalid load average")


@dataclass(frozen=True)
class MemoryInfo:
    total_bytes: int
    available_bytes: int
    swap_total_bytes: int | None = None
    swap_free_bytes: int | None = None

    def __post_init__(self) -> None:
        if self.total_bytes <= 0 or not 0 <= self.available_bytes <= self.total_bytes:
            raise ValueError("Invalid memory counters")
        total, free = self.swap_total_bytes, self.swap_free_bytes
        if total is None and free is None:
            return
        if total is None or free is None or not 0 <= free <= total:
            raise ValueError("Invalid swap counters")

    @property
    def used_bytes(self) -> int:
        return self.total_bytes - self.available_bytes

    @property
    def usage_percent(self) -> float:
        return 100 * self.used_bytes / self.total_bytes


@dataclass(frozen=True)
class DiskInfo:
    path: str
    total_bytes: int
    used_bytes: int
    free_bytes: int

    def __post_init__(self) -> None:
        # Reserved blocks can make used + free smaller than total.
        if self.total_bytes <= 0 or min(self.free_bytes, self.used_bytes) < 0:
            raise ValueError("Invalid disk counters")
        if self.used_bytes + self.free_bytes > self.total_bytes:
            raise ValueError("Disk counters exceed capacity")

    @property
    def usage_percent(self) -> float:
        return 100 * self.used_bytes / self.total_bytes


@dataclass(frozen=True)
class UptimeInfo:
    seconds: float

    def __post_init__(self) -> None:
        if self.seconds < 0 or not isfinite(self.seconds):
            raise ValueError("Invalid uptime")


@dataclass(frozen=True)
class SystemInfo:
    distribution: str | None = None
    version: str | None = None
    kernel: str | None = None
    architecture: str | None = None
    hostname: str | None = None


@dataclass(frozen=True)
class SystemReport:
    cpu: CPUInfo | None = None
    memory: MemoryInfo | None = None
    disk: DiskInfo | None = None
    uptime: UptimeInfo | None = None
    system: SystemInfo | None = None
    warnings: tuple[str, ...] = ()
