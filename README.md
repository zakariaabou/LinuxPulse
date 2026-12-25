# LinuxPulse

LinuxPulse is a read-only Linux diagnostics CLI with text and JSON output.

## Quick start on Linux or WSL (Python 3.10+)

From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
linuxpulse
python -m linuxpulse
```

Both commands display the full report. Use a separate virtual environment for each OS.

## Commands

| Command | Output |
| --- | --- |
| `linuxpulse` | System, CPU, memory, disk and uptime |
| `linuxpulse cpu` | CPU topology, usage and load |
| `linuxpulse memory` | RAM and swap |
| `linuxpulse disk` | Root filesystem |
| `linuxpulse uptime` | Elapsed time since boot |
| `linuxpulse system` | Host, distribution, kernel and architecture |
| `linuxpulse --json > report.json` | Machine-readable report |
| `linuxpulse memory --json` | Memory object and warnings |
| `linuxpulse --help` | Usage information |
| `linuxpulse --version` | Installed version |

JSON retains byte counts, fractional seconds and numeric percentages.
A failed section is null and its error appears in the warnings array.
Optional missing fields are null without failing the section.
Text output uses binary units and rounds percentages to one decimal place.

Exit codes are 0 for success, 1 for an unsupported OS or no successful
sections, 2 for invalid arguments and 3 for a partial report. Help and
version work on other platforms. Diagnostics require Linux or WSL.

## Development

In the activated environment:

```sh
python -m pip install -e ".[dev]"
python -m pytest --cov=linuxpulse --cov-report=term-missing
ruff check .
ruff format --check .
mypy src tests
```

The coverage threshold is 90%. Models in `src/linuxpulse/models.py` store
bytes and seconds. Missing metrics use `None`. RAM usage excludes available
memory. Disk usage is used bytes divided by total capacity, including
reserved blocks in the denominator.

## Read a Linux host

After installing the package, run this Python example on Linux or WSL.

```python
from linuxpulse.collectors.cpu import collect_cpu
from linuxpulse.collectors.memory import collect_memory
from linuxpulse.collectors.disk import collect_disk
from linuxpulse.collectors.uptime import collect_uptime
from linuxpulse.collectors.system import collect_system

for collect in (
    collect_system,
    collect_cpu,
    collect_memory,
    collect_disk,
    collect_uptime,
):
    try:
        print(collect())
    except (OSError, ValueError) as error:
        print(collect.__name__, error)
```

- CPU usage samples aggregate counters 100 ms apart. Idle includes iowait.
  Invalid deltas return None. Load averages cover 1, 5 and 15 minutes.
  Missing CPU topology falls back to the host logical count.
- RAM usage uses MemAvailable. Missing swap counters are distinct from zero swap.
- Pass a directory to collect_disk to inspect a filesystem other than root.
- Uptime retains fractional seconds. System metadata can be partially available.

The CPU, memory and uptime readers accept a replacement proc directory
as a pathlib.Path for tests. Run `pytest tests/test_linux.py -v` on a
Linux host with procfs mounted for a live smoke test.
