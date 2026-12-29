#!/bin/bash
# ca.sh NAME [N]: custom attributes that only one of us has, by kind; then N of them
export LC_ALL=C; cd ~/.cache/blood-csc/probe; n=$1; dll=$(cat $n/dll)
python3 ../ca.py $n/theirs/$dll | sort > $n/g.ca; python3 ../ca.py $n/ours/$dll | sort > $n/o.ca
comm -23 $n/g.ca $n/o.ca | sed 's/^/-\t/' > $n/ca.diff; comm -13 $n/g.ca $n/o.ca | sed 's/^/+\t/' >> $n/ca.diff
cut -f1,2,4 $n/ca.diff | sort | uniq -c | sort -rn | head -40; head -${2:-0} $n/ca.diff | cut -c1-260
