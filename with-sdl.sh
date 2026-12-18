#!/bin/bash
set -euo pipefail
if (( $# == 0 )); then echo 'Usage: ./with-sdl.sh command [args...]' >&2; exit 2; fi
mapping=$(cat "$(dirname "$0")/gamecontrollerdb.txt")
export SDL_GAMECONTROLLERCONFIG="${SDL_GAMECONTROLLERCONFIG:+$SDL_GAMECONTROLLERCONFIG$'\n'}$mapping"
exec "$@"
