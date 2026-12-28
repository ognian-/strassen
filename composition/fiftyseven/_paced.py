"""Run a single local command at reduced duty, limited to its own process group."""

import argparse
import json
import os
import signal
import subprocess
import time
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--duty", type=int, default=30, choices=range(1, 101), metavar="PERCENT"
    )
    parser.add_argument("--temperature", type=Path)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        parser.error("supply a command after --")
    if len(os.sched_getaffinity(0)) != 1:
        parser.error("set a single CPU with taskset before starting the wrapper")

    def temp():
        return int(args.temperature.read_text()) if args.temperature else 0

    peak = start = temp()
    held = pulses = 0
    began = time.monotonic()
    proc = subprocess.Popen(command, start_new_session=True)

    def send(s):
        try:
            os.killpg(proc.pid, s)
        except ProcessLookupError:
            pass

    def terminate(*_):
        raise SystemExit(143)

    signal.signal(signal.SIGTERM, terminate)
    try:
        # Thermal holds are recorded separately. No unrelated process or
        # CPU setting is changed, and a launch always has a private group.
        while proc.poll() is None:
            current = temp()
            peak = max(peak, current)
            if current >= 89000:
                send(signal.SIGSTOP)
                while temp() >= 76000 and proc.poll() is None:
                    time.sleep(0.5)
                    held += 1
                send(signal.SIGCONT)
                continue
            pulses += 1
            time.sleep(args.duty / 1000)
            if args.duty < 100:
                send(signal.SIGSTOP)
                time.sleep((100 - args.duty) / 1000)
                send(signal.SIGCONT)
    finally:
        if proc.returncode is None:
            send(signal.SIGCONT)
            send(signal.SIGTERM)
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                send(signal.SIGKILL)
                proc.wait()
    if args.receipt:
        data = {
            "exit": proc.returncode,
            "seconds": time.monotonic() - began,
            "duty": args.duty,
            "affinity": sorted(os.sched_getaffinity(0)),
            "pulses": pulses,
            "extra_half_seconds": held,
            "start_mC": start,
            "peak_mC": peak,
            "end_mC": temp(),
        }
        args.receipt.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
    raise SystemExit(proc.returncode)


if __name__ == "__main__":
    main()
