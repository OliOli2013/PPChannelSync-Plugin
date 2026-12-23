#!/bin/sh
# Use the same verified installer during tests. Never restart Enigma2 automatically.
set -eu
sh "$(dirname "$0")/installer.sh"
