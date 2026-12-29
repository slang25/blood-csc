#!/usr/bin/env python3
# rows.py FILE TABLE_HEX: the rows of a metadata table, names resolved
import sys,os
sys.path.insert(0,os.path.join(open(os.path.expanduser('~/.cache/blood-csc/proj')).read().strip(),'tools'))
from pe import Pe
p=Pe(sys.argv[1]); t=int(sys.argv[2],16)
for i in range(p.count[t]):
    r=p.raw(t,i); out=[]
    print(i+1,r)
