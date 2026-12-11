#!/usr/bin/env bash
set -euo pipefail
src="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/rel/linux" "$tmp/rel/bin" "$tmp/proton" "$tmp/home" "$tmp/game"
cp "$src"/{run.sh,common.sh,neo_options.py} "$tmp/rel/linux/"
touch "$tmp/rel/bin/larp.exe" "$tmp/proton/proton" "$tmp/game/title.exe"
printf 'LarpCity Neo Test 6 (Windows AMD)\n' > "$tmp/rel/BUILD.txt"
printf 'preload_threads=high\nframe_rate=30\n' > "$tmp/rel/options.ini"
run() { env -i HOME="$tmp/home" PATH="$PATH" PROTONPATH="$tmp/proton" LARP_GAME_EXE="$tmp/game/title.exe" LARP_LINUX_CONFIG=/dev/null "$@" bash "$tmp/rel/linux/run.sh" --print-env 2>&1; }
out=$(run); grep -Eq 'LARP_PRELOAD_THREADS:[[:space:]]+high' <<<"$out"; grep -Eq 'LARP_FRAME_RATE:[[:space:]]+30' <<<"$out"
out=$(run LARP_PRELOAD_THREADS=4); grep -Eq 'LARP_PRELOAD_THREADS:[[:space:]]+4' <<<"$out"
printf 'preload_threads=invalid\n' > "$tmp/rel/options.ini"
if run > /dev/null; then echo 'invalid option unexpectedly accepted' >&2; exit 1; fi
printf 'regular LARP\n' > "$tmp/rel/BUILD.txt"
out=$(run); grep -Eq 'LARP_PRELOAD_THREADS:[[:space:]]*$' <<<"$out"
echo 'Neo options integration: passed'
