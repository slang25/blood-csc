# ddiff.py OURS THEIRS: where the constants of FieldRva and other raw parts differ
import sys
a=open(sys.argv[1],'rb').read(); b=open(sys.argv[2],'rb').read()
runs=[]; 
for i in range(min(len(a),len(b))):
    if a[i]!=b[i]:
        if runs and i-runs[-1][1]<=8: runs[-1][1]=i
        else: runs.append([i,i])
for s,e in runs[:40]: print(hex(s),e-s+1,a[s-8:e+9].hex(' '),'|',b[s-8:e+9].hex(' '))
