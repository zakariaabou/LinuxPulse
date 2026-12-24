"""CPU topology, utilization and system load."""

import os
import time
from math import isfinite
from pathlib import Path

from linuxpulse.models import CPUInfo


def _sample(path: Path) -> tuple[int, ...]:
    # Guest time is already counted in user and nice.
    with path.open(encoding="ascii") as stream:
        fields = stream.readline().split()
    if len(fields) < 5 or fields[0] != "cpu":
        raise ValueError("Missing aggregate CPU counters")
    counters = tuple(int(value) for value in fields[1:9])
    if min(counters) < 0:
        raise ValueError("Negative CPU counter")
    return counters


def _usage(path: Path, interval: float) -> float | None:
    first = _sample(path)
    time.sleep(interval)
    last = _sample(path)
    delta = [b - a for a, b in zip(first, last, strict=True)]
    total = sum(delta)
    if not total or min(delta) < 0:
        return None
    idle = sum(delta[3:5])  # idle and iowait
    return 100 * (total - idle) / total


def collect_cpu(proc: Path = Path("/proc"), interval: float = 0.1) -> CPUInfo:
    if interval < 0 or not isfinite(interval):
        raise ValueError("Invalid sample interval")
    try:
        text = (proc / "cpuinfo").read_text(encoding="utf-8", errors="replace")
    except OSError:
        text = ""
    records = []
    for block in text.split("\n\n"):
        fields = {
            k.strip(): v.strip()
            for k, sep, v in (line.partition(":") for line in block.splitlines())
            if sep
        }
        if fields.get("processor", "").isdigit():
            records.append(fields)
    logical = len(records) or os.cpu_count()
    if not logical:
        raise ValueError("CPU count unavailable")
    model = next((r["model name"] for r in records if r.get("model name")), None)
    pairs = {(r.get("physical id", ""), r.get("core id", "")) for r in records}
    physical = (
        len(pairs)
        if pairs and all(a.isdigit() and b.isdigit() for a, b in pairs)
        else None
    )
    try:
        usage = _usage(proc / "stat", interval)
    except (OSError, ValueError):
        usage = None
    try:
        a, b, c = map(float, (proc / "loadavg").read_text(encoding="ascii").split()[:3])
        load = (a, b, c) if all(isfinite(x) and x >= 0 for x in (a, b, c)) else None
    except (OSError, ValueError):
        load = None
    return CPUInfo(logical, model, physical, usage, load)
