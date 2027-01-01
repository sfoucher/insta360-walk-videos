# cut every not-yet-exported part in two so each export fits the tool timeout (run in day folder)
import json,os,shutil
def at(k,f):
    if f<=k[0]['frame']: return k[0]['value']
    for a,b in zip(k,k[1:]):
        if a['frame']<=f<=b['frame']: return a['value']+(b['value']-a['value'])*(f-a['frame'])/(b['frame']-a['frame'])
    return k[-1]['value']
def cut(s,lo,hi):
    r=dict(s,duration_frames=hi-lo)
    for key,k in s.items():
        if isinstance(k,list) and k and 'frame' in k[0]:
            fr=sorted({lo,hi-1}|{x['frame'] for x in k if lo<x['frame']<hi-1})
            r[key]=[dict(frame=f-lo,value=at(k,f),ease='linear') for f in fr]
            assert all(abs(at(r[key],f-lo)-at(k,f))<1e-6 for f in range(lo,hi)),key
    return r
P=json.load(open('plan.json'))
if not os.path.exists('plan.orig.json'): shutil.copy('plan.json','plan.orig.json')
parts=[]
for n,rec,o,l in P['parts']:
    if os.path.exists(n+'.mp4') or l<=900: parts.append([n,rec,o,l]); continue
    s=json.load(open(n+'.json')); m=l//2
    assert s['duration_frames']==l
    for suf,lo,hi in (('a',0,m),('b',m,l)):
        json.dump(cut(s,lo,hi),open(n+suf+'.json','w'))
        parts.append([n+suf,rec,o+lo,hi-lo])
assert sum(p[3] for p in parts)==P['total']
P['parts']=parts; json.dump(P,open('plan.json','w'))
m=[p[0] for p in parts if not os.path.exists(p[0]+'.mp4')]
print(len(m),'to export:',' '.join(m))
