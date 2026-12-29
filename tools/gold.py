import sys,pickle
g=pickle.load(open('null.gold','rb'));o=pickle.load(open('null.ours','rb'))
for i in map(int,sys.argv[1:]):
    a=g[i][1];b=o.get(i,('',[]))[1];print('##',i)
    for x in sorted(set(a)|set(b),key=lambda x:x[3]): print(' ','=' if x in a and x in b else 'R' if x in a else 'o',x)
