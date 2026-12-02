#!/bin/sh
# Run lucix straight from this checkout, from any directory, with nothing installed but uv: `./lucix.sh denoise
# SOURCE... --task TASK` is `lucix denoise SOURCE... --task TASK`. It runs the skill's own script, so the skill and
# this launcher always behave the same.
exec "$(dirname "$(realpath "$0")")/skills/lucix/scripts/lucix.sh" "$@"
