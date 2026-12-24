from importlib.metadata import version


def main() -> int:
    print(f"LinuxPulse v{version('linuxpulse')}")
    return 0
