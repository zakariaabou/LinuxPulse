from pathlib import Path

from linuxpulse.models import MemoryInfo


def collect_memory(proc: Path = Path("/proc")) -> MemoryInfo:
    """Read RAM and optional swap counters in bytes."""
    values = {}
    for line in (proc / "meminfo").read_text(encoding="ascii").splitlines():
        key, _, raw = line.partition(":")
        fields = raw.split()
        if len(fields) == 2 and fields[1] == "kB" and fields[0].isdigit():
            values[key] = int(fields[0]) * 1024
    if not {"MemTotal", "MemAvailable"} <= values.keys():
        raise ValueError("Missing or invalid MemTotal or MemAvailable")
    total, free = values.get("SwapTotal"), values.get("SwapFree")
    if total is None or free is None or free > total:
        total = free = None
    return MemoryInfo(values["MemTotal"], values["MemAvailable"], total, free)
