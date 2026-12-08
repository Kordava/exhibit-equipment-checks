# Exhibit Equipment Checks

An exhibit operator can run installed equipment probes and see whether the room is ready. The synthetic checks report a projector image, a sound error and a lighting timeout separately.

[Run and verify the demo](#run-and-verify-the-demo)

## Run and verify the demo

Verified on Linux with CPython 3.12.3, pip 24.0, and setuptools 80.9.0. The build interpreter needs setuptools 68 or newer.

Start in the checkout root in Bash. Install a wheel into a temporary environment and run the demo from outside the checkout.

```bash
PROJECT="$(pwd)"
RUN_DIR="$(mktemp -d)"
python3.12 -m pip wheel --no-build-isolation --no-deps --wheel-dir "$RUN_DIR" .
python3.12 -m venv "$RUN_DIR/venv"
. "$RUN_DIR/venv/bin/activate"
python -m pip install --no-index --no-deps "$RUN_DIR"/*.whl
cd "$RUN_DIR"
```

```bash
exhibit-equipment-checks "$PROJECT/examples/ready.json"
exhibit-equipment-checks "$PROJECT/examples/faults.json"
python "$PROJECT/tests/test_cli.py"
```

## Engineering decision

A stalled probe must not block other equipment results. Installed probes advertise entry points, run in separate child processes, and have an individual deadline. The report retains the result of every probe in name order.

See the [implementation](src/exhibit_equipment_checks.py) and the [regression tests](tests/test_cli.py).

## Run the tests

Run the full suite from the same temporary directory with its environment active.

```bash
python -m unittest discover -s "$PROJECT/tests" -v
```
