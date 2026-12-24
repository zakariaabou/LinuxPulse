import shutil
from pathlib import Path

from linuxpulse.models import DiskInfo


def collect_disk(path: str | Path = "/") -> DiskInfo:
    """Return filesystem capacity for a path, preserving reserved blocks."""
    usage = shutil.disk_usage(path)
    return DiskInfo(str(path), usage.total, usage.used, usage.free)
