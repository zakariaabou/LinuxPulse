import platform
from collections.abc import Callable

from linuxpulse.models import SystemInfo


def _optional(read: Callable[[], str]) -> str | None:
    try:
        return read() or None
    except (OSError, ValueError):
        return None


def collect_system() -> SystemInfo:
    """Read os-release independently from kernel and hostname information."""
    try:
        release = platform.freedesktop_os_release()
    except (OSError, ValueError):
        release = {}
    return SystemInfo(
        distribution=release.get("NAME") or None,
        version=release.get("VERSION_ID") or release.get("VERSION") or None,
        kernel=_optional(platform.release),
        architecture=_optional(platform.machine),
        hostname=_optional(platform.node),
    )
