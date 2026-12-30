#!/bin/bash
# all.sh [debug|plus]: builds, then compiles every try file and the 16 real assemblies like a Debug build (debug) and with
# /debug+ /optimize+ (plus); says what is not the same as Roslyn's. JOBS=8 at a time. NOBUILD=1 skips the build.
# The first run makes Roslyn's versions, which takes some minutes.
T=$(dirname $(realpath $0)); H=~/.cache/blood-csc-debug; mkdir -p $H; cd $T/../..
[ -n "$NOBUILD" ] || { blood check > $H/check.out 2>&1 || { head -40 $H/check.out; exit 1; }; blood build --release -o $H/csc > $H/build.out 2>&1 || { tail -5 $H/build.out; exit 1; }; }
for f in $T/../try/*.cs; do cmp -s $f ~/.cache/blood-csc/try/$(basename $f) || cp $f ~/.cache/blood-csc/try/; done
for m in ${1:-debug plus}; do
  echo $m corpus all; echo $m core all
  for n in npgsql human json lite brighter fusion polly automap money csv serilog mediatr saying fluent; do echo $m probe $n; done
  for f in $T/../try/*.cs; do echo $m try $(basename $f .cs); done
done | xargs -P ${JOBS:-6} -L 1 $T/one.sh > $H/all.out
for m in ${1:-debug plus}; do echo "$m: $(grep "^$m" $H/all.out | grep -c ": same same$") of $(grep -c "^$m" $H/all.out) the same"; done
grep -v ": same same$" $H/all.out | sort | cut -c1-170
