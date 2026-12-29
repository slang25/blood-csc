#!/bin/bash
# whole.sh [names]: compile each try file with Roslyn and with ours, compare the assemblies byte by byte
cd ~/.cache/blood-csc
for f in ${@:-$(cd try; ls *.cs | sed 's/\.cs$//')}; do r=$(X=$f NOBUILD=1 ./pe.sh 2>&1 | head -40 | tr '\n' ' ' | cut -c1-230); if cmp -s try/o/g.dll try/g.dll; then echo "$f SAME"; else echo "$f DIFF $r"; fi; done
