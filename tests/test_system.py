from unittest.mock import patch

from linuxpulse.collectors.system import collect_system
from linuxpulse.models import SystemInfo


def test_system() -> None:
    with (
        patch(
            "platform.freedesktop_os_release",
            return_value={"NAME": "Ubuntu", "VERSION_ID": "24.04"},
        ),
        patch("platform.release", return_value="6.8"),
        patch("platform.machine", return_value="x86_64"),
        patch("platform.node", return_value="demo"),
    ):
        assert collect_system() == SystemInfo(
            "Ubuntu", "24.04", "6.8", "x86_64", "demo"
        )


def test_partial_system() -> None:
    with (
        patch("platform.freedesktop_os_release", side_effect=FileNotFoundError),
        patch("platform.node", side_effect=PermissionError),
        patch("platform.machine", return_value="arm64"),
    ):
        info = collect_system()
    assert info.distribution is None
    assert info.hostname is None
    assert info.architecture == "arm64"
