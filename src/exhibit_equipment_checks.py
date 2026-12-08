"""Run installed, isolated exhibit equipment probes."""
import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import entry_points
from pathlib import Path

GROUP = "exhibit_equipment.probes"


def projector(config):
    """Report that the synthetic projector has an image."""
    return "image present"


def sound(config):
    """Report a tone or raise a synthetic amplifier fault."""
    if config.get("sound_broken"):
        raise RuntimeError("amplifier disconnected")
    return "reference tone present"


def lighting(config):
    """Report the synthetic lighting reading after its configured delay."""
    time.sleep(config.get("light_seconds", 0))
    return "lighting preset active"


def check(plugin, config, timeout):
    """Run one entry point with a timeout that terminates the child."""
    argv = [sys.executable, "-m", "exhibit_equipment_checks", config, "--probe", plugin]
    try:
        result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"name": plugin, "status": "timeout", "detail": f"exceeded {timeout:g}s"}
    if result.returncode:
        return {"name": plugin, "status": "error", "detail": result.stderr.strip()}
    return {"name": plugin, "status": "ok", "detail": result.stdout.strip()}


def main():
    """Discover probe entry points and print the readiness report."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--timeout", type=float, default=1.5)
    parser.add_argument("--probe", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not 0 < args.timeout <= 60:
        parser.error("timeout must be positive and no greater than 60 seconds")
    plugins = {item.name: item for item in entry_points(group=GROUP)}
    try:
        if args.probe:
            config = json.loads(args.config.read_text(encoding="utf-8"))
            print(plugins[args.probe].load()(config))
            return 0
        if not plugins:
            raise ValueError("no exhibit probes installed")
        with ThreadPoolExecutor() as pool:
            futures = [pool.submit(check, name, args.config, args.timeout) for name in sorted(plugins)]
            results = [future.result() for future in futures]
        print(json.dumps({"ready": all(row["status"] == "ok" for row in results), "checks": results}))
    except Exception as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
