#!/bin/bash
# gate.sh: copy the corpus, replace the bodies we give up on by `throw null`, until none is left
C=~/.cache/blood-csc; cd $C; X=base/bin/Release/net11.0/linux-x64/base; rm -rf gate/src
while read -r l; do d="$C/gate/src/${l#$C/roslyn/}"; mkdir -p "$(dirname "$d")"; cp "$l" "$d"; echo "$d"; done < gold/files.txt > gate/files.txt
{ grep "^/keyfile\|^/publicsign" cs.rsp; grep -v "^$C/roslyn/.*\.cs\$" gold/gold.rsp | grep -v "^/analyzer\|^/additionalfile\|\.cs\"\?\$"; cat gate/files.txt; } > gate/g2.rsp
for i in 1 2 3 4; do bin/csc bodies refs.txt gate/files.txt "$(cat cs.sym)" gate/out.txt > gate/run.out 2>&1; tail -1 gate/run.out; [ -s gate/out.txt.bail ] || break; $X stub gate/g2.rsp gate/out.txt.bail | tail -1; done
cut -f1 gate/out.txt.bail | sort | uniq -c
