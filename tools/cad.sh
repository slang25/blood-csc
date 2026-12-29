#!/bin/bash
# cad.sh: attributes of the second corpus that only one of us has
cd ~/.cache/blood-csc; export LC_ALL=C; python3 ca.py cg | sort > core/g.ca; python3 ca.py co | sort > core/o.ca; comm -23 core/g.ca core/o.ca | sed 's/^/- /' > core/ca.miss; comm -13 core/g.ca core/o.ca | sed 's/^/+ /'> core/ca.more; sort -k2 core/ca.miss core/ca.more | cut -c1-${W:-230} | head -${N:-80}
