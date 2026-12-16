# Local development

Run these commands from the root of your ReqSpindle checkout. Follow [AGENTS.md](../AGENTS.md) and review the applicable engineering baseline before changing implementation.

## Set up the environment

Install Git and Python 3.11–3.14. For portal development on Linux or macOS, create the project virtual environment and install the development dependencies.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install '.[dev]'
```

Use explicit paths under `.venv/bin/` to select this checkout's development environment. A bare `reqspindle` may resolve to a global installation. Use `command -v reqspindle` to check which executable your shell selects.

## Run from the checkout

The wheel bundles the root `schemas/` directory inside the Python package. To run directly from the checkout, create an ignored import directory that links to both the source package and the schemas. Run this setup once per checkout and again if you add a top-level Python module.

```sh
mkdir -p build/local-source/reqspindle
for source_entry in src/reqspindle/*.py src/reqspindle/portal schemas; do
  link="build/local-source/reqspindle/${source_entry##*/}"
  if [ ! -e "$link" ] && [ ! -L "$link" ]; then
    ln -s "$PWD/$source_entry" "$link"
  fi
done
```

Point `PYTHONPATH` at that directory when running the CLI. This reads the current Python, schema and template files on every invocation, so edits to those files take effect without reinstalling.

```sh
PYTHONPATH="$PWD/build/local-source" .venv/bin/python -m reqspindle validate --project .
```

## Preview the portal

`scripts/portal.sh` regenerates this project's portal into `build/portal` from the checkout sources and serves it on [http://127.0.0.1:8000/](http://127.0.0.1:8000/). It checks the port first and keeps the previous portal if the build fails. Options: `--port PORT`, `--no-open` (do not open the browser) and `--installed` (use the wheel installed in `.venv`). Stop it with Ctrl+C.

```sh
scripts/portal.sh
```

To do the same by hand, build into a fresh output directory and serve that same directory on loopback.

```sh
output_dir=$(mktemp -d "$PWD/build/portal-dev.XXXXXX")
PYTHONPATH="$PWD/build/local-source" .venv/bin/python -m reqspindle build \
  --project . --output-dir "$output_dir"
.venv/bin/python -m http.server 8001 --bind 127.0.0.1 --directory "$output_dir"
```

Open [http://127.0.0.1:8001/](http://127.0.0.1:8001/). To see a subsequent build, stop the server with Ctrl+C and run the block again. Each build requires a new or empty destination. An already running server continues to serve the directory it was started with.

When changing `frontend/src/`, use a Node.js release line still supported by the Node.js project (24 or later) with its bundled npm (11 or later). Exact versions are not prescribed. Install the locked dependencies with `npm ci` on first use and after lockfile changes; never update `package-lock.json` incidentally. Check the TypeScript and rebuild the browser bundle before generating another portal. Record `node --version` and `npm --version` in any evidence that rebuilds or reproduces the bundle. A committed bundle must be reproduced byte for byte by `npm ci` and `npm run build` under the recorded toolchain; if another toolchain produces different bytes, rebuild and commit the bundle with that toolchain recorded rather than mixing outputs.

```sh
npm --prefix frontend ci
npm --prefix frontend run typecheck
npm --prefix frontend run test
npm --prefix frontend run build
```

Changes to the portal HTML and CSS are picked up by the next portal generation.

## Verify the installed wheel

The Python regression suite exercises the installed CLI, including subprocesses. Build and install a wheel before running it to check the packaged schemas and browser assets that users receive. If you changed the TypeScript, build the browser bundle first.

```sh
mkdir -p build
wheel_dir=$(mktemp -d "$PWD/build/wheel-dev.XXXXXX")
.venv/bin/python -m build --wheel --outdir "$wheel_dir"
.venv/bin/python -m pip install --force-reinstall "$wheel_dir"/*.whl
.venv/bin/python -m pytest -q tests/m2 tests/m3
.venv/bin/reqspindle validate --project . --format json
```

For a clean-install check, install the wheel in a separate fresh virtual environment and invoke its `reqspindle` entry point from outside the checkout. The tests commit isolated copies of the example layouts. Direct self-validation uses the configured worktree. Keep redirected reports outside the worktree or in an ignored output directory to avoid changing its Git status.

The M2 suite reuses applicable M1 assertions through the current output contract. Run the historical suite with the installed wheel and checkout at `v0.1.0`. Record the exact revision and observed outcomes when reporting verification. See the [M2 verification records](verification/m2/).
