#!/usr/bin/env bash
# Regenerate this project's ReqSpindle portal and serve it on this machine only.
# Usage: scripts/portal.sh [--port PORT] [--no-open] [--installed]
set -euo pipefail

usage() {
  echo "Usage: scripts/portal.sh [--port PORT] [--no-open] [--installed]"
  echo "  --port PORT  local port (default 8000)"
  echo "  --no-open    do not open the browser"
  echo "  --installed  build with the wheel installed in .venv instead of the checkout sources"
}

port=8000
open_browser=yes
installed=no
while [ $# -gt 0 ]; do
  case "$1" in
    --port) port="${2:-}"; shift; [ $# -gt 0 ] && shift ;;
    --no-open) open_browser=no; shift ;;
    --installed) installed=yes; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done
if ! [[ "$port" =~ ^[1-9][0-9]{0,4}$ ]] || [ "$port" -gt 65535 ]; then
  echo "Invalid port: give a number between 1 and 65535." >&2
  exit 2
fi

cd "$(dirname "${BASH_SOURCE[0]}")/.."
python=.venv/bin/python
if [ ! -x "$python" ]; then
  echo "No .venv: see \"Set up the environment\" in docs/local-development.md." >&2
  exit 1
fi

# Check the port before regenerating, so a portal already being served is not replaced.
if ! "$python" - "$port" <<'PY'
import socket, sys
with socket.socket() as s:
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("127.0.0.1", int(sys.argv[1])))
    except OSError:
        sys.exit(1)
PY
then
  echo "Port $port is not available. Stop the other server or choose another port with --port." >&2
  exit 1
fi

if [ "$installed" = yes ]; then
  if [ ! -x .venv/bin/reqspindle ]; then
    echo "ReqSpindle is not installed in .venv: see docs/local-development.md." >&2
    exit 1
  fi
  reqspindle=(.venv/bin/reqspindle)
else
  # Run from the checkout, as in docs/local-development.md: edits to Python, schema
  # and template files take effect without reinstalling.
  mkdir -p build/local-source/reqspindle
  for source_entry in src/reqspindle/*.py src/reqspindle/portal schemas; do
    link="build/local-source/reqspindle/${source_entry##*/}"
    if [ ! -e "$link" ] && [ ! -L "$link" ]; then
      ln -s "$PWD/$source_entry" "$link"
    fi
  done
  export PYTHONPATH="$PWD/build/local-source"
  reqspindle=("$python" -m reqspindle)
fi

# Build next to the current portal, then swap: the previous portal is kept if the build fails.
rm -rf build/portal.tmp
if ! "${reqspindle[@]}" build --project . --output-dir build/portal.tmp; then
  rm -rf build/portal.tmp
  echo "The build failed. The previous portal, if any, is kept." >&2
  exit 1
fi
rm -rf build/portal
mv build/portal.tmp build/portal

url="http://127.0.0.1:$port/"
echo
echo "Portal: $url (Ctrl+C to stop)"
if [ "$open_browser" = yes ]; then
  if command -v open >/dev/null; then
    (sleep 1; open "$url") &
  elif command -v xdg-open >/dev/null; then
    (sleep 1; xdg-open "$url") &
  fi
fi
exec "$python" -m http.server "$port" --bind 127.0.0.1 --directory build/portal
