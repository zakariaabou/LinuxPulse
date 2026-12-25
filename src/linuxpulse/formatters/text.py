from linuxpulse.models import SystemReport
from linuxpulse.services.diagnostics import SECTIONS


def size(value: int | None) -> str | None:
    if value is None:
        return None
    if value < 1024:
        return f"{value} B"
    amount = float(value)
    for unit in ("KiB", "MiB", "GiB", "TiB", "PiB"):
        amount /= 1024
        if amount < 1024:
            break
    return f"{amount:.1f} {unit}"


def duration(seconds: float) -> str:
    days, rest = divmod(int(seconds), 86400)
    hours, rest = divmod(rest, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{days}d {hours:02}h {minutes:02}m {secs:02}s"


def format_text(report: SystemReport, section: str | None = None) -> str:
    blocks = []
    for key in (section,) if section else SECTIONS:
        rows: dict[str, object] = {}
        if key == "system" and (system := report.system):
            rows = {
                "Host": system.hostname,
                "Distribution": system.distribution,
                "Version": system.version,
                "Kernel": system.kernel,
                "Architecture": system.architecture,
            }
        elif key == "cpu" and (cpu := report.cpu):
            rows = {
                "Model": cpu.model,
                "Logical CPUs": cpu.logical_cores,
                "Physical cores": cpu.physical_cores,
                "Usage": f"{cpu.usage_percent:.1f}%"
                if cpu.usage_percent is not None
                else None,
                "Load (1/5/15m)": "  ".join(f"{n:.2f}" for n in cpu.load_average)
                if cpu.load_average
                else None,
            }
        elif key == "memory" and (mem := report.memory):
            rows = {
                "Total": size(mem.total_bytes),
                "Used": size(mem.used_bytes),
                "Available": size(mem.available_bytes),
                "Usage": f"{mem.usage_percent:.1f}%",
                "Swap total": size(mem.swap_total_bytes),
                "Swap free": size(mem.swap_free_bytes),
            }
        elif key == "disk" and (disk := report.disk):
            rows = {
                "Path": disk.path,
                "Total": size(disk.total_bytes),
                "Used": size(disk.used_bytes),
                "Free": size(disk.free_bytes),
                "Usage": f"{disk.usage_percent:.1f}%",
            }
        elif key == "uptime" and (uptime := report.uptime):
            rows = {"Running for": duration(uptime.seconds)}
        lines = [
            f"  {label:<16} {value if value is not None else 'Unavailable'}"
            for label, value in rows.items()
        ]
        blocks.append(key.upper() + "\n" + ("\n".join(lines) or "  Unavailable"))
    if report.warnings:
        blocks.append("WARNINGS\n  " + "\n  ".join(report.warnings))
    return "\n\n".join(blocks)
