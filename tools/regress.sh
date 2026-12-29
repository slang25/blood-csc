#!/bin/bash
# regress.sh: everything that has to stay the same, byte for byte, four at a time. NOBUILD=1: do not build first
cd ~/.cache/blood-csc; [ -n "$NOBUILD" ] || ./fast.sh || exit 1
{ echo cs corpus1; echo core core; for p in polly money fusion saying brighter human serilog lite mediatr csv npgsql json fluent automap; do echo probe $p; done; for f in try/*.cs; do echo try $(basename $f .cs); done; } |
  systemd-run --user --scope -q -p MemoryMax=8G xargs -P ${J:-4} -L1 ./one.sh > regress.out
echo "$(grep -c SAME regress.out) same; different: $(grep DIFFERENT regress.out | cut -d' ' -f1 | sort | tr '\n' ' ')"
