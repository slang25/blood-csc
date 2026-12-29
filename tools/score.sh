#!/bin/bash
# score.sh [options of score.py]
cd ~/.cache/blood-csc; systemd-run --user --scope -q -p MemoryMax=8G timeout 115 python3 "$(cat proj)/tools/score.py" diag bin/csc snip/src.pack "$@"
