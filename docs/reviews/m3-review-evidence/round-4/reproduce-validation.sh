#!/usr/bin/env bash
# Usage: bash reproduce-validation.sh M2_PYTHON RELEASED_M2 THIRD_REVIEWED REVISED OUTPUT
# All three checkouts must already be clean ordinary Git worktrees at their exact commits.
set -euo pipefail

m2_python="$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")"
m2=$(realpath "$2")
third=$(realpath "$3")
revised=$(realpath "$4")
out="$5"
cli="$(dirname "$m2_python")/reqspindle"

check_revision() {
    test "$(git -C "$1" rev-parse HEAD)" = "$2"
    test -z "$(git -C "$1" status --porcelain)"
}

check_revision "$m2" 51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3
check_revision "$third" 8d2af07a3a29fe8d02dbd91cdfebcbdb84d79334
check_revision "$revised" 58fbf01004027c4e67a869c969200481729d951f
"$m2_python" -c 'from importlib.metadata import version; assert version("reqspindle") == "0.2.0"'
mkdir -p "$out"
: > "$out/exits.txt"

run() {
    local name="$1" result=0
    shift
    "$@" > "$out/$name.json" || result=$?
    printf '%s %s\n' "$name" "$result" | tee -a "$out/exits.txt"
    test "$result" -eq 0
}

run m2-validation "$cli" validate --project "$m2" --format json
run third-validation "$cli" validate --project "$third" --format json
run revised-validation "$cli" validate --project "$revised" --format json
run revised-repeat "$cli" validate --project "$revised" --format json
run m2-policies "$cli" policies --project "$m2" --format json
run revised-policies "$cli" policies --project "$revised" --format json
run rules "$cli" rules --format json
cmp "$out/revised-validation.json" "$out/revised-repeat.json"
cmp "$out/m2-policies.json" "$out/revised-policies.json"
(cd "$out" && sha256sum m2-validation.json third-validation.json revised-validation.json revised-repeat.json m2-policies.json revised-policies.json rules.json) > "$out/validation-sha256.txt"
