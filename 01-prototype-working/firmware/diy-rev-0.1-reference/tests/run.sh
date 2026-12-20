#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
for mode in 0 1; do
  g++ -std=c++17 -Wall -Wextra -Werror -DFRANKS_HW_FLOW="$mode" -I. bridge_test.cpp -o "$d/bridge"
  "$d/bridge"
done
printf '%s\n' 'PASS: both host test configurations, binary bytes, partial writes, reconnect and pairing timer.'
