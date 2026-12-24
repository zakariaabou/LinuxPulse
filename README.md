# LinuxPulse

A read-only Linux diagnostics CLI in development. Version 0.1 prints its
version. CPU, memory, disk and uptime collection are planned.

## Quick start on Linux or WSL (Python 3.10+)

From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
linuxpulse
python -m linuxpulse
```

Both commands should print `LinuxPulse v0.1.0`. Use a separate virtual
environment for each operating system.
