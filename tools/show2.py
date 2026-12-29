# show2.py CODE [N] [LEN]: snippets where we say CODE and Roslyn does not
import subprocess,sys,re
o=subprocess.run(['bash','score.sh','-n','34781','-s','B','-v','false','-w',sys.argv[1],'-k','400'],capture_output=True,text=True,errors='replace',cwd='/home/stu/.cache/blood-csc').stdout
L=int(sys.argv[3]) if len(sys.argv)>3 else 400
bs=[re.sub(r'\s*\n\s*',' ',b) for b in re.split(r'(?m)^----- ',o)[1:]]
bs.sort(key=len); step=max(1,len(bs)//int(sys.argv[2] if len(sys.argv)>2 else 10))
for b in bs[::step]: print('--',b[:L])
