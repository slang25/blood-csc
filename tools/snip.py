import sys
src=open('/home/stu/.cache/blood-csc/snip/src.pack','rb').read();at=[];p=0
while p<len(src): n=int.from_bytes(src[p:p+4],'little');at.append((p+4,n));p+=4+n
want=set(map(int,sys.argv[1:]))
for i in want: print('=====',i);print(src[at[i][0]:at[i][0]+at[i][1]][:int(__import__("os").environ.get("LEN","900"))].decode(errors='replace'))
