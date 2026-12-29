#!/bin/bash
# all.sh: builds, then compiles every try file and the 16 real assemblies with and without a PDB, and options.sh; says what is
# not the same as Roslyn's. JOBS=8 at a time. The first run makes Roslyn's versions, which takes some minutes.
T=$(dirname $(realpath $0)); H=~/.cache/blood-csc-pdb; mkdir -p $H/{bin,try,gn,gp,w}; cd $T/../..
blood check > $H/check.out 2>&1 || { head -40 $H/check.out; exit 1; }
blood build --symbols -o $H/bin/csc > $H/build.out 2>&1 || { tail -5 $H/build.out; exit 1; }
cd $H; for f in $T/../try/*.cs; do cmp -s $f try/$(basename $f) || cp $f try/; done
sed 's|^|/reference:|' ~/.cache/blood-csc/refs.txt > r.rsp
R="corpus core npgsql human json lite brighter fusion polly automap money csv serilog mediatr saying fluent"; F=$(ls try/*.cs | xargs -n1 basename -s .cs)
{ for n in $R; do echo real $n; done; for n in $F; do echo try $n; done; } | xargs -P 4 -L 1 $T/ref.sh > ref.out 2>&1
{ for p in plain pdb; do for n in $R; do echo real $n $p; done; for n in $F; do echo try $n $p; done; done; } | xargs -P ${JOBS:-8} -L 1 bash -c 'p=$3; [ $p = plain ] && p=; $0 $1 $2 $p | sed "s/^/$1 $3 /"' $T/one.sh > all.out
for k in "real plain" "real pdb" "try plain" "try pdb"; do echo "$k: $(grep "^$k" all.out | grep -c ": same$\|: same same$") of $(grep -c "^$k" all.out) the same"; done
grep -v ": same$\|: same same$" all.out | sort | cut -c1-150; $T/options.sh
