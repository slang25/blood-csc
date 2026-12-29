#!/bin/bash
# both.sh TRY [LINES]: build, both corpora, one try file; stops if the build fails
cd ~/.cache/blood-csc; ./go.sh "$1" ${2:-60} || exit 1
NOBUILD=1 B=${B:-40} ./cgo.sh --groups ${G2:-12} --show ${S2:-0} | cut -c1-${W:-150}
