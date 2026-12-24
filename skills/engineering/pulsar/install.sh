#!/bin/sh
# Pulsar moved to its own repository. This keeps the earlier address of its installer alive.
set -eu
new="$(mktemp)"
trap 'rm -f "$new"' EXIT
curl -fsSL https://raw.githubusercontent.com/LuCazzola/pulsar/main/install.sh -o "$new" || { echo "pulsar: GitHub did not give the installer. Is there a connection?" >&2; exit 1; }
sh "$new"
