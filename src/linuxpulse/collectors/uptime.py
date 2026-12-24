from pathlib import Path

from linuxpulse.models import UptimeInfo


def collect_uptime(proc: Path = Path("/proc")) -> UptimeInfo:
    """The second field is cumulative CPU idle time, not uptime."""
    fields = (proc / "uptime").read_text(encoding="ascii").split()
    if not fields:
        raise ValueError("Missing uptime")
    return UptimeInfo(float(fields[0]))
