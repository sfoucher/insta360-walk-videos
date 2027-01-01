# video.json chapters+cards -> index.html + slots.json (render with HyperFrames to cards.webm, transparent).
# Needs gsap.min.js beside index.html (npm i gsap).
import json
C=json.load(open('video.json',encoding='utf-8'))
TOP={c['title'] for c in C['chapters']+C.get('cards',[]) if c.get('top')}  # "top": true moves a card to the top
V=[(c['t'],8,f'CHAPTER {i+1}'+(f" · {C['kicker']}" if i==0 else ''),c['title'],'+'+c['coming']) for i,c in enumerate(C['chapters'])]
busy=sorted((t,t+d) for t,d,*_ in V)
for c in sorted(C.get('cards',[]),key=lambda c:c['t']):
    t,d=c['t'],c.get('dur',6)
    for a,b in sorted(busy):
        if t<b+.5 and t+d+.5>a: t=b+.5
    assert t-c['t']<=12, ('card pushed too far',c['title'],c['t'],t)
    busy.append((t,t+d)); V.append((t,d,C['area'],c['title'],c.get('fact')))
V.sort(key=lambda v:v[0])
S=[];tops=[];body=js='';t=0
for i,(at,d,k,title,fact) in enumerate(V):
    S.append((t,d,at))
    top=i==0 or title in TOP
    if top: tops.append([at,at+d])
    cls='card intro' if top else 'card'
    fact_html=f'<div class="fact"><b>{"Coming up" if fact[0]=="+" else "Fun fact"}</b>{fact.lstrip("+")}</div>' if fact else ''
    body+=f'<div id="c{i}" class="clip {cls}" data-start="{t}" data-duration="{d}" data-track-index="0"><div class="box"><div class="bar"></div><div><div class="kick">{k}</div><div class="title">{title}</div>{fact_html}</div></div></div>\n'
    js+=f'''tl.fromTo("#c{i} .box",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.6,ease:"power3.out"}},{t});
tl.fromTo("#c{i} .bar",{{scaleY:0}},{{scaleY:1,duration:.5,ease:"power3.out"}},{t+.2});
tl.fromTo("#c{i} .title, #c{i} .fact",{{opacity:0,y:24}},{{opacity:1,y:0,duration:.5,stagger:.25,ease:"power2.out"}},{t+.25});
tl.to("#c{i} .box",{{opacity:0,x:-30,duration:.5,ease:"power2.in"}},{t+d-.5});
'''
    t+=d
json.dump(S,open('slots.json','w'));json.dump(tops,open('tops.json','w'))
open('index.html','w',encoding='utf-8').write(f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"><script src="gsap.min.js"></script><style>
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1920px;height:1080px;overflow:hidden;background:transparent}}
#root{{position:relative;width:1920px;height:1080px;font-family:'Montserrat',sans-serif;color:#fff}}
.card{{position:absolute;left:70px;bottom:80px}}
.intro{{left:0;right:0;top:90px;bottom:auto;display:flex;justify-content:center}}
.box{{display:flex;gap:28px;padding:28px 40px 28px 28px;background:rgba(12,18,32,.72);border-radius:18px;max-width:1150px}}
.bar{{width:8px;border-radius:4px;background:#ffc857;transform-origin:top}}
.kick{{font-size:24px;letter-spacing:.2em;color:#ffc857;font-weight:700}}
.title{{font-size:60px;font-weight:700;margin-top:6px}}
.fact{{font-size:32px;line-height:1.35;margin-top:12px}}.fact b{{color:#ffc857;margin-right:14px}}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{t}" data-width="1920" data-height="1080">
{body}</div><script>const tl=gsap.timeline({{paused:true}});
{js}window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;tl.seek(0);</script></body></html>''')
print(t)
