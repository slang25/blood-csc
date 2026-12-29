#!/usr/bin/env python3
"""Renders DESIGN.md as one self-contained HTML page. Usage: render_design.py DESIGN.md OUT"""
import html,re,sys
HEAD='<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>C# compiler in Blood</title><style>:root{--bg:#fbfaf8;--fg:#1d1c1a;--mut:#6a655d;--line:#dcd7ce;--acc:#a3211f;--code:#efebe4}\n@media(prefers-color-scheme:dark){:root{--bg:#171615;--fg:#e9e5de;--mut:#a09a90;--line:#38352f;--acc:#f0716b;--code:#25231f}}\nbody{margin:0;background:var(--bg);color:var(--fg);font:17px/1.6 system-ui,sans-serif}main{max-width:46rem;margin:0 auto;padding:2.5rem 1rem 5rem}\nh1{font-size:2rem;line-height:1.2;margin:0 0 .5rem}h2{font-size:1.3rem;margin:2.6rem 0 .6rem;padding-top:1rem;border-top:1px solid var(--line)}\ncode{background:var(--code);padding:.1em .3em;border-radius:3px;font-size:.88em}.t{overflow-x:auto;margin:1rem 0}table{border-collapse:collapse;width:100%;font-size:.93rem}\nth,td{text-align:left;vertical-align:top;padding:.45rem .8rem .45rem 0;border-bottom:1px solid var(--line)}th{color:var(--mut);font-weight:600}td strong{color:var(--acc)}li{margin:.35rem 0}</style><main>'
def inline(t):
    t=html.escape(t,quote=False);t=re.sub(r'`([^`]+)`',r'<code>\1</code>',t);return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
out=[]
for b in re.split(r'\n\s*\n',open(sys.argv[1]).read().strip()):
    l=b.split('\n')
    if m:=re.match(r'(#+) (.*)',b): out.append(f'<h{len(m[1])}>{inline(m[2])}</h{len(m[1])}>')
    elif l[0].startswith('|'):
        rows=[[inline(c.strip()) for c in x.strip('|').split('|')] for x in l]
        row=lambda r,t:'<tr>'+''.join(f'<{t}>{c}</{t}>' for c in r)+'</tr>'
        out.append('<div class=t><table>'+row(rows[0],'th')+''.join(row(r,'td') for r in rows[2:])+'</table></div>')
    elif re.match(r'(- |\d+\. )',b):
        tag='ul' if b[0]=='-' else 'ol';out.append(f'<{tag}>'+''.join('<li>'+inline(re.sub(r'^(- |\d+\. )','',x))+'</li>' for x in l)+f'</{tag}>')
    else: out.append('<p>'+inline(' '.join(l))+'</p>')
open(sys.argv[2],'w').write(HEAD+'\n'.join(out)+'</main></html>\n')
