#!/usr/bin/env bash
# Mutation testing gate: fails as soon as one mutant survives or is not covered.
#
# mutmut skips every decorated function, which would hide all handlers and adapters
# (@override). It therefore runs on a copy of the project without @override, a no-op at runtime.
set -euo pipefail

workdir=$(mktemp -d)
cp -r pyproject.toml config_di.py src tests "$workdir"
cd "$workdir"
mkdir tmp
find src -name '*.py' -exec sed -i '/^ *@override$/d' {} +

mutmut run > mutmut.log 2>&1 || { tr '\r' '\n' < mutmut.log | tail -40; exit 1; }
tr '\r' '\n' < mutmut.log | grep -E '[0-9]+/[0-9]+' | tail -1

survivors=$(mutmut results | grep -E ': ' || true)
if [ -n "$survivors" ]; then
    echo "$survivors"
    echo "$survivors" | awk -F: '{gsub(/ /, "", $1); print $1}' | while read -r mutant; do mutmut show "$mutant"; done
    exit 1
fi
