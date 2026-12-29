#!/bin/bash
# regress.sh: everything that has to stay the same, byte for byte
cd ~/.cache/blood-csc; ./fast.sh || exit 1
NOBUILD=1 ./pe.sh | tail -3; sha256sum ours/Microsoft.CodeAnalysis.CSharp.dll | grep -q ^7ba2cf60f0b97a2b && echo "corpus 1 IDENTICAL" || echo "corpus 1 DIFFERENT"
NOBUILD=1 ./corpus.sh core Microsoft.CodeAnalysis.dll | tail -4
for p in polly money fusion saying brighter human serilog lite mediatr csv npgsql json fluent automap; do echo "$p: $(probe/cmp.sh $p | grep -c IDENTICAL)"; done
./whole.sh | grep -v SAME
