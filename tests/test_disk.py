from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from linuxpulse.collectors.disk import collect_disk


def test_disk(tmp_path: Path) -> None:
    with patch(
        "shutil.disk_usage", return_value=SimpleNamespace(total=100, used=65, free=30)
    ) as read:
        info = collect_disk(tmp_path)
    read.assert_called_once_with(tmp_path)
    assert info.path == str(tmp_path)
    assert (info.usage_percent, info.free_bytes) == (65, 30)


def test_disk_denied() -> None:
    with (
        patch("shutil.disk_usage", side_effect=PermissionError),
        pytest.raises(PermissionError),
    ):
        collect_disk()
