import json
from dataclasses import asdict

from linuxpulse.models import SystemReport


def format_json(report: SystemReport, section: str | None = None) -> str:
    """Keep counters numeric and include derived properties omitted by asdict."""
    data = asdict(report)
    if report.memory is not None:
        data["memory"].update(
            used_bytes=report.memory.used_bytes,
            usage_percent=report.memory.usage_percent,
        )
    if report.disk is not None:
        data["disk"]["usage_percent"] = report.disk.usage_percent
    if section:
        data = {section: data[section], "warnings": report.warnings}
    return json.dumps(data, indent=2, allow_nan=False)
