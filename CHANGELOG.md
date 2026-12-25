# LinuxPulse 1.0.0

First stable release of the read-only Linux diagnostics CLI for Python 3.10+.

- Inspect system identity, CPU utilization, memory, swap, disk and uptime.
- Select a section or request a full report in text or JSON.
- Keep available measurements when a source fails. Exit status 3 identifies partial reports.

Install the wheel with `python -m pip install linuxpulse-1.0.0-py3-none-any.whl`.
Run `linuxpulse --help` for options. Use Linux or WSL with procfs mounted.
